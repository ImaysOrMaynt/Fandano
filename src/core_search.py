#!/usr/bin/env python3
"""Level-3 verification: complete enumeration of solution "cores" up to X.

Reduction (proof.md, Prop. 2): write the powerful part of n as
K = prod p^e over the prime powers p^e || n with e >= 2.  Then

    sigma(n) = 2*usigma(n)   <=>   R(K) := prod_{p^e || K} r(p^e) = 2,
    where r(p^e) = sigma(p^e) / (p^e + 1),

because primes of exponent 1 contribute the same factor 1+p to sigma
and to usigma.  So classifying solutions n <= X reduces to finding all
powerful K <= X with R(K) = 2 (K <= n always, since K | n).

This program enumerates ALL such K <= X by depth-first search over
prime powers in increasing prime order, with exact rational arithmetic
and three rigorously justified devices (proofs in proof.md, Prop. 6):

  P1 (overshoot)  r(p^e) > 1 and r(p^e) is strictly increasing in e,
                  so once the partial product exceeds 2 the branch dies,
                  and the exponent loop may stop at the first overshoot.
  P2 (budget)     every core prime satisfies p^2 <= remaining budget B.
  P3 (tail bound) any completion using distinct primes >= p_i within
                  budget B has ratio product STRICTLY below
                  Umax(i,B) = prod p/(p-1) over the greedy smallest
                  admissible primes p_i, p_{i+1}, ... with cumulative
                  product of squares <= B.  If P*Umax <= 2, prune.
  P4 (solo)       if the smallest next prime p has p^4 > B, at most one
                  more prime power p^e fits (a second prime q > p would
                  need q^2 <= B/p^e < p^2).  Exact completion
                  r(p^e) = t = tn/td (reduced) forces, mod p,
                  td*sigma(p^e) = tn*(p^e+1) ==> td == tn (mod p),
                  i.e. p | tn - td.  So solo candidates are read off
                  the prime factorisation of tn - td instead of
                  scanning all primes up to sqrt(B).

Everything is exact integer arithmetic; floats are never consulted for
a pruning decision.

Usage: core_search.py [X]            (default X = 10**12)
       core_search.py --selftest     (cross-check against an
                                      independent brute-force core
                                      enumeration up to 10**7)
"""
import sys
import time
from math import gcd, isqrt

# ----------------------------------------------------------------------
# prime sieve (regular-range primes; solo primes come from factoring)
# ----------------------------------------------------------------------
def sieve(limit):
    comp = bytearray(limit + 1)
    out = []
    for i in range(2, limit + 1):
        if not comp[i]:
            out.append(i)
            comp[i * i::i] = b"\x01" * len(comp[i * i::i])
    return out

SIEVE_LIMIT = 1_000_000
PRIMES = sieve(SIEVE_LIMIT)

# The Miller-Rabin base set below is PROVEN deterministic for all
# n < 3,317,044,064,679,887,385,961,981 (Sorenson-Webster).  Every solo
# integer D we factor is asserted to lie under this bound at runtime,
# so primality verdicts used by the search are unconditional.
MR_PROVEN_BOUND = 3_317_044_064_679_887_385_961_981

# ----------------------------------------------------------------------
# deterministic Miller-Rabin + Pollard-Brent rho (self-contained)
# ----------------------------------------------------------------------
_MR_BASES = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)  # exact for n < 3.3e24

def is_prime(n):
    if n < 2:
        return False
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % p == 0:
            return n == p
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for a in _MR_BASES:
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True

def _rho(n):
    if n % 2 == 0:
        return 2
    while True:
        x = y = 2 + int(time.time_ns()) % (n - 3)
        c = 1 + int(time.time_ns()) % (n - 2)
        d = 1
        while d == 1:
            x = (x * x + c) % n
            y = (y * y + c) % n
            y = (y * y + c) % n
            d = gcd(abs(x - y), n)
        if d != n:
            return d

def prime_factors(n):
    """Set of prime factors of n (n >= 1)."""
    out, stack = set(), [n]
    while stack:
        m = stack.pop()
        if m == 1:
            continue
        for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47):
            while m % p == 0:
                out.add(p)
                m //= p
        if m == 1:
            continue
        if is_prime(m):
            out.add(m)
            continue
        d = _rho(m)
        stack.append(d)
        stack.append(m // d)
    return out

# ----------------------------------------------------------------------
# core search
# ----------------------------------------------------------------------
def sigma_pp(p, e):
    return (p ** (e + 1) - 1) // (p - 1)

def can_reach(i, B, a, b):
    """True unless it is PROVEN that no completion using distinct primes
    >= PRIMES[i], with product of prime powers <= B, lifts a/b to 2.
    Uses P3: completion ratio < Umax(i,B); prune iff (a/b)*Umax <= 2.
    Conservative (returns True) if the prime list runs out."""
    un, ud = a, 2 * b
    bud, j, npr = B, i, len(PRIMES)
    while True:
        if j >= npr:
            return True  # never happens for our X; be conservative
        p = PRIMES[j]
        pp = p * p
        if pp > bud:
            return un > ud
        bud //= pp
        un *= p
        ud *= p - 1
        if un > ud:
            return True
        j += 1

class Search:
    def __init__(self, X):
        self.X = X
        self.cores = []
        self.path = []
        self.nodes = 0
        self.solo_factored = 0
        self.max_loop = 0

    def record(self, extra=None):
        items = self.path + ([extra] if extra else [])
        val = 1
        for p, e in items:
            val *= p ** e
        self.cores.append((val, tuple(items)))

    def dfs(self, i, a, b, B):
        """Partial product a/b (reduced) over chosen prime powers; next
        prime index >= i; remaining budget B = floor(X / chosen)."""
        self.nodes += 1
        if a == 2 * b:           # product exactly 2: a core (P1: stop)
            self.record()
            return
        # regular loop: next prime taken from PRIMES[j], p <= C = B^(1/4)
        C = isqrt(isqrt(B))
        j, loops = i, 0
        npr = len(PRIMES)
        while j < npr:
            p = PRIMES[j]
            if p * p > B or p > C:
                break
            if not can_reach(j, B, a, b):
                return  # P3 also kills every solo prime q >= PRIMES[j]
            loops += 1
            pe = p * p
            e = 2
            while pe <= B:
                rn, rd = sigma_pp(p, e), pe + 1
                g = gcd(rn, rd)
                rn //= g
                rd //= g
                na, nb = a * rn, b * rd
                g = gcd(na, nb)
                na //= g
                nb //= g
                if na > 2 * nb:  # P1: overshoot, larger e only worse
                    break
                self.path.append((p, e))
                self.dfs(j + 1, na, nb, B // pe)
                self.path.pop()
                e += 1
                pe *= p
            j += 1
        self.max_loop = max(self.max_loop, loops)
        # solo phase (P4): a single prime power q^e, q > C, q >= PRIMES[i]
        q0 = max(C + 1, PRIMES[i] if i < npr else C + 1)
        if q0 * q0 > B:
            return
        # completion needs t = 2b/a < q/(q-1) <= q0/(q0-1)
        g = gcd(2 * b, a)
        tn, td = 2 * b // g, a // g
        if tn * (q0 - 1) >= td * q0:
            return
        D = tn - td  # >= 1 here since t > 1
        if D == 1:
            return
        assert D < MR_PROVEN_BOUND, (
            "solo integer outside the proven deterministic Miller-Rabin "
            "range; extend the base set before trusting this run")
        self.solo_factored += 1
        for q in sorted(prime_factors(D)):
            if q <= C or q < q0 or q * q > B:
                continue
            qe = q * q
            e = 2
            while qe <= B:
                lhs, rhs = td * sigma_pp(q, e), tn * (qe + 1)
                if lhs == rhs:
                    self.record((q, e))
                if lhs > rhs:  # r(q^e) increasing in e
                    break
                qe *= q
                e += 1

    def run(self):
        # completeness of the regular loop needs every prime <= X^(1/4)
        # to be in PRIMES (larger next-primes are in the solo regime)
        assert isqrt(isqrt(self.X)) <= SIEVE_LIMIT, "extend the sieve"
        t0 = time.time()
        self.dfs(0, 1, 1, self.X)
        self.elapsed = time.time() - t0
        return self.cores

# ----------------------------------------------------------------------
# independent brute-force core enumeration (self-test)
# ----------------------------------------------------------------------
def brute_cores(X):
    """All powerful K <= X with sigma(K) = 2*usigma(K), enumerated via
    the classical parametrisation K = a^2 * b^3 (b squarefree) and
    checked by direct trial-division factorisation."""
    powerful = set()
    b = 1
    while b ** 3 <= X:
        bb = b ** 3
        sq = all(b % (k * k) for k in range(2, isqrt(b) + 1))
        if sq:
            aa = 1
            while aa * aa * bb <= X:
                powerful.add(aa * aa * bb)
                aa += 1
        b += 1
    out = []
    for K in sorted(powerful):
        if K == 1:
            continue
        m, sig, usg = K, 1, 1
        d = 2
        while d * d <= m:
            if m % d == 0:
                e = 0
                while m % d == 0:
                    m //= d
                    e += 1
                sig *= (d ** (e + 1) - 1) // (d - 1)
                usg *= d ** e + 1
            d += 1
        if m > 1:
            sig *= 1 + m
            usg *= 1 + m
        if sig == 2 * usg:
            out.append(K)
    return out

# ----------------------------------------------------------------------
if __name__ == "__main__":
    if "--selftest" in sys.argv:
        X = 10 ** 7
        s = Search(X)
        s.run()
        dfs_cores = sorted(v for v, _ in s.cores)
        bf_cores = brute_cores(X)
        print(f"selftest X = {X}")
        print(f"DFS cores:   {dfs_cores}")
        print(f"brute cores: {bf_cores}")
        assert dfs_cores == bf_cores, "SELF-TEST FAILED"
        print("SELF-TEST PASS: DFS agrees with independent brute force.")
        sys.exit(0)

    X = int(sys.argv[1]) if len(sys.argv) > 1 else 10 ** 12
    s = Search(X)
    cores = s.run()
    print(f"X = {X:.3e} = {X}")
    print(f"cores found (powerful K <= X with R(K) = 2):")
    for v, items in sorted(cores):
        desc = " * ".join(f"{p}^{e}" for p, e in items)
        print(f"  K = {v} = {desc}")
    print(f"stats: nodes={s.nodes} solo_factorisations={s.solo_factored} "
          f"max_regular_loop={s.max_loop} time={s.elapsed:.2f}s")
    ok = [v for v, _ in cores] == [108]
    print("RESULT:", "PASS — unique core 108 = 2^2 * 3^3; hence every "
          "solution n <= X is 108*s (s squarefree, gcd(s,6)=1), so "
          "n == 108 (mod 216)." if ok else "UNEXPECTED CORE LIST — see above!")
    sys.exit(0 if ok else 1)
