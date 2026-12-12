"""Upper envelope accounting for the number of short tokens and unscored letters."""
from screen import *
from whole_words import evaluator, assessment, SCALE
import recount543


def main(j):
    start = time.monotonic()
    report = json.loads((OUT/"screen.json").read_text())
    src = "EN" if j=="FI" else "FI"
    rows = json.loads((OUT/"packets.json").read_text())[src]["test"]
    cut = round(report["threshold"][j]*1000*SCALE)
    book = load(src)
    native = load(j)
    series,cost = evaluator(native,j,325*SCALE//100)
    rng = seed("short-"+j,0)
    model = recount543.Model(recount543.parse(j),PALETTES[j])
    exact = 0
    for _ in range(64):
        w = [rng.choice(["A","B","IT","S","KA","KOTI","EYE","THEN"]) for _ in range(6)]
        class Tiny:
            text = "".join(w)
            def cut(self,i,n):
                assert i==0 and n==len(self.text)
                return w
        lim = next(series(Tiny(),len(Tiny.text)))/SCALE
        best = max(sum(model.series("".join(p))) for p in itertools.permutations(w))
        assert lim+1e-9>=best
        exact += abs(lim-best)<1e-9
    grids = {}
    for r in range(26,51):
        v = book[r]
        prefix = list(itertools.accumulate(map(cost,quads(ranks(v.text))),initial=0))
        grid = []
        for n in LENGTHS:
            values = list(series(v,n))
            assert len(values)==len(v.text)-n+1
            assert all(x>=b-a for x,a,b in zip(values,prefix,prefix[n-3:]))
            grid.append(values)
        grids[r] = grid
        for row in rows:
            if row["r"]==r:
                lim = sum(a[i] for a,i in zip(grid,row["starts"]))/(1000*SCALE)
                assert lim+1e-10>=max(row[j]["intact"],row[j]["words"])
        print(j,r,round(sum(map(max,grid))/(1000*SCALE),5),round(time.monotonic()-start,1),flush=True)
    res = assessment(grids,cut)
    res.update(seconds=time.monotonic()-start,tiny_exact=exact)
    print(j,res["upper"],res["seconds"],flush=True)
    write("short_"+j+".json",res)


if __name__=="__main__":
    main(sys.argv[1])
