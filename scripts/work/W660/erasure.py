"""Generate finite input and run both collision counters."""
from source import *
from itertools import combinations
import subprocess
B=Path('generated/work_W660')

def packet(rows,ps):
    yield str(len(rows))
    for row in rows:yield ' '.join(map(str,[len(row),*row]))
    yield str(len(ps))
    for a,b in ps:
        keys=sorted(set(a+b))
        yield ' '.join(map(str,[len(a),len(b),len(keys),*map(keys.index,a+b)]))

def exhaustive(t,x):
    for k in range(len(t)+1):
        for kept in combinations(range(len(t)),len(t)-k):
            if all(x[i]==x[j] or t[i]!=t[j] for i in kept for j in kept):return k

def main():
    t0=time.perf_counter()
    arms,lines,_,_=roster()
    seq={i:''.join(v) for i,v in encode(lines).items()}
    X=physical()[0]
    tiny=[];data=[]
    for n in range(1,121):
        r=rng('erase',n)
        a,b=[''.join(r.choices('ABC',k=4)) for _ in range(2)]
        x,y=[r.choices(range(5),k=4) for _ in range(2)]
        tiny.append(Counter([exhaustive(a+b,x+y),exhaustive(a+b,y+x)]))
        data.extend(packet([x,y],[(a,b)]))
    pairs=[(seq[i],seq[j]) for ps in arms.values() for i,j in ps]
    data.extend(packet(X,pairs))
    data=('\n'.join(data)+'\n').encode()
    report={}
    for mode in ('count','post'):
        start=time.perf_counter()
        ans=subprocess.check_output([B/'erasure',mode],input=data).decode().splitlines()
        report[mode]=time.perf_counter()-start
        print(mode,report[mode],flush=True)
        if mode=='count':expected=ans
        else:assert expected==ans
    def parse(row):
        z=list(map(int,row.split()))
        return z[0],z[1:5],Counter(dict(zip(z[5::2],z[6::2])))
    for row,h in zip(ans,tiny):assert parse(row)[2]==h
    rows=iter(ans[len(tiny):])
    for arm,ps in arms.items():
        h=Counter();witness=[]
        for i,j in ps:
            k,w,g=parse(next(rows))
            if not h or k<min(h):witness=[]
            h.update(g)
            if k==min(h):
                p,s,q,t=w
                a,b=seq[i],seq[j]
                u=X[p][s:s+len(a)]+X[q][t:t+len(b)]
                # Partition each class into conflicting groups by occurrence number.
                seen=Counter()
                layer=set()
                for c,z in zip(a+b,u):
                    seen[c,z]+=1
                    layer.add((c,seen[c,z]))
                assert k==len(u)-len(layer)
                witness.append([i,j,*w,len(u)])
        print(arm,sum(h.values()),min(h),h[min(h)],witness[:3])
        report[arm]=dict(hist=h,firstPerPair=witness)
    assert next(rows,None) is None
    report['seconds']=time.perf_counter()-t0
    save('erasure',report)
if __name__=='__main__':main()
