#!/usr/bin/env python3
"""Synthetic-only move-connectivity controls for depth-one clauses."""
from __future__ import annotations
import itertools, json
from pathlib import Path
OUT=Path(__file__).resolve().parent

def partitions(items):
    items=tuple(items)
    if not items:
        yield ()
        return
    first,*tail=items
    for p in partitions(tail):
        yield ((first,),)+p
        for i in range(len(p)):
            yield p[:i]+(tuple(sorted((first,)+p[i])),)+p[i+1:]

def canon(blocks): return tuple(sorted((tuple(sorted(b)) for b in blocks if b),key=lambda b:b[0]))
def gaps_for(bodies):
    out=[]
    for bi,body in enumerate(bodies):
        last={}
        for j,a in enumerate(body):
            if a in last and j-last[a]>=2:
                i=last[a]; out.append((bi,i,j,a,tuple(body[i+1:j])))
            last[a]=j
    return out

def legal(part,gaps):
    cls={x:i for i,b in enumerate(part) for x in b}
    return all(any(cls.get(x)==cls.get(a) for x in inside) for _,_,_,a,inside in gaps)

def single_neighbors(part,n,gaps):
    loc={x:i for i,b in enumerate(part) for x in b}; ans=set()
    for x in range(n):
        src=loc[x]
        rem=[tuple(v for v in b if v!=x) for b in part]
        rem=[b for b in rem if b]
        for dest in range(len(rem)+1):
            q=rem.copy()
            if dest==len(rem): q.append((x,))
            else: q[dest]=tuple(sorted(q[dest]+(x,)))
            q=canon(q)
            if q!=part and legal(q,gaps): ans.add(q)
    return ans

def swap_neighbors(part,n,gaps):
    # Existing annealer swaps two labels' class IDs; in one pool every swap is a no-op.
    cls={x:i for i,b in enumerate(part) for x in b}; ans=set()
    for a in range(n):
        for b in range(a+1,n):
            qcls=cls.copy(); qcls[a],qcls[b]=qcls[b],qcls[a]
            blocks={}
            for x,c in qcls.items(): blocks.setdefault(c,[]).append(x)
            q=canon(list(blocks.values()))
            if q!=part and legal(q,gaps): ans.add(q)
    return ans
def batch_neighbors(part,gaps):
    # All nonempty proper subsets of a source block may split into a fresh block;
    # canonical dedup includes arbitrary block merges separately.
    ans=set()
    for i,b in enumerate(part):
        if len(b)>1:
            for mask in range(1,(1<<len(b))-1):
                s=tuple(b[j] for j in range(len(b)) if mask>>j&1)
                r=tuple(x for x in b if x not in s)
                q=canon([*part[:i],*part[i+1:],s,r])
                if q!=part and legal(q,gaps): ans.add(q)
    # Any two blocks may merge. Legality follows from equality-class union.
    for i in range(len(part)):
        for j in range(i+1,len(part)):
            q=canon([b for k,b in enumerate(part) if k not in (i,j)]+[part[i]+part[j]])
            if legal(q,gaps): ans.add(q)
    return ans

def component(start,n,gaps,neighbors):
    seen={start}; todo=[start]
    while todo:
        p=todo.pop()
        for q in neighbors(p,n,gaps):
            if q not in seen: seen.add(q); todo.append(q)
    return seen

def exhaustive_partitions_through_six():
    rows=[]
    for size in range(1,7):
        labels=range(size)
        parts=list(partitions(labels))
        bodies=[[a,b,a] for a,b in zip(range(0,size-1,2),range(1,size,2))]
        if size%2: bodies.append([size-1])
        gaps=gaps_for(bodies)
        legal_parts=[p for p in parts if legal(p,gaps)]
        one=canon([tuple(labels)])
        comp=component(one,size,gaps,lambda p,n,g:single_neighbors(p,n,g))
        rows.append({"labels":size,"partitions_enumerated":len(parts),"legal_partitions":len(legal_parts),"one_pool_component":len(comp),"one_pool_component_equals_legal_set":len(comp)==len(legal_parts)})
    return rows
def find_disconnected():
    # Exhaust every partition for each candidate n<=6 and a deterministic,
    # small multi-body family; select the first observed-label example.
    for n in range(2,7):
        labels=range(n)
        allp=list(partitions(labels))
        # Triple return clauses pair adjacent labels; bodies reset independently.
        bodies=[[a,b,a] for a,b in zip(range(0,n-1,2),range(1,n,2))]
        if n%2: bodies.append([n-1])
        gaps=gaps_for(bodies)
        legalp=[p for p in allp if legal(p,gaps)]
        one=canon([tuple(labels)])
        comp=component(one,n,gaps,lambda p,n,g: single_neighbors(p,n,g))
        stranded=next((p for p in legalp if len(p)>1 and p not in comp),None)
        if stranded is not None:
            return n,bodies,gaps,one,stranded,legalp,comp
    raise AssertionError('expected disconnected legal key not found through n=6')

def batch_path(one,target,gaps):
    # Construct by splitting each target block from the remaining onepool block.
    # Each operation is checked against the full clause oracle.
    current=one; path=[current]
    for block in target[1:]:
        # Find the containing source block and split the target block into a fresh class.
        src=next(i for i,b in enumerate(current) if set(block)<=set(b))
        remain=tuple(x for x in current[src] if x not in block)
        q=canon([*current[:src],*current[src+1:],tuple(block),remain])
        assert legal(current,gaps) and legal(q,gaps)
        current=q; path.append(current)
    assert current==target
    return path

def main():
    n,bodies,gaps,one,target,legalp,singlecomp=find_disconnected()
    target=canon(target); singlecomp=component(one,n,gaps,lambda p,n,g:single_neighbors(p,n,g))
    assert legal(one,gaps) and legal(target,gaps) and target not in singlecomp
    path=batch_path(one,target,gaps)
    # For this witness, enumerate entire legal-state graph under batch moves and confirm reachability.
    batchcomp=component(one,n,gaps,lambda p,n,g:batch_neighbors(p,g))
    assert target in batchcomp
    receipt={"schema":"recency-decoder-moves-v1","scope":"synthetic-only","partition_enumeration_through_six":exhaustive_partitions_through_six(),
      "rule":"Depth-one consecutive same-label returns require an interior member in the endpoint's class; bodies reset independently.",
      "counterexample":{"labels":n,"bodies":bodies,"constraints":[{"body":b,"start":i,"end":j,"endpoint":a,"interior":list(mid)} for b,i,j,a,mid in gaps],"one_pool_partition":one,"valid_multiclass_partition":target,"legal_partition_count":len(legalp),"single_label_component_size":len(singlecomp),"single_label_graph_total_legal_states":len(legalp),"single_label_target_reachable":False,"single_label_one_pool_degree":len(single_neighbors(one,n,gaps)),"annealer_pair_swap_one_pool_degree":len(swap_neighbors(one,n,gaps))},
      "batch_control":{"constructed_path":path,"path_states_all_legal":True,"batch_component_size":len(batchcomp),"batch_target_reachable":True,"all_legal_partitions_reachable_in_this_fixture":len(batchcomp)==len(legalp)},
      "proof_scope":"Merging legal classes preserves every equality clause. Any legal partition is reached from one pool by successively splitting each target block into a fresh class; each intermediate is a coarsening of the target, hence legal. This proves connectivity for batch moves over the abstract legal-partition graph, not that a language-guided solver can discover the target splits.",
      "limits":["Synthetic words only; no game data, private fixture, target snapshot, ninth body, or language corpus read.","This validates move topology and batch split legality; no full search or candidate decoding was run.","Single-label graph uses relocation to an existing class or new singleton; pairwise class-ID swaps are separately evaluated at the one-pool state.","Batch move assumes the proposed split subset is supplied; it does not solve the combinatorial split-discovery problem."]}
    p=OUT/'attempt_04'/'result.json'
    with p.open('x',encoding='utf-8',newline='\n') as f: json.dump(receipt,f,indent=2); f.write('\n')
    print(json.dumps(receipt,indent=2))
if __name__=='__main__': main()





