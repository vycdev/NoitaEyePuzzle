from matched import interval
from parity import *
from array import array

def run():
    st=time.perf_counter()
    p=load()
    observed=verify(p,p,0)[6:]
    assert observed==[15-x for x in json.loads((out/'primary.json').read_text())['loss'].values()]
    orbit=[]
    conditional(p,lambda q:orbit.append(verify(q,p,1)[6:]))
    n=1999999
    cases=[]
    header=''.join(line([len(v),*v,len(f),*f]) for v,f in zip(p,free)).encode()
    for a in range(0,n,50000):
        m=min(50000,n-a)
        seeds=array('I')
        assert seeds.itemsize==4
        seeds.frombytes(b''.join(hashlib.sha256(('W597|influence|%d'%i).encode()).digest() for i in range(a,a+m)))
        if sys.byteorder=='little':seeds.byteswap()
        inp=header+line([a,m]).encode()+seeds.tobytes()
        res=subprocess.run(['generated/work_W597/influence'],input=inp,capture_output=True,check=True)
        for row in res.stdout.splitlines():
            ix,*w=map(int,row.split())
            q=[]
            values=[15-t for t in w[:9]]
            w=w[9:]
            for l in L:q.append(w[:l]);w=w[l:]
            v=verify(q,p,0)
            assert not w and v[0]==15 and v[6:]==values
            cases.append([ix,*values])
        if (a+m)%250000==0:print(a+m,len(cases),time.perf_counter()-st,flush=True)
    z=dict(n=n,accepted=len(cases),cases=cases)
    ps={k:v for k,v,w in json.loads((out/'menu.json').read_text())['rows']}
    for tag,group in [('givenT',[r[1:] for r in cases]),('signGivenT',orbit)]:
        stats=z[tag]={}
        family={}
        for label,x,values in zip(names,observed,zip(*group)):
            d=stats[label]=tail(x,values)
            d['lossMean']=15-d['mean']
            if tag=='givenT':d['interval']=interval(d['le'],d['n'])
            else:d['p']=d['le']/d['n']
            family[label]=d['p']
            ps[tag+'-'+label]=d['p']
            print(tag,label,d['le'],d['p'],d['lossMean'],flush=True)
        z[tag+'Holm']=holm(family)
        z[str(len(ps))]=holm(ps)
        print(z[tag+'Holm'],[(k,v) for k,v in z[str(len(ps))].items() if v<=.05])
    assert len(ps)==146
    z['seconds']=time.perf_counter()-st
    (out/'influence.json').write_text(json.dumps(z)+'\n')
    print(z['seconds'])
if __name__=='__main__':run()
