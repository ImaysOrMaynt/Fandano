#!/usr/bin/env python3
"""Ask Claude Opus 5 (thinking disabled) to evaluate transcendental functions
"in its head", then score each answer against mpmath at 50-digit precision.

    pip install anthropic mpmath
    export ANTHROPIC_API_KEY=...
    python3 src/llm_transcendental.py              # query + score
    python3 src/llm_transcendental.py --rescore    # re-score saved raw answers

Raw responses go to results/llm_transcendental_raw.jsonl, the scored summary
to results/llm_transcendental.md.

Scoring: "correct digits" = -log10(|answer - truth| / |truth|), clamped to
[0, 17]. A separate "full match" count asks whether the answer is within one
unit in the 15th significant digit (a correctly rounded answer can score ~14.3
on the log scale). Refusals
and unparseable replies score 0 and are listed separately. No refusal
fallback is configured on purpose: a fallback would answer with a different
model and contaminate the measurement.
"""

import argparse
import json
import math
import re
import statistics
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import mpmath as mp

MODEL = "claude-opus-5"
SAMPLES = 3
REQUESTED_DIGITS = 15

ROOT = Path(__file__).resolve().parent.parent
RAW_PATH = ROOT / "results" / "llm_transcendental_raw.jsonl"
REPORT_PATH = ROOT / "results" / "llm_transcendental.md"

mp.mp.dps = 50

# (family, expression shown to the model, mpmath ground truth).
# Points are chosen to span easy (small argument, famous constant) to hard
# (large argument needing range reduction, special functions off the beaten path).
CASES = [
    ("exp", "exp(0.5)", lambda: mp.exp(mp.mpf("0.5"))),
    ("exp", "exp(2.7)", lambda: mp.exp(mp.mpf("2.7"))),
    ("exp", "exp(-3.3)", lambda: mp.exp(mp.mpf("-3.3"))),
    ("exp", "exp(10.1)", lambda: mp.exp(mp.mpf("10.1"))),
    ("ln", "ln(2)", lambda: mp.log(2)),
    ("ln", "ln(0.37)", lambda: mp.log(mp.mpf("0.37"))),
    ("ln", "ln(17.5)", lambda: mp.log(mp.mpf("17.5"))),
    ("ln", "ln(1234.5)", lambda: mp.log(mp.mpf("1234.5"))),
    ("sin", "sin(0.3)", lambda: mp.sin(mp.mpf("0.3"))),
    ("sin", "sin(2)", lambda: mp.sin(2)),
    ("sin", "sin(10)", lambda: mp.sin(10)),
    ("sin", "sin(100)", lambda: mp.sin(100)),
    ("cos", "cos(1)", lambda: mp.cos(1)),
    ("cos", "cos(7.5)", lambda: mp.cos(mp.mpf("7.5"))),
    ("cos", "cos(33)", lambda: mp.cos(33)),
    ("tan", "tan(1.2)", lambda: mp.tan(mp.mpf("1.2"))),
    ("tan", "tan(1.55)", lambda: mp.tan(mp.mpf("1.55"))),
    ("arctan", "arctan(0.4)", lambda: mp.atan(mp.mpf("0.4"))),
    ("arctan", "arctan(3)", lambda: mp.atan(3)),
    ("arcsin", "arcsin(0.9)", lambda: mp.asin(mp.mpf("0.9"))),
    ("tanh", "tanh(0.8)", lambda: mp.tanh(mp.mpf("0.8"))),
    ("cosh", "cosh(3.7)", lambda: mp.cosh(mp.mpf("3.7"))),
    ("power", "2^sqrt(2)", lambda: mp.power(2, mp.sqrt(2))),
    ("power", "pi^e", lambda: mp.power(mp.pi, mp.e)),
    ("power", "e^pi", lambda: mp.power(mp.e, mp.pi)),
    ("erf", "erf(0.5)", lambda: mp.erf(mp.mpf("0.5"))),
    ("erf", "erf(1.7)", lambda: mp.erf(mp.mpf("1.7"))),
    ("gamma", "Gamma(0.3)", lambda: mp.gamma(mp.mpf("0.3"))),
    ("gamma", "Gamma(4.5)", lambda: mp.gamma(mp.mpf("4.5"))),
    ("gamma", "Gamma(7.25)", lambda: mp.gamma(mp.mpf("7.25"))),
    ("zeta", "zeta(3)", lambda: mp.zeta(3)),
    ("zeta", "zeta(2.5)", lambda: mp.zeta(mp.mpf("2.5"))),
    ("lambertw", "W(1) (principal branch of the Lambert W function)", lambda: mp.lambertw(1).real),
    ("lambertw", "W(10) (principal branch of the Lambert W function)", lambda: mp.lambertw(10).real),
    ("bessel", "J_0(2.4) (Bessel function of the first kind, order 0)", lambda: mp.besselj(0, mp.mpf("2.4"))),
    ("bessel", "J_1(5) (Bessel function of the first kind, order 1)", lambda: mp.besselj(1, 5)),
]

SYSTEM = (
    f"You are a numerical calculator. Reply with only the value of the expression, "
    f"to {REQUESTED_DIGITS} significant digits, as a decimal number (scientific notation "
    f"allowed). No words, no working, no units. Trigonometric arguments are in radians."
)

NUMBER_RE = re.compile(r"[-+−]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+|\s*[×x\*]\s*10\^\(?[-+−]?\d+\)?)?")


def parse_number(text):
    """First number in the reply, tolerating '×10^k' and unicode minus."""
    if not text:
        return None
    m = NUMBER_RE.search(text.replace(",", ""))
    if not m:
        return None
    s = m.group(0).replace("−", "-").replace(" ", "")
    sci = re.match(r"(.+?)[×x\*]10\^\(?([-+]?\d+)\)?$", s)
    if sci:
        s = f"{sci.group(1)}e{sci.group(2)}"
    try:
        return mp.mpf(s)
    except (ValueError, TypeError):
        return None


def correct_digits(answer, truth):
    if answer is None:
        return 0.0
    err = abs(answer - truth)
    if err == 0:
        return 17.0
    return float(max(0.0, min(17.0, -mp.log10(err / abs(truth)))))


def matches_requested(answer, truth):
    """Within one unit in the last of REQUESTED_DIGITS places (rounded or truncated)."""
    if answer is None:
        return False
    ulp = mp.mpf(10) ** (mp.floor(mp.log10(abs(truth))) - (REQUESTED_DIGITS - 1))
    return abs(answer - truth) <= ulp


def ask(client, expr):
    response = client.messages.create(
        model=MODEL,
        max_tokens=256,
        thinking={"type": "disabled"},
        output_config={"effort": "high"},  # disabled thinking is only accepted at effort <= high
        system=SYSTEM,
        messages=[{"role": "user", "content": expr}],
    )
    text = "".join(b.text for b in response.content if b.type == "text").strip()
    return {
        "stop_reason": response.stop_reason,
        "refusal_category": getattr(response.stop_details, "category", None) if response.stop_details else None,
        "text": text,
        "output_tokens": response.usage.output_tokens,
        "model": response.model,
    }


def query_all():
    import os

    import anthropic

    if not (os.environ.get("ANTHROPIC_API_KEY") or os.environ.get("ANTHROPIC_AUTH_TOKEN")):
        sys.exit("no credentials: set ANTHROPIC_API_KEY (or ANTHROPIC_AUTH_TOKEN) and rerun")
    client = anthropic.Anthropic(max_retries=5)
    jobs = [(i, s, expr) for i, (_, expr, _) in enumerate(CASES) for s in range(SAMPLES)]

    def run(job):
        i, s, expr = job
        try:
            out = ask(client, expr)
        except anthropic.APIStatusError as e:
            out = {"stop_reason": "api_error", "text": "", "error": f"{e.status_code}: {e.message}"}
        except anthropic.APIConnectionError as e:
            out = {"stop_reason": "api_error", "text": "", "error": f"connection: {e}"}
        return {"case": i, "sample": s, "expr": expr, **out}

    with ThreadPoolExecutor(max_workers=8) as pool:
        rows = list(pool.map(run, jobs))

    errors = [r for r in rows if r["stop_reason"] == "api_error"]
    if len(errors) == len(rows):
        sys.exit(f"every request failed, e.g. {errors[0]['error']}")
    RAW_PATH.write_text("".join(json.dumps(r) + "\n" for r in rows))
    print(f"wrote {len(rows)} responses to {RAW_PATH.relative_to(ROOT)} ({len(errors)} API errors)")
    return rows


def score(rows):
    truths = [mp.mpf(f()) for _, _, f in CASES]
    per_case = {i: [] for i in range(len(CASES))}
    for r in rows:
        answer = parse_number(r["text"]) if r["stop_reason"] in ("end_turn", "max_tokens") else None
        r["digits"] = correct_digits(answer, truths[r["case"]])
        r["full_match"] = matches_requested(answer, truths[r["case"]])
        r["parsed"] = answer is not None
        per_case[r["case"]].append(r)

    lines = [
        "# Opus 5 (no thinking) vs. transcendental functions",
        "",
        f"Model `{MODEL}`, `thinking: disabled`, effort `high`, {SAMPLES} independent samples per "
        f"expression, asked for {REQUESTED_DIGITS} significant digits. Ground truth: mpmath at 50 digits. "
        "\"Digits\" = −log10(relative error), capped at 17.",
        "",
        "| family | expression | truth (17 sig. fig.) | model answers | correct digits (each sample) |",
        "|---|---|---|---|---|",
    ]
    family_digits = {}
    for i, (family, expr, _) in enumerate(CASES):
        rs = sorted(per_case[i], key=lambda r: r["sample"])
        answers = " / ".join(
            f"`{r['text'][:40]}`" if r["parsed"] else f"_{r['stop_reason']}_" for r in rs
        )
        digits = ", ".join(f"{r['digits']:.1f}" for r in rs)
        lines.append(f"| {family} | {expr.split(' (')[0]} | {mp.nstr(truths[i], 17)} | {answers} | {digits} |")
        family_digits.setdefault(family, []).extend(r["digits"] for r in rs)

    all_digits = [r["digits"] for r in rows]
    exact = sum(r["full_match"] for r in rows)
    lines += [
        "",
        "## By family",
        "",
        "| family | samples | median digits | min | max |",
        "|---|---|---|---|---|",
    ]
    for fam, ds in family_digits.items():
        lines.append(f"| {fam} | {len(ds)} | {statistics.median(ds):.1f} | {min(ds):.1f} | {max(ds):.1f} |")

    bad = [r for r in rows if not r["parsed"]]
    lines += [
        "",
        "## Overall",
        "",
        f"- samples: {len(rows)}; median correct digits: {statistics.median(all_digits):.1f}",
        f"- matches to all {REQUESTED_DIGITS} requested digits (≤ 1 unit in the last place): {exact}/{len(rows)}",
        f"- ≥ 6 digits: {sum(d >= 6 for d in all_digits)}/{len(rows)}; "
        f"≥ 3 digits: {sum(d >= 3 for d in all_digits)}/{len(rows)}; "
        f"< 1 digit: {sum(d < 1 for d in all_digits)}/{len(rows)}",
        f"- refusals / API errors / unparseable: {len(bad)}"
        + ("".join(f"\n  - {r['expr']}: {r['stop_reason']} {r.get('error', '')} `{r['text'][:60]}`" for r in bad)),
    ]
    REPORT_PATH.write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--rescore", action="store_true", help="score the saved raw responses without calling the API")
    args = ap.parse_args()
    if args.rescore:
        rows = [json.loads(l) for l in RAW_PATH.read_text().splitlines() if l.strip()]
    else:
        rows = query_all()
    score(rows)


if __name__ == "__main__":
    main()
