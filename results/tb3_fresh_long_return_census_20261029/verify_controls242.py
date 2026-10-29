import json,hashlib,importlib.util
from pathlib import Path
P=Path('results/tb3_fresh_long_return_census_20261029');G=P/'generated';p=Path('/Users/vycdev/code/NoitaEyePuzzle-lane10/results/be_rate_length_map_20261029/generated/pilot.jsonl');b=p.read_bytes();assert hashlib.sha256(b).hexdigest()=='e79e27d33cc044dc1b84f30c9549ebb46b2cb676bf57fe9100cb62590c8937c1';key=json.loads(b.splitlines()[0])['key'];w=json.loads((G/'physical_control_witness.json').read_text());src=[json.loads(x) for x in (G/'physical_controls_input.jsonl').read_text().splitlines()];det=[json.loads(x) for x in (G/'physical_controls_detector.jsonl').read_text().splitlines()];assert det[-1]['footer']==2
spec=importlib.util.spec_from_file_location('c',P/'census251.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
for row,pts in zip(src,[w['positive_pt'],w['broken_pt']]):
 for S,pt in zip(row['S'],pts):
  deck=key['deck'][:]; decoded=[]
  for c in S:
   matches=[a for a,p in enumerate(key['read']) if deck[p]==c];assert len(matches)==1;a=matches[0];decoded.append(a);z=[None]*83
   for dest,origin in enumerate(key['actions'][a]):z[dest]=deck[origin]
   deck=z
  assert decoded==pt
  assert all(a!=b for a,b in zip(S,S[1:]))
 assert all(m.stream(a,b,None)==m.direct(a,b,None) for i,a in enumerate(row['S']) for b in row['S'][i+1:])
pair= m.stream(src[0]['S'][2],src[0]['S'][3],None);assert pair['d']==5 and [6,19] in pair['runs']
broken=m.stream(src[1]['S'][2],src[1]['S'][3],None);assert not any(e-s>=13 for s,e in broken['runs'])
for row,expect in zip(det[:2],[{3,7,11,15},set()]):
 found={h['offset'] for h in row['H'] if h['i']==0 and h['j']==1};assert found==expect,(found,expect)
assert det[0]['max_offsets']>=4 and det[1]['max_offsets']<4
(P/'PHYSICAL_CONTROL.json').write_text(json.dumps({'status':'PASS','seed':242000000,'key_hash':w['key_hash'],'legal_key':'saved same-trial pilot key; 27 actions independently reconstructed from common permutation and sixteen transpositions, universal no-double verified','characters':sum(len(s) for row in src for s in row['S']),'positive_run':[5,6,19],'positive_offsets':[3,7,11,15],'broken_offsets':[],'positive_max_offsets':det[0]['max_offsets'],'broken_max_offsets':det[1]['max_offsets'],'framing':'constructed nine 310-character bodies, capability control, not source-law plant'},indent=2)+'\n')
