from screen import *
import struct,subprocess
from math import prod

def verify(q,p,mode):
    for v,w,f,rs in zip(p,q,free,runs):
        assert clean(w) and all(t in f or a==b for t,(a,b) in enumerate(zip(v,w)))
        assert sorted(v[t] for t in f)==sorted(w[t] for t in f)
        if mode in [1,2]:
            for l,h in rs:
                assert sorted(v[l:h])==sorted(w[l:h])
                if mode==2:assert (v[l],v[h-1])==(w[l],w[h-1])
        if mode==3:
            assert len({(v[t],w[t]) for t in f})==len({v[t] for t in f})
    t,f=measure(q)
    m,close=replay(q)
    mult=Counter((j,v[i],v[i+1]) for j,(v,ix) in enumerate(zip(q,starts)) for i in ix)
    u=set()
    adj=defaultdict(set)
    for (x,y) in close:adj[x].add(y);adj[y].add(x)
    for a in adj:
        for b in adj[a]:
            for c in adj[b]&adj[a]:
                if a<b<c and any(len(set(s))==3 for s in product(*(close[x,y]|close[y,x] for x,y in [(a,b),(b,c),(c,a)]))):
                    u.add((a,b,c))
    sites=sum(prod(mult[j,x,y] for j,x,y in zip(s,k,k[1:]+k[:1])) for k,z in m.items() for s in z)
    return [t,f,len(u),4*t-len(u),sum(map(len,m.values())),sites]+[sum(any(j not in s for s in z) for z in m.values()) for j in range(9)]

def line(seq):return ' '.join(map(str,seq))+'\n'
def generate(p,mode,arm,n,check=0,extra=None,start=0):
    width=29 if mode==15 else 15
    header=''.join(line([len(v),*v,len(f),*f]) for v,f in zip(p,free))
    buf=[header]
    for i in range(n):
        seed=struct.unpack('>8I',hashlib.sha256(f'W597|{arm}|{i+start}'.encode()).digest())
        buf.append(line([mode,int(i<check),*seed]))
    res=subprocess.run(['generated/work_W597/sim'],input=''.join(buf),capture_output=True,check=True,text=True)
    data=res.stdout.splitlines()
    assert len(data)==n
    for i,row in enumerate(data):
        vals=list(map(int,row.split()))
        if i<check:
            q=[]
            w=vals[width:]
            for l in L:q.append(w[:l]);w=w[l:]
            assert not w and verify(q,p,mode)==vals[:15]
            if extra:assert extra(q)==vals[15:width]
        yield vals[:width]

def tail(x,s):
    le=sum(v<=x for v in s)
    return dict(x=x,n=len(s),le=le,p=(1+le)/(1+len(s)),mean=statistics.mean(s),sd=statistics.stdev(s),hist=sorted(Counter(s).items()))
def holm(ps):
    h={}
    last=0
    for i,k in enumerate(sorted(ps,key=ps.get)):
        last=max(last,min(1,(len(ps)-i)*ps[k]))
        h[k]=last
    return h
def controls(p):
    z={}
    for tag in ['low','lowneg']:
        trials=[]
        for i in range(24):
            pool=[r[0] for r in generate(p,0,f'{tag}-{i}',64 if tag=='low' else 1)]
            ref=[r[0] for r in generate(p,0,('lref-' if tag=='low' else 'nref-')+str(i),199)]
            trials.append([min(pool),1+sum(v<=min(pool) for v in ref)])
        z[tag]=trials;z[tag+'Calls']=sum(b<=10 for a,b in trials)
    return z
if __name__=='__main__':
    st=time.perf_counter()
    p=load()
    observed=verify(p,p,0)
    z=controls(p)
    print(z,flush=True)
    labels=['T','F','U','contrast','assign','sites']+names
    ps={'primary':json.loads((out/'primary.json').read_text())['primary']['p']}
    orb=json.loads((out/'orbit.json').read_text())
    for i,n in enumerate(orb['ge']):ps['orbit'+str(i)]=n/orb['n']
    for mode,arm in enumerate(['deep','run','ends','names']):
        rows=generate(p,mode,arm,49999 if mode else 99999,128)
        tab=z[arm]={k:tail(x,s) for k,x,s in zip(labels,observed,zip(*rows))}
        for k in labels[:4]: ps[arm+k]=tab[k]['p']
        print(arm,[(k,r['x'],round(r['mean'],3),r['p']) for k,r in tab.items()],flush=True)
    z['adjusted']=holm(ps)
    z['deletion']=holm({k:z['deep'][k]['p'] for k in names})
    z['seconds']=time.perf_counter()-st
    (out/'sensitivity.json').write_text(json.dumps(z)+'\n')
    print(z['adjusted'],z['deletion'],z['seconds'])
