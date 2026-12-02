# Arithmetic audit (not on the eyes): is the published claim "non-linear level-(p-2)-complete
# permutation polynomials exist in every odd-characteristic field" true at q = 5?
# Level k = Definition 1 of arXiv 2310.12466: f, f+x, ..., f+kx are all permutations.
# A function F_5 -> F_5 is a polynomial, so enumerating all 5^5 functions is the exact question.
# Cross-check: such an f would give a complete set of orthomorphisms of Z_5 (theta_j = f + jx,
# theta_j - theta_i = (j-i)x bijective), i.e. a non-Desarguesian projective plane of order 5.
import itertools
q, k = 5, 3
P = set(itertools.permutations(range(q)))
good = [f for f in itertools.product(range(q), repeat=q)
        if all(tuple((f[x] + j*x) % q for x in range(q)) in P for j in range(k+1))]
def affine(f):
    a = (f[1] - f[0]) % q
    return all((f[x] - f[0]) % q == (a*x) % q for x in range(q))
print("q=5 level-3 complete functions:", len(good))
print("affine among them:", sum(1 for f in good if affine(f)))
print("non-affine:", [f for f in good if not affine(f)])
