from pool import *
import math

def interval(a,n):
    z=1.959963984540054
    r=a/n
    w=z*math.sqrt(n*r*(1-r)+z*z/4)
    return [(a+z*z/2+d*w)/(n+z*z) for d in [-1,1]]

def run():
    st=time.perf_counter()
    p=load()
    observed=verify(p,p,0)+extras(p)
    assert observed[15]==44
    header=''.join(line([len(v),*v,len(f),*f]) for v,f in zip(p,free))
    n=6000000
    cases=[]
    for a in range(0,n,20000):
        buf=[header]
        for i in range(a,a+20000):
            seed=struct.unpack('>8I',hashlib.sha256(f'W597|matchpool|{i}'.encode()).digest())
            buf.append(line([16,1,*seed]))
        res=subprocess.run(['generated/work_W597/sim'],input=''.join(buf),capture_output=True,check=True,text=True)
        for row in res.stdout.splitlines():
            vals=list(map(int,row.split()))
            ix=vals[0]+a
            w=vals[30:]
            q=[]
            for l in L:q.append(w[:l]);w=w[l:]
            assert not w and vals[1:30]==verify(q,p,0)+extras(q) and vals[16]==44
            assert not cases or ix>cases[-1][0]
            cases.append([ix,*vals[1:3],*vals[21:30]])
        if (a+20000)%500000==0:print(a+20000,len(cases),time.perf_counter()-st,flush=True)
    z=dict(n=n,accepted=len(cases),cases=cases,span=[statistics.mean(t) for t in list(zip(*cases))[3:]])
    ps={}
    for i,k in enumerate(['T','F']):
        u=z[k]=tail(observed[i],[r[i+1] for r in cases])
        u['interval']=interval(u['le'],len(cases))
        ps[k]=u['p']
        print(k,u)
    z['adjusted']=holm(ps)
    z['seconds']=time.perf_counter()-st
    (out/'matched.json').write_text(json.dumps(z)+'\n')
    print(z['adjusted'],z['span'],z['seconds'])
if __name__=='__main__':run()
