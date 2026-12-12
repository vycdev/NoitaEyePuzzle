"""Independent checks for the charged-history and matching bounds, in float logs."""
import time
import json
from functools import lru_cache
import recount543 as alt
from screen import OUT, load, seed, LENGTHS, LANG
from refine import evaluator, PRICE, SCALE, priced


def match(a):
    # Grow a maximum-weight matching one row at a time by a highest-gain
    # alternating path. No potentials or Hungarian implementation used here.
    n = len(a)
    owners = {}
    for new in range(n):
        best = [(a[new][c],[(new,c)]) for c in range(n)]
        for _ in range(new):
            before = best[:]
            for c,r in owners.items():
                gain = before[c][0]-a[r][c]
                for k,v in enumerate(a[r]):
                    if gain+v>best[k][0]+1e-10:
                        best[k] = (gain+v,before[c][1]+[(r,k)])
        _,path = max(best[c] for c in range(n) if c not in owners)
        for r,c in path:
            owners[c] = r
        assert sorted(owners.values())==list(range(new+1))
    return sum(a[r][c] for c,r in owners.items())


def independent(book,model):
    @lru_cache(maxsize=300000)
    def incoming(s,h):
        return sum(model.series(s+h))-3.25*min(3-len(s),len(h))

    def calc(r,i,n,do_match=False):
        text,labels = book[r]
        grouped = {}
        for pos in range(i,i+n):
            grouped.setdefault(labels[pos],[]).append(text[pos])
        w = ["".join(v) for v in grouped.values()]
        fixed = 9.75+sum(sum(model.series(t)) for t in w)
        columns = [t[:3] for t in w]
        rows = []
        for ix,token in enumerate(w):
            pending = {token[-3:]}
            seen = set()
            while pending:
                c = pending.pop()
                seen.add(c)
                if len(c)<3:
                    pending.update({(t+c)[-3:] for t in w}-seen)
            # The relaxed histories allow a truncated earlier word, too.
            if len(token)==1:
                seen.update(t[-1]+token for t in w)
            rows.append([max(incoming(c,h) for c in seen) for h in columns])
        long = [line for line,t in zip(rows,w) if len(t)>=3]
        origin = [incoming("",h) for h in columns]
        base = list(map(max,zip(origin,*long)))
        possible = list(map(max,zip(origin,*rows)))
        gains = sorted([x-y for x,y in zip(possible,base)],reverse=True)
        coarse = fixed+sum(base)+sum(gains[:len(w)-len(long)])
        if not do_match:
            return coarse
        for ix,line in enumerate(rows):
            line[ix] = -1e8
            line.append(0)
        rows.append(origin+[-1e8])
        return coarse,fixed+match(rows)
    return calc


def verify(j,src):
    old = json.loads((OUT/("refine_"+j+".json")).read_text())["rows"]
    check = independent(alt.parse(src),alt.Model(alt.parse(j),26 if j=="EN" else 29))
    book = load(src)
    series,cost = evaluator(load(j),j,PRICE)
    solve = priced(cost)
    error,count,assigned = 0,0,0
    worst = max(old,key=lambda r:old[r]["upper"])
    for r in range(26,51):
        v = book[r]
        steps = old[str(r)]["steps"]
        maxima = []
        for n in LENGTHS:
            if steps or str(r)==worst:
                upper = list(series(v,n))
                changed = set()
                for _ in range(steps//9):
                    i = upper.index(max(upper))
                    assert i not in changed
                    changed.add(i)
                    a,b = check(r,i,n,True)
                    error = max(error,abs(a-upper[i]/SCALE))
                    upper[i] = solve(v.cut(i,n))
                    error = max(error,abs(b-upper[i]/SCALE))
                    assigned += 1
                top = upper.index(max(upper))
                assert top not in changed
                direct = check(r,top,n)
                error = max(error,abs(direct-max(upper)/SCALE))
                maxima.append(direct)
            # Directly score a separately drawn start for each runo and length.
            i = seed("verify-"+j,r*1000+n).randrange(len(v.text)-n+1)
            class Window:
                text = v.text[i:i+n]
                def cut(self,offset,length):
                    return v.cut(i+offset,length)
            score = next(series(Window(),n))/SCALE
            error = max(error,abs(score-check(r,i,n)))
            count += 1
            assert error<1e-8,(j,r,i,n,error,score,check(r,i,n),v.cut(i,n))
        if maxima:
            assert abs(sum(maxima)/1000-old[str(r)]["upper"])<1e-10
        assert error<1e-8,(j,r,n,error)
    return dict(max_body_error=error,random_windows=count,assignments=assigned,worst=worst)


if __name__=="__main__":
    start = time.monotonic()
    out = {}
    for j,src in (LANG,LANG[::-1]):
        out[j] = verify(j,src)
        print(j,out[j],flush=True)
    out["seconds"] = time.monotonic()-start
    (OUT/"verify_words.json").write_text(json.dumps(out)+"\n")
