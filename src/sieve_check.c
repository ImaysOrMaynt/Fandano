/* Level-2 verification: exhaustive scan of all n <= N (default 10^9).
 *
 * Segmented sieve. For each n in a segment we extract the exact prime
 * factorisation using primes <= sqrt(N) and build
 *     sigma(n)  = prod (p^(a+1)-1)/(p-1)
 *     usigma(n) = prod (p^a + 1)
 * (any cofactor left after removing primes <= sqrt(N) is a prime with
 * exponent 1, contributing q+1 to both).
 *
 * For every solution of sigma(n) = 2*usigma(n) it checks:
 *   - n == 108 (mod 216)
 *   - n / 108 is squarefree and coprime to 6
 * and it also counts the expected family {108*s <= N : s squarefree,
 * gcd(s,6)=1} independently, so the two counts must match.
 *
 * Build:  gcc -O2 -o sieve_check sieve_check.c -lm
 * Run:    ./sieve_check 1000000000
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

#define SEG (1u << 20)

static uint32_t *primes, nprimes;

static void prime_sieve(uint32_t limit) {
    char *comp = calloc(limit + 1, 1);
    primes = malloc(sizeof(uint32_t) * (limit / 8 + 64));
    nprimes = 0;
    for (uint32_t i = 2; i <= limit; i++) {
        if (!comp[i]) {
            primes[nprimes++] = i;
            for (uint64_t j = (uint64_t)i * i; j <= limit; j += i) comp[j] = 1;
        }
    }
    free(comp);
}

/* squarefree test by trial division (used only for the rare solutions) */
static int squarefree(uint64_t s) {
    for (uint64_t d = 2; d * d <= s; d++)
        if (s % (d * d) == 0) return 0;
    return 1;
}

int main(int argc, char **argv) {
    uint64_t N = argc > 1 ? strtoull(argv[1], 0, 10) : 1000000000ull;
    uint32_t root = 1;
    while ((uint64_t)(root + 1) * (root + 1) <= N) root++;
    prime_sieve(root);

    static uint64_t rem[SEG], sig[SEG], usg[SEG];
    uint64_t nsol = 0, badmod = 0, badform = 0;
    uint64_t first_bad = 0;

    for (uint64_t lo = 1; lo <= N; lo += SEG) {
        uint64_t hi = lo + SEG - 1; if (hi > N) hi = N;
        uint32_t len = (uint32_t)(hi - lo + 1);
        for (uint32_t i = 0; i < len; i++) { rem[i] = lo + i; sig[i] = 1; usg[i] = 1; }
        for (uint32_t k = 0; k < nprimes; k++) {
            uint64_t p = primes[k];
            if (p * p > hi) break;
            uint64_t start = ((lo + p - 1) / p) * p;
            for (uint64_t m = start; m <= hi; m += p) {
                uint32_t i = (uint32_t)(m - lo);
                uint64_t pe = 1, sum = 1, q = 1;
                while (rem[i] % p == 0) { rem[i] /= p; pe *= p; q *= p; sum += q; }
                /* sum = sigma(p^a), pe = p^a */
                sig[i] *= sum;
                usg[i] *= pe + 1;
            }
        }
        for (uint32_t i = 0; i < len; i++) {
            uint64_t n = lo + i;
            uint64_t s = sig[i], u = usg[i];
            if (rem[i] > 1) { s *= rem[i] + 1; u *= rem[i] + 1; }
            if (s == 2 * u) {
                nsol++;
                if (n % 216 != 108) {
                    badmod++;
                    if (!first_bad) first_bad = n;
                    printf("VIOLATION mod 216: n = %llu\n", (unsigned long long)n);
                } else {
                    uint64_t t = n / 108;
                    if (t % 2 == 0 || t % 3 == 0 || !squarefree(t)) {
                        badform++;
                        if (!first_bad) first_bad = n;
                        printf("VIOLATION form: n = %llu\n", (unsigned long long)n);
                    }
                }
            }
        }
    }

    /* independent count of {108*s <= N : s squarefree, gcd(s,6)=1} */
    uint64_t M = N / 108, expected = 0;
    char *sq = calloc(M + 1, 1);
    for (uint64_t d = 2; d * d <= M; d++)
        for (uint64_t j = d * d; j <= M; j += d * d) sq[j] = 1;
    for (uint64_t t = 1; t <= M; t++)
        if (!sq[t] && t % 2 && t % 3) expected++;
    free(sq);

    printf("N = %llu\n", (unsigned long long)N);
    printf("solutions of sigma(n) = 2*usigma(n): %llu\n", (unsigned long long)nsol);
    printf("expected |{108*s : s squarefree, gcd(s,6)=1}|: %llu\n",
           (unsigned long long)expected);
    printf("violations of n == 108 mod 216: %llu\n", (unsigned long long)badmod);
    printf("violations of 108*squarefree form: %llu\n", (unsigned long long)badform);
    if (!badmod && !badform && nsol == expected)
        printf("PASS: all solutions <= N are 108*s, s squarefree coprime to 6.\n");
    else
        printf("FAIL (first bad n = %llu)\n", (unsigned long long)first_bad);
    return (badmod || badform || nsol != expected) ? 1 : 0;
}
