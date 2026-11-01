"""A: chronological physical source and source-histogram engine."""
from fractions import Fraction as F
from collections import defaultdict
from functools import lru_cache
from spec import catalogue,cid,rid

def recipe(c):
    return fixed_recipe(c['n'],c['a'],c['name'],c['prior'])
@lru_cache(maxsize=64)
def fixed_recipe(n,a,name,prior):
    d=[1+(11*i+3)%(n-1) for i in range(a)]
    rho=[q if name=='id' else (q*q*q+7)%n for q in range(n)]
    if prior=='uniform': p=[F(1,a)]*a
    elif prior=='tied':
        z=a*(a+1)//2-2;p=[F(2,z),F(1,z),F(1,z)]+[F(i+1,z) for i in range(3,a)]
    else: p=[F(a-i,a*(a+1)//2) for i in range(a)]
    return d,rho,p
@lru_cache(maxsize=8)
def inverse_names(rho):return {label:q for q,label in enumerate(rho)}
def index(q,a,c,d,mode):
    b=a
    if mode=='global12' and b in (1,2): b=3-b
    if c['law']=='SWAP' and mode!='suppress' and q==d[0] and b in (1,2): b=3-b
    return b
def forward(c,w,mode):
    d,rho,p=recipe(c);q=1 if mode=='reset1' else 0;coords=[q];wire=[]
    for a in w:
        q=(q+d[index(q,a,c,d,mode)])%c['n'];coords.append(q);wire.append(rho[q])
    return coords,wire
def inverse(c,wire):
    d,rho,p=recipe(c);q=0;out=[];path=[0]
    for label in wire:
        r=inverse_names(tuple(rho))[label];delta=(r-q)%c['n']
        if delta not in d: return None,path
        b=d.index(delta)
        a=3-b if c['law']=='SWAP' and q==d[0] and b in (1,2) else b
        out.append(a);q=r;path.append(q)
    return out,path
def kernel(c,mode):
    d,rho,p=recipe(c);out=[]
    for q in range(c['n']):
        owners=[-1]*c['n'];probs=[F(0)]*c['n']
        for a in range(c['a']):
            r=(q+d[index(q,a,c,d,mode)])%c['n'];owners[r]=a;probs[r]+=p[a]
        out.append(dict(q=q,owner=owners,p=list(map(str,probs))))
    return dict(id=cid(c),rows=out)
def cylinder(wire,c,k):
    _,rho,_=recipe(c);q=0;p=F(1)
    for x in wire:
        r=inverse_names(tuple(rho))[x];p*=F(k['rows'][q]['p'][r]);q=r
    return str(p)
def make(small=False,only=None,mode='normal',cap=None):
    configs=catalogue(small,only);rows=[];kernels=[];hist=[];mass=[];decisions=[]
    if cap==0:
        return dict(schema='857.v1',status='INCOMPLETE',selection=dict(small=small,only=only),rows=[],kernels=[],hist=[],mass=[],decisions=[],summary=dict(rows=0,events=0,epsilon=0,kernel_states=0,kernel_cells=0,positive=0,zero=0,rule_fail=0,source_fail=0,replay_fail=0,weight_fail=0,doubles=0))
    for c in configs:
        d,rho,pi=recipe(c);h=defaultdict(lambda:defaultdict(F))
        for w in c['words']:
            coords,wire=forward(c,w,mode);inv,ipath=inverse(c,wire)
            replay=forward(c,inv,'normal')[1] if inv is not None else None
            sr=forward(c,w,'normal')[1];weight=F(1);iw=F(1)
            for a in w: weight*=pi[a]
            if inv is not None:
                for a in inv: iw*=pi[a]
            else: iw=F(0)
            ok=coords[0]==0 and all(coords[t+1]==(coords[t]+d[index(coords[t],a,c,d,'normal')])%c['n'] for t,a in enumerate(w))
            nd=all(x!=y for x,y in zip([rho[coords[0]]]+wire,wire))
            rows.append(dict(id=rid(c,w),source=w,coordinates=coords,wire=wire,inverse=inv,inverse_coordinates=ipath,replay=replay,source_replay=sr,mass=str(weight),observer=dict(rule_ok=ok,source_ok=inv==w,replay_ok=replay==wire,source_replay_ok=sr==wire,no_doubles=nd,legal=inv is not None,weight_ok=iw==weight)))
            h[len(w)][tuple(wire)]+=weight
        kernels.append(kernel(c,mode))
        for length,atoms in sorted(h.items()): hist.append(dict(id=cid(c),length=length,total=str(sum(atoms.values(),F())),atoms=[[list(w),str(p)] for w,p in sorted(atoms.items())]))
    km={k['id']:k for k in kernels}
    for c in configs:
        if c['law']!='ADD': continue
        other=dict(c,law='SWAP');key=cid(c).rsplit('.',1)[0];ka,kb=km[cid(c)],km[cid(other)]
        support=not sum((x!='0')!=(y!='0') for ra,rb in zip(ka['rows'],kb['rows']) for x,y in zip(ra['p'],rb['p']))
        equal=not sum(x!=y for ra,rb in zip(ka['rows'],kb['rows']) for x,y in zip(ra['p'],rb['p']))
        wa=forward(c,[0,1],mode)[1];wb=forward(other,[0,1],mode)[1]
        decisions.append(dict(id=key,support_equal=support,kernel_equal=equal,fixed_source_equal=wa==wb,reset_singletons_equal=ka['rows'][0]['owner']==kb['rows'][0]['owner'],witness_source=[0,1],witness_wires=[wa,wb],verdict='WIRE_EQUAL' if equal else 'WIRE_DIFFERENT'))
        wires=sorted({tuple(r['wire']) for r in rows if r['id'].startswith(cid(c)+'/') or r['id'].startswith(cid(other)+'/')})
        mass.append(dict(id=key,atoms=[[list(w),cylinder(w,c,ka),cylinder(w,other,kb)] for w in wires]))
    s=dict(rows=len(rows),events=sum(len(r['source']) for r in rows),epsilon=sum(not r['source'] for r in rows),kernel_states=sum(len(k['rows']) for k in kernels),kernel_cells=sum(len(r['p']) for k in kernels for r in k['rows']),positive=sum(p!='0' for k in kernels for r in k['rows'] for p in r['p']),zero=sum(p=='0' for k in kernels for r in k['rows'] for p in r['p']))
    for field,obs in [('rule_fail','rule_ok'),('source_fail','source_ok'),('replay_fail','source_replay_ok'),('weight_fail','weight_ok'),('doubles','no_doubles')]: s[field]=sum(not r['observer'][obs] for r in rows)
    return dict(schema='857.v1',status='COMPLETE',selection=dict(small=small,only=only),rows=rows,kernels=kernels,hist=hist,mass=mass,decisions=decisions,summary=s)
