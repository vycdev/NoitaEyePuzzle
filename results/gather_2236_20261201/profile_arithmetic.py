"""Arithmetic on published formulas only (gather 2236 continuation).

No shuffle is simulated and no Eye data is touched.  Each line evaluates a
formula printed in a cited paper at n = 83 (or along the paper's own
parameter c), so the output is a scale, not a measurement.
"""
import math
from math import log, exp, sqrt, erf

n = 83

def phi(x):
    return 0.5 * (1.0 + erf(x / sqrt(2.0)))

def tv_poisson(a, b, kmax=400):
    # d_TV(Poisson(a), Poisson(b)) = 1/2 sum |p_a(k)-p_b(k)|; series truncated
    pa = math.exp(-a); pb = math.exp(-b)
    s = 0.0
    for k in range(kmax):
        s += abs(pa - pb)
        pa *= a / (k + 1)
        pb *= b / (k + 1)
    return 0.5 * s

print("n =", n, "  log n = %.6f" % log(n))
print()
print("Teyssier (2020) Thm 1.1: TV -> d_TV(Poisson(1+e^{-2c}), Poisson(1))")
for c in [-2, -1.5, -1, -0.5, 0, 0.5, 1, 1.5, 2]:
    print("  c=%5.1f  k=%7.1f  TV=%.4f" % (c, 0.5*n*log(n) + c*n, tv_poisson(1+exp(-2*c), 1)))
print()
print("Francis-Nestoridi (2026) Thm 4: separation -> 1 - exp(-exp(-c))")
for c in [-2, -1, 0, 1, 2]:
    print("  c=%5.1f  k=%7.1f  sep=%.4f" % (c, 0.5*n*log(n) + c*n, 1-exp(-exp(-c))))
print()
print("Shen (2026) Thm 1.3: cutoff at (n/2)(log n - 0.5 log l), n = m l")
for l in [1, 2, 3, 4, 8]:
    m = n / l
    t = 0.5*n*(log(n) - 0.5*log(l))
    print("  l=%d m=%5.2f  t=%7.2f" % (l, m, t))
print("  (l = 1 is the distinct-card case; Thm 1.3 assumes l = omega(1))")
print()
print("Shen Thm 1.3 Gaussian profile 2*Phi(sqrt(1-1/m)e^{-c}/2)-1, m=27.67")
for c in [-1, 0, 1]:
    m = 27.0
    print("  c=%5.1f  TV=%.4f" % (c, 2*phi(sqrt(1-1/m)*exp(-c)/2)-1))
print()
print("Berestycki-Sengul (2014) Thm 1.1: cutoff (n/|Gamma|) log n, |Gamma| = support")
for k in [2, 3, 4]:
    print("  support=%d  t=%7.2f" % (k, n*log(n)/k))
print()
print("Chen-Saloff-Coste (2008) Thm 1.4: p-shuffle cutoff (3 log n)/(2 mu), mu=E log X")
for label, mu in [("GSR", log(2)), ("p(2)=p(3)=1/2", 0.5*log(6)), ("4-shuffle", log(4)), ("8-shuffle", log(8))]:
    print("  %-14s mu=%.4f  t=%6.3f" % (label, mu, 1.5*log(n)/mu))
print()
print("Jain-Sawhney (2025) Thm 1.1: TV at tau <= exp(-(log n)^(1/2+o(1)))")
print("  n=83: exp(-sqrt(log n)) = %.4f (the o(1) is not evaluated)" % exp(-sqrt(log(n))))
print()
print("Diaconis-Shahshahani / White baseline: 0.5 n log n = %.6f" % (0.5*n*log(n)))
