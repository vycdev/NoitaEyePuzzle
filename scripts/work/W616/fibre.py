from screen import *
import struct,subprocess,statistics
from fractions import Fraction

def matched(p,edges=E):
    sets=[{tuple(v[t:t+2]) for t in starts} for v,starts in zip(p,edges)]
    return {(i,j,s,x) for i in range(0,len(p),2) for j in range(1,len(p),2)
            for x in sets[i] for s in [1,-1] if x[::-s] in sets[j]}

def matrix(h):return Counter(k[:3] for k in h)

def tiny_symmetry():
    A=[(0,1,2,0),(2,0,1,3)]
    def seq(v):
        return [s for s in sorted(set(itertools.permutations(v))) if base.clean(s)]
    def mat(z):return matrix(matched(z,[range(3),range(3)]))
    states=[x for x in itertools.product(*map(seq,A)) if mat(x)==mat(A)]
    mass=Counter()
    for x in states:
        for i in range(2):
            for d in range(1,7):
                denom=2*max(1,5-d)**2
                w=Fraction(3,4) if d==1 else Fraction(1,20)
                for a,b in itertools.product(range(max(1,5-d)),repeat=2):
                    y=x
                    if abs(a-b)>=d:
                        p=list(x)
                        v=list(p[i])
                        v[a:a+d],v[b:b+d]=v[b:b+d],v[a:a+d]
                        p[i]=tuple(v)
                        if base.clean(v) and mat(p)==mat(x):y=tuple(p)
                    mass[x,y]+=w/denom
    assert all(v==mass[y,x] for (x,y),v in mass.items())
    assert all(sum(mass[x,y] for y in states)==1 for x in states)
    return len(states),sum(x!=y for x,y in mass)

def main():
    start=time.monotonic()
    toy=tiny_symmetry()
    p=base.load()
    H=matched(p)
    goal=matrix(H)
    assert len(H)==17
    data=[]
    for v,A in zip(p,base.free):data.extend([len(v),*v,len(A),*A])
    n,steps,audit=999,200000,10000
    data.extend([n,steps,audit])
    for arm,m in [('ancestor',1),('branch',n)]:
        for i in range(m):
            data.extend(struct.unpack('>8I',hashlib.sha256(f'W616|{arm}|{i}'.encode()).digest()))
    proc=subprocess.run(['generated/work_W616/fibre'],input=' '.join(map(str,data)),text=True,
                        stdout=subprocess.PIPE,check=True)
    lines=iter(proc.stdout.splitlines())
    q=[v[:] for v in p]
    allowed=[[set(t for a,b in rs for t in range(a,b+1-d)) for d in range(7)] for rs in base.runs]
    for _ in range(audit):
        i,a,b,d,ok=map(int,next(lines).split())
        if a<0:assert not allowed[i][d] and not ok
        else:
            assert {a,b}<=allowed[i][d]
            w=q[i][:]
            if b-a>=d:
                w[a:a+d],w[b:b+d]=w[b:b+d],w[a:a+d]
            trial=q[:]
            trial[i]=w
            valid=b-a>=d and base.clean(w) and matrix(matched(trial))==goal
            assert valid==bool(ok)
            if ok:q=trial
    print('ancestor audit',toy,time.monotonic()-start,flush=True)
    parent=base.hist(p)
    rows=[]
    def changed(x,y):return sum(u!=v for a,b in zip(x,y) for u,v in zip(a,b))
    for k in range(n+1):
        a=iter(map(int,next(lines).split()))
        accepted=next(a)
        w=[v[:] for v in p]
        for v,A in zip(w,base.free):
            for t in A:v[t]=next(a)
            assert base.clean(v)
        assert base.hist(w)==parent and next(a,None) is None
        h=matched(w)
        assert matrix(h)==goal
        if k==0:anc=w;ancH=h
        rows.append([score(check(w)),changed(p,w),len(H-h),changed(anc,w),len(ancH-h),accepted])
    assert next(lines,None) is None
    cols=list(zip(*rows[1:]))
    result=dict(toy=toy,ancestor=rows[0],tail=summary(score(check(p)),cols[0]),
                ranges=[[min(x),statistics.median(x),max(x)] for x in cols],rows=rows[1:])
    save('fibre',result)
    print({k:v for k,v in result.items() if k!='rows'},time.monotonic()-start)
if __name__=='__main__':main()
