#!/usr/bin/env python3
"""Level-1 verification: straight from the definitions, no multiplicativity.

sigma(n)  = sum of all divisors d | n
usigma(n) = sum of unitary divisors: d | n with gcd(d, n/d) = 1

Finds every n <= N with sigma(n) = 2*usigma(n) and checks that the
solution set is exactly { 108*s : s squarefree, gcd(s, 6) = 1 },
in particular that every solution is == 108 (mod 216).

Divisor sums are accumulated by the d -> multiples-of-d double loop,
i.e. directly from the definition of "divisor"; nothing about
multiplicative structure is assumed anywhere in this file.
"""
import sys
from math import gcd, isqrt

N = int(sys.argv[1]) if len(sys.argv) > 1 else 10**6

sigma = [0] * (N + 1)
usigma = [0] * (N + 1)
for d in range(1, N + 1):
    for m in range(d, N + 1, d):
        sigma[m] += d
        if gcd(d, m // d) == 1:
            usigma[m] += d

solutions = [n for n in range(1, N + 1) if sigma[n] == 2 * usigma[n]]

# Independently build the predicted set {108*s : s squarefree, gcd(s,6)=1}.
def squarefree(s: int) -> bool:
    return all(s % (k * k) for k in range(2, isqrt(s) + 1))

predicted = [108 * s for s in range(1, N // 108 + 1)
             if gcd(s, 6) == 1 and squarefree(s)]

bad_mod = [n for n in solutions if n % 216 != 108]

print(f"N = {N}")
print(f"solutions found: {len(solutions)}   first few: {solutions[:12]}")
print(f"solutions not == 108 (mod 216): {bad_mod}")
print(f"solution set == {{108*s : s squarefree, gcd(s,6)=1}} ? "
      f"{solutions == predicted}")
assert not bad_mod and solutions == predicted, "CLAIM FAILS"
print("PASS: every solution is 108*s with s squarefree coprime to 6 "
      "(hence == 108 mod 216), and conversely.")
