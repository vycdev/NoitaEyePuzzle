"""Finite-population envelope on arbitrary word permutations. One judge per invocation."""
import heapq
import operator
from array import array
from fractions import Fraction
from functools import lru_cache
from screen import *
from extrema import fixed, SCALE
from integrate import bounds, PAD
import word_bound


def contexts(tokens):
    ends = {x[-3:] for x in tokens}
    shorts = [x for x in ends if len(x)<3]
    if shorts:
        # Anywhere in the first two positions a preceding history can be short.
        singles = {x[-1:] for x in ends}
        pairs = {x[-2:] for x in ends if len(x)>1}
        pairs.update(a+x for x in shorts if len(x)==1 for a in singles)
        for x in shorts:
            ends.update(a+x for a in singles)
            if len(x)==1:
                ends.update(a+x for a in pairs)
    return ends


def evaluator(book,j,price=0):
    cost = fixed(book,PALETTES[j])

    # Left-pad histories and right-pad heads with 0. Letters are 1..26.
    # A missing symbol at either edge suppresses that crossing term.
    def encoded(w):
        result = 0
        for c in w:
            result = 27*result+ord(c)-64
        return result

    @lru_cache(None)
    def term(a,b,c,d):
        if not d:
            return 0
        return cost((a-1,b-1,c-1,d-1)) if a*b*c else -price

    @lru_cache(None)
    def first(x):
        return [term(a,b,c,x) for a,b,c in itertools.product(range(27),repeat=3)]

    @lru_cache(None)
    def pair(x,y):
        return [term(b,c,x,y) for b,c in itertools.product(range(27),repeat=2)]

    @lru_cache(None)
    def table(h):
        x,y,z = (*[ord(c)-64 for c in h],*([0]*(3-len(h))))
        third = [term(c,x,y,z) for c in range(27)]
        tail = list(map(operator.add,pair(x,y),third*27))
        return array("q",map(operator.add,first(x),tail*27))

    @lru_cache(None)
    def parts(w):
        return table(w[:3]),sum(cost(q) for q in quads(ranks(w)))

    codes = {''.join(a):encoded(a) for k in (1,2,3)
             for a in itertools.product("ABCDEFGHIJKLMNOPQRSTUVWXYZ",repeat=k)}

    def priced_bound(words,heads,inside,maxima):
        # A long predecessor supplies its suffix unchanged. A missing
        # prediction is charged only if the corresponding head letter exists.
        full = [codes[x[-3:]] for x in words if len(x)>=3]
        short = len(words)-len(full)
        base = [-price*min(3,len(x)) for x in words]
        if full:
            look = operator.itemgetter(*full)
            if len(full)==1:
                orig = map(look,heads)
            else:
                orig = map(max,map(look,heads))
            base = list(map(max,base,orig))
        gain = sorted((max(0,m-b) for m,b in zip(maxima,base)),reverse=True)
        return sum(inside)+3*price+sum(base)+sum(gain[:short])

    def series(v,n):
        for i in range(len(v.text)-n+1):
            w = v.cut(i,n)
            ctx = contexts(w)
            lookup = operator.itemgetter(*map(codes.__getitem__,ctx))
            heads,inside = zip(*map(parts,w))
            if len(ctx)==1:
                maxima = list(map(lookup,heads))
            else:
                maxima = list(map(max,map(lookup,heads)))
            if price:
                value = priced_bound(w,heads,inside,maxima)
            else:
                value = sum(inside)+sum(maxima)-min(maxima)
            if i<2:
                # Direct variable-length history replay on each runo and length.
                check = [max(sum(cost(q) for q in quads(ranks(c+h[:3])))
                             -price*min(3-len(c),len(h)) for c in ctx) for h in w]
                assert check==maxima
            yield value
    return series,cost


def assessment(grids,cut):
    result = {}
    prob = Fraction(0)
    for r,grid in grids.items():
        maximum = sum(map(max,grid))
        n = math.prod(map(len,grid))
        if maximum+PAD<cut:
            b = 0
        else:
            below,_,den = bounds(grid,cut)
            assert den==n
            b = n-below
        prob += Fraction(b,n)/25
        result[r] = dict(maximum=maximum/(SCALE*1000),upper_count=b,all=n)
    return dict(rows=result,upper=float(prob))


def main(j):
    start = time.monotonic()
    report = json.loads((OUT/"screen.json").read_text())
    src = "EN" if j=="FI" else "FI"
    rows = json.loads((OUT/"packets.json").read_text())[src]["test"]
    d = json.loads((OUT/"word_bound.json").read_text())[j]["bounds"]
    cut = round(report["threshold"][j]*1000*SCALE)
    book = load(src)
    native = load(j)
    series,cost = evaluator(native,j)
    grids = {}
    top = []
    limit = 100000
    for r in range(26,51):
        v = book[r]
        prefix = list(itertools.accumulate(map(cost,quads(ranks(v.text))),initial=0))
        grid = []
        for k,n in enumerate(LENGTHS):
            values = list(series(v,n))
            assert len(values)==len(v.text)-n+1
            for i,x in enumerate(values):
                assert x>=prefix[i+n-3]-prefix[i]
                t = (x/(n-3),-r,-k,-i)
                if len(top)<limit:
                    heapq.heappush(top,t)
                elif t>top[0]:
                    heapq.heapreplace(top,t)
            grid.append(values)
        grids[r] = grid
        for row,y in zip(rows,d):
            if row["r"]==r:
                assert sum(a[i] for a,i in zip(grid,row["starts"]))/(1000*SCALE)+1e-10>=y
        print(j,r,round(sum(map(max,grid))/(1000*SCALE),5),round(time.monotonic()-start,1),flush=True)
    res = dict(initial=assessment(grids,cut),tightened=0)
    print("first",j,res["initial"]["upper"],flush=True)
    if res["initial"]["upper"]:
        tighter = word_bound.make_bound(native,j)
        active = {r for r,row in res["initial"]["rows"].items() if row["upper_count"]}
        for _,rr,kk,ii in sorted(top,reverse=True):
            r,k,i = -rr,-kk,-ii
            if r not in active:
                continue
            grid = grids[r]
            value = tighter(book[r].cut(i,LENGTHS[k]))
            # Account for body score rounding on conversion from D.
            x = math.ceil(value*1000*SCALE)+100
            assert x<=grid[k][i]+200
            grid[k][i] = min(grid[k][i],x)
            res["tightened"] += 1
            if res["tightened"]%10000==0:
                print(j,res["tightened"],round(time.monotonic()-start,1),flush=True)
        res["final"] = assessment(grids,cut)
    else:
        res["final"] = res["initial"]
    res["seconds"] = time.monotonic()-start
    print(j,res["final"]["upper"],res["seconds"],flush=True)
    write("whole_"+j+".json",res)


if __name__=="__main__":
    main(sys.argv[1])
