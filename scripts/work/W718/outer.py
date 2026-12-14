"""Independent exclusion above the candidate supremum, with an explicit row check."""
from fractions import Fraction as F
import json
from base import A, P, S, OUT, Budget, save, sampler
from audit import audit, SIZES
from geometry import sweep
from verify import Local
from limits import polygon, H1, vertical


def maximum(lines,word):
    return max(a+2*z/P for a,z in polygon(lines,word)[2])


def run():
    b = Budget()
    ref = json.loads((OUT/'extreme.json').read_text())
    levels = {k:F(r['bound']) for r in ref['records'] for k in range(r['from_depth'],r['through']+1)}
    limit = levels[82]
    # The only upper exclusion needed on long tables is absence of a fifth
    # row strictly above the bound. Check the shorter intermediate maxima too.
    h = 2600
    xs = [S*pow(A,-i,P)%P for i in range(h+1)]
    lines = [(-x,P-82*x%P) for x in xs]
    cache = {}
    def before(ends,code):
        prev = set()
        for e in ends:
            if e not in cache:
                cache[e] = Local(xs[e:(H1 if e<=252 else h)+1],83,P,('held_force',))
            prev.update(e+d for d in cache[e].get(code>>e)[1])
        return prev
    maxima = [F(-1)]*5
    tested = positive = above = 0
    for word in sweep(xs[:H1+1],83,b):
        after1 = before({0},word)
        if not after1:
            continue
        after2 = before(after1,word)
        if not after2:
            continue
        z = maximum(lines[:H1+1],word)
        maxima[2] = max(maxima[2],z)
        if z<=limit:
            continue
        cells,_ = vertical(word,lines,b)
        tested += len(cells)
        for code in cells:
            after3 = before(after2,code)
            if not after3:
                continue
            positive += 1
            q = maximum(lines,code)
            maxima[3] = max(maxima[3],q)
            if q<=limit:
                continue
            after4 = before(after3,code)
            if after4:
                above += 1
                maxima[4] = max(maxima[4],q)
                assert not before(after4,code)
    assert all(maxima[j]==levels[j] for j in (2,3,4))
    proof = ref['records'][-1]['proof']
    v = tuple(map(F,proof['vertex']))
    pt = tuple(map(F,proof['toward']))
    near = tuple(map(F,proof['nearby']))
    assert v[0]+2*v[1]==limit and pt[0]+2*pt[1]<limit
    rows = proof['certificate']
    total = sum(r['length'] for r in rows)
    # Check every signed inequality on this whole segment, ignoring the
    # endpoint itself when its tie belongs to a different cell.
    x = S
    read = sampler(83,near)
    ties = 0
    for _ in range(total):
        j = read(x)
        assert j < (82+pt[0])*x/P+pt[1] < j+1
        z = (82+v[0])*x/P+v[1]
        assert j<=z<=j+1
        ties += z.denominator==1
        x = x*pow(A,-1,P)%P
    checks = {k:audit(rows[k-1]['predecessor'],83,near,rows[:k],True) for k in SIZES}
    result = dict(horizon=h,refined=tested,with_three=positive,four_above=above,
                  suprema=list(map(str,maxima[2:]+[limit])),ties=ties,replays=checks,resources=b.report())
    print(tested,positive,above,ties,b.report())
    save('outer',result)


if __name__ == '__main__':
    run()
