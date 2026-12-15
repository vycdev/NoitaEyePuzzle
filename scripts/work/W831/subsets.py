"""Exact effect of assuming only a subset of the 18 supplied windows."""
from model import *

def window_edges(frame):
    return [tuple((p*d.N+a+1-frame+j,q*d.N+b+1-frame+j) for j in range(n))
            for p,a,q,b,n in w.TIES['trim_windows']]

def retained(frame,mask):
    return sorted({e for e in d.edges(frame) if e[0]%d.N+frame<33}|
                  {e for i,window in enumerate(window_edges(frame)) if mask>>i&1 for e in window})

def spans(pairs):
    out=[]
    for i,k in sorted(pairs):
        if (i-1,k-1) in pairs:continue
        n=1
        while (i+n,k+n) in pairs:n+=1
        out.append((i//d.N,i%d.N,k//d.N,k%d.N,n))
    return tuple(out)

@lru_cache(None)
def signatures():
    # Component 0 uses only E1,W1,E2. Component 1 uses only E3,E4,W4,E5.
    edges=window_edges(1)
    panels=[{i//d.N for e in win for i in e} for win in edges]
    assert set.union(*panels[:5]).isdisjoint(set.union(*panels[5:]))
    parts=[]
    for start,m in [(0,5),(5,13)]:
        grouped={}
        for bits in range(1<<m):
            mask=bits<<start
            selected={e for j in range(start,start+m) if mask>>j&1 for e in edges[j]}
            even=frozenset((i,k) for i,k in d.transitive(selected) if (k-i)%2==0)
            grouped.setdefault(even,[]).append(mask)
        parts.append([(s,spans(s),ms) for s,ms in grouped.items()])
    return parts

if __name__=='__main__':
    t=time.process_time()
    for part in signatures():
        print(len(part),len(set(r for s,z,m in part for r in z)))
        print(sorted((p,a+1,q,b+1,n) for p,a,q,b,n in set(r for s,z,m in part for r in z)))
    print('cpu',time.process_time()-t)

@lru_cache(None)
def kernel():
    k=C.CDLL(str(TMP/'windows.dylib'))
    p=C.c_char_p
    i=C.c_int
    k.enumerate_sets.argtypes=[i,i,p,p,p,i,i,p,i,p,C.c_double]
    k.get_sets.argtypes=[C.c_void_p]
    return k

def evaluate(rev,data,b,q,ranges,full):
    n=kernel().enumerate_sets(rev,len(b),*data,b,q,len(ranges),w.flat(ranges),len(full),w.flat(full),60)
    assert n>=0
    buf=(C.c_uint64*(3*n))()
    kernel().get_sets(buf)
    return {buf[j]:(buf[j+1],buf[j+2]) for j in range(0,3*n,3)}

def tiny(rev):
    stats=Counter()
    r=rng('subsets')
    for h in range(4,11):
        data=bytes(r.randrange(4) for _ in range(3*h*16))
        adj=bytes(int((e==h or e>=s+2) and r.random()<.9)
                  for s in range(h) for e in range(h+1))
        full=[(0,0,1,1,h-1),(0,0,2,0,h)]
        spans=sorted({(p,a+i,q,b+i,l-i) for p,a,q,b,m in full for i in range(2) for l in (m-1,m) if l-i>=1})
        for q in (2,3):
            b=bytes(r.randrange(q) for i in range(h))
            found=evaluate(rev,(data,adj),b,q,spans,full)
            want=Counter()
            for tab in it.product(range(2,17),repeat=q):
                stats['tables']+=1
                path,_=calendar(tab,b)
                if not all(adj[u*(h+1)+u+k] for u,k in Counter(path).items()):continue
                z=[[data[(p*h+i)*16+i-s] for i,s in enumerate(path)] for p in range(3)]
                mask=sum(1<<j for j,run in enumerate(spans) if holes.ok(z,[run],set()))
                want[mask]+=1
                stats['legal']+=1
            assert want=={k:v for k,(v,code) in found.items()}
            stats['cases']+=1
    return stats

def all_spans():
    return sorted({r for part in signatures() for s,z,m in part for r in z})

def idxs(mask):
    return [i for i in range(18) if mask>>i&1]

def classify(rows,totals,witnesses):
    ranges=all_spans()
    first,second=signatures()
    classes=[]
    weights=[0]*(1<<18)
    for (a,x,ms),(b,y,ns) in it.product(first,second):
        need=sum(1<<ranges.index(r) for r in x+y)
        good=[k for k in totals if not need&~k]
        count=sum(totals[k] for k in good)
        classes.append((a|b,ms[0]|ns[0],need,good))
        for i,j in it.product(ms,ns):weights[i|j]=count
    sat=[t for t in classes if t[3]]
    frontier=[t for t in sat if not any(t[0]<u[0] for u in sat)]
    # Only like-parity links can be generated. Subsets of the closed
    # like-parity pairs are therefore weaker, including after a split.
    for pairs,mask,need,good in frontier:
        cell,rule,code=witnesses[good[0]]
        stop,frame,inv=cell
        E=retained(frame,mask)
        assert pairs=={(i+frame-1,k+frame-1) for i,k in d.transitive(E)
                       if not (i-k)%2 and i%160+frame>=33}
        h=max(map(len,rows))-frame
        tr,_=calendar(decode(code,rule[-1]),bins2(stop,h,rule))
        z=d.undo(rows,cell,tr)
        assert not c.failures(z,d.bar(rows,w.DECKS[stop],frame))
        assert d.check_slots(z,E,2)
        assert sum(1<<j for j,(p,a,q,b,n) in enumerate(ranges)
                   if holes.ok(z,[(p,a+1-frame,q,b+1-frame,n)],set()))==good[0]
    assert all(any(t[0]<=u[0] for u in frontier) for t in sat)
    smallest=[]
    largest=[]
    fail=Counter()
    for mask,count in enumerate(weights):
        below=[weights[mask^(1<<i)] for i in range(18) if mask>>i&1]
        assert all(v>=count for v in below)
        if not count:
            fail[len(below)]+=1
            if all(below):smallest.append(mask)
        elif not any(weights[mask|(1<<i)] for i in range(18) if not mask>>i&1):
            largest.append(mask)
    minimum=min(map(lambda x:len(idxs(x)),smallest))
    return dict(total=sum(totals.values()),patterns=len(totals),classes=len(classes),passing_classes=len(sat),
                verified=len(frontier),failure_by_size=fail,weight_digest=digest(weights),
                minimum=minimum,minimum_sets=[idxs(m) for m in smallest if len(idxs(m))==minimum],
                minimal=smallest,maximal=largest,maximal_counts=[weights[m] for m in largest],
                leave_one=[weights[((1<<18)-1)^(1<<i)] for i in range(18)])

def run(rev):
    import errors
    tic=time.process_time()
    start=time.monotonic()
    t=tiny(rev)
    print('tiny',t,flush=True)
    rows=preflight()
    ref=read('errors_eyes')['packets'][0]['cases']
    ranges=all_spans()
    assert len(ranges)==30
    totals=Counter()
    witness={}
    cases=[]
    for cell,x in zip(d.CELLS,ref):
        stop,frame,inv=cell
        h=max(map(len,rows))-frame
        active=[(p,a+1-frame,q,b+1-frame,n) for p,a,q,b,n in ranges]
        data=errors.materials(rows,w.DECKS,cell)[rev]
        checks=[]
        for rule,y in zip(RULES,x['rules']):
            b=(bins2 if rev else bins)(stop,h,rule)
            masks=evaluate(rev,data,b,rule[-1],active,d.runs(frame,2))
            assert sum(v for v,code in masks.values())==y['legal']
            for mask,(count,code) in masks.items():
                witness.setdefault(mask,(cell,rule,code))
                totals[mask]+=count
            checks.append(digest(sorted((k,v) for k,(v,code) in masks.items())))
        cases.append(dict(cell=cell,checks=checks))
        print(rev,cell,len(totals),round(time.process_time()-tic,2),flush=True)
    decision=classify(rows,totals,witness)
    print('min',decision['minimum'],len(decision['minimal']),len(decision['maximal']),flush=True)
    save('windows'+str(rev),dict(tiny=t,cases=cases,decision=decision,cpu=time.process_time()-tic,
                                 wall=time.monotonic()-start))

if __name__=='__main__' and len(sys.argv)>1:run(int(sys.argv[1]))
