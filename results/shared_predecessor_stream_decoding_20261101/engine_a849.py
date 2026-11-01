"""A: chronological successor lists, dictionary inverse, explicit merged replay."""
from collections import Counter
from domain849 import parameters, relation

def tables(s,meter):
    n=s['N']; names=s['names']; meter.setup(n)
    bins=[[[names[c] for c in range(a,n,aa)] for a in range(aa)] for aa in s['A']]
    successors=[{c:b[(k+1)%len(b)] for b in bs for k,c in enumerate(b)} for bs in bins]
    inverse=[{c:a for a,b in enumerate(bs) for c in b} for bs in bins]
    return bins,successors,inverse

def choose(i,a,p,t):
    bins,succ,inv=t
    if a is None or not 0<=a<len(bins[i]): return None
    return succ[i][p] if p in inv[i] and inv[i][p]==a else bins[i][a][0]

def construct(s,meter,mutation='lawful'):
    meter.add(constructed_bodies=1, physical_visits=1)
    meter.event('recipe',len(s['word']))
    if not parameters(s):
        return dict(spec=s,status='IMPOSSIBLE',out=[],states=[],decoded=[[],[]],merged=[],replay=[])
    t=tables(s,meter); p=s['p']; local=[p,p]
    if mutation=='reset': p=(p+1)%s['N']
    out=[]; states=[p]
    for i,a in s['word']:
        q=local[i] if s['feedback']=='own' or mutation=='feedback' else p
        j=1-i if mutation=='voice' else i
        a_used=(a+1)%s['A'][j] if mutation=='bin' else a%s['A'][j]
        c=choose(j,a_used,q,t)
        if mutation=='minimum': c=t[0][j][a_used][0]
        if mutation=='shift' and i==1: c=(c+1)%s['N']
        out.append(c); p=c; local[i]=c; states.append(p)
        meter.event('constructor'); meter.add(transitions=1)
    decoded=[[],[]]
    # The inverse is actually fed only each voice's own subsequence.
    for i in (0,1):
        subseq=[c for (v,_),c in zip(s['word'],out) if v==i]
        for c in subseq:
            a=t[2][i].get(c)
            if mutation=='inverse' and a is not None: a=(a+1)%s['A'][i]
            decoded[i].append(a); meter.event('inverse')
    pos=[0,0]; merged=[]; replay=[]; p=s['p']; local=[p,p]
    for i,_ in s['word']:
        a=decoded[i][pos[i]]; pos[i]+=1; merged.append([i,a])
        q=local[i] if s['feedback']=='own' else p
        c=choose(i,a,q,t); replay.append(c); p=c; local[i]=c
        meter.event('replay'); meter.add(transitions=1)
    return dict(spec=s,status='OK',out=out,states=states,decoded=decoded,merged=merged,replay=replay)

def observe_body(b,meter):
    s=b['spec']; meter.add(physical_visits=1); e=Counter()
    if not parameters(s):
        e['impossible_record']+=int(b!=dict(spec=s,status='IMPOSSIBLE',out=[],states=[],decoded=[[],[]],merged=[],replay=[]))
        return dict(errors={k:v for k,v in e.items() if v},doubles=0)
    t=tables(s,meter); p=s['p']; local=[p,p]; pos=[0,0]; doubles=0
    e['status']+=int(b['status']!='OK')
    e['state']+=int(b['states']!=[p]+b['out'])
    e['length']+=int(len(b['out'])!=len(s['word']))
    for k,(i,a) in enumerate(s['word']):
        c=b['out'][k] if k<len(b['out']) else None
        q=local[i] if s['feedback']=='own' else p
        e['rule']+=int(c!=choose(i,a,q,t))
        doubles+=int(c==p)
        e['double']+=int(c==p and s['feedback']=='global')
        e['source']+=int(pos[i]>=len(b['decoded'][i]) or b['decoded'][i][pos[i]]!=a)
        e['merged']+=int(k>=len(b['merged']) or b['merged'][k]!=[i,a])
        e['replay']+=int(k>=len(b['replay']) or b['replay'][k]!=c)
        p=c;local[i]=c;pos[i]+=1
        meter.event('observer');meter.add(transitions=1,pair_checks=1,label_charges=4)
    return dict(errors={k:v for k,v in e.items() if v},doubles=doubles)

def observe(r,meter):
    errors=[observe_body(b,meter) for b in r['bodies']]
    rel=relation(r,r['bodies'],meter)
    return dict(ok=not any(x['errors'] for x in errors) and rel, bodies=errors, relation_ok=rel)
