"""Independent audit of every arithmetic claim in GATHER_2236.md.

Only published formulas are evaluated; nothing is simulated and no Eye data is
used.  Each entry is (note value, recomputed value, tolerance, label).
"""
import math
from math import log, log2, exp, sqrt, erf

n = 83
ln = log(n)
out = []

def chk(label, note, calc, tol=5e-3):
    ok = abs(note - calc) <= tol * max(1.0, abs(note))
    out.append((label, note, calc, ok))

def phi(x):
    return 0.5 * (1 + erf(x / sqrt(2)))

def tvp(a, b, kmax=5000):
    pa, pb = math.exp(-a), math.exp(-b)
    s = 0.0
    for k in range(kmax):
        s += abs(pa - pb)
        pa *= a / (k + 1)
        pb *= b / (k + 1)
    return 0.5 * s

chk("half n log n", 183.3819, 0.5 * n * ln)
chk("n log n", 366.7638, n * ln)
chk("3/4 n log n - 1/4 n loglog n", 244.2409, 0.75 * n * ln - 0.25 * n * log(ln))
chk("3/2 log2 n", 9.5626, 1.5 * log2(n))
chk("2 log2 n", 12.75, 2 * log2(n))
chk("LPW lower eps=1/2", 79.29, ((n - 1) / 2) * log(n * 0.5 / 6))
chk("2 n log n", 733.5, 2 * n * ln)
chk("n/2", 41.5, n / 2)
chk("E fixed k=5", 73.585, 1 + 82 * (1 - 2 / n) ** 5)
chk("E fixed k=41.5", 30.799, 1 + 82 * (1 - 2 / n) ** 41.5)
chk("E fixed k=45", 28.361, 1 + 82 * (1 - 2 / n) ** 45)
chk("E fixed k=183.4", 1.936, 1 + 82 * (1 - 2 / n) ** 183.4, 1e-2)
chk("parity bias k=5", 0.4426, 0.5 * (1 - 2 / n) ** 5, 1e-3)
chk("parity bias k=45", 0.1668, 0.5 * (1 - 2 / n) ** 45, 1e-3)
chk("parity bias k=183.4", 0.00576, 0.5 * (1 - 2 / n) ** 183.4, 1e-2)
chk("untouched k=5", 73.53, n * (1 - 1 / n) ** 10, 1e-3)
chk("untouched k=45", 27.88, n * (1 - 1 / n) ** 90, 1e-3)
chk("untouched k=183.4", 0.98, n * (1 - 1 / n) ** 366.8, 2e-2)

# ball of radius 5 in transposition Cayley graph
from math import comb
ball = sum(comb(n, 2 * j) * math.prod(range(1, 2 * j, 2)) for j in range(0, 6))
chk("radius-5 ball", 2.3027e15, ball, 1e-4)
chk("log10 ball fraction", -109.2339, math.log10(ball / math.factorial(n)), 1e-4)
chk("log2 ball", 51.03, math.log2(ball), 1e-3)

def ballfrac(r):
    b = sum(comb(n, 2 * j) * math.prod(range(1, 2 * j, 2)) for j in range(0, r + 1))
    return math.log10(b / math.factorial(n))
chk("log10 radius-8 fraction", -101.6, ballfrac(8), 5e-3)
chk("log10 radius-9 fraction", -99.2, ballfrac(9), 5e-3)

chk("support lower bound", 35.2, log(math.factorial(n) / 2) / log(3404), 1e-2)
chk("5-step support deficit log10", -106.9, math.log10(3404 ** 5 / math.factorial(n)), 1e-2)
chk("coupon E[tau] n=83", 207.6, 41.5 * (ln + 0.5772156649 + 1 / (2 * n)), 1e-3)
chk("exp(-sqrt(log n))", 0.1222, exp(-sqrt(ln)), 1e-3)
chk("36 n^2", 248004, 36 * n * n)
chk("1/8 n log n", 45.8, 0.125 * n * ln)
chk("1/4 n log n", 91.7, 0.25 * n * ln)
chk("3/2 n log n", 550.1, 1.5 * n * ln)
chk("Lulov 1.5n", 124.5, 1.5 * n)
chk("mult bound k", 228.0, (log(0.1 / 6724)) / (2 * log(1 - 2 / n)))
chk("misprinted k-cycle time", 15038.0,
    -n * (ln) / log(1 - 2 / n), 1e-3)

# Teyssier profile table
for c, tv in [(-1, .9485), (-0.5, .6373), (0, .3298), (0.5, .1328),
              (1, .0496), (1.5, .0183), (2, .0067)]:
    chk(f"TV profile c={c}", tv, tvp(1 + exp(-2 * c), 1), 5e-3)

# crossings by bisection
def tvof(c):
    return tvp(1 + exp(-2 * c), 1)
for target, k in [(0.5, 159.6), (0.25, 196.8), (0.184, 211.0), (0.01, 333.0), (0.001, 428.6)]:
    lo, hi = -6.0, 6.0
    for _ in range(80):
        mid = (lo + hi) / 2
        if tvof(mid) > target:
            lo = mid
        else:
            hi = mid
    chk(f"TV crossing {target}", k, 0.5 * n * ln + ((lo + hi) / 2) * n, 3e-3)

# separation profile crossings
for target, k in [(0.5, 213.8), (0.25, 286.8), (0.1, 370.2), (0.01, 565.2)]:
    c = -log(-log(1 - target))
    chk(f"sep crossing {target}", k, 0.5 * n * ln + c * n, 1e-3)

# Shen repeated-card cutoffs
for l, t in [(1, 183.4), (2, 169.0), (3, 160.59), (4, 154.62), (8, 140.23)]:
    chk(f"Shen l={l}", t, 0.5 * n * (ln - 0.5 * log(l)), 1e-3)

# Berestycki-Sengul and Chen-Saloff-Coste times
for k, t in [(2, 183.38), (3, 122.25), (4, 91.69)]:
    chk(f"BS support {k}", t, n * ln / k, 1e-3)
for lab, mu, t in [("GSR", log(2), 9.563), ("2or3", 0.5 * log(6), 7.399),
                   ("4", log(4), 4.781), ("8", log(8), 3.188)]:
    chk(f"CSC {lab}", t, 1.5 * ln / mu, 1e-3)

# cycle transitions for k-cycles
for k, t in [(2, 41.5), (3, 13.83), (4, 6.92)]:
    chk(f"k-cycle tc n {k}", t, n / (k * (k - 1)), 1e-3)


# ---- third sitting: the numbers added in section 7 ----
chk("Stark multiset lambda 27x3/81", 3.0, sum([9] * 27) / 81)
chk("Salez product condition (2/n) t_mix", 4.4188, (2 / n) * (0.5 * n * ln), 1e-3)
chk("Salez necessity floor log(50)", 3.9120, log(50), 1e-3)
chk("Salez alpha t_mix", 2.2094, (1 / n) * (0.5 * n * ln), 1e-3)
chk("Salez log log d, d=n^2", 2.1790, log(log(n * n)), 1e-3)
chk("NOT k=27 half n log k", 136.78, 0.5 * n * log(27), 1e-3)
chk("NOT k=41 half n log k", 154.11, 0.5 * n * log(41), 1e-3)
for k, t in [(1, 366.7638), (5, 357.8183), (27, 308.6183)]:
    chk(f"k-star coefficient k={k}", t, ((2 * n - (k + 1)) / (2 * (n - 1))) * n * ln, 1e-4)
chk("Lacoin AT TV 83", 1542.179, n * n * ln / (2 * math.pi ** 2), 1e-4)
chk("Lacoin AT separation 83", 3084.358, n * n * ln / math.pi ** 2, 1e-4)
chk("Lacoin ratio to half n log n", 8.4097, (n * n * ln / (2 * math.pi ** 2)) / (0.5 * n * ln), 1e-3)
chk("NOT p-fixed c=0 k=27", 0.049085, (1 / n) * (1 + n / 27), 1e-3)
chk("Ghosh-Kumari (n-3/2) log n", 360.136, (n - 1.5) * ln, 1e-4)
for k, t in [(1, 10.28), (2, 5.935), (3, 3.885), (4, 2.654), (5, 1.846), (6, 1.295), (7, 0.912), (8, 0.644)]:
    chk(f"guessing k={k}", t, 2 * sqrt(n / ((2 ** k - 1) * math.pi)), 2e-3)

bad = [r for r in out if not r[3]]
for label, note, calc, ok in out:
    if not ok:
        print("MISMATCH", label, "note", note, "calc", round(calc, 6))
print(f"{len(out)} checks, {len(bad)} mismatches")
