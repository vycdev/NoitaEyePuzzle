#!/usr/bin/env python3
import json
from pathlib import Path
from diagnostic596 import replay,masks,triangles,fixed_segments,digest
P=Path(__file__).resolve().parent/'generated'
p=json.loads((P/'physical_plant.json').read_text()); allh=json.loads((P/'physical_detection.json').read_text())['H']; H=[allh[i] for i in (0,2,5)]
T=[]
for a,c in zip(p['pt'],p['S']):
    z,t=replay(p['key'],a);assert z==c;T.append(t)
M=[]
for h in H:
    a,b=h['i'],h['j'];M.append(masks(p['pt'][a],p['pt'][b],T[a],T[b],p['key']['d'],h['offset'],True))
calc={}
for name in ('baseline','F','G','union'):
    m={i:(z['F'] if name=='F' else z['G'] if name=='G' else z['F']|z['G'] if name=='union' else set()) for i,z in enumerate(M)}
    t,pieces=fixed_segments(p['S'],H,m);calc[name]=dict(support=t['support'],segments=len(pieces),conflicts=t['conflicts'])
assert [calc[x]['support'] for x in ('baseline','F','G','union')]==[45,44,42,42]
assert all(calc[x]['conflicts']==0 for x in calc)
# Timing mutation would mark a post-flush tick as still flush and is caught by explicit boundary.
assert all(x in M[0]['F'] for x in (14,15,16)) and 17 not in M[0]['F']
assert M[0]['G'] & {17,18}
assert (len(M[0]['F'] | M[0]['G']) != len(M[0]['F'] | M[0]['G'] | {17})) is False
assert json.loads(json.dumps(calc,sort_keys=True))==calc
print(json.dumps({'full_packet_characters':sum(map(len,p['pt'])),'detected_passages':len(allh),'triangle_ids':[0,2,5],'physical_triangle':calc,'selected_G':sum(len(z['selected']) for z in M),'input_hash':digest(p['pt']),'key_hash':digest(p['key']),'ciphertext_hash':digest(p['S']),'timing_boundary_asserted':True},sort_keys=True))
