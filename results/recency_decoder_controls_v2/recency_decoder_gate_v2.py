#!/usr/bin/env python3
"""Corrected synthetic-only depth-one recency evaluator and independent oracle."""
from __future__ import annotations
import hashlib, itertools, json, random
from pathlib import Path
ROOT=Path(__file__).resolve().parent

def constraints(bodies):
    """Every consecutive same-label return, including adjacent AA."""
    out=[]
    for bi,body in enumerate(bodies):
        last={}
        for j,a in enumerate(body):
            if a in last:
                i=last[a]; out.append((bi,i,j,a,tuple(body[i+1:j])))
            last[a]=j
    return out

def clause_legal(gaps,key):
    return all(any(key.get(x)==key.get(a) for x in inside) for _,_,_,a,inside in gaps)

def projection_oracle(bodies,key):
    """Independent physical check: group each body by class, reject adjacent AA."""
    for body in bodies:
        projected={}
        for cipher in body: projected.setdefault(key[cipher],[]).append(cipher)
        if any(a==b for events in projected.values() for a,b in zip(events,events[1:])):
            return False
    return True

def incidence(gaps,labels):
    by={x:[] for x in labels}
    for gi,(_,_,_,a,inside) in enumerate(gaps):
        by.setdefault(a,[]).append(gi)
        for x in set(inside): by.setdefault(x,[]).append(gi)
    return {x:tuple(v) for x,v in by.items()}

def change_one(gaps,sat,index,key,label,new_class):
    key[label]=new_class
    for gi in index.get(label,()):
        _,_,_,a,inside=gaps[gi]
        sat[gi]=any(key.get(x)==key.get(a) for x in inside)
    return all(sat)

def exhaustive():
    words=assignments=edits=0
    for n in range(1,8):
        for word in itertools.product(range(3),repeat=n):
            words+=1; bodies=[list(word)]; labels=set(word)
            gaps=constraints(bodies); idx=incidence(gaps,labels)
            for values in itertools.product(range(2),repeat=3):
                key=dict(enumerate(values)); assignments+=1
                sat=[any(key[x]==key[a] for x in inside) for _,_,_,a,inside in gaps]
                physical=projection_oracle(bodies,key)
                assert all(sat)==physical,(word,key,gaps,sat,physical)
                for label in labels:
                    for cls in range(2):
                        edited=key.copy(); updated=sat.copy()
                        result=change_one(gaps,updated,idx,edited,label,cls)
                        assert result==projection_oracle(bodies,edited),(word,key,label,cls)
                        edits+=1
    aa=[0,0]
    for cls in range(2):
        key={0:cls}
        assert not clause_legal(constraints([aa]),key)
        assert not projection_oracle([aa],key)
    separate=[[0],[0]]; key={0:0}
    assert clause_legal(constraints(separate),key) and projection_oracle(separate,key)
    return {"word_alphabet_size":3,"max_word_length":7,"words":words,"binary_maps_per_word":8,
      "assignments":assignments,"single_label_edits":edits,"adjacent_AA_same_body":"rejected_for_both_keys",
      "A_then_A_in_separate_bodies":"accepted","oracle":"per-body class projections; adjacent equal cipher labels reject",
      "clause_oracle_agreement":"pass"}

def make_plant(seed=914083):
    rng=random.Random(seed); lengths=[115,115,114,114,114,114,114,114]
    pools=[list(range(i,min(i+4,83))) for i in range(0,83,4)]
    owner={x:i for i,pool in enumerate(pools) for x in pool}; bodies=[]
    for length in lengths:
        cursors=[0]*len(pools)
        body=[]
        for _ in range(length):
            c=rng.randrange(len(pools)); pool=pools[c]
            body.append(pool[cursors[c]%len(pool)]); cursors[c]+=1
        bodies.append(body)
    return bodies,owner,pools

def plant_control():
    bodies,key,pools=make_plant(); labels={x for body in bodies for x in body}
    assert sum(map(len,bodies))==914 and len(labels)==83
    gaps=constraints(bodies); idx=incidence(gaps,labels)
    assert projection_oracle(bodies,key) and clause_legal(gaps,key)
    rng=random.Random(914084); bad={x:rng.randrange(len(pools)) for x in labels}
    bad_physical=projection_oracle(bodies,bad); assert not bad_physical
    sat=[any(bad[x]==bad[a] for x in inside) for _,_,_,a,inside in gaps]
    assert all(sat)==bad_physical
    current=key.copy(); current_sat=[any(current[x]==current[a] for x in inside) for _,_,_,a,inside in gaps]
    edit_count=0
    for label in sorted(labels):
        if current[label]!=bad[label]:
            result=change_one(gaps,current_sat,idx,current,label,bad[label]); edit_count+=1
            assert result==projection_oracle(bodies,current)
    assert not all(current_sat)
    for label in sorted(labels):
        if current[label]!=key[label]:
            result=change_one(gaps,current_sat,idx,current,label,key[label]); edit_count+=1
            assert result==projection_oracle(bodies,current)
    assert all(current_sat)
    return {"seed":914083,"body_lengths":list(map(len,bodies)),"events":914,"observed_labels":len(labels),
      "pool_count":len(pools),"independent_body_phase_resets":True,"gap_constraints_including_adjacent":len(gaps),
      "physical_plant_key":"accepted","scrambled_key":"rejected","incremental_edits_oracle_checked":edit_count,
      "source":"generated synthetic events only"}

def main():
    ex=exhaustive(); plant=plant_control(); source=Path(__file__).resolve()
    result={"schema":"recency-decoder-controls-v2","scope":"synthetic-only",
      "executed_source":source.name,"executed_source_sha256":hashlib.sha256(source.read_bytes()).hexdigest(),
      "semantics":"All consecutive within-body same-label returns, including adjacent AA, require an interior label in endpoint class; empty interior is unsatisfiable. Independent oracle checks per-body class projections for adjacent equal ciphertext labels.",
      "exhaustive":ex,"plant":plant,
      "interpretation":"Synthetic evaluator matches an independent physical projection oracle; it does not decode or validate the rule on actual ciphertext.",
      "limits":["No game ciphertext, raw snapshot, private fixture, Eye target, ninth body, or language corpus was read.",
      "Synthetic plant is evaluator control only; it supplies no actual-key or prevalence evidence.",
      "No expensive search or annealer was run.",
      "Earlier v1 controls are invalid as physical validation: gap extraction omitted adjacent AA and the purported literal comparator repeated the same clause expression."]}
    target=ROOT/'result.json'
    with target.open('x',encoding='utf-8',newline='\n') as f: json.dump(result,f,indent=2); f.write('\n')
    print(json.dumps(result,indent=2))
if __name__=='__main__': main()
