"""Check the receipt alone; referenced edge occurrences remain inherited."""
import collections
import json
import pathlib

SOURCE = pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane3/results/dice_parity_lock_20261030')
OUT = pathlib.Path(__file__).resolve().parent
r = json.loads((SOURCE/'EYE_RECEIPT.json').read_text())
# Lengths from the allowed synthetic reference framing, not a target read.
first = json.loads((SOURCE/'generated/reference.jsonl').open().readline())
lengths = [len(s) for s in first['S']]
assert len(lengths) == len(r['body_names']) == 9
seen=set(); edges=set(); references=0
for cycle, refs in zip(r['packing'],r['packing_references'],strict=True):
    assert len(cycle) % 2 == 1 and len(cycle) == len(set(cycle))
    assert all(isinstance(x,int) and 0 <= x < 83 for x in cycle)
    assert not seen.intersection(cycle)
    seen.update(cycle)
    assert len(refs)==len(cycle)
    for i,(body,pos) in enumerate(refs):
        assert 0 <= body < len(lengths) and 0 <= pos < lengths[body]-1
        edges.add(tuple(sorted((cycle[i],cycle[(i+1)%len(cycle)]))))
        references += 1
assert len(r['packing']) == r['packing_lower'] == 24
# This graph contains only vertex-disjoint declared cycles: one deletion per
# cycle suffices, while the packing requires one per cycle. This says nothing
# about the optimum of the unavailable full target graph.
witness_delete={cycle[0] for cycle in r['packing']}
assert len(witness_delete)==24
for cycle in r['packing']:
    assert len(set(cycle)&witness_delete)==1
deleted=set(r['deleted']); colors={int(k):v for k,v in r['colouring'].items()}
assert len(deleted)==r['upper']==50 and deleted.isdisjoint(colors) and deleted | set(colors)==set(range(83))
assert set(colors.values()) <= {0,1}
assert dict(collections.Counter(str(v) for v in colors.values())) == r['colouring_sizes']
assert set(map(int,r['deleted_counts']))==deleted and all(x>0 for x in r['deleted_counts'].values())
assert all(a in deleted or b in deleted or colors[a]!=colors[b] for a,b in edges)
out={'packing_cycles':len(r['packing']),'disjoint_vertices':len(seen),'declared_edges':len(edges), 'conditional_witness_subgraph_oct':24,'coordinate_references':references,'body_lengths_from_synthetic_framing':lengths,'deleted':len(deleted),'coloured':len(colors), 'scope':'Declared witness subgraph only; edge occurrences, U=82, and full-graph colouring INHERITED_NOT_RECOMPUTABLE_FROM_RECEIPT.'}
(OUT/'EYE_CHECK.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
print(json.dumps(out))
