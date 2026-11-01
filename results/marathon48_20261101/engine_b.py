"""B: prefix sums, inverse permutation tables, state-conditioned action tables."""
from itertools import accumulate
from common import config_id

def rho(c): return tuple(range(c['N'])) if not c['name'] else tuple((pow(x,3,c['N'])+7)%c['N'] for x in range(c['N']))
def menu(c): return tuple((11*j+3)%(c['N']-1)+1 for j in range(c['A']))
_tables={}
def table(c,m):
    key=(c['N'],c['A'],c['name'])
    if key not in _tables:
        names=rho(c); ds=menu(c)
        _tables[key]=(names,dict(zip(names,range(c['N']))),ds,dict(zip(ds,range(c['A']))))
        m.add(labels=4*c['N']+4*c['A'])
    return _tables[key]
def encode(screen,c,source,m,mutant='none'):
    m.add(occ=1,labels=2); names,_,ds,_=table(c,m); n=c['N']; aa=c['A']
    if screen==2 and all(0<=x<aa for x in source):
        prior=[0]+list(source[:-1]); increments=[]
        for a,s in zip(source,prior):
            b=(a-s)%aa if c['law']=='DIFF' else a
            if mutant=='M1' and c['law']=='DIFF': b=(a+s)%aa
            if mutant=='M2' and c['law']=='DIRECT': b=(a+1)%aa
            increments.append(b+1); m.add(labels=6,transitions=1)
        positions=[z%n for z in accumulate(increments)]
        return [names[z] for z in positions],[[0,0]]+[[p,a] for p,a in zip(positions,source)]
    coords=[0]; outputs=[]
    for a in source:
        m.add(labels=6,transitions=1)
        if not 0<=a<aa: outputs.append(-1); coords.append(-1); continue
        j=a; p=coords[-1]
        if screen==1:
            change=c['law']=='SWAP' and p==(0 if mutant=='M2' else ds[0])
            change=change or (c['law']=='ADD' and mutant=='M1')
            if change and j in (1,2): j=3-j
            inc=ds[j]
        else: inc=1+a
        q=(p+inc)%n; coords.append(q); outputs.append(names[q])
    return outputs,[[p,0] for p in coords]

def decode(screen,c,wire,m):
    m.add(occ=1,labels=2); _,rev,ds,lookup=table(c,m); sources=[]; pos=last=0
    for value in wire:
        m.add(labels=6,transitions=1); dest=rev.get(value,-1)
        if dest<0: sources.append(-1); continue
        distance=(dest-pos)%c['N']
        if screen==1:
            a=lookup.get(distance,-1)
            if c['law']=='SWAP' and pos==ds[0] and a in (1,2): a=3-a
        else:
            digit=distance-1
            a=((last+digit)%c['A'] if c['law']=='DIFF' else digit) if digit in range(c['A']) else -1
            if a>=0: last=a
        sources.append(a); pos=dest
    return sources

def learn(c,cal,m):
    z=(7%c['N']) if c['name'] else 0
    orbit=[z]+[v for r in cal if r['kind']=='anchor' for v in r['wire']]
    index={value:j for j,value in enumerate(orbit)}
    singleton={r['source'][0]:r['wire'][0] for r in cal if r['kind']=='probe'}
    normalized=[1]+[index.get(singleton[j],-1) for j in range(1,c['A'])]
    m.add(labels=3*c['N']+3*c['A']); return orbit,normalized,index,{v:a for a,v in enumerate(normalized)}

def unlearn(c,wire,key,m):
    m.add(occ=1,labels=2); orbit,increments,loc,back=key; coord=[0]+[loc.get(v,-1) for v in wire]
    result=[]
    for p,q in zip(coord,coord[1:]):
        m.add(labels=5,transitions=1); result.append(back.get((q-p)%c['N'],-1) if q>=0 else -1)
    return result

def relearn(c,source,key,m):
    m.add(occ=1,labels=2); orbit,increments,_,_=key; value=0; wire=[]
    for a in source:
        m.add(labels=4,transitions=1)
        if a not in range(c['A']): wire.append(-1); continue
        value=(value+increments[a])%c['N']; wire.append(orbit[value])
    return wire

def observe(screen,rows,status,m):
    groups={}; counts=[0]*6
    for r in rows:
        n=len(r['source']); m.add(occ=1,rows=1,labels=16*n,pairs=max(n-1,0))
        counts[0]+=n; counts[1]+=(n==0); counts[2]+=(r['source']!=r['decoded']); counts[3]+=(r['wire']!=r['replay'])
        counts[4]+=sum(r['wire'][i]==r['wire'][i-1] for i in range(1,n))
        counts[5]+=screen==1 and (r['source']!=r['learned'] or r['wire']!=r['learned_replay'])
        groups.setdefault(config_id(r['cfg']),[]).append(r)
    decisions={}
    for gid in sorted(groups):
        rr=groups[gid]
        if screen==1: decisions[gid]=('STATEFUL_COUNTERFEIT' if any(x['learned']!=x['source'] or x['learned_replay']!=x['wire'] for x in rr) else 'ADDITIVE')
        else:
            ww={x['kind']:x for x in rr if x['kind'] in ('WU','WV')}
            if len(ww)!=2: decisions[gid]='UNTESTED'
            else: decisions[gid]='COLLISION' if ww['WU']['wire'][-8:]==ww['WV']['wire'][-8:] and ww['WU']['source'][-8:]!=ww['WV']['source'][-8:] else 'LOCAL'
    result=dict(zip(('events','empty','inverse_bad','replay_bad','doubles','local_bad'),counts)); result.update(rows=len(rows),decisions=decisions)
    result['verdict']='INCOMPLETE' if status=='INCOMPLETE' else ('PASS' if not any(counts[2:5]) else 'FAIL')
    return result
