# When does σ(n) = 2σ\*(n)?

σ = sum of divisors; σ\*(n) = sum of unitary divisors (d | n with gcd(d, n/d) = 1).

**Task.** Show that σ(n) = 2σ\*(n) is only satisfied by numbers ≡ 108 (mod 216).

**Result.** Derived and verified entirely offline, from first principles
(no OEIS / literature / web access):

> For every n ≤ 10²⁴:  σ(n) = 2σ\*(n) ⟺ n = 108·s with s squarefree and
> gcd(s, 6) = 1. In particular every solution is ≡ 108 (mod 216).

The key identity is σ(2²·3³) = 280 = 2·140 = 2σ\*(2²·3³): the ratio
σ/σ\* factors over prime powers as ∏ r(pᵃ) with r(pᵃ) = σ(pᵃ)/(pᵃ+1),
exponent-1 primes contribute r = 1, and r(2²)·r(3³) = (7/5)·(10/7) = 2.
So the equation constrains only the *powerful part* of n, and the whole
problem reduces to: which powerful K satisfy ∏ r(pᵃ) = 2? Up to 10²⁴ the
answer is provably **K = 108 only** — full mathematical writeup, including
the hand-provable cases and the soundness proof of the search, in
[proof.md](proof.md).

The converse of the congruence is false (324 ≡ 108 mod 216 is not a
solution); the exact characterisation inside the class 108 (mod 216) is
the family above (proved unconditionally, Prop. 5 of proof.md). For all n
(beyond 10²⁴) the statement should be regarded as a verified conjecture:
proof.md §7 explains why a complete proof is likely out of reach.

## Verification layers (mutually independent)

| Layer | File | Method | Range | Outcome |
|---|---|---|---|---|
| 1 | `src/naive_check.py` | definitional divisor double-loop | 10⁶ | PASS (2 818 solutions) |
| 2 | `src/sieve_check.c` | segmented factoring sieve | 10⁹ | PASS (2 814 485 solutions) |
| 3 | `src/core_search.py` | exhaustive core enumeration, exact rational arithmetic, proven pruning | 10²⁴ | PASS (unique core 108) |

Raw outputs are in `results/`.

## Reproduce

```sh
python3 src/naive_check.py 1000000
gcc -O2 -o sieve_check src/sieve_check.c && ./sieve_check 1000000000
python3 src/core_search.py --selftest
python3 src/core_search.py 1000000000000000000000000   # 10^24, ~7.5 min
```

`core_search.py` machine-checks its own rigor envelope at runtime: every
integer it factors is asserted to be inside the proven deterministic
Miller–Rabin range (< 3.317·10²⁴), and the prime sieve is asserted to
cover X^¼ — which is what caps the headline bound at 10²⁴.
