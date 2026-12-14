"""Follow-up 7: invert and physically replay every simulated and prior-menu hit."""
import time
from collections import defaultdict, Counter
import numpy as np
from common import (A,P,S,OFF,CRCS,ORDERS,FOLDS,prior_hashes,predecessors,
                    replay,shuffle,independently_shuffle,both,save,nulls,sha)
from expanded import HASHES,projection,table
from imports import load,versions
from tables import physical,schedule,seeds
from retry_inverse import matrix,simulate,RULES


def run():
    start = time.perf_counter()
    union = load('union')
    draws = nulls()
    sources = defaultdict(list)
    for i in union['final_null_indices']:
        sources[draws[i]].append(i)
    for s,paths in prior_hashes().items():
        for d in range(10):
            sources[s*pow(A,d,P)%P].append([s,d,paths])
    sources[S] = []
    output = defaultdict(list)
    registry = load('origins')
    groups = registry['groups']
    primary, adapters = defaultdict(list), defaultdict(list)
    for i, g in enumerate(groups):
        for j,s in enumerate(g[3]):
            primary[s].append([i,j])
        for k,h in enumerate(g[2]):
            for e,u in enumerate(both(h)):
                for name,s in versions(u):
                    adapters[s].append([i,CRCS[k],ORDERS[e],name])
    data,_ = projection()
    keys = list(data)
    _, extended = table(data)
    assert sha(extended.tobytes())==load('expanded')['digest_bytes_hash_BE_or_LE_fold']
    flat = extended.ravel()
    ix = np.argsort(flat)
    sorted_seeds = flat[ix]
    schedules = schedule()
    all_offsets = sorted(set(OFF) | schedules.keys())
    checks = Counter()
    for d in all_offsets:
        factor = pow(A,-d,P)
        for t in sources:
            s = t*factor%P
            if d in OFF:
                if s in primary:
                    output[t].append(['primary',s,d,primary[s]])
                if s in adapters:
                    output[t].append(['imports',s,d,adapters[s]])
                low = int(sorted_seeds.searchsorted(np.uint32(s)))
                high = int(sorted_seeds.searchsorted(np.uint32(s),'right'))
                if high>low:
                    paths = []
                    for at in ix[low:high]:
                        i,k,e,f = np.unravel_index(at,extended.shape)
                        refs = data[keys[i]]
                        paths.append([HASHES[k],ORDERS[e],FOLDS[f],refs])
                    output[t].append(['expanded',s,d,paths])
                if high>low or s in adapters or s in primary:
                    assert predecessors(t,[d])[d]==s
                    replay(s,d,t)
                    checks['base']+=1
            if d in schedules and s in primary:
                for program in schedules[d]:
                    assert physical(s,program)[0]==t
                    output[t].append(['tables',s,d,primary[s],program])
                    checks['table']+=1
    log = matrix()
    starts = seeds()
    for i,j in np.argwhere(np.isin(log[:,:,0], list(sources),kind='sort')).tolist():
        t,d = map(int,log[i,j])
        s = int(starts[i])
        assert s==t*pow(A,-d,P)%P and simulate(s,*RULES[j])==(t,d)
        assert shuffle(t)==independently_shuffle(t)
        output[t].append(['retry',s,d,primary[s],RULES[j]])
        checks['retry']+=1
    assert S not in output
    rows = []
    null_hits = defaultdict(set)
    overlaps = defaultdict(set)
    for t,paths in sorted(output.items()):
        drawn = [v for v in sources[t] if isinstance(v,int)]
        old = [v for v in sources[t] if isinstance(v,list)]
        for kind,s,d,*_ in paths:
            null_hits[kind].update(drawn)
            if old:
                overlaps[kind].add(t)
        rows.append([t,drawn,old,paths])
    for name in union['stages']:
        summary = load(name)
        expected = ([h[0] for h in summary['hits_index0']] if name=='primary'
                    else summary['coverage']['null_indices'])
        assert sorted(null_hits[name])==expected
        assert len(overlaps[name])==union['stages'][name]['W671_overlap']
    assert sorted(set().union(*null_hits.values()))==union['final_null_indices']
    assert len(set().union(*overlaps.values()))==union['stages']['retry']['cumulative_overlap']
    info = dict(checks=checks, matched_targets=len(rows), routes=sum(len(row[-1]) for row in rows),
                elapsed_s=time.perf_counter()-start)
    save('control_paths.json',dict(summary=info,
        layout=['target','null indices (0-based)','prior [seed,offset,W671 sources]',
                'routes [menu,seed,draws,references,optional setup]'],
        references={'primary/tables/retry':'[group0,column0] in origins.json',
                    'imports':'[group0,CRC,byte order,conversion]',
                    'expanded':'[hash,byte order,fold, [[line1,field0,case,encoding],...]]'},
        rows=rows),compact=True)
    print(info)


if __name__ == '__main__':
    run()
