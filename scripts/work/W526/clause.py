"""Enumerate compatible occurrence tuples with one shared nondecreasing delay."""
from collections import Counter, defaultdict
from itertools import combinations
import time, json, hashlib
import screen, replay, skips

def placements(w,t,existence=False):
    # For index i, position p, slack p-i never decreases.
    groups=defaultdict(list)
    for i,c in enumerate(t):
        groups[c].append(i)
    by=defaultdict(list)
    for j,x in enumerate(w):
        by[x].append(j)
    hi=len(w)-len(t)
    slots=[None]*len(t)
    choices=[]
    free=[]
    for group in groups.values():
        if len(group)==1:
            free+=group
            continue
        options=[]
        for x,where in by.items():
            for seq in combinations(where,len(group)):
                if seq[0]<group[0] or seq[-1]>hi+group[-1]:
                    continue
                q=tuple(u-v for u,v in zip(seq,group))
                if all(a<=b for a,b in zip(q,q[1:])):
                    options.append((x,q))
        if not options:
            return
        choices.append((len(options),group,options))
    choices.sort()
    def fill(left,right,used,z):
        if z==len(free):
            yield tuple(p+i for i,p in enumerate(slots))
            return
        i=free[z]
        lo=max(left[i],slots[i-1] if i else 0)
        for q in range(lo,right[i]+1):
            x=w[q+i]
            if x not in used:
                slots[i]=q
                yield from fill(left,right,used|{x},z+1)
    def feasible(left,right,used,remaining):
        # Existence only: place the narrowest remaining slot first.
        if not remaining:
            yield tuple(p+i for i,p in enumerate(slots))
            return
        i=min(remaining,key=lambda j:right[j]-left[j])
        other=[j for j in remaining if j!=i]
        for q in range(left[i],right[i]+1):
            x=w[q+i]
            if x in used:
                continue
            slots[i]=q
            l,r=left.copy(),right.copy()
            for j in other:
                if j<i:
                    r[j]=min(r[j],q)
                else:
                    l[j]=max(l[j],q)
            yield from feasible(l,r,used|{x},other)

    def walk(left,right,used,z):
        if z==len(choices):
            if existence:
                yield from feasible(left,right,used,free)
            else:
                yield from fill(left,right,used,0)
            return
        _,group,items=choices[z]
        for x,q in items:
            if x in used:
                continue
            if any(a<left[i] or a>right[i] for i,a in zip(group,q)):
                continue
            l,r=left.copy(),right.copy()
            for i,a in zip(group,q):
                slots[i]=a
                j=i
                while j<len(t) and l[j]<a:
                    l[j]=a
                    j+=1
                j=i
                while j>=0 and r[j]>a:
                    r[j]=a
                    j-=1
            yield from walk(l,r,used|{x},z+1)
    yield from walk([0]*len(t),[hi]*len(t),set(),0)

def metrics(p):
    gaps=[j-i for i,j in zip(p,p[1:])]
    return p[-1]-p[0]+1,sum(v>1 for i,v in enumerate(gaps) if i not in (4,10,12)),max(gaps)

def actual(b):
    ref=json.loads((screen.OUT/'skips.json').read_text())
    out={}
    for k,row in b.items():
        w=row[1:]
        for mode,t in zip(screen.MODES,replay.phrases(screen.MID)):
            best=[(1000,())]*3
            total=0
            sig=replay.sig(t[8:])
            for p in placements(w,t[8:]):
                assert replay.sig([w[i] for i in p])==sig
                total+=1
                best=[min(pair,(val,p)) for pair,val in zip(best,metrics(p))]
            assert bool(total)==bool(ref[k][mode+'_8_False'])
            if total:
                out[k+mode]=dict(total=total,best=[[v,[j+1 for j in p]] for v,p in best])
                print(k,mode,total,[v for v,p in best],flush=True)
    return out

def draw(b,arm,i):
    if arm!='I':
        return screen.null(b,arm,i)[:2]
    r=screen.rng(arm,i)
    parts=[]
    for word in ('SAUNA','SYSTEM','ON'):
        a=list(word)
        r.shuffle(a)
        parts+=a
    return b,''.join(parts)

def main():
    start=time.monotonic()
    b=screen.load()[0]
    hits=actual(b)
    report={'observed':hits}
    n=len(set(k[:2] for k in hits))
    for arm in 'NTI':
        counts=Counter()
        h=hashlib.sha256()
        for i in range(999):
            packet,mid=draw(b,arm,i)
            seen=set()
            for k,row in packet.items():
                for mode,t in zip(screen.MODES,replay.phrases(mid)):
                    p=next(placements(row[1:],t[8:],True),None)
                    h.update(bytes([p is not None]))
                    if i<5:
                        assert (p is None)==(skips.tuples(row[1:],screen.tokens(mode,mid)[8:]) is None)
                    if p:
                        assert replay.sig([row[1+j] for j in p])==replay.sig(t[8:])
                        seen.add(k)
            counts[len(seen)]+=1
            if i%200==0:
                print(arm,i,time.monotonic()-start,flush=True)
        report[arm]=dict(hist=counts,digest=h.hexdigest(),rank=(1+sum(v for k,v in counts.items() if k>=n))/1000)
        print(arm,report[arm],time.monotonic()-start,flush=True)
    report['seconds']=time.monotonic()-start
    (screen.OUT/'clause.json').write_text(json.dumps(report,indent=2)+'\n')

if __name__=='__main__':
    main()
