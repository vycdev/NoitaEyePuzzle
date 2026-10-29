#!/usr/bin/env python3
"""Authenticate the named streams and extract only the exposed design, not scores."""
import hashlib,json,pathlib,subprocess,random
R=pathlib.Path(__file__).resolve().parent
G=R/'generated'; G.mkdir(exist_ok=True)
P=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane11/results/structure_floor_corruption_sensitivity_20261029')
B=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane8/results/tb3_fresh_onset_baseline_20261029/generated/main_v2_packets.jsonl')
def sha(b): return hashlib.sha256(b).hexdigest()
def write(p,x): p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
metadata=['SELECTOR.json','PROTOCOL.json','FREEZE.json','OUTPUT_SEAL.json','GENERATED_MANIFEST.json','REPRODUCE.md']
for n in metadata:
 b=(P/n).read_bytes(); original=subprocess.check_output(['git','show',f'bb66a741:results/structure_floor_corruption_sensitivity_20261029/{n}']); assert b==original,n
 (G/n).write_bytes(b)
obs=(P/'generated/main_observations.jsonl').read_bytes(); assert len(obs)==4676546 and sha(obs)=='3a41b0f26c12411bad8b8a800f89cbfc942717a265fc5d5ccf3f2aec18c54bf8'
b=B.read_bytes(); assert len(b)==19134241 and sha(b)=='2c1d154f1c4a9c69b5547f16e62ce9b3b977cffc3aeb6ac55b3d8a11b1a2a370'
selector=json.loads((G/'SELECTOR.json').read_text())['identities']; ids={x['trial'] for x in selector}
packets=[json.loads(s) for s in b.splitlines()]; tb=sorted([p for p in packets if p['id']=='TB3' and p['stage']=='main_v2'],key=lambda p:p['trial']); selected=sorted([p for lang in ['en','fi'] for p in [x for x in tb if x['language']==lang][:32]],key=lambda p:p['trial']); assert [{k:p[k] for k in ('trial','source_trial','key_trial','language','key_hash','source_hash')} for p in selected]==selector
(G/'baseline.jsonl').write_text(''.join(json.dumps({k:p[k] for k in ['trial','language','source_trial','key_trial','pt','key','S']},separators=(',',':'))+'\n' for p in selected))
physical=0
for p in selected:
 k=p['key']
 for pt,expected in zip(p['pt'],p['S']):
  d=k['deck'][:]; out=[]
  for a in pt:
   out.append(d[k['read'][a]]); d=[d[i] for i in k['actions'][a]]
  assert out==expected; physical+=len(out)
rows=[json.loads(s) for s in obs.splitlines()]; assert len(rows)==320
original={r['trial']:r['H'] for r in rows if r['quota']==[0,1]}; assert set(original)==ids
# Full records are parsed and necessarily exposed to the extractor. Only coordinates, ordering and edit actions survive.
coords=['i','j','start','end','other_start','other_end','offset']
design=[]
for r in rows:
 assert r['trial'] in ids
 design.append({'trial':r['trial'],'quota':r['quota'],'order':r['order'],'actions':[{'id':x['id'],'edits':x['edits']} for x in r['log']]})
(G/'design.json').write_text(json.dumps({'original':{str(k):[{c:h[c] for c in coords} for h in v] for k,v in original.items()},'rows':design},separators=(',',':'))+'\n')
write(R/'PREFLIGHT.json',{'metadata_commit':'bb66a741','observation_bytes':len(obs),'observation_sha256':sha(obs),'baseline_bytes':len(b),'baseline_sha256':sha(b),'selected':len(selected),'language_counts':{lang:sum(p['language']==lang for p in selected) for lang in ['en','fi']},'forward_replay_characters':physical,'design_rows':len(design),'full_original_records_exposed_to_extractor':True,'stored_scores_and_statuses_extracted':False})
print('preflight PASS',len(selected),physical,len(design))
