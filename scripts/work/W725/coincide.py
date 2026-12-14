"""Last-difference necessity for local copies. Only reads the frozen local counts and public data."""
import time
from independent import Reference, digits
from model import *


def main():
    begin=time.perf_counter()
    local=json.loads((OUT/'local.json').read_text())['records']
    ws=wires()
    assert ws==digits()
    records={}
    for c in cells():
        ref=Reference(c)
        y=[slots(c,w) for w in ws[:2]]
        loops={i for i,j in zip(c.rows[0],c.rows[1]) if i==j}
        hits=[]
        stable=[]
        for start in (29,37):
            z=y[0][start-c.start:start-c.start+4]
            assert z==y[1][start-c.start:start-c.start+4]
            match=[]
            for j,s in enumerate(z):
                assert (s in loops)==(ref.rank(s,(0,))==ref.rank(s,(1,)))
                if s in loops:match.append(j)
            hits.append(match)
            stable.append(list(z))
        def passes(mask,matches):
            # LSB = last change, bit i=0..m-1 becomes oldest at clock m-1-i.
            for i in range(c.width):
                if mask&(1<<i):return c.width-1-i in matches
            return True
        pairs={(i,j) for i in range(16) for j in range(16) if passes(i,hits[0]) and passes(j,hits[1])}
        exact={(i,j) for i,j,v in local[c.name]['masks'] if v}
        assert exact<=pairs
        records[c.name]=dict(loops=sorted(loops),slots=stable,hits=hits,bound=len(pairs),exact=len(exact))
        if c.width==4 and c.start==1:print(c.name,records[c.name])
    c=next(c for c in cells() if c.name=='D9-s-c1-m4')
    s=records[c.name]['slots'][0][1]
    four=[Reference(c).rank(s,h) for h in it.product((0,1),repeat=2)]
    assert four==[r[s] for r in tables(c)[4:8]]
    print('c30 scatter',s,four,set(four[::2]).isdisjoint(four[1::2]))
    save('coincide.json',dict(records=records,at30=four,seconds=time.perf_counter()-begin))
    print(sum(d['bound']==d['exact'] for d in records.values()))


if __name__=='__main__':main()
