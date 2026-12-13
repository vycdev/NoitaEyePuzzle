from pool import *
from array import array

def run():
    st=time.perf_counter()
    p=load()
    header=''.join(line([len(v),*v,len(f),*f]) for v,f in zip(p,free)).encode()
    n=6000000
    cases=[]
    for a in range(0,n,50000):
        seeds=array('I')
        assert seeds.itemsize==4
        seeds.frombytes(b''.join(hashlib.sha256(('W597|matchpool|%d'%i).encode()).digest() for i in range(a,a+50000)))
        if sys.byteorder=='little':seeds.byteswap()
        payload=header+line([a,50000]).encode()+seeds.tobytes()
        res=subprocess.run(['generated/work_W597/trace'],input=payload,capture_output=True,check=True)
        for row in res.stdout.splitlines():
            ix,*w=map(int,row.split())
            q=[]
            for l in L:q.append(w[:l]);w=w[l:]
            assert not w
            t,f=verify(q,p,0)[:2]
            extra=extras(q)
            assert extra[0]==44
            cases.append([ix,t,f,*extra[5:]])
        if (a+50000)%1000000==0:print(a+50000,len(cases),time.perf_counter()-st,flush=True)
    ref=json.loads((out/'matched.json').read_text())
    assert cases==ref['cases']
    z=dict(n=n,accepted=len(cases),verified=True,seconds=time.perf_counter()-st)
    (out/'trace.json').write_text(json.dumps(z)+'\n')
    print(z)
if __name__=='__main__':run()
