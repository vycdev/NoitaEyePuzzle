"""Exact pair mass across the complete registered tree."""
from tiny import forward
from itertools import permutations
from math import factorial
from tree import OUT, TMP, save, load, w, pairwise, perf_counter
from evaluate import revealed
from local import neighbors
from calibrate import read_physical, inverse


def accept(guard,wires,depths):
    # Transpose first guard with each head in the entire emitted word.
    # After the first step, all panels then start in the same naming.
    def strip(xs):
        h = xs[0]
        return [h if x==guard else guard if x==h else x for x in xs[1:]]
    tails = list(map(strip,wires))
    return len({x[0] for x in wires})==len(wires) and all(
        w.common_prefix(tails[a],tails[b])==d for a,b,d in depths)


def small():
    words = set()
    for b in permutations(range(5)):
        words.update(forward(b))
    single = {wire for pair in words for wire in pair}
    depths = [(0,1,1)]
    allowed = {g:{pair for pair in words if accept(g,pair,depths)} for g in range(5)}
    for b in permutations(range(5)):
        rows = {x:read_physical(b,inverse(b),range(5),x) for x in single}
        actual = {(x,y) for x,y in words if pairwise((rows[x],rows[y]),depths)}
        assert actual==allowed[b[0]]
    return len(words)*120


def run():
    t = perf_counter()
    checks = small()
    records = []
    for (p,lists,key),local in zip(revealed(),load(TMP/'local.json')):
        reset = p['reset']
        good = [j for j in range(83) if accept(reset[j],p['wires'],p['depths'])]
        base = p['menu'][key['index']]
        for menu,s in ((p['menu'],lists),(neighbors(base),local)):
            assert [i for i,b in enumerate(menu) if b[0] in good]==s['pair']
        for j in range(83):
            b = list(range(83))
            b[0],b[j] = j,0
            rows = [read_physical(b,inverse(b),reset,x) for x in p['wires']]
            assert pairwise(rows,p['depths'])==(j in good)
        denom = 56*factorial(82)-1
        num = sum(factorial(82) if j==0 else 55*factorial(81) for j in good)-1
        records.append(dict(rune=p['rune'],sites=good,numerator=num,denominator=denom,
                            probability=num/denom,observed=len(lists['pair'])-1))
        print(p['rune'],len(good),0 in good,round(num/denom,5),len(lists['pair'])-1)
    save(OUT/'guard.json',dict(records=records,small=checks,seconds=perf_counter()-t))


if __name__ == '__main__':
    run()
