"""Forward cache / timer diagnostics at fixed inventories, no hidden parameters."""
from primary import *

def candidates(prefix,remaining,mode):
    offer=[]
    for v in set(remaining):
        inds=[i for i,w in enumerate(prefix) if w==v]
        if len(inds)<2: continue
        i,j=inds[-2:]
        a=prefix[i+1:j]
        b=prefix[j+1:]
        if (len(set(a))==len(set(b)) if mode=='depth' else len(a)==len(b)):
            offer.append(v)
    return sorted(offer)

def trace(m,segments,mode,verify=False):
    rem=[m[i] for a,b in segments for i in range(a,b)]
    events=[]
    for a,b in segments:
        seen={}
        targets={}
        deck=[]
        for i in range(a,b):
            offered=sorted(v for v,d in targets.items() if v in rem and
                          (deck.index(v) if mode=='depth' else i-seen[v])==d)
            if verify:
                assert offered==candidates(m[a:i],rem,mode)
            if offered:
                events.append((i,offered,m[i],len(rem),sum(rem.count(v) for v in offered)))
            v=m[i]
            rem.remove(v)
            if v in seen:
                targets[v]=deck.index(v) if mode=='depth' else i-seen[v]
                deck.remove(v)
            deck.insert(0,v)
            seen[v]=i
    return events

def generate(m,segments,bag,mode,odds,r,check=False):
    y=m[:]
    for attempt in range(1,10001):
        remaining=bag[:]
        log=[]
        for a,b in segments:
            last={}
            targets={}
            stack=[]
            for i in range(a,b):
                offered=[v for v,d in targets.items() if
                         (stack.index(v) if mode=='depth' else i-last[v])==d]
                extra=[v for v in remaining if v in offered] if offered else []
                if extra:
                    log.append((i,sorted(set(extra)),len(remaining),len(extra)))
                if odds==0 and extra:
                    v=r.choice(extra)
                else:
                    t=r.randrange(len(remaining)+(odds-1)*len(extra))
                    v=remaining[t] if t<len(remaining) else extra[(t-len(remaining))%len(extra)]
                if y[i-1]==v or (i+1==b and b<len(m) and y[b]==v): break
                y[i]=v
                remaining.remove(v)
                if v in last:
                    if v in remaining and mode!='base':
                        targets[v]=stack.index(v) if mode=='depth' else i-last[v]
                    else:
                        targets.pop(v,None)
                    stack.remove(v)
                last[v]=i
                stack.insert(0,v)
            else:
                continue
            break
        else:
            assert not remaining and prev.legal(y) and Counter(y)==Counter(m)
            if check and mode!='base':
                assert [(i,o,n,d) for i,o,v,n,d in trace(y,segments,mode,True)]==log
            if odds==0: assert all(y[i] in o for i,o,n,d in log)
            return y,attempt,len(log),sum(y[i] in o for i,o,n,d in log)
    raise RuntimeError('panel cap')

def main():
    start=time.perf_counter()
    x,R=prev.load()
    P={}
    for p,I in prev.blocks(R,'M'):
        bag=[x[p][i] for i in I]
        if max(Counter(bag).values())>=3:
            P[p]=([(a,b) for q,a,b in R if q==p],bag)
    runs=[t for t in R if t[0] in P]
    out={}
    for mode in ('depth','wait'):
        out[mode]={names[p]:trace(x[p],spans,mode,True) for p,(spans,_) in P.items()}
    for mode,odds in [('base',1)]+list(product(('depth','wait'),(4,16,64,0))):
        arm=mode+str(odds)
        joint=Counter()
        opp=Counter()
        attempts=Counter()
        maximum=0
        for j in range(4096):
            r=rng(arm,j)
            y=x[:]
            seen=chosen=0
            for p,(segments,bag) in P.items():
                y[p],a,n,d=generate(x[p],segments,bag,mode,odds,r,j<12)
                attempts[names[p]]+=a
                maximum=max(maximum,a)
                seen+=n
                chosen+=d
            T,D,H=audit(y,runs)
            W=prev.events(y,runs)
            both=sum(t[-2]==t[-1] and t[2]+t[4]==2*t[3] for t in T)
            assert mode=='base' or chosen==(len(H)+both if mode=='depth' else len(W))
            joint[len(H),len(W),both]+=1
            opp[seen]+=1
        power=sum(v for (h,w,b),v in joint.items() if h>=2)
        zero=sum(v for (h,w,b),v in joint.items() if h==0)
        print(arm,zero,power,maximum,time.perf_counter()-start,flush=True)
        out[arm]=dict(joint=[[*k,v] for k,v in sorted(joint.items())],opportunities=opp,
                      attempts=attempts,maximum=maximum,zero=zero,power=power)
    out['seconds']=time.perf_counter()-start
    (OUT/'cache.json').write_text(json.dumps(out,indent=1)+'\n')

if __name__=='__main__': main()
