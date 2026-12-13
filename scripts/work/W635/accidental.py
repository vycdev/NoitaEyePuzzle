"""Explain the C contrast without removing or regrading any observation."""
from common import OUT,TMP,t,rep,CELLS
import time,json,random
from collections import defaultdict
from fractions import Fraction

def run(tag,expected):
    other=t.verse.book(tag[:2])[1]
    matches=json.loads((OUT/('hard-'+tag+'.json')).read_text())
    groups=defaultdict(list)
    totals=[]
    for i,line in enumerate((TMP/('dose-'+tag+'.jsonl')).open()):
        arm='fresh-'+tag+'-new'
        _,k=t.pools(other,arm,i)
        perm=random.Random(rep.seed(arm,i)).sample(range(83),83)[::-1]
        for c,n in other.items():
            assert all(k[x]==c for x in perm[:n])
            perm=perm[n:]
        needed,rows=json.loads(line)
        vectors=[dict(zip(needed['C'],v['C'])) for _,_,v in rows]
        m=matches[i]['A']
        for p,q,*_ in m:
            flags=tuple(len({k[a] for a in t.PAIRS[j]})==1 for j in (p,q))
            label={(True,False):'trueOnly',(False,True):'foilOnly',(True,True):'both',(False,False):'neither'}[flags]
            groups[label].append((sum(v[p]-v[q] for v in vectors),len(m)))
        totals.append(Fraction(sum(sum(v[p] for p,q,*_ in m)-sum(v[q] for p,q,*_ in m)
                                   for v in vectors),len(m) or 1))
    assert len(totals)==256
    result={}
    scale=256*199*8
    contributions=[]
    for label in ('trueOnly','foilOnly','both','neither'):
        g=groups[label]
        total=sum(Fraction(d,n) for d,n in g)
        contributions.append(total)
        result[label]=dict(n=len(g),wins=sum(d>0 for d,_ in g),losses=sum(d<0 for d,_ in g),
                           contribution=float(total)/scale)
    assert sum(contributions)==sum(totals) and abs(float(sum(totals))/scale-expected)<1e-12
    return result

if __name__=='__main__':
    tic=time.monotonic()
    tests=json.loads((OUT/'dose-summary.json').read_text())['tests']
    out={tag:run(tag,tests['hard-'+tag+'-C']['delta']) for tag in CELLS}
    print(out)
    (OUT/'accidental.json').write_text(json.dumps(dict(seconds=time.monotonic()-tic,rows=out),indent=1)+'\n')
