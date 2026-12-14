"""Finite LRU with forgotten depths at eviction. All indices zero-based."""
from primary import *
from cache import trace

def panel(m,spans,c,r):
    free=[i for a,b in spans for i in range(a,b)]
    for attempt in range(1,10001):
        y=m[:]
        bag=[m[i] for i in free]
        log=[]
        for a,b in spans:
            # Records are (rank, depth of last hit), None on a miss.
            cache=[]
            for i in range(a,b):
                offered=[v for j,(v,old) in enumerate(cache) if j==old and v in bag]
                if offered: log.append((i,sorted(offered)))
                if r is None: v=m[i]
                elif offered: v=r.choice([v for v in bag if v in offered])
                else: v=r.choice(bag)
                if v==y[i-1] or (i+1==b and b<len(y) and y[b]==v): break
                y[i]=v
                bag.remove(v)
                depth=None
                for j,(w,_) in enumerate(cache):
                    if v==w:
                        depth=j
                        cache.pop(j)
                        break
                cache.insert(0,(v,depth))
                if len(cache)>c: cache.pop()
            else: continue
            break
        else:
            assert not bag and Counter(m)==Counter(y) and prev.legal(y)
            return y,log,attempt
    raise RuntimeError('panel cap')

def replay(m,spans,c,log):
    expected=[]
    detail=[]
    for i,offer,actual,n,d in trace(m,spans,'depth',True):
        a,b=next((a,b) for a,b in spans if a<=i<b)
        seen=[]
        for v in offer:
            u,t=[q for q in range(a,i) if m[q]==v][-2:]
            d=len(set(m[t+1:i]))
            if d<c:
                seen.append(v)
                detail.append([u,t,i,v,d,i-t!=t-u])
        if seen: expected.append((i,seen))
    assert expected==log
    return detail

def main():
    start=time.perf_counter()
    x,R=prev.load()
    P={}
    for p,I in prev.blocks(R,'M'):
        if max(Counter(x[p][i] for i in I).values())>=3:
            P[p]=[(a,b) for q,a,b in R if q==p]
    runs=[t for t in R if t[0] in P]
    E=json.loads((OUT/'offers.json').read_text())['events']
    out={}
    for c in (2,3,5,9,17,33):
        observed=[]
        for p,F in P.items():
            m,log,_=panel(x[p],F,c,None)
            for u,t,i,v,d,unequal in replay(m,F,c,log):
                assert any(r['panel']==names[p] and r['sites']==[u,t,i] and r['rank']==v and
                           r['offered'] and r['unequal']==unequal for r in E)
                observed.append([names[p],u,t,i,v,d,unequal])
        joint=Counter()
        maximum=0
        attempts=Counter()
        for j in range(4096):
            y=x[:]
            r=rng('lru'+str(c),j)
            n=0
            for p,F in P.items():
                y[p],log,a=panel(x[p],F,c,r)
                maximum=max(maximum,a)
                attempts[names[p]]+=a
                if j<12: replay(y[p],F,c,log)
                assert all(y[p][i] in offer for i,offer in log)
                n+=len(log)
            T,D,H=audit(y,runs)
            finite=sum(d==e and d<c for p,v,i,t,k,d,e in T)
            assert finite==n
            unequal=sum(t[-1]<c for t in H)
            joint[len(H),unequal,n-unequal]+=1
        power=sum(v for (h,u,b),v in joint.items() if h>=2)
        print(c,len(observed),power,maximum,time.perf_counter()-start,flush=True)
        out[c]=dict(observed=observed,power=power,attempts=attempts,maximum=maximum,
                    joint=[[*k,v] for k,v in sorted(joint.items())])
    assert len(out[33]['observed'])==len(E)
    out['seconds']=time.perf_counter()-start
    (OUT/'finite.json').write_text(json.dumps(out,indent=1)+'\n')

if __name__=='__main__': main()
