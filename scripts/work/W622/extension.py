from common import OUT,TMP,rng,data,wire
from main import invoke
import json,time,sys

def jobs_for(s,p,lo,hi):
    for e,kind in [(1,0),(3,0),(3,1),(3,2)]:
        for rev in range(2):
            yield (p,e,kind,lo,hi,0,p if kind else 1),[v[::(-1 if rev else 1)] for v in s]

def compute(suite,name):
    text=''.join(' '.join(map(str,h))+'\n'+wire(s) for h,s in suite)
    lines,t=invoke(name,text)
    assert len(lines)==len(suite)
    for (q,_,_,l,h,u,v),row in zip((a[0] for a in suite),lines):
        assert len(row)==27
        assert row[0]==sum(row[9:18])==sum(row[18:])==q*q*(h-l)*(v-u)
        assert row[8]==row[17]==row[26]
    return lines,t

def direct(job):
    (p,e,kind,lo,hi,first,last),s=job
    ans=[0]*27
    for c in range(lo,hi):
        for z in range(first,last):
            def step(h,x):
                if kind==1:return (c*(h+x)**e+z*x+b)%p
                if kind==2:return (c*h**e+(x+z)**3+b)%p
                return (c*h**e+x+b)%p
            for b in range(p):
                for h in range(p):
                    end=[]
                    for seq in s:
                        k=h
                        for x in seq:k=step(k,x)
                        end.append(k)
                    for i,y in enumerate(end):
                        if y!=end[0]:break
                        ans[i]+=1
                    ans[8+end.count(end[0])]+=1
                    ans[17+max(end.count(v) for v in end)]+=1
    return ans

def controls():
    small=[]
    for p in (5,11):
        r=rng('direct',p)
        s=[[r.randrange(p) for _ in range(j+1)] for j in range(9)]
        small.extend(jobs_for(s,p,1,p))
    expected=list(map(direct,small))
    for name in ['mixed','recount']:
        assert compute(small,name)[0]==expected
    # Synthetic systematic checks on full-size processed payloads.
    plants=[]
    for i in range(24):
        r=rng('mixed',i)
        e,kind=[(1,0),(3,0),(3,1),(3,2)][i%4]
        c=r.randrange(1,83)
        z=r.randrange(83) if kind else 0
        b,h,y=[r.randrange(83) for _ in range(3)]
        s=[]
        for n in [97,101,116,100,135,122,117,118,112]:
            def step(k,x):
                u=x if kind==1 else 0
                t=[x,z*x,(x+z)**3][kind]
                return (c*(k+u)**e+t+b)%83
            while True:
                k=h
                seq=[]
                while len(seq)<n-1:
                    x=r.randrange(83)
                    if x!=(seq[-1] if seq else 66):
                        seq.append(x)
                        k=step(k,x)
                good=[x for x in range(83) if x!=seq[-1] and step(k,x)==y]
                if good:break
            seq.append(good[0])
            s.append(seq)
        plants.append(((83,e,kind,c,c+1,z,z+1),s))
    f,t=compute(plants,'mixed')
    g,u=compute(plants,'recount')
    assert f==g and all(v[8]>=1 for v in f)
    for p in [5,11,83]:
        for d in range(p):
            assert (len({(i**3+d*i)%p for i in range(p)})==p)==(d==0)
            assert len({(i*i+d*i)%p for i in range(p)})<p
    return dict(tiny=sum(v[0] for v in expected),plants=[v[8] for v in f],seconds=[t,u])

if __name__=='__main__':
    name=sys.argv[1]
    if name=='controls':
        receipt=controls()
    else:
        s=[v[1:] for v in data()]
        jobs=list(jobs_for(s,83,1,83))
        rows,t=compute(jobs,name)
        receipt=dict(counts=rows,seconds=t)
    print(receipt)
    (OUT/(name+'.json')).write_text(json.dumps(receipt,indent=1)+'\n')
