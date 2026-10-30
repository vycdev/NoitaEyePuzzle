import json,hashlib,pathlib,collections
import run730 as R
base=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane3');paths=['results/coded_input_deck_20261030/OPENING_ARITY.json','results/coded_input_deck_20261030/PASSAGE_POSITIONS.json','results/passage_map_group_structure_20261029/MAPS.json','results/coded_reader_cover_20261030/EYE_GAPS.json','results/anomaly_scan_20261025/SCHEMA.json','results/anomaly_scan_20261025/EYE_FEATURES.json']
info=[{'path':p,'sha256':R.sha(base/p),'bytes':(base/p).stat().st_size} for p in paths]
gaps=json.loads((base/paths[3]).read_text()); ps=json.loads((base/paths[1]).read_text()); assert all(p['start']>=24 and p['other_start']>=24 for p in ps['passages'])
for e in gaps['receipt_inputs']:
 x=base/e['path'];assert R.sha(x)==e['sha256'] and x.stat().st_size==e['bytes']
assert R.sha(base/ps['source']['path'])==ps['source']['sha256']
a=json.loads((base/paths[0]).read_text());splits={r['t']:r for r in a['rows']}; groups=[tuple(range(9))]; weights={}
for t in range(24):
 if t in splits:
  s=splits[t];parent=tuple(s['members']);assert parent in groups;groups.remove(parent);groups.extend(tuple(c) for c in s['children']);assert sum(map(len,groups))==9
 weights[t]=[len(x) for x in groups if len(x)>1]

def ext(weights,private,total,mode):
 # Subset DP: equality of a shared node contributes its multiplicity to raw count.
 # Deliberately relax all label-consistency and cross-gap constraints.
 dp={0:(0,0)}
 for m in weights+[1]*min(private,total):
  cost=(m if m>1 else 0) if mode=='remove' else 1
  nd=dp.copy()
  for c,(lo,hi) in dp.items():
   if c+m<=total:
    z=c+m;v=(lo+cost,hi+cost); old=nd.get(z);nd[z]=(min(old[0],v[0]),max(old[1],v[1])) if old else v
  dp=nd
 return dp[total]
out={}
for g,C in zip(R.G,R.E):
 ws=[w for t in range(g,24) for w in weights[t]];opp=1027-9*g;private=opp-sum(ws);removed=ext(ws,private,C,'remove');unique=ext(ws,private,C,'unique')
 out[str(g)]={'raw_count':C,'opportunities':opp,'shared_opening_opportunities':sum(ws),'private_opportunities':private,'shared_node_pairs':len(ws),'remove_both_shared_count_bounds':[C-removed[1],C-removed[0]],'distinct_node_pair_count_bounds':list(unique)}
R.dump('EYE_OPENING_BOUNDS.json',{'receipt_inventory':info,'source_equality_information':'Pooled gaps contain no contributing positions. Opening arities identify shared node multiplicities, not equality between different ticks. Passage maps contain position spans and label correspondences, but no per-position labels; listed spans start beyond shared opening.','adjusted_rank':'UNAVAILABLE','bounds_method':'Exact integer subset bounds after relaxing all equality-label consistency and all constraints from other gaps; hence conservative certified bounds, not claims of attainability. Shared nodes only up to t=23; private opportunities include all other positions.','per_gap':out})
