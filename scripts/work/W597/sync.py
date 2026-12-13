from pool import *
from itertools import groupby

def structure(mode):
    active=[tuple(j for j in range(9) if t in free[j]) for t in range(max(L))]
    if mode=='sync':
        groups=[[i for i,x in enumerate(active) if x==s] for s in sorted(set(active)) if s]
    else:
        groups=[]
        for s,clocks in groupby(range(len(active)),key=active.__getitem__):
            if s:groups.append(list(clocks))
    width=1
    if mode=='paired':
        width=2
        groups=[v[:len(v)//2*2:2] for v in groups]
    groups=[w for w in groups if len(w)>1]
    vertex={(j,t+k):i for i,g in enumerate(groups) for t in g for j in active[t] for k in range(width)}
    parts=[{i} for i in range(len(groups))]
    for (j,t),a in vertex.items():
        b=vertex.get((j,t+1))
        if b is None:continue
        x=next(w for w in parts if a in w)
        y=next(w for w in parts if b in w)
        if x!=y:x.update(y);parts.remove(y)
    comp=[[groups[i] for i in sorted(w)] for w in parts]
    return width,active,comp,vertex

def check(p,q,width,active,comp,vertex):
    for w in comp:
        for g in w:
            def tuples(r):
                return sorted(tuple(r[j][t+k] for j in active[t] for k in range(width)) for t in g)
            assert tuples(q)==tuples(p)
    assert all(x==q[j][t] or (j,t) in vertex for j,v in enumerate(p) for t,x in enumerate(v))
    return sum(v[i:i+2]!=q[j][i:i+2] for j,(v,ix) in enumerate(zip(p,starts)) for i in ix)

def trial(p,arm,n):
    width,active,comp,vertex=structure(arm)
    buf=[line([len(v),*v,len(f),*f]) for v,f in zip(p,free)]
    buf.append(line([width,len(comp)]))
    for w in comp:
        buf.append(line([len(w)]))
        for g in w:
            a=active[g[0]]
            buf.append(line([len(g),*g,len(a),*a]))
    for i in range(n):
        seed=struct.unpack('>8I',hashlib.sha256(f'W597|{arm}|{i}'.encode()).digest())
        buf.append(line([int(i<128),*seed]))
    res=subprocess.run(['generated/work_W597/sync'],input=''.join(buf),capture_output=True,check=True,text=True)
    t=[];pooled=[];changed=[];attempts=[]
    for i,row in enumerate(res.stdout.splitlines()):
        a,b,c,d,lost,*w=map(int,row.split())
        if i<128:
            q=[]
            for l in L:q.append(w[:l]);w=w[l:]
            assert not w and check(p,q,width,active,comp,vertex)==c
            assert verify(q,p,0)[0]==a and extras(q)[0]==b
        t.append(a);pooled.append(b);changed.append(c);attempts.append(d)
    assert len(t)==n
    return dict(width=width,groups=comp,movable=len(vertex),maxAttempt=max(attempts),meanChanged=statistics.mean(changed),
                T=tail(15,t),P=tail(44,pooled))
if __name__=='__main__':
    st=time.perf_counter()
    p=load()
    z={};ps={}
    for arm in ['sync','interval','paired']:
        r=z[arm]=trial(p,arm,19999)
        for k in ['T','P']:ps[arm+k]=r[k]['p']
        print(arm,r['movable'],r['meanChanged'],r['maxAttempt'],r['T']['mean'],r['P']['mean'],ps,flush=True)
    z['adjusted']=holm(ps)
    z['seconds']=time.perf_counter()-st
    (out/'sync.json').write_text(json.dumps(z)+'\n')
    print(z['adjusted'],z['seconds'])
