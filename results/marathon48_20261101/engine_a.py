"""A: chronological coordinates, dictionary lookup and incremental prefix inverse."""
from common import config_id

def naming(c): return [q if c['name']==0 else (q*q*q+7)%c['N'] for q in range(c['N'])]
def steps(c): return [1+(11*a+3)%(c['N']-1) for a in range(c['A'])]
_tables={}
def table(c,m):
    key=(c['N'],c['A'],c['name'])
    if key not in _tables:
        rho=naming(c); d=steps(c)
        _tables[key]=(rho,{v:k for k,v in enumerate(rho)},d,{v:k for k,v in enumerate(d)})
        m.add(labels=4*c['N']+4*c['A'])
    return _tables[key]
def encode(screen,c,source,m,mutant='none'):
    m.add(occ=1,labels=2); rho,_,d,_=table(c,m); p=s=0; wire=[]; states=[[0,0]]
    for a in source:
        m.add(labels=6,transitions=1)
        if not 0<=a<c['A']: wire.append(-1); states.append([-1,-1]); continue
        if screen==1:
            a1=a
            trigger=(p==d[0])
            if c['law']=='ADD' and mutant=='M1' and a in (1,2): a1=3-a
            if c['law']=='SWAP':
                if mutant=='M2': trigger=(p==0)
                if trigger and a in (1,2): a1=3-a
            inc=d[a1]
        else:
            b=(a-s)%c['A'] if c['law']=='DIFF' else a
            if mutant=='M1' and c['law']=='DIFF': b=(a+s)%c['A']
            if mutant=='M2' and c['law']=='DIRECT': b=(a+1)%c['A']
            inc=1+b
        p=(p+inc)%c['N']; s=a if screen==2 else 0
        wire.append(rho[p]); states.append([p,s])
    return wire,states

def decode(screen,c,wire,m):
    m.add(occ=1,labels=2); _,inv,d,di=table(c,m); p=s=0; out=[]
    for y in wire:
        m.add(labels=6,transitions=1)
        q=inv.get(y,-1)
        if q<0: out.append(-1); continue
        diff=(q-p)%c['N']
        if screen==1:
            a=di.get(diff,-1)
            if c['law']=='SWAP' and p==d[0] and a in (1,2): a=3-a
        else:
            b=diff-1
            a=((b+s)%c['A'] if c['law']=='DIFF' else b) if 0<=b<c['A'] else -1
            if a>=0: s=a
        out.append(a); p=q
    return out

def learn(c,cal,m):
    reset=naming(c)[0]; anchor=next(r['wire'] for r in cal if r['kind']=='anchor')
    atlas=[reset]+list(anchor); inv={v:k for k,v in enumerate(atlas)}; e=[1]+[-1]*(c['A']-1)
    for r in cal:
        if r['kind']=='probe': e[r['source'][0]]=inv.get(r['wire'][0],-1)
    m.add(labels=3*c['N']+3*c['A'])
    return atlas,e,inv,{x:a for a,x in enumerate(e)}

def unlearn(c,wire,key,m):
    m.add(occ=1,labels=2); atlas,e,inv,invstep=key; p=0; out=[]
    for y in wire:
        m.add(labels=5,transitions=1); q=inv.get(y,-1)
        out.append(invstep.get((q-p)%c['N'],-1) if q>=0 else -1); p=q
    return out

def relearn(c,source,key,m):
    m.add(occ=1,labels=2); atlas,e,_,_=key; p=0; out=[]
    for a in source:
        m.add(labels=4,transitions=1)
        if not 0<=a<c['A']: out.append(-1); continue
        p=(p+e[a])%c['N']; out.append(atlas[p])
    return out

def observe(screen,rows,status,m):
    total=dict(rows=len(rows),events=0,empty=0,inverse_bad=0,replay_bad=0,doubles=0,local_bad=0,decisions={})
    groups={}
    for r in rows:
        m.add(occ=1,rows=1,labels=16*len(r['source']),pairs=max(0,len(r['wire'])-1))
        total['events']+=len(r['source']); total['empty']+=not r['source']
        total['inverse_bad']+=r['decoded']!=r['source']; total['replay_bad']+=r['replay']!=r['wire']
        total['doubles']+=sum(x==y for x,y in zip(r['wire'],r['wire'][1:]))
        if screen==1: total['local_bad']+=r['learned']!=r['source'] or r['learned_replay']!=r['wire']
        groups.setdefault(config_id(r['cfg']),[]).append(r)
    for key,rr in sorted(groups.items()):
        if screen==1:
            total['decisions'][key]='ADDITIVE' if all(r['learned']==r['source'] and r['learned_replay']==r['wire'] for r in rr) else 'STATEFUL_COUNTERFEIT'
        else:
            u=next((r for r in rr if r['kind']=='WU'),None); v=next((r for r in rr if r['kind']=='WV'),None)
            total['decisions'][key]='UNTESTED' if u is None or v is None else ('COLLISION' if u['wire'][-8:]==v['wire'][-8:] and u['source'][-8:]!=v['source'][-8:] else 'LOCAL')
    total['verdict']='INCOMPLETE' if status=='INCOMPLETE' else ('FAIL' if total['inverse_bad'] or total['replay_bad'] or total['doubles'] else 'PASS')
    return total
