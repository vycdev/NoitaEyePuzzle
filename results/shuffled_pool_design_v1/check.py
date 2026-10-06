from __future__ import annotations
import itertools, json, random
from pathlib import Path

OUT=Path(__file__).resolve().parent
SEED=2026100617
LENGTHS=(98,102,117,101,136,123,118,119)

def pair_phase(word):
    for phase in (0,1):
        tail=word[phase:]
        paired=(len(tail)//2)*2
        if all(tail[i]!=tail[i+1] for i in range(0,paired,2)):
            return phase
    return None

def prefix_walk_range(word):
    level=0; low=0; high=0
    for x in word:
        level += 1 if x==0 else -1
        low=min(low,level); high=max(high,level)
    return high-low

def pair_condition(words,a,b):
    for row in words:
        p=[0 if x==a else 1 for x in row if x==a or x==b]
        if pair_phase(p) is None or prefix_walk_range(p)>2:
            return False
        if abs(p.count(0)-p.count(1))>2:
            return False
    return True

def shuffled_cycle_oracle(word,q,alphabet=None):
    alphabet=set(range(q)) if alphabet is None else set(alphabet)
    n=len(word)
    for prefix_len in range(min(q-1,n)+1):
        prefix=word[:prefix_len]
        if len(set(prefix))!=len(prefix): continue
        remaining=word[prefix_len:]
        full_count=len(remaining)//q
        suffix=remaining[full_count*q:]
        if len(set(suffix))!=len(suffix): continue
        ok=True
        for j in range(full_count):
            block=remaining[j*q:(j+1)*q]
            if len(block)!=q or set(block)!=alphabet:
                ok=False; break
        if ok: return True
    return False

def compatibility(words,labels):
    graph={x:set() for x in labels}
    for a,b in itertools.combinations(labels,2):
        if pair_condition(words,a,b):
            graph[a].add(b);graph[b].add(a)
    return graph

def independent_witness(graph):
    # Deterministic greedy independent set in compatibility graph.
    remaining=set(graph); selected=[]
    while remaining:
        x=min(remaining,key=lambda v:(len(graph[v]&remaining),v))
        selected.append(x);remaining.remove(x);remaining.difference_update(graph[x])
    if any(b in graph[a] for a,b in itertools.combinations(selected,2)):
        raise AssertionError('not an independent set')
    return sorted(selected)

def exhaustive_controls():
    oracle_valid=0
    checked=0
    counterexample=None
    for q in range(2,5):
        alphabet=tuple(range(q))
        for n in range(0,8):
            for word in itertools.product(alphabet,repeat=n):
                checked+=1
                valid=shuffled_cycle_oracle(word,q,alphabet)
                if valid:
                    oracle_valid+=1
                    for a,b in itertools.combinations(alphabet,2):
                        p=[x for x in word if x==a or x==b]
                        encoded=[0 if x==a else 1 for x in p]
                        if pair_phase(encoded) is None or prefix_walk_range(encoded)>2:
                            raise AssertionError(('valid shuffled-cycle word rejected',q,word,a,b))
                pairwise=all(pair_phase([0 if x==a else 1 for x in word if x==a or x==b]) is not None
                             for a,b in itertools.combinations(alphabet,2))
                if pairwise and not valid and counterexample is None:
                    counterexample={'q':q,'word':list(word),'all_pairs_pass':True,
                                    'cycle_oracle_accepts':False}
    # Exhaust every binary string for pair-phase/range equivalence, counts,
    # and reversal invariance.
    binary_count=0
    for n in range(13):
        for word in itertools.product((0,1),repeat=n):
            binary_count+=1
            phase=pair_phase(word) is not None
            ranged=prefix_walk_range(word)<=2
            if phase!=ranged:
                raise AssertionError(('pair phase / prefix range mismatch',word,phase,ranged))
            if abs(word.count(0)-word.count(1))>2 and phase:
                raise AssertionError(('count difference exceeds2',word))
            if phase!=(pair_phase(word[::-1]) is not None):
                raise AssertionError(('reversal changed pair phase',word))
    # Explicit pairwise false positive, no single common q-cycle segmentation.
    witness=(0,0,1,1,2,2)
    if not all(pair_phase([x for x in witness if x in pair]) is not None
               for pair in itertools.combinations(range(3),2)):
        raise AssertionError('aabbcc should be pairwise compatible')
    if shuffled_cycle_oracle(witness,3,set(range(3))):
        raise AssertionError('aabbcc unexpectedly decomposes into shuffled 3-cycles')
    return {'word_checks':checked,'valid_cycle_words':oracle_valid,
            'binary_strings_checked':binary_count,'binary_pair_range_mismatches':0,
            'reversal_mismatches':0,'pairwise_false_positive':counterexample,
            'explicit_global_segmentation_counterexample':list(witness)}

def physical_control():
    rng=random.Random(SEED)
    labels=list(range(83));rng.shuffle(labels)
    sizes=[4,4]+[3]*25
    pools=[];at=0
    for q in sizes:pools.append(labels[at:at+q]);at+=q
    rows=[];class_rows=[]
    for bi,n in enumerate(LENGTHS):
        bags=[]
        for pool in pools:
            bag=pool[:];rng.shuffle(bag)
            bags.append({'bag':bag,'cursor':rng.randrange(len(pool))})
        classes=[(j+5*bi)%len(pools) for j in range(n)]
        body=[]
        for cls in classes:
            state=bags[cls]
            if state['cursor']>=len(state['bag']):
                state['bag']=pools[cls][:]
                rng.shuffle(state['bag'])
                state['cursor']=0
            body.append(state['bag'][state['cursor']])
            state['cursor']+=1
        rows.append(body);class_rows.append(classes)
    if {x for row in rows for x in row}!=set(range(83)):
        raise AssertionError('physical plant missed a label')
    for pool in pools:
        for a,b in itertools.combinations(pool,2):
            for row in rows:
                p=[0 if x==a else 1 for x in row if x==a or x==b]
                if pair_phase(p) is None or prefix_walk_range(p)>2:
                    raise AssertionError(('planted within-pool pair failed',a,b))
                if abs(p.count(0)-p.count(1))>2:
                    raise AssertionError(('pair count bound failed',a,b))
    graph=compatibility(rows,list(range(83)))
    independent=independent_witness(graph)
    if len(independent)>27:
        raise AssertionError('lower bound exceeds planted pool count')
    return {'seed':SEED,'body_lengths':list(LENGTHS),'events':sum(LENGTHS),
            'labels':83,'pool_count':27,'pool_sizes':sizes,
            'within_pool_pairs_checked':sum(q*(q-1)//2 for q in sizes),
            'all_true_pairs_pass':True,'compatible_edges':sum(map(len,graph.values()))//2,
            'independent_lower_bound':len(independent),'independent_set':independent,
            'all_labels_observed':True}

def main():
    exhaustive=exhaustive_controls()
    physical=physical_control()
    result={'status':'PASS_SYNTHETIC','seed':SEED,'theorem_control':exhaustive,
            'physical_control':physical,
            'scope':'Synthetic only. Pair-block/range rule is necessary for pools shuffled without replacement after exhaustion. It is not sufficient for a common cycle partition or any plaintext assignment.'}
    (OUT/'result.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'status':result['status'],'exhaustive_words':exhaustive['word_checks'],
                      'binary_strings':exhaustive['binary_strings_checked'],
                      'false_positive':exhaustive['explicit_global_segmentation_counterexample'],
                      'physical_bound':physical['independent_lower_bound'],'events':physical['events']}))
if __name__=='__main__':main()

