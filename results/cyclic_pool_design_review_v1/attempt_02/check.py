from __future__ import annotations
import json, random
from pathlib import Path

OUT=Path(__file__).resolve().parent
SEED=2026100615
BODY_LENGTHS=(19,23,29,31,37,41,43,47,53)

def pair_ok(streams,a,b):
    for seq in streams:
        projected=[x for x in seq if x==a or x==b]
        if abs(projected.count(a)-projected.count(b))>1:
            return False
        if any(projected[i]==projected[i+1] for i in range(len(projected)-1)):
            return False
    return True

def compatibility(streams,labels):
    graph={x:set() for x in labels}
    for i,a in enumerate(labels):
        for b in labels[i+1:]:
            if pair_ok(streams,a,b):
                graph[a].add(b); graph[b].add(a)
    return graph

def greedy_incompatibility_clique(graph):
    # An independent set in compatibility: each selected pair must be
    # incapable of sharing a pool. Deterministic minimum-degree greedy.
    remaining=set(graph); chosen=[]
    while remaining:
        v=min(remaining,key=lambda x:(len(graph[x]&remaining),x))
        chosen.append(v)
        remaining.remove(v)
        remaining.difference_update(graph[v])
    if any(b in graph[a] for i,a in enumerate(chosen) for b in chosen[i+1:]):
        raise AssertionError('not independent in compatibility graph')
    return chosen

def emit_positive(rng):
    sizes=[4,4]+[3]*25
    labels=list(range(sum(sizes)))
    rng.shuffle(labels)
    pools=[]; off=0
    for size in sizes:
        pools.append(labels[off:off+size]); off+=size
    streams=[]
    for length in BODY_LENGTHS:
        # Broaden the control: each body may choose an independently shuffled
        # cycle order for every pool, then an arbitrary starting phase.
        orders=[]
        phases=[]
        for pool in pools:
            order=pool[:]; rng.shuffle(order)
            orders.append(order); phases.append(rng.randrange(len(order)))
        counters=[0]*len(pools)
        body=[]
        for _ in range(length):
            p=rng.randrange(len(pools))
            order=orders[p]; phase=phases[p]
            body.append(order[(phase+counters[p])%len(order)])
            counters[p]+=1
        streams.append(body)
    return pools,streams

def main():
    rng=random.Random(SEED)
    pools,streams=emit_positive(rng)
    labels=list(range(83))
    graph=compatibility(streams,labels)
    pool_checks=0
    for pool in pools:
        for i,a in enumerate(pool):
            for b in pool[i+1:]:
                if b not in graph[a]:
                    raise AssertionError(('true-pool pair rejected',a,b))
                pool_checks+=1
    independent=greedy_incompatibility_clique(graph)
    if len(independent)>len(pools):
        raise AssertionError('certified lower bound exceeds planted pool count')

    # Every pair is compatible in both bodies, but these two streams require
    # opposite 3-label cycle orientations; pair cliques do not certify one
    # globally fixed cyclic order.
    ex_streams=[[0,1,2,0,1,2],[0,2,1,0,2,1]]
    ex_graph=compatibility(ex_streams,[0,1,2])
    if any(len(ex_graph[x])!=2 for x in ex_graph):
        raise AssertionError('orientation counterexample should be K3')

    negatives=[
        {'streams':[[0,0,1]],'pair':[0,1]},
        {'streams':[[0,1,1,0]],'pair':[0,1]},
        {'streams':[[0,0,0,1],[0,1]],'pair':[0,1]},
    ]
    negative_checks=[]
    for item in negatives:
        ok=pair_ok(item['streams'],*item['pair'])
        if ok: raise AssertionError('malformed pair unexpectedly compatible')
        negative_checks.append({'streams':item['streams'],'pair':item['pair'],'accepted':ok})
    result={'status':'PASS_SYNTHETIC','seed':SEED,'model':'83 labels in 27 disjoint pools (two size4, twenty-five size3); each body has arbitrary initial phase and independently randomized pool cycle order; no plaintext-equality or motif assumptions.',
      'body_lengths':list(BODY_LENGTHS),'body_count':len(streams),'label_count':len(labels),'pool_count':len(pools),
      'within_true_pool_pair_checks':pool_checks,'all_true_pool_pairs_compatible':True,
      'independent_set_certificate':independent,'independent_set_size':len(independent),
      'planted_pool_count':len(pools),'lower_bound_valid':len(independent)<=len(pools),
      'negative_pair_controls':negative_checks,
      'fixed_order_not_sufficient_example':{'streams':ex_streams,'compatibility_graph':{str(x):sorted(ex_graph[x]) for x in ex_graph},
         'all_three_pairwise_compatible':True,'one_common_cycle_orientation_exists':False},
      'scope':'Pairwise alternation is necessary for a pool under any per-body cyclic ordering/phase, but a compatibility clique is not sufficient to establish one common order across bodies. Greedy independent-set size is a certified lower bound, not an exact clique-cover optimum.'}
    (OUT/'result.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'status':result['status'],'pool_checks':pool_checks,'independent_lower_bound':len(independent),'counterexample_clique':True}))

if __name__=='__main__': main()

