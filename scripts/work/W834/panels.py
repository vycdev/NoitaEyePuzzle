"""Maximum number of compatible panels when the pair table sees word positions."""
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import product
from time import process_time, monotonic
import sys
from model834 import Packet, base, cell, compare, prepare, save, P, rng, init
from graph import values,bits
from slots import process
from classes import decision

@lru_cache(None)
def subsets(n):
    ordered=sorted(range(1,1<<n),key=lambda x:-bin(x).count('1'))
    downward=[sum(1<<j for j in ordered if not j&~i) for i in range(1<<n)]
    return ordered,downward


def local(n,m,left,right):
    """First route intersects down-sets represented by 511-bit integers.
    Second route marks a subset bad if it contains a conflicting set."""
    order,down=subsets(n)
    allowed=down[-1]
    for e,events in left.items():
        if len(events)==1:
            p,mask=next(iter(events.items()))
            if not mask:
                allowed &= down[(1<<n)-1-(1<<p)]
            continue
        union=0
        for r in range(m+(e is None)):
            missing=0
            for p,mask in events.items():
                if not (mask>>r)&1:
                    missing |= 1<<p
            union |= down[(1<<n)-1-missing]
        allowed &= union
    rejected=set()
    # Find all minimal conflicts in the direct, per-panel sets.
    for e,sets in right.items():
        if len(sets)==1:
            p,s=next(iter(sets.items()))
            if not s:
                rejected.add(1<<p)
            continue
        if not sets or set.intersection(*sets.values()):
            continue
        items=list(sets)
        def walk(start,partial,keep):
            for i in range(start,len(items)):
                p=items[i]
                hit=partial|(1<<p)
                new=keep & sets[p]
                if not new:
                    rejected.add(hit)
                else:
                    walk(i+1,hit,new)
        walk(0,0,set(range(m+int(e is None))))
    independent=down[-1]
    for fail in sorted(rejected,key=lambda x:bin(x).count('1')):
        if independent>>fail&1:
            # Remove supersets by excluding the complement's down-set reflected
            # around the full mask (include the full set itself).
            fixed=fail
            block=0
            free=(1<<n)-1-fail
            sub=free
            while True:
                block|=1<<(fixed|sub)
                if sub==0:
                    break
                sub=(sub-1)&free
            independent &= ~block
    assert independent==allowed
    return [k for k in order if allowed&(1<<k)]


def group(d,l):
    c=d.c
    m,f=c.A,c.frame
    left,right=defaultdict(dict),defaultdict(dict)
    for p,w in enumerate(d.wires):
        g=init(c,w)
        if w[f]==g:
            left[None][p]=0
        else:
            y=c.B.index(w[f])-int(c.B.index(w[f])>c.B.index(g))
            left[None][p]=bits(r for r in range(m+1) if c.D[r][y]>=0)
        right[None][p]={r for r,z in enumerate(d.lists[g]) if w[f] in z}
    rank={g:i%l for i,g in enumerate(c.B)}
    for p,t,(g,h),z in d.raw:
        key=(rank[g],rank[h]),t%l
        row=left[key]
        row[p]=row.get(p,(1<<m)-1)&z
    groups={v:j for j in range(l) for v in d.B[j::l]}
    for (p,t),((g,h),s) in d.rev.items():
        key=(groups[g],groups[h]),t-l*(t//l)
        row=right[key]
        if p in row:
            row[p]&=s
        else:
            row[p]=s.copy()
    assert left=={e:{p:bits(s) for p,s in z.items()} for e,z in right.items()}
    return left,right


def project(mask,a,b):
    left,right={},{}
    for e,by in a.items():
        for p,v in by.items():
            if mask>>p&1:
                left[e]=left.get(e,-1)&v
    for e,by in b.items():
        options=[s for p,s in by.items() if mask&(1<<p)]
        if options:
            right[e]=set.intersection(*options)
    return left,right


def examine(proc,d,l,seconds,just_local=False):
    start=process_time()
    m=d.c.A
    a,b=group(d,l)
    allowed=local(9,m,a,b)
    upper=bin(allowed[0]).count('1') if allowed else 0
    z=dict(local=upper,admitted=len(allowed))
    if just_local:
        return z
    native=0
    work=Counter()
    caps=[]
    compatible=0
    best=0
    for mask in allowed:
        size=bin(mask).count('1')
        left,right=project(mask,a,b)
        assert all(left.values()) and all(right.values())
        r0=min(right.pop(None))
        del left[None]
        remaining=seconds-(process_time()-start+native)
        if remaining<.01 or work['splits']>=2000000:
            caps.append(mask)
            break
        result,wit=decision(proc,m,l,left,right,min(.09,remaining),2000000-work['splits'])
        native+=result.get('cpu',0)
        work['splits']+=result.get('splits',0)
        if result['status']=='cap':
            caps.append(mask)
        elif result['status']=='no':
            work['no']+=1
            work['nodes']+=result['replay']
        else:
            assert wit
            digits,H=wit
            for p,wire in enumerate(d.wires):
                if not mask&(1<<p):
                    continue
                g=init(d.c,wire)
                h=None
                for t,v in enumerate(wire[d.c.frame:]):
                    r=r0 if not t else (H[d.B.index(g)%l,d.B.index(h)%l]+d.K[t]+digits[t%l])%m
                    assert v in d.lists[g][r]
                    h,g=g,v
            best=size
            compatible=mask
            break
    return dict(**z,best=best,mask=compatible,upper=max([best]+[bin(x).count('1') for x in caps]),
                caps=caps,work=work,cpu=native)


def controls(proc):
    r=rng('subsets')
    tests=0
    for _ in range(500):
        n,m=r.randrange(1,7),r.choice((4,6))
        a,b={},{}
        for j in [None]+list(range(r.randrange(1,8))):
            b[j]={p:set(r.sample(range(m+(j is None)),r.randrange(m+1))) for p in range(n) if r.random()<.75}
            a[j]={p:bits(s) for p,s in b[j].items()}
        truth={ms for ms in range(1,1<<n) if all(
            any(all(x in s for p,s in by.items() if ms>>p&1) for x in range(m+(j is None)))
            for j,by in b.items())}
        assert set(local(n,m,a,b))==truth
        tests+=1
    # Fresh arbitrary slot-pair tables and a repeated correction.
    rows=[]
    for cid in range(48):
        c=cell(cid)
        l=2+cid%11
        m=c.A
        digits=[r.randrange(m) for i in range(l)]
        first=r.randrange(m+1)
        H={(x,y):r.randrange(m) for x,y in product(range(l),repeat=2)}
        book=base.book(c.lang)
        wires=[]
        for p,n in enumerate(P.lengths):
            w=[base.C0[p],66,5][:c.frame]
            g,h=init(c,w),None
            pos=r.randrange(len(book)-n)
            for t,x in enumerate(book[pos:pos+n+1-c.frame]):
                deck=list(c.B)
                deck.remove(g)
                row=first if t==0 else (H[c.B.index(g)%l,c.B.index(h)%l]+digits[t%l]+c.tape[t])%m
                g,h=deck[c.Q[row][c.C[c.alpha.index(x)]]],g
                w.append(g)
            wires.append(w)
        d=Packet(c,wires)
        table={(g,h):H[c.B.index(g)%l,c.B.index(h)%l] for _,_,(g,h),_ in d.raw}
        d.physical(first,digits,table,l)
        z=examine(proc,d,l,1)
        assert z['local']==z['upper']==9
        rows.append([cid,l,z])
    print(tests,Counter(z['best'] for _,_,z in rows),flush=True)
    return dict(tests=tests,plants=rows)


def run(proc,eyes):
    base=process_time()
    w,_=prepare(True)
    rows=[]
    total=0
    cap=450 if eyes else 80
    for tag,v,perm in compare(w):
        if (tag=='eyes')!=eyes:
            continue
        for cid in range(48):
            d=Packet(cell(cid,perm),v,perm)
            for l in (range(2,13) if eyes else [12]):
                remaining=cap-(process_time()-base+total)
                if remaining<1:
                    z=dict(skipped=True)
                else:
                    z=examine(proc,d,l,min(remaining-.75,2),not eyes)
                rows.append([tag,cid,l,z])
                total+=z.get('cpu',0)
            if eyes and cid%4==3:
                print(cid,Counter(z.get('upper') for t,i,n,z in rows),round(total+process_time()-base,2),flush=True)
    return dict(rows=rows,cpu=total+process_time()-base)


if __name__=='__main__':
    mode=sys.argv[1]
    wall=monotonic()
    with process() as proc:
        if mode=='controls':
            prepare()
            output=controls(proc)
        else:
            output=run(proc,mode=='eyes')
    save('panels_'+mode,dict(wall=monotonic()-wall,**output))
