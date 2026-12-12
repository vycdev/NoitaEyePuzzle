"""One-sided certificates from the wire and the sealed offer only."""
from itertools import groupby
import json
from time import perf_counter
from physical import OUT, LABELS, load, physical


def analyze():
    _,wire,pin = physical()
    seal = load(OUT/'seal.json')
    assert load(OUT/'spent.json',seal['spent'])['record']['frame']['wire_sha256']==pin
    ticket = load(OUT/'sealed.json',seal['output'])
    offer = ticket['offer']
    (_,v),_ = offer['key']
    report = {}
    for name,row,b in zip(LABELS,wire,offer['text']):
        ranks = [(z-int(z>a)-17*i)%82 for i,(a,z) in enumerate(zip(row,row[1:]),1)]
        q = [x//2 for x in b[1:]]
        assert q==[x//2 for x in ranks[v:]+ranks[:v]]
        n = len(q)
        stats = {}
        for lang,size in (('EN',26),('FI',29)):
            bound = (size+1)//2
            bad = [i for i,x in enumerate(ranks) if x>=2*bound]
            assert len(bad)==sum(x>=bound for x in q)
            gap = max((j-i-1 for i,j in zip(bad,bad[1:]+[bad[0]+n])),default=n) if bad else n
            bands = ''.join('a' if x<bound else ' ' for x in q)
            assert gap==min(n,max(map(len,(bands*2).split(' '))))
            outside = sum(x>=size for x in b)
            assert outside>=len(bad)
            runs = [len(list(r)) for ok,r in groupby(b,lambda x:x<size) if ok]
            assert sum(runs)==len(b)-outside and max(runs,default=0)<=gap+1
            terms = sum(max(b[i:i+4])<size for i in range(len(b)-3))
            assert terms==sum(max(0,k-3) for k in runs)
            stats[lang]=dict(forced=len(bad),span_bound=gap+1,
                             outside=outside,span=max(runs,default=0),terms=terms)
        report[name]=stats
    totals = {l:{k:sum(r[l][k] for r in report.values()) for k in ('forced','outside','terms')}
              for l in ('EN','FI')}
    assert totals['FI']['forced']<=ticket['minimum']<=totals['FI']['outside']
    return dict(panels=report,totals=totals)


if __name__=='__main__':
    t = perf_counter()
    result = analyze()
    result['seconds'] = perf_counter()-t
    with (OUT/'bounds.json').open('x') as f:
        print(json.dumps(result),file=f)
    print(result)
