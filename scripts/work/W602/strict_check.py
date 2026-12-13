from common import *
from itertools import combinations
from time import perf_counter

def possible(bags,d):
    l=len(bags[0])
    if l<=d:return True
    # Allocate target multiplicities by sign, only for close cases.
    # State is the remaining match requirements of the copies.
    counts=[Counter(x) for x in bags]
    start=(l-d,)*len(bags)
    states={start:0}
    for x in sorted(set().union(*bags)):
        nxt=states.copy()
        col=[c[x] for c in counts]
        for need,cost in states.items():
            for n in range(1,min(l-cost,max(col))+1):
                req=tuple(max(0,q-min(k,n)) for q,k in zip(need,col))
                if not any(req):return True
                if max(req)+cost+n<=l:nxt[req]=min(nxt.get(req,l+1),cost+n)
        states=nxt
    return False

def run():
    start=perf_counter()
    head,eye,_=eyes()
    ref=json.loads((OUT/'strict.json').read_text())['data']
    report=[]
    for h,lang in enumerate(BOOKS):
        b=Book(verse(lang))
        ws=b.windows()[-1]
        for t,win in enumerate(ws):
            a,p=divmod(t,9)
            tags=b.keys[a]
            z=eye[p]
            hist,samples=ref[h*18+t]
            for mode,(lower,wit,_) in enumerate(samples):
                score,r,u,m,changes,worst=wit
                lo=([0]+b.ends)[r-1]+u
                y=list(z)
                for k,v in changes:
                    assert 0<=v<83 and y[k]!=v
                    y[k]=v
                assert legal(head,y)
                s=0
                costs=[]
                left=[];right=[]
                for x in b.words[lo:lo+m]:
                    l=len(x)
                    costs.append(sum(v!=w for v,w in zip(y[s:s+l],z[s:s+l])))
                    left.append(Counter(x) if a else x)
                    right.append(Counter(y[s:s+l]))
                    s+=l
                assert s==len(z) and max(costs)==worst and len(changes)==sum(costs)
                assert [sum(costs),max(costs)][mode]==score
                assert all((left[j]==left[i])==(right[j]==right[i]) for i in range(m) for j in range(i))
                assert sum(len(b.words[lo+i]) for i in range(m) if left[i] in left[:i])>=12
                assert sum(1 for i in range(m) if left[i] not in left[:i] and left[i] in left[i+1:])>=3
            d=samples[1][0]-1
            by_pair=by_dp=0
            for i,j,_ in win:
                groups={}
                k=0
                for x,l in zip(tags[i:j],b.lengths[i:j]):
                    groups.setdefault(x,[]).append(z[k:k+l]);k+=l
                groups=sorted((g for g in groups.values() if len(g)>=2),key=lambda g:-len(g[0]))
                if any(sum((Counter(x)-Counter(y)).values())>2*d for g in groups for x,y in combinations(g,2)):
                    by_pair+=1
                else:
                    assert not all(possible(g,d) for g in groups)
                    by_dp+=1
            report.append([by_pair,by_dp])
    save('strict_check.json',dict(data=report,seconds=perf_counter()-start))
if __name__=='__main__':run()
