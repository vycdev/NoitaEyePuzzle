"""Full phase extension. Indexed controls preserve the special first column."""
import time
import random
from collections import Counter
from basis import lattice
from main import X, COL, S, UNIQUE, targets, relations, build, execute, save, state

def row(*x):
    return ' '.join(map(str,x))

def preamble():
    return [row(*r) for m in lattice() for r in m]

def run():
    build('phases')
    t=time.monotonic()
    lines=preamble()
    for k,c in UNIQUE.items():
        lines.append(row('replay',0,k,0,82,*c))
    base=[('left',k,0,82,c) for k,c in enumerate(COL) if k]
    base+=[('right',k,0,82,tuple(x[-k] for x in X)) for k in range(1,len(COL))]
    lengths=[('length',int(name[-1]),l,h,v) for group,name,v,ranges in targets() if group=='A1' for l,h in ranges]
    rng=random.Random(67302)
    rr=random.Random(67303)
    free=sorted(set(range(83))-set(COL[0]))
    stats=Counter()
    for trial in range(1000):
        trans=list(range(83))
        order=list(range(9))
        if trial:
            for x,y in zip(free,rng.sample(free,len(free))):
                trans[x]=y
            rr.shuffle(order)
        for side,k,l,h,v in base:
            lines.append(row(side,trial,k,l,h,*(trans[x] for x in v)))
            if not trial:
                stats[side+'_draw']+=6
                if len(set(v))==9:stats[side+'_deal']+=4
        for side,k,l,h,v in lengths:
            lines.append(row(side,trial,k,l,h,*(v[i] for i in order)))
            if not trial:stats['length']+=6
    logs,elapsed=execute('phases','\n'.join(lines)+'\n')
    assert logs[0]=='plants 12000'
    replay=[]
    matches=[]
    for line in logs[1:]:
        side,rest=line.split(' ',1)
        trial,k,l,h,deal,law,rev,seed=map(int,rest.split())
        if side=='replay':
            replay.append((k,seed))
            continue
        r=dict(side=side,trial=trial,k=k,low=l,high=h,deal=deal,law='FRD'[law],reverse=rev,seed=seed)
        if trial==0:
            s=seed if deal or not rev else state(10,seed)
            r['directional_seed']=s
            r['relations']=relations(k,s)
        matches.append(r)
    assert sorted(replay)==[(0,S)]
    result=dict(plants=12000,replay=replay,orders=len(UNIQUE)*362880,tests_per_packet=stats,
                matches=matches,seconds=elapsed,wall_seconds=time.monotonic()-t)
    for name in ['length','columns']:
        trials=set(m['trial'] for m in matches if (m['side']=='length')==(name=='length'))
        result[name]=dict(observed=0 in trials,controls=len(trials-{0}),p_if_hit=(1+len(trials-{0}))/1000)
    print(result,flush=True)
    save('phases.json',result)
if __name__=='__main__':run()
