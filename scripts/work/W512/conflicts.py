"""Find inclusion-minimal conflicts using subset closure then verify joins."""
from itertools import product
from time import perf_counter
from collections import Counter
import json
from price import OUT


def conflicts(nodes, rows, distinct, matrices):
    r = range(17)
    m = len(rows)
    full = (1<<m)-1
    rel = []
    for row in rows:
        a,b = row['starts']
        u,v = map(nodes.index,row['bodies'])
        ok = matrices[row['id']]
        cond = {(i,j) for i,j in product(r,repeat=2) if ok[i][j] and
                (not distinct or (i+a-j-b)%17)}
        rel.append((u,v,cond))
    hist = Counter()
    tie_hist = Counter()
    for h in product(r,repeat=len(nodes)):
        mask = sum(1<<k for k,(u,v,c) in enumerate(rel) if (h[u],h[v]) in c)
        hist[mask]+=1
        if mask==full:
            tie_hist[tuple(row['id'] for row,(u,v,c) in zip(rows,rel)
                           if (h[u]+row['starts'][0]-h[v]-row['starts'][1])%17==0)]+=1
    sat = set(hist)
    for mask in range(full,0,-1):
        if mask in sat:
            sat.update(mask^(1<<k) for k in range(m) if mask>>k&1)

    def exists(mask,values):
        if not mask:
            return True
        bit = mask&-mask
        u,v,c = rel[bit.bit_length()-1]
        for x,y in sorted(c):
            if values.get(u,x)==x and values.get(v,y)==y and exists(mask^bit,{**values,u:x,v:y}):
                return True
        return False

    minimal=[]
    for mask in range(1,full+1):
        subs = [mask^(1<<k) for k in range(m) if mask>>k&1]
        if mask not in sat and all(s in sat for s in subs):
            assert not exists(mask,{}) and all(exists(s,{}) for s in subs)
            minimal.append([row['id'] for k,row in enumerate(rows) if mask>>k&1])
    maximum=max(bin(x).count('1') for x in hist)
    return dict(maximum=maximum, count_at_maximum=sum(n for x,n in hist.items() if bin(x).count('1')==maximum),
                count_at_full=hist[full],ties={','.join(t):n for t,n in tie_hist.items()},
                conflicts=sorted(minimal,key=lambda x:(len(x),x)))


def run(matrices,base):
    start=perf_counter()
    rows=json.loads((OUT/'prices.json').read_text())
    reference=json.loads((OUT/'resets.json').read_text())['counts']
    result={}
    for group,prior in reference.items():
        nodes=group.split(',')
        edges=[row for row in rows if row['bodies'][0] in nodes]
        for mode in ('any','distinct'):
            d=conflicts(nodes,edges,mode=='distinct',matrices)
            if base=='conflicts':
                assert d['count_at_full']==prior[mode]['count_at_two']
            result[group+' '+mode]=d
            print(group,mode,d['maximum'],d['count_at_maximum'],d['count_at_full'],
                  len(d['conflicts']),d['conflicts'][:4])
    result['seconds']=perf_counter()-start
    print(result['seconds'])
    (OUT/(base+'.json')).write_text(json.dumps(result)+'\n')


if __name__=='__main__':
    data=json.loads((OUT/'resets.json').read_text())['pairs']
    run({pid:[[c<=2 for c in row] for row in rec['origin_costs']] for pid,rec in data.items()},'conflicts')
