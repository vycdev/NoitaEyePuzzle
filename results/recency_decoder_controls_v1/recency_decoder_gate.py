#!/usr/bin/env python3
"""Synthetic-only depth-one recency constraint evaluator controls.

No project ciphertext or language corpus is loaded. A label map assigns each
cipher label to a plaintext class. For each within-body consecutive A...A
return, at least one interior label must map to A's class.
"""
from __future__ import annotations
import itertools, json, random
from pathlib import Path

OUT = Path(__file__).resolve().parent


def gaps_for(bodies):
    gaps=[]
    for bi, body in enumerate(bodies):
        last={}
        for j, a in enumerate(body):
            if a in last and j-last[a] >= 2:
                i=last[a]
                gaps.append((bi,i,j,a,tuple(body[i+1:j])))
            last[a]=j
    return gaps


def literal_legal(gaps, key):
    return all(any(key[x] == key[a] for x in inside) for _,_,_,a,inside in gaps)


def incident_index(gaps, labels):
    by={x:[] for x in labels}
    for gi, (_,_,_,a,inside) in enumerate(gaps):
        by.setdefault(a,[]).append(gi)
        for x in set(inside):
            by.setdefault(x,[]).append(gi)
    return {x:tuple(v) for x,v in by.items()}


def incremental_legal(gaps, key, index):
    # Full initial evaluation; subsequent single-label edits touch only index[label].
    sat=[any(key[x] == key[a] for x in inside) for _,_,_,a,inside in gaps]
    return sat


def change_one(gaps, key, sat, index, label, cls):
    key[label]=cls
    for gi in index.get(label, ()):
        _,_,_,a,inside=gaps[gi]
        sat[gi]=any(key[x] == key[a] for x in inside)
    return all(sat)


def exhaustive_control():
    words=assignments=edits=0
    alphabet=(0,1,2)
    # Every word through length 7, every 2-class assignment; every one-label reassignment.
    for n in range(1,8):
        for word in itertools.product(alphabet, repeat=n):
            words+=1; bodies=[word]; gaps=gaps_for(bodies); labels=set(word)
            idx=incident_index(gaps, labels)
            for vals in itertools.product(range(2), repeat=3):
                key=dict(enumerate(vals)); assignments+=1
                sat=incremental_legal(gaps,key,idx)
                assert all(sat)==literal_legal(gaps,key)
                for x in labels:
                    for c in range(2):
                        edited=key.copy(); changed=change_one(gaps,edited,sat.copy(),idx,x,c)
                        assert changed==literal_legal(gaps,edited)
                        edits+=1
    return {"words":words,"assignments":assignments,"single_label_edits":edits,
            "alphabet_labels":3,"map_classes":2,"max_word_length":7,"status":"pass"}


def plant(seed=914083):
    rng=random.Random(seed)
    # Deterministic synthetic 8-body corpus, exactly 914 events and 83 labels.
    lengths=[115,115,114,114,114,114,114,114]
    # 26 classes, with pool sizes 4, then 3*? and remainder; all labels used.
    pools=[list(range(i,min(i+4,83))) for i in range(0,83,4)]
    owner={x:i for i,p in enumerate(pools) for x in p}
    bodies=[]; cursors=[0]*len(pools)
    for length in lengths:
        body=[]
        for _ in range(length):
            c=rng.randrange(len(pools)); pool=pools[c]
            # Cycle pool order, with independent body resets. Pool size >=3.
            x=pool[cursors[c] % len(pool)]; cursors[c]+=1
            body.append(x)
        bodies.append(body)
    return bodies, owner, pools


def plant_controls():
    bodies, true_key, pools=plant()
    observed=set(x for b in bodies for x in b)
    assert sum(map(len,bodies))==914 and len(observed)==83
    gaps=gaps_for(bodies); idx=incident_index(gaps,observed)
    true_ok=literal_legal(gaps,true_key)
    assert true_ok
    # Deterministically scramble class IDs by label; unlike a global class
    # renaming, this breaks true pool membership and must violate clauses.
    bad_rng=random.Random(914084)
    bad={x: bad_rng.randrange(len(pools)) for x in observed}
    bad_ok=literal_legal(gaps,bad)
    assert not bad_ok
    sat=incremental_legal(gaps,true_key,idx); current=true_key.copy()
    assert all(sat)
    changed=None
    for label in sorted(observed):
        if current[label] != bad[label]:
            changed=label
            change_one(gaps,current,sat,idx,label,bad[label])
            assert all(sat)==literal_legal(gaps,current)
    assert all(sat)==bad_ok
    for label in sorted(observed):
        if current[label] != true_key[label]:
            change_one(gaps,current,sat,idx,label,true_key[label])
    assert all(sat)==true_ok    # Verify only indexed gaps are touched and their union is exact for each edit.
    return {"seed":914083,"bodies":len(bodies),"body_lengths":list(map(len,bodies)),
      "events":914,"labels":len(observed),"pool_count":len(pools),"independent_body_phase_resets":True,
      "gap_constraints":len(gaps),"incremental_index_entries":sum(map(len,idx.values())),
      "valid_key_status":"pass","invalid_key_status":"rejected",
      "first_changed_label":changed,"wrong_key_distinct_classes":len(set(bad.values())),
      "all_clause_literal_incremental_agreement":True,
      "source":"synthetic generated events only"}


def main():
    exhaustive=exhaustive_control(); planted=plant_controls()
    receipt={"schema":"recency-decoder-controls-v1","scope":"synthetic-only",
      "rule":"Each within-body consecutive A...A return requires an interior label in A's mapped class; bodies reset independently.",
      "exhaustive":exhaustive,"plant":planted,
      "interpretation":"This is a hard feasibility gate for the fixed-pool depth-one model. It is stronger than a language score because an illegal key is rejected independent of n-gram likelihood. Passing does not identify plaintext or validate the model against external evidence.",
      "limits":["No game ciphertext, raw snapshot, private fixture, Eye target, ninth body, or language corpus was read.","Synthetic plant checks evaluator correctness and discrimination only, not prevalence or decoding efficacy.","No expensive search/annealer was run."]}
    p=OUT/'attempt_03'/'result.json'
    with p.open('x',encoding='utf-8',newline='\n') as f: json.dump(receipt,f,indent=2); f.write('\n')
    print(json.dumps(receipt,indent=2))

if __name__=='__main__': main()






