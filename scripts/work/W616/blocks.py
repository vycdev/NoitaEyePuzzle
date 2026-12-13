"""Cross-check conditional overlap samples independently with full panel counters."""
from screen import *
import struct,subprocess

def arcs(v,A):
    return Counter((v[t],v[t+1]) for t in A if t+1 in A)

def key(x):return tuple(sorted(x))

def overlap(p,F,d):
    result={}
    H=[arcs(v,set(a)) for v,a in zip(p,F)]
    for i in range(0,len(p),2):
        for j in range(1,len(p),2):
            A,B=H[i],H[j]
            common=set(map(key,A))&set(map(key,B))
            result[i,j]=tuple(Counter({x:n for x,n in h.items() if key(x) in common})
                              if d else Counter(key(x) for x in h.elements() if key(x) in common)
                              for h in (A,B))
    return result

def params(p,F,ij,d):
    H=[arcs(v,set(a)) for v,a in zip(p,F)]
    S=[set(key(x) for i in range(s,len(p),2) for x in H[i]) for s in range(2)]
    res=[]
    for i in ij:
        A=F[i]
        req=[x for x in H[i].elements() if key(x) in S[1-i%2]]
        assert len(set(map(key,req)))==len(req)
        forbid=sorted(83*a+b for a,b in S[1-i%2]-set(map(key,req)))
        res.extend([len(p[i]),*p[i],len(A),*A,len(forbid),*forbid,len(req)])
        for x in req:res.extend(x)
    return res

def tiny(p,F,d):
    target=overlap(p,F,d)
    def possibilities(v,A):
        for x in sorted(set(itertools.permutations(v[i] for i in A))):
            w=v[:]
            for k,t in zip(A,x):w[k]=t
            if base.clean(w):yield tuple(w)
    return {q for q in itertools.product(*(possibilities(v,A) for v,A in zip(p,F)))
            if overlap(q,F,d)==target}

def run(p,F,ij,arm,n,small):
    d=int(arm=='D')
    target=overlap(p,F,d)
    data=[d,n,*params(p,F,ij,d)]
    seed='tiny-'+arm if small else arm
    for i in range(n):
        data.extend(struct.unpack('>8I',hashlib.sha256(f'W616|{seed}|{i}'.encode()).digest()))
    proc=subprocess.run(['generated/work_W616/blocks'],input=' '.join(map(str,data)),text=True,
                        stdout=subprocess.PIPE,check=True)
    lines=proc.stdout.splitlines()
    assert len(lines)==n
    hist=Counter()
    tries=[]
    for line in lines:
        z=iter(map(int,line.split()))
        q=[v[:] for v in p]
        attempts=[next(z)]
        for i in ij:
            attempts.append(next(z))
            for t in F[i]:q[i][t]=next(z)
            assert base.clean(q[i]) and sorted(q[i])==sorted(p[i])
        assert next(z,None) is None and overlap(q,F,d)==target
        if small:hist[tuple(map(tuple,q))]+=1
        else:hist[score(check(q))]+=1
        tries.append(attempts)
    report=dict(total=[sum(x) for x in zip(*tries)],maxtry=[max(x) for x in zip(*tries)])
    if small:
        exact=tiny(p,F,d)
        assert hist.keys()==exact
        mu=n/len(exact)
        deviation=max(abs(x-mu) for x in hist.values())/math.sqrt(mu*(1-1/len(exact)))
        assert deviation<6
        report.update(support=len(exact),z=deviation,frequencies=sorted(hist.values()))
    else:report.update(summary(score(check(p)),list(hist.elements())))
    return report

if __name__=='__main__':
    start=time.monotonic()
    report={}
    for small in [True,False]:
        for arm in ['U','D']:
            if small:
                rec=run([[1,0,1,2,6,1,3,7],[8,2,1,0,4,9]],[[1,2,3,5,6],[1,2,3,4]],(0,1),arm,20000,True)
            else: rec=run(base.load(),base.free,(4,5),arm,1999,False)
            report[('tiny-' if small else '')+arm]=rec
            print(arm,small,{k:v for k,v in rec.items() if k!='frequencies'},time.monotonic()-start,flush=True)
    save('blocks',report)
