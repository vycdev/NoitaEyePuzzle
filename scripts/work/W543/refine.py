"""Refine only runo/length maxima that could affect the threshold conclusion."""
import heapq
from screen import *
from whole_words import evaluator, assessment, SCALE
from word_bound import assignment,histories
from functools import lru_cache
import recount543


PRICE = 325*SCALE//100
LIMIT = 2000


def priced(cost):
    @lru_cache(maxsize=250000)
    def val(s):
        return sum(cost(q) for q in quads(s))

    def solve(words):
        tokens = [ranks(w) for w in words]
        heads = [x[:3] for x in tokens]
        hist = histories(tokens)
        # Incoming edges contribute every predicted letter in the head,
        # charging a constant instead of zero before three letters exist.
        mat = [[max(val(c+h)-PRICE*min(3-len(c),len(h)) for c in ctx)
                if i!=k else -10**20 for k,h in enumerate(heads)]+[0]
               for i,ctx in enumerate(hist)]
        mat.append([-PRICE*len(h) for h in heads]+[-10**20])
        total = sum(map(val,tokens))+assignment(mat)+3*PRICE
        assert val(b"".join(tokens))<=total
        return total
    return solve


def tighten(grid,verse,solve,cut):
    heaps = [[(-v,i,False) for i,v in enumerate(row)] for row in grid]
    for q in heaps:
        heapq.heapify(q)
    steps = 0
    while sum(-q[0][0] for q in heaps)>=cut:
        changed = False
        for n,row,q in zip(LENGTHS,grid,heaps):
            if q[0][2] or steps>=LIMIT:
                continue
            before,i,_ = heapq.heappop(q)
            x = solve(verse.cut(i,n))
            assert x<=-before
            row[i] = x
            heapq.heappush(q,(-x,i,True))
            steps += 1
            changed = True
        if not changed:
            break
    assert all(max(v)==-q[0][0] for v,q in zip(grid,heaps))
    return dict(steps=steps,upper=sum(max(a) for a in grid)/(1000*SCALE),
                starts=[q[0][1] for q in heaps],capped=steps>=LIMIT)


def main(j):
    start = time.monotonic()
    report = json.loads((OUT/"screen.json").read_text())
    src = "EN" if j=="FI" else "FI"
    old = json.loads((OUT/("short_"+j+".json")).read_text())
    threshold = report["threshold"][j]-1e-10
    cut = math.floor(threshold*1000*SCALE)
    book = load(src)
    native = load(j)
    series,cost = evaluator(native,j,PRICE)
    solve = priced(cost)
    rng = seed("priced-"+j,0)
    model = recount543.Model(recount543.parse(j),PALETTES[j])
    exact = 0
    for _ in range(64):
        w = [rng.choice(["A","B","IT","S","KA","KOTI","EYE","THEN"]) for _ in range(6)]
        lim = solve(w)/SCALE
        best = max(sum(model.series("".join(p))) for p in itertools.permutations(w))
        assert lim+1e-9>=best
        exact += abs(lim-best)<1e-9
    res = {}
    grids = {}
    for r in range(26,51):
        previous = old["rows"][str(r)]["maximum"]
        if previous<threshold:
            res[r] = dict(steps=0,upper=previous,capped=False)
            continue
        v = book[r]
        grid = [list(series(v,n)) for n in LENGTHS]
        assert sum(map(max,grid))/(1000*SCALE)==previous
        res[r] = tighten(grid,v,solve,cut)
        if res[r]["upper"]>=threshold:
            grids[r] = grid
        print(j,r,res[r],round(time.monotonic()-start,1),flush=True)
    total = assessment(grids,cut)["upper"]
    out = dict(rows=res,seconds=time.monotonic()-start,unresolved=list(grids),
               tiny_exact=exact,upper=total)
    print(j,total,out["seconds"],flush=True)
    write("refine_"+j+".json",out)


if __name__=="__main__":
    main(sys.argv[1])
