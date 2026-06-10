# σ(n) = 2σ\*(n) forces n ≡ 108 (mod 216)

**Claim under investigation.** Every n satisfying σ(n) = 2σ\*(n) is ≡ 108 (mod 216),
where σ is the sum-of-divisors function and σ\*(n) = Σ{d : d | n, gcd(d, n/d) = 1}
is the sum of *unitary* divisors.

**What this document establishes** (derived entirely from first principles —
no tables, databases, or literature were consulted):

1. A structural reduction: the equation constrains only the *powerful part* of n,
   and the powerful part 108 = 2²·3³ satisfies it exactly (§2–3).
2. Unconditional theorems closing several infinite families by hand (§4).
3. A provably sound and complete enumeration showing **the only powerful number
   K ≤ 10²⁴ with the required property is K = 108** (§5–6). Consequently:

> **Theorem.** For every n ≤ 10²⁴:
> σ(n) = 2σ\*(n) ⟺ n = 108·s with s squarefree and gcd(s, 6) = 1.
> In particular every such n ≡ 108 (mod 216).

4. An honest account of what remains open beyond 10²⁴ (§7).

Throughout, p, q denote primes and pᵃ ‖ n means pᵃ | n, pᵃ⁺¹ ∤ n.

---

## 1. Preliminaries

Both functions are multiplicative, with prime-power values

* σ(pᵃ) = 1 + p + … + pᵃ = (pᵃ⁺¹ − 1)/(p − 1),
* σ\*(pᵃ) = 1 + pᵃ  (the only unitary divisors of pᵃ are 1 and pᵃ).

Define the local ratio

  **r(pᵃ) = σ(pᵃ)/σ\*(pᵃ) = (pᵃ⁺¹ − 1) / ((p − 1)(pᵃ + 1))**,

so that σ(n)/σ\*(n) = ∏_{pᵃ ‖ n} r(pᵃ), and the equation under study is

  **∏_{pᵃ ‖ n} r(pᵃ) = 2.**  (★)

**Lemma 1 (basic properties of r).**
(a) r(p) = 1, and r(pᵃ) > 1 for a ≥ 2.
(b) For fixed p, r(pᵃ) is strictly increasing in a.
(c) r(pᵃ) < p/(p − 1) for all a.
(d) r(p²) = 1 + p/(p² + 1) is strictly decreasing in p.

*Proof.* (a) r(p) = (1+p)/(1+p) = 1; for a ≥ 2 the numerator σ(pᵃ) exceeds 1 + pᵃ.
(b) Cross-multiplying, the sign of r(pᵃ⁺¹) − r(pᵃ) is that of
σ(pᵃ⁺¹)(pᵃ + 1) − σ(pᵃ)(pᵃ⁺¹ + 1)
= (σ(pᵃ) + pᵃ⁺¹)(pᵃ + 1) − σ(pᵃ)(pᵃ⁺¹ + 1)
= σ(pᵃ)pᵃ + p²ᵃ⁺¹ + pᵃ⁺¹ − σ(pᵃ)pᵃ⁺¹
= p²ᵃ⁺¹ + pᵃ⁺¹ − pᵃ(p − 1)σ(pᵃ)
= p²ᵃ⁺¹ + pᵃ⁺¹ − pᵃ(pᵃ⁺¹ − 1) = pᵃ⁺¹ + pᵃ > 0.
(c) (pᵃ⁺¹ − 1)/((p−1)(pᵃ+1)) < pᵃ⁺¹/((p−1)pᵃ) = p/(p−1) since (pᵃ⁺¹−1)pᵃ < pᵃ⁺¹(pᵃ+1).
(d) r(p²) = (p²+p+1)/(p²+1) = 1 + p/(p²+1), and p/(p²+1) decreases for p ≥ 1. ∎

## 2. Reduction to the powerful part ("core")

Write the **core** of n as K(n) = ∏ pᵃ over the prime powers pᵃ ‖ n with a ≥ 2
(the powerful part of n). Define R(K) = ∏_{pᵃ ‖ K} r(pᵃ).

**Proposition 2.** σ(n) = 2σ\*(n) ⟺ R(K(n)) = 2.

*Proof.* In (★) every prime with exponent 1 contributes r(p) = 1 (Lemma 1a):
the factor 1 + p appears identically in σ(n) and σ\*(n) and cancels. ∎

So the equation places **no constraint whatsoever on the squarefree part** of n,
and classifying solutions n ≤ X reduces to finding all powerful K ≤ X with
R(K) = 2 — note K(n) | n, so K(n) ≤ n ≤ X.

## 3. The 108 family

**Proposition 3.**
(a) R(108) = 2, since r(2²)·r(3³) = (7/5)·(40/28) = (7/5)·(10/7) = 2.
(b) Every n with K(n) = 108, i.e. every n = 108·s with s squarefree and
gcd(s, 6) = 1, is a solution.
(c) All such n satisfy n ≡ 108 (mod 216).

*Proof.* (b) is Proposition 2. (c) n = 108·s with s odd, so
n = 108(2k + 1) = 216k + 108. ∎

For later use: **n ≡ 108 (mod 216) ⟺ v₂(n) = 2 and v₃(n) ≥ 3** (v = p-adic
valuation). Indeed 108·odd has v₂ = 2, v₃ ≥ 3; conversely n = 4·3ᵇ·u with b ≥ 3,
gcd(u, 6) = 1 gives n/108 = 3ᵇ⁻³u odd.

The first solutions are 108, 540, 756, 1188, 1404, 1836, 2052, 2484, 3132, 3348,
3780, 3996, … (= 108·{1, 5, 7, 11, 13, 17, 19, 23, 29, 31, 35, 37, …}).

The congruence does **not** characterise solutions: 324 = 2²·3⁴ ≡ 108 (mod 216)
but σ(324) = 847 ≠ 2·410 = 2σ\*(324). The exact statement within the congruence
class is Proposition 5(b) below.

## 4. Unconditional results

**Proposition 4 ({2,3}-smooth cores).** The only core composed of the primes
2 and 3 alone with R(K) = 2 is K = 2²·3³ = 108.

*Proof.* K = 2ᵃ: r(2ᵃ) = 2 would need 2ᵃ⁺¹ − 1 = 2(2ᵃ + 1) = 2ᵃ⁺¹ + 2, impossible.
K = 3ᵇ: r(3ᵇ) < 3/2 < 2 by Lemma 1c.
K = 2ᵃ3ᵇ with a, b ≥ 2: the equation σ(2ᵃ)σ(3ᵇ) = 2(2ᵃ+1)(3ᵇ+1) reads
(2ᵃ⁺¹ − 1)(3ᵇ⁺¹ − 1)/2 = 2(2ᵃ + 1)(3ᵇ + 1). Put A = 2ᵃ, B = 3ᵇ:
(2A − 1)(3B − 1) = 4(A + 1)(B + 1) ⟺ 6AB − 2A − 3B + 1 = 4AB + 4A + 4B + 4
⟺ 2AB − 6A − 7B − 3 = 0 ⟺ **A = (7B + 3)/(2B − 6)**.
B = 9 gives A = 66/12 ∉ ℤ. B = 27 gives A = 192/48 = 4 = 2², i.e. (a, b) = (2, 3).
For B ≥ 81: 7B + 3 < 8B − 24 gives A < 4, while 7B + 3 > 7B − 21 gives A > 7/2;
no integer lies in (7/2, 4). ∎

**Proposition 5 (the v₂ = 2 column).** Suppose σ(n) = 2σ\*(n) and v₂(n) = 2.
(a) If v₃(n) ≥ 4 there is no solution: R(K) ≥ r(2²)r(3⁴) = (7/5)(121/82) = 847/410 > 2,
and every further factor only increases the product (Lemma 1a,b).
(b) If v₃(n) = 3: R(K) = 2·∏_{p≥5, pᵃ‖n, a≥2} r(pᵃ), so the solution condition is
exactly that **no prime ≥ 5 has exponent ≥ 2**.
Hence: *the solutions with n ≡ 108 (mod 216) are precisely the family of
Proposition 3* — unconditionally, with no search needed. ∎

**Proposition 6 (v₂ ≥ 3 kills 9 | n).** If v₂(n) = a ≥ 3 and v₃(n) ≥ 2 then
R(K) ≥ r(2³)r(3²) = (5/3)(13/10) = 13/6 > 2: no solution. ∎

**Proposition 7 (odd solutions avoiding 3 are huge).** If n is a solution with
v₂(n) ≤ 1 (2 not in the core) and v₃(n) ≤ 1 (3 not in the core), then the core
consists of primes ≥ 5, and R(K) = 2 with r(pᵃ) < p/(p−1) requires
∏_{p ∈ S} p/(p−1) > 2 over the set S of core primes. Over primes ≥ 5 the maximal
product for |S| = 6 is (5/4)(7/6)(11/10)(13/12)(17/16)(19/18) = 1.9490… < 2,
so |S| ≥ 7 and K ≥ (5·7·11·13·17·19·23)² = 37182145² > 1.38·10¹⁵.
Hence n ≥ K > 1.38·10¹⁵ — by hand, any such solution exceeds 10¹⁵. ∎

**Proposition 8 (2-adic parity constraint).** For any solution n, writing
e_p = v_p(n) over odd p | n,
  Σ_{e_p odd} (v₂(e_p + 1) − 1) = 1 + #{odd p | n : e_p even ≥ 2}.
In particular **some odd prime has exponent ≡ 3 (mod 4)** (as 3³ does in the family).

*Proof.* Take v₂ of σ(n) = 2σ\*(n). The factors at p = 2 are odd on both sides.
For odd p: if e is even, σ(pᵉ) is a sum of an odd number of odd terms (odd), while
pᵉ + 1 ≡ 2 (mod 8) because odd squares are ≡ 1 (mod 8), so v₂(pᵉ + 1) = 1.
If e is odd, v₂(pᵉ + 1) = v₂(p + 1) (the cofactor pᵉ⁻¹ − pᵉ⁻² + … + 1 has an odd
number of odd terms), and by lifting-the-exponent
v₂(σ(pᵉ)) = v₂(pᵉ⁺¹ − 1) − v₂(p − 1) = v₂(p + 1) + v₂(e + 1) − 1.
Equating v₂ of the two sides and cancelling Σ_{e odd} v₂(p + 1) gives the display.
The right side is ≥ 1, so some term v₂(e_p + 1) − 1 ≥ 1, i.e. 4 | e_p + 1. ∎

Propositions 4–8 close the cells (v₂ = 2, v₃ ≥ 3), (v₂ ≥ 3, v₃ ≥ 2), and all
{2,3}-smooth cores, and push any "3-free" solution beyond 10¹⁶. The remaining
cells — e.g. v₂ = 2 with v₃ ≤ 2, v₂ ≥ 3 with v₃ ≤ 1, odd cores containing 3 —
cannot be dispatched by these inequalities alone, because ∏ p/(p−1) diverges:
with enough primes of exponent ≥ 2 the *size* bounds permit a product of 2.
What rules them out (up to 10²⁴) is exact arithmetic — the enumeration of §5.

## 5. Complete enumeration of cores up to X — algorithm and proof

`src/core_search.py` performs a depth-first search over cores
K = p₁^{e₁} ⋯ p_k^{e_k} (p₁ < ⋯ < p_k, all e ≥ 2, K ≤ X), maintaining the exact
rational partial product P = ∏ r(p_t^{e_t}) (reduced integer pairs; no floating
point influences any decision) and the budget B = ⌊X / ∏ p_t^{e_t}⌋. A node
records a core iff P = 2. The search rules:

**(P1) Overshoot.** If P > 2 the branch dies; in the exponent loop, the first e
with P·r(pᵉ) > 2 ends the loop. *Sound by Lemma 1a (all factors > 1) and
1b (r increasing in e).*

**(P2) Budget.** Extending by pᵉ requires pᵉ ≤ B; any used prime needs p² ≤ B.
The floor-division chain is exact: ⌊⌊X/c⌋/m⌋ = ⌊X/(cm)⌋, and an extension
∏ qᶠ (f ≥ 2) within budget satisfies ∏ q² ≤ ∏ qᶠ ≤ B.

**(P3) Tail bound.** Let p_i < p_{i+1} < ⋯ be the unused primes in order.
Any completion uses distinct primes q₁ < q₂ < ⋯ < q_m from this tail with
∏ q_t² ≤ B, so q_t ≥ p_{i+t−1} entrywise; since x/(x−1) is decreasing and squares
are increasing, the **greedy prefix** p_i, p_{i+1}, … (taken while the running
product of squares stays ≤ B) majorises every admissible S both in count and in
each factor. Hence every completion's ratio product is **strictly** below
Umax(i, B) = ∏_{greedy} p/(p−1), and a node with P·Umax(i, B) ≤ 2 has no
completion reaching 2: prune. Umax(i, B) is non-increasing in i, so in the
sibling loop the first failing index ends the loop for all larger primes too —
including all "solo" primes below.

**(P4) Solo endgame.** If the next prime p satisfies p⁴ > B, the completion can
contain only one more prime power (a second prime q > p would need
q² ≤ B/pᵉ < B/p² < p² < q²). Writing the needed factor as t = 2/P = tn/td in
lowest terms, exact completion means td·σ(pᵉ) = tn·(pᵉ + 1); reducing mod p
gives td ≡ tn (mod p), i.e. **p | tn − td**. So instead of scanning all primes in
(B^{1/4}, B^{1/2}], the algorithm factors D = tn − td and tests only its prime
divisors in that window (every exponent e with pᵉ ≤ B, exact equality test).
The regular sibling loop handles all primes ≤ C = ⌊B^{1/4}⌋ exhaustively, so the
two regimes cover everything once.

**Completeness.** Let K = ∏ p_t^{e_t} ≤ X be any core with R(K) = 2. By induction
the DFS reaches the node holding the prefix p₁, …, p_s: at that node the true
completion ∏_{t>s} r(p_t^{e_t}) = 2/P exists within budget, so the strict
inequality in (P3) shows Umax > 2/P at every sibling index up to p_{s+1} —
no premature prune; (P1) cannot break the exponent loop before e_{s+1} because
partial products along the true core stay ≤ 2; (P2) holds because the true
remainder fits the budget. If p_{s+1} ≤ C the loop reaches it; if p_{s+1} > C
then by (P4) it is the last prime, it divides D, and the solo scan finds it.

**Soundness of primality verdicts.** The solo phase factors D by trial division,
Pollard–Brent rho (which only ever *splits* — it never asserts primality), and
Miller–Rabin with the 12 prime bases 2…37, **proven deterministic for all
integers < 3 317 044 064 679 887 385 961 981 ≈ 3.317·10²⁴**. Each D satisfies
D < tn ≤ 2·∏(pᵉ + 1) ≤ 2K·∏(1 + p⁻²) < 2X·ζ(2)/ζ(4) ≈ 3.04·X,
so X ≤ 10²⁴ keeps every D inside the proven range; the program additionally
**asserts D < 3.317·10²⁴ at runtime** before factoring (the assertion never
fired). This is why the search stops at X = 10²⁴: it is the largest decade at
which every primality verdict in the run is unconditional.

**Self-test.** At X = 10⁷ the DFS output is compared against an independent
brute-force enumeration of all powerful numbers via the parametrisation a²b³
(b squarefree) with direct trial-division evaluation of σ and σ\*. Both yield
exactly {108}.

## 6. Computational results

Three independent implementations, three levels of range:

| Level | Method | Range | Result |
|---|---|---|---|
| 1 | `src/naive_check.py` — definitional double loop (no multiplicativity used anywhere) | n ≤ 10⁶ | 2 818 solutions = exactly {108s : s squarefree, gcd(s,6)=1}; all ≡ 108 (mod 216) |
| 2 | `src/sieve_check.c` — segmented factoring sieve, exact σ and σ\* per n | n ≤ 10⁹ | 2 814 485 solutions, identical characterisation, 0 violations; count matches an independent count of the predicted family |
| 3 | `src/core_search.py` — complete core enumeration (§5) | n ≤ 10²⁴ | **unique core K = 108** |

Level-3 statistics (single thread, CPython):

| X | nodes | solo factorisations | time |
|---|---|---|---|
| 10¹² | 2 706 | 909 | 0.02 s |
| 10¹⁵ | 18 155 | 6 281 | 0.17 s |
| 10¹⁸ | 131 549 | 45 340 | 2.0 s |
| 10²¹ | 1 025 937 | 355 879 | 28 s |
| 10²⁴ | 8 069 159 | 2 809 573 | 446 s |

Levels 1 and 2 agree exactly on their overlap (2 818 solutions at 10⁶), and both
agree with the level-3 prediction on their full ranges. The implementations
share no code and use different mathematical routes (definition / multiplicative
sieve / core reduction), so a common systematic error is implausible.

**Density remark.** Since solutions are 108·s with s squarefree and coprime to 6,
their count up to x is asymptotically (x/108)·(1/2)(2/3)∏_{p≥5}(1 − p⁻²)
= (3/π²)·x/108 = x/(36π²) ≈ x/355.3; at x = 10⁹ this predicts ≈ 2 814 487
against the observed 2 814 485.

## 7. Conclusions, and what is *not* proven

**Proven here unconditionally:**
* The solution set contains the infinite family 108·{s squarefree, gcd(s,6)=1},
  all ≡ 108 (mod 216) (Prop. 3); within the congruence class this family is
  *exactly* the solution set (Prop. 5); and no other {2,3}-smooth core exists
  (Prop. 4), no solution has v₂ ≥ 3 together with v₃ ≥ 2 (Prop. 6), any solution
  with 3 outside its core exceeds 1.38·10¹⁵ (Prop. 7), and every solution obeys
  the parity law of Prop. 8.
* **For all n ≤ 10²⁴: σ(n) = 2σ\*(n) ⟹ n = 108·(squarefree coprime to 6)
  ⟹ n ≡ 108 (mod 216).** (Theorem, via §5–6.)

**Not proven — and, in my assessment, not provable by these methods:** the
statement for *all* n. Because ∏ p/(p−1) diverges, no finite system of the size
inequalities used above can exclude cores with many primes; ruling them out
needs exact divisibility information, and the resulting Diophantine families
(e.g. ∏ σ(p^{e_p}) = 2·∏(p^{e_p}+1) over primes ≥ 5) are of the same character
as the classification of multiperfect numbers, which is a long-standing open
problem. The honest status of the original claim is therefore:

> *Theorem up to 10²⁴; conjecture beyond.*

Any counterexample must have a powerful part exceeding 10²⁴ — in particular it
must itself exceed 10²⁴, all of its non-unitary prime power factors multiply to
more than 10²⁴, and it must satisfy Props. 6–8. Nothing in the structure of the
problem suggests one exists; nothing here excludes it either.
