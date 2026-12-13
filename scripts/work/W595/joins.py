"""Second join order. Intersect four-five compatibility with five-five compatibility."""
from frontier import *

def fit(w,row):
    # All occurrences of each sign two apart must have a boundary between them.
    v=[x for x in w if x in row]
    length=2*len(row)
    ok=set(range(length))
    for x in row:
        ix=[i for i,t in enumerate(v) if t==x]
        for i,j in zip(ix,ix[2:]):
            ok&={(-h)%length for h in range(i+1,j+1)}
    return bool(ok)

def audit():
    start=time.monotonic()
    b=csv_bodies()
    data=read_json(OUT/'frontier.json')
    eligible=data['eligible']
    o=OffsetOracle(b,83,time.process_time()+300)
    # Test spread via negative cycles rather than the offset enumerator.
    def spread(r,h):
        for m in o.matrices:
            d=[0]*len(r)
            for _ in r:
                nxt=[min(d[i],min(d[j]+h-m[x][y] for j,y in enumerate(r))) for i,x in enumerate(r)]
                if nxt==d:break
                d=nxt
            else:return False
        return True
    menu=[r for k in (4,5) for r in combinations(eligible,k) if spread(r,2) and not spread(r,1)]
    out={}
    for name in ('double','spread'):
        cand=[r for r in menu if name=='spread' or all(fit(w,r) for w in b)]
        four,five=([sum(1<<x for x in r) for r in cand if len(r)==k] for k in (4,5))
        flags=sum(1<<i for i in [40,43,59])
        compat=[sum(1<<j for j in range(i+1,len(five)) if a&five[j]==0) for i,a in enumerate(five)]
        freq=Counter()
        for a in four:
            partners=sum(1<<j for j,t in enumerate(five) if a&t==0)
            s=partners
            while s:
                choice=s&-s
                s^=choice
                i=choice.bit_length()-1
                t=partners&compat[i]
                while t:
                    j=(t&-t).bit_length()-1
                    t&=t-1
                    m=a|five[i]|five[j]
                    if m&flags!=flags:freq[m]+=1
        assert {str(k):v for k,v in Counter(freq.values()).items()}==data[name]['multiplicity']
        out[name]=dict(sizes=[len(four),len(five)],rosters=len(freq),splits=sum(freq.values()),
                       disjoint_fives=sum(bin(x).count('1') for x in compat))
    out['seconds']=time.monotonic()-start
    print(out)
    save('joins',out)

if __name__=='__main__':audit()
