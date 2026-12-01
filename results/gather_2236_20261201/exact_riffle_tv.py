#!/usr/bin/env python3
"""Exact total-variation distance for k GSR riffle shuffles at n cards.

Formula: Levin, Peres & Wilmer, *Markov Chains and Mixing Times* 2e, Remark 8.14
(Eulerian numbers), after Bayer & Diaconis (1992):

    TV_k = (1/2) * sum_{r=1..n} A(n, r-1) * | C(2^k + n - r, n)/2^(k n) - 1/n! |

where A(n, j) is the Eulerian number (permutations of n with j descents) and r is
the number of rising sequences. Pure integer/Fraction arithmetic: no simulation,
no sampling, no random numbers.

This was used once, in gathering step 2236, only to fix the n = 83 riffle column
of the note. It is validated against the published rows before the n = 83 values
are reported: Bayer-Diaconis Table 3 (n = 78, 104) and Saloff-Coste Table 1 /
LPW Figure 8.5 (n = 52).

Run:  python3 exact_riffle_tv.py
"""
from fractions import Fraction
from math import comb, factorial


def eulerian_row(n):
    """A[k] = number of permutations of n with exactly k descents, k = 0..n-1."""
    A = [1]
    for m in range(1, n + 1):
        B = [0] * m
        for k in range(m):
            left = (k + 1) * A[k] if k < len(A) else 0
            right = (m - k) * A[k - 1] if k >= 1 else 0
            B[k] = left + right
        A = B
    assert len(A) == n and sum(A) == factorial(n)
    return A


def tv(n, k):
    """Total variation distance after k GSR riffles of an n-card deck."""
    A = eulerian_row(n)
    denom = 2 ** (k * n)
    nf = factorial(n)
    total = Fraction(0)
    for r in range(1, n + 1):
        m = 2 ** k + n - r
        num = comb(m, n) if m >= n else 0
        total += A[r - 1] * abs(Fraction(num, denom) - Fraction(1, nf))
    return total / 2


def main():
    published = {52: [5, 6, 7, 8, 9, 10], 78: [7, 8, 9, 10], 104: [7, 8, 9, 10]}
    print("validation against published rows")
    for n, ks in published.items():
        print(f"  n={n}: " + " ".join(f"{k}:{float(tv(n, k)):.4f}" for k in ks))
    print("n=83")
    for k in range(6, 14):
        print(f"  k={k}: {float(tv(83, k)):.6f}")


if __name__ == "__main__":
    main()
