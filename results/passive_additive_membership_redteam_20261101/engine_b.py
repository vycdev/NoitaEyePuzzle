"""B: independently weighted reverse-edge wire tree. No A import."""
from fractions import Fraction
from functools import lru_cache
from spec import catalogue,cid,rid

def declarations(c):
    return fixed_declarations(c['n'],c['a'],c['name'],c['prior'])
@lru_cache(maxsize=64)
def fixed_declarations(n,a,name,prior):
    steps=tuple((11*j+3)%(n-1)+1 for j in range(a))
    labels=tuple(range(n)) if name=='id' else tuple((pow(j,3)+7)%n for j in range(n))
    weights=([1]*a if prior=='uniform' else ([2,1,1]+list(range(4,a+1)) if prior=='tied' else list(range(a,0,-1))))
    return steps,labels,[Fraction(v,sum(weights)) for v in weights]
@lru_cache(maxsize=8)
def coordinate_of(labels):return dict(zip(labels,range(len(labels))))
@lru_cache(maxsize=8)
def step_owners(steps):return {v:j for j,v in enumerate(steps)}
def edge_owner(c,q,r,steps,mode):
    delta=(r-q)%c['n']
    lookup=step_owners(steps)
    if delta not in lookup:return -1
    j=lookup[delta]
    if mode!='suppress' and c['law']=='SWAP' and q==steps[0] and j in [1,2]:j=3-j
    if mode=='global12' and j in [1,2]:j=3-j
    return j
def tree(c,mode):
    steps,labels,p=declarations(c);layers=[]
    for q in range(c['n']):
        ownership=[edge_owner(c,q,r,steps,mode) for r in range(c['n'])]
        layers.append(dict(q=q,owner=ownership,p=[str(p[j]) if j>=0 else '0' for j in ownership]))
    return dict(id=cid(c),rows=layers)
def path(c,word,k,reset=0):
    _,labels,_=declarations(c);states=[reset];wire=[]
    for a in word:
        q=k['rows'][states[-1]]['owner'].index(a);states.append(q);wire.append(labels[q])
    return states,wire
def physical(c,word,mode):
    steps,labels,_=declarations(c);q=1 if mode=='reset1' else 0;states=[q];wire=[]
    for a in word:
        q=next(r for r in range(c['n']) if edge_owner(c,q,r,steps,mode)==a)
        states.append(q);wire.append(labels[q])
    return states,wire
def original_decode(c,wire):
    steps,labels,p=declarations(c);coords=[0];source=[]
    for x in wire:
        r=coordinate_of(labels)[x]
        a=edge_owner(c,coords[-1],r,steps,'normal')
        if a<0:return None,coords
        coords.append(r);source.append(a)
    return source,coords
def original_encode(c,word):
    steps,labels,_=declarations(c);q=0;out=[]
    for letter in word:
        j=letter
        if q==steps[0] and c['law']=='SWAP' and j in [1,2]:j=3-j
        q=(q+steps[j])%c['n'];out.append(labels[q])
    return out
def mass_of(c,wire,k):
    _,labels,_=declarations(c);last=0;weight=Fraction(1)
    for lab in wire:
        nxt=coordinate_of(labels)[lab];weight=weight*Fraction(k['rows'][last]['p'][nxt]);last=nxt
    return str(weight)
def make(small=False,only=None,mode='normal',cap=None):
    cs=catalogue(small,only)
    if cap==0:
        return dict(schema='857.v1',status='INCOMPLETE',selection=dict(small=small,only=only),rows=[],kernels=[],hist=[],mass=[],decisions=[],summary={x:0 for x in ['rows','events','epsilon','kernel_states','kernel_cells','positive','zero','rule_fail','source_fail','replay_fail','weight_fail','doubles']})
    result=[];ks=[];hs=[]
    for c in cs:
        steps,labels,prob=declarations(c);buckets={}
        for word in c['words']:
            states,wire=physical(c,word,mode)
            recovered,istates=original_decode(c,wire)
            replay=None if recovered is None else original_encode(c,recovered)
            source_replay=original_encode(c,word);weight=Fraction(1);iw=Fraction(1)
            for a in word:weight*=prob[a]
            if recovered is None:iw=Fraction(0)
            else:
                for a in recovered:iw*=prob[a]
            rules=states[0]==0
            for t,a in enumerate(word):rules=rules and edge_owner(c,states[t],states[t+1],steps,'normal')==a
            nd=all(wire[t]!=(labels[states[0]] if t==0 else wire[t-1]) for t in range(len(wire)))
            result.append(dict(id=rid(c,word),source=word,coordinates=states,wire=wire,inverse=recovered,inverse_coordinates=istates,replay=replay,source_replay=source_replay,mass=str(weight),observer=dict(rule_ok=rules,source_ok=recovered==word,replay_ok=replay==wire,source_replay_ok=source_replay==wire,no_doubles=nd,legal=recovered is not None,weight_ok=iw==weight)))
            atoms=buckets.setdefault(len(word),{});tw=tuple(wire);atoms[tw]=atoms.get(tw,Fraction(0))+weight
        ks.append(tree(c,mode))
        for length in sorted(buckets):
            atoms=buckets[length];hs.append(dict(id=cid(c),length=length,total=str(sum(atoms.values(),Fraction(0))),atoms=[[list(w),str(atoms[w])] for w in sorted(atoms)]))
    byid={k['id']:k for k in ks};ds=[];ms=[]
    for c in cs:
        if c['law']=='SWAP':continue
        s={**c,'law':'SWAP'};ka=byid[cid(c)];kb=byid[cid(s)];base=cid(c)[:-4]
        eq=True;support=True
        for q in range(c['n']):
            for r in range(c['n']):
                x,y=ka['rows'][q]['p'][r],kb['rows'][q]['p'][r]
                eq=(x==y) and eq;support=((x!='0')==(y!='0')) and support
        wa=path(c,[0,1],ka)[1];wb=path(s,[0,1],kb)[1]
        ds.append(dict(id=base,support_equal=support,kernel_equal=eq,fixed_source_equal=wa==wb,reset_singletons_equal=ka['rows'][0]['owner']==kb['rows'][0]['owner'],witness_source=[0,1],witness_wires=[wa,wb],verdict='WIRE_EQUAL' if eq else 'WIRE_DIFFERENT'))
        selected=set()
        for row in result:
            if row['id'].split('/')[0] in [cid(c),cid(s)]:selected.add(tuple(row['wire']))
        ms.append(dict(id=base,atoms=[[list(w),mass_of(c,w,ka),mass_of(s,w,kb)] for w in sorted(selected)]))
    summary=dict(rows=len(result),events=sum(len(x['source']) for x in result),epsilon=sum(len(x['source'])==0 for x in result),kernel_states=sum(len(k['rows']) for k in ks),kernel_cells=sum(len(r['owner']) for k in ks for r in k['rows']),positive=sum(v!='0' for k in ks for r in k['rows'] for v in r['p']),zero=sum(v=='0' for k in ks for r in k['rows'] for v in r['p']))
    summary.update({out:sum(not x['observer'][fld] for x in result) for out,fld in [('rule_fail','rule_ok'),('source_fail','source_ok'),('replay_fail','source_replay_ok'),('weight_fail','weight_ok'),('doubles','no_doubles')]})
    return dict(schema='857.v1',status='COMPLETE',selection=dict(small=small,only=only),rows=result,kernels=ks,hist=hs,mass=ms,decisions=ds,summary=summary)
