#!/usr/bin/env python3
"""Post-seal historical comparison; no producer values feed the census."""
import json,pathlib,itertools,datetime,sys
import census as c
P=pathlib.Path(__file__).resolve().parent
own=json.loads((P/'SEALED_CENSUS.json').read_text())
hist=json.loads((P.parent/'k0_unicity_v2_a3_20261030'/'FRAMING_CONTROL.json').read_text())
g=c.derive();nodes,par,ch,forks,edges,fe=g
pairs=list(itertools.combinations(range(9),2))
old={f['published_depth']:sorted(tuple(x) for x in f['groups']) for f in hist['forks']}
new={f[0]:sorted(tuple(x[1]) for x in ch[f]) for f in forks}
assert old==new
old_lcp=[]
for i,j in pairs:
 matches=[f['published_depth'] for f in hist['forks'] if any(i in a for a in f['groups']) and any(j in a for a in f['groups']) and not any(i in a and j in a for a in f['groups'])]
 assert len(matches)==1
 old_lcp.append(matches[0])
assert old_lcp==c.V
assert hist['scaled_lcp_upper_triangle']==own['geometry']['scaled_lcp']
assert hist['published_lengths']==own['geometry']['lengths'] and hist['scaled_lengths']==own['geometry']['scaled_lengths']
assert hist['scaled_unique_trie_edges']==own['geometry']['scaled_unique_edges_length']
assert [(x['A'],x['global_assignments_checked'],x['global_assignments_legal']) for x in hist['census']]==[(2,8192,0),(3,1594323,7776)]
for cell in hist['physical_A3_cells']:
 here=next(x for x in own['census'] if x['n']==cell['N'])
 assert cell['assignments_physically_checked']==here['assignments']
 assert cell['witness_actions']==[x['action'] for x in here['fixed_action_factors']]
 assert cell['exhaustive_characters']==here['assignments']*sum(own['geometry']['scaled_lengths'])
assert hist['minimal_binary_repair']['extra_branching_vertices']==own['binary_refinement']['minimum_additional_forks']==3
assert hist['minimal_binary_repair']['unique_trie_edges']==own['binary_refinement']['unique_length']==234
# Reconstruct actual codeword paths independently from the sealed insertion rule.
codes={}
for f in forks:
 choices=['0','1'] if len(ch[f])==2 else ['0','10','11']
 for child,code in zip(ch[f],choices):codes[(f,child)]=list(map(int,code))
paths=[[] for i in range(9)]
for f,child in edges:
 k=(child[0]+3)//4-(f[0]+3)//4
 bits=codes.get((f,child),[0])+[0]*(k-1)
 for i in child[1]:paths[i]+=bits
lcp=[]
for i,j in pairs:
 lcp.append(next((k for k,(a,b) in enumerate(zip(paths[i],paths[j])) if a!=b),min(len(paths[i]),len(paths[j]))))
for n in (4,5):
 actions=[tuple(x['action']) for x in own['binary_refinement']['physical_witnesses'][str(n)]]
 streams=[c.encode(p,actions,n) for p in paths]
 assert [next((k for k,(a,b) in enumerate(zip(streams[i],streams[j])) if a!=b),min(len(streams[i]),len(streams[j]))) for i,j in pairs]==lcp
assert list(map(len,paths))==own['binary_refinement']['lengths']
result={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'PASS for specified historical framing comparisons','published_openings_checked':36,'scaled_openings_checked':36,'fork_groups':'match as unordered sibling sets','assignment_counts':'match','lengths_and_scaled_unique_edges':'match','witness_actions':'match; identity reset and shuffle, same reader positions and even no-repeat actions','physical_scope':'producer checks scaled 261 characters per assignment; this census checks original 1027 plus scaled 261','binary_refinement_own_lengths':list(map(len,paths)),'binary_refinement_own_lcp':lcp,'binary_refinement_own_total':sum(map(len,paths)),'binary_refinement_historical_lengths':hist['minimal_binary_repair']['changed_lengths'],'binary_refinement_historical_total':hist['minimal_binary_repair']['changed_total'],'binary_difference':'Both use 0/10/11, but child order differs. This changes which descendants gain one position; it is a convention difference, not a mismatch in the shared input or lower bound.','historical_full_grid':'FAILED_CONTROL because its original protocol required positive plants for impossible A2; this task expressly defines A2 as negative only.'}
(P/'COMPARISON.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
print(json.dumps(result,indent=2))
