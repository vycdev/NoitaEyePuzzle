"""Bounds on every window under independently reversible output groups."""
import json, time, math
from itertools import product
import trial570 as t
import replay, power, bounds

alphabets={'L':bounds.sets['L'],'Q':''.join(dict.fromkeys(bounds.sets['L']+bounds.sets['P']))}
widths=(24,40,64)

def groups(n,b,desc):
    g={}
    i=r=0
    while i<n:
        for c in range(min(r+1,n-i)):
            g.setdefault(c if b=='C' else r-c,[]).append(i)
            i+=1
        r+=1
    return [g[j] for j in sorted(g,reverse=desc)]

def flags(x,blocks,shifts,valid):
    pos=0
    result=[None]*len(x)
    for g,block in enumerate(blocks):
        v=x[pos:pos+len(block)]
        for idx,a,b in zip(block,v,reversed(v)):
            s=shifts[idx%len(shifts)]
            result[idx]=(g,int((a-s)%83 not in valid),int((b-s)%83 not in valid))
        pos+=len(v)
    return result

def sliding(events):
    # For longest compatible span, the last bad position in both directions
    # of one group excludes every start up to the earlier bad position.
    n=len(events)
    last=[[-1,-1] for _ in range(n)]
    start=longest=0
    for i,(g,a,b) in enumerate(events):
        if a: last[g][0]=i
        if b: last[g][1]=i
        start=max(start,1+min(last[g]))
        longest=max(longest,i-start+1)
    result=[longest]
    for w in widths+(n,):
        if w>n: continue
        counts=[[0,0] for _ in range(n)]
        cost=0
        low=w
        for i,(g,a,b) in enumerate(events):
            if i>=w:
                j,u,v=events[i-w]
                l,r=counts[j]
                counts[j]=[l-u,r-v]
                cost+=min(l-u,r-v)-min(l,r)
            l,r=counts[g]
            counts[g]=[l+a,r+b]
            cost+=min(l+a,r+b)-min(l,r)
            if i>=w-1:
                low=min(low,cost)
                if low==0: break
        result.append(low)
    return result

def masks(x,b,desc,key,phase,step,sign,chars):
    # Reverse the wire for descending blocks; both directions still allowed.
    # Route inverse gives the ascending group's left-to-right slot for each t.
    v=x[::-1] if desc else x
    n=len(v)
    slots=t.inverse(n,b)
    runs={}
    for i,j in enumerate(slots):
        r=(math.isqrt(8*i+1)-1)//2
        c=i-r*(r+1)//2
        g=c if b=='C' else r-c
        runs.setdefault(g,[]).append(j)
    out=[]
    for group in runs.values():
        m=h=0
        for j in group:
            # t is recovered from the inverse lookup, not group traversal.
            i=slots.index(j)
            s=sign*t.A.index(key[(phase+step*i)%len(key)])
            if t.A[(v[j]-s)%83] not in chars: m |= 1<<i
            if t.A[(v[group[0]+group[-1]-j]-s)%83] not in chars: h |= 1<<i
        out.append((m,h))
    return out

def bits(pairs,n):
    # Any zero-cost window contains no conflicting pair from the same group.
    # Compute next bad position in each direction for every starting index.
    best=0
    ones=1<<n
    for start in range(n):
        if start+best>=n: break
        lim=ones
        for a,b in pairs:
            l,r=a>>start,b>>start
            if l and r:
                lim=min(lim,max(l&-l,r&-r))
        best=max(best,n-start if lim==ones else lim.bit_length()-1)
    result=[best]
    for w in widths+(n,):
        if w>n: continue
        if w<=best:
            result.append(0)
            continue
        mask=(1<<w)-1
        low=w
        for i in range(n-w+1):
            cost=0
            for a,b in pairs:
                cost+=min(bin(a&mask).count('1'),bin(b&mask).count('1'))
                if cost>=low: break
            low=min(low,cost)
            mask<<=1
        result.append(low)
    return result

def brute(ev):
    n=len(ev)
    result=[0]+[n]*sum(w<=n for w in widths+(n,))
    for dirs in product((1,2),repeat=1+max(g for g,_,_ in ev)):
        bad=[i for i,e in enumerate(ev) if e[dirs[e[0]]]]
        longest=max(b-a-1 for a,b in zip([-1]+bad,bad+[n]))
        costs=[min(sum(i<=j<i+w for j in bad) for i in range(n-w+1)) for w in widths+(n,) if w<=n]
        result=combine(result,[longest]+costs)
    return result

def combine(a,b):
    return [max(a[0],b[0])]+[min(x,y) for x,y in zip(a[1:],b[1:])]

def control():
    cases=0
    for n in list(range(1,32))+[40,50,64,65]:
        rand=t.rng('dir',n)
        x=[]
        for _ in range(n):
            x.append(rand.choice([j for j in range(83) if j!=(x[-1] if x else 66)]))
        for b,desc in product('CD',(0,1)):
            k=rand.choice(t.keys)
            phase=rand.randrange(len(k))
            sign=rand.choice([-1,1])
            step=rand.choice([-1,1])
            chars=rand.choice(list(alphabets.values()))
            shift=[sign*t.A.index(k[(phase+step*i)%len(k)]) for i in range(len(k))]
            ev=flags(x,groups(n,b,desc),shift,bounds.allowed(chars))
            assert brute(ev)==sliding(ev)==bits(masks(x,b,desc,k,phase,step,sign,chars),n)
            cases+=1
    for _,v in power.texts():
        for key,b in product(t.keys,t.routes):
            _,packet=power.make(v,key,b)
            for x in packet:
                n=len(x)
                ev=flags(x,groups(n,b[0],0),bounds.schedule(key,len(key),1),bounds.allowed(alphabets['L']))
                assert sliding(ev)==bits(masks(x,b[0],0,key,0,1,1,alphabets['L']),n)==[n,0,0,0,0]
    return cases

def main():
    before=time.monotonic()
    report={'tiny':control()}
    for tag,chars in alphabets.items():
        valid=bounds.allowed(chars)
        records=[]
        for x in replay.source():
            n=len(x)
            aggregate={k:[0,n,n,n,n] for k in t.keys}
            fixed=[0,n,n,n,n]
            tested=direction_count=0
            for b,desc in product('CD',(0,1)):
                blocks=groups(n,b,desc)
                choices=2**sum(len(g)>1 for g in blocks)
                for k in t.keys:
                    for phase,step,sign in product(range(len(k)),(1,-1),(1,-1)):
                        shift=[sign*(ord(k[(phase+step*j)%len(k)])-65) for j in range(len(k))]
                        ev=flags(x,blocks,shift,valid)
                        score=sliding(ev)
                        assert score==bits(masks(x,b,desc,k,phase,step,sign,chars),n)
                        aggregate[k]=combine(aggregate[k],score)
                        tested+=1
                        direction_count+=choices
                        if (phase,step,sign,desc)==(0,1,1,0):
                            for alt in (0,1):
                                direct=[(g,v,v) for g,a,h in ev for v in [h if alt and g%2 else a]]
                                costs=sliding(direct)
                                assert bounds.fixed(x,k,b+'~'*alt,chars)==(costs[-1],costs[0])
                                fixed=combine(fixed,costs)
            best=fixed
            for a in aggregate.values(): best=combine(best,a)
            print(tag,n,tested,direction_count,fixed,best,flush=True)
            records.append(dict(n=n,tested=tested,choices=direction_count,fixed=fixed,best=best,bykey=aggregate))
        report[tag]=records
    report['seconds']=time.monotonic()-before
    print(report['seconds'])
    (t.out/'directions.json').write_text(json.dumps(report)+'\n')

if __name__=='__main__': main()
