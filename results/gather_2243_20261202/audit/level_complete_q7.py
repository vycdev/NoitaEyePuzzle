# Same audit at q = 7, level 5 (f, f+x, ..., f+5x all permutations). 7^7 = 823,543 functions.
import itertools
q, k = 7, 5
P = set(itertools.permutations(range(q)))
def ok(f):
    return all(tuple((f[x] + j*x) % q for x in range(q)) in P for j in range(k+1))
good = [f for f in itertools.product(range(q), repeat=q) if ok(f)]
def affine(f):
    a = (f[1] - f[0]) % q
    return all((f[x] - f[0]) % q == (a*x) % q for x in range(q))
print("q=7 level-5 complete functions:", len(good))
print("affine among them:", sum(1 for f in good if affine(f)))
print("non-affine:", [f for f in good if not affine(f)])
