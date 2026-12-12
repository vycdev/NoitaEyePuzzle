"""Exact header/trailer robustness of each K test."""
from common import *
from time import perf_counter

TRIM=c.CDLL(str(BULK/'trim.dylib'))
TRIM.trim.restype=None


def frontier(src,y,tiny=False):
    w=len(y)
    result=ints([0]*(2*w))
    args=(src.mask,src.ends,len(src.ends))
    TRIM.trim(*args,y,w,result)
    rules=[result[:w],result[w:]]
    for i,ends in enumerate(rules):
        assert ends==sorted(ends)
        for a,b in enumerate(ends):
            assert a<b<=w
            assert TRIM.exists_at(*args,y[a:b],b-a,i)
            if b<w: assert not TRIM.exists_at(*args,y[a:b+1],b-a+1,i)
            if tiny:
                for end in range(a+1,w+1):
                    hit=any(explicit(y[a:end],bytes(x==' ' for x in r[j:j+end-a]))[i]
                            for r in src.runos for j in range(len(r)-(end-a)+1))
                    assert hit==(end<=b)
    return rules


def summarize(rows):
    # For every common left trim choose the smallest compatible right trim.
    w=min(map(len,rows))
    costs=[max(len(f)-f[a] for f in rows) for a in range(w)]
    feasible=[(a+b,a,b) for a,b in enumerate(costs) if a+b<w]
    if not feasible: return None
    best=min(feasible)[0]
    return dict(left=next((a for a,b in enumerate(costs) if b==0),None),
                right=costs[0] if costs[0]<w else None,
                total=best,splits=[[a,b] for score,a,b in feasible if score==best],
                clock24=sum(f[23]==len(f) for f in rows))


def main():
    t=perf_counter()
    rng=Random(seed('trim',0))
    total=0
    for _ in range(240):
        src=Source([''.join(rng.choices('X ',k=rng.randrange(1,16))) for _ in range(2)])
        y=bytes(rng.randrange(4) for _ in range(rng.randrange(1,13)))
        frontier(src,y,True)
        total+=len(y)*(len(y)+1)
    data=dict(tiny=total)
    base=json.loads((OUT/'exact.json').read_text())['editions']
    _,packet,_=eyes()
    for lang in BOOKS:
        src=Source(verse(lang))
        data[lang]={}
        full=[frontier(src,y) for y in packet]
        for rule,rows in zip(['pure','alternating'],zip(*full)):
            for p,f in zip(PANELS,rows):
                assert (f[0]==len(f))==bool(base[lang][p]['counts'][int(rule=='alternating')])
            summary=summarize(rows)
            print(lang,rule,summary,flush=True)
            data[lang][rule]=dict(common=summary,ends=rows,panels=[summarize([row]) for row in rows])
    data['seconds']=perf_counter()-t
    dump('trim.json',data)


if __name__=='__main__': main()
