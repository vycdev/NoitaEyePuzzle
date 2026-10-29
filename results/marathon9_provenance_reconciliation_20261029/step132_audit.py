import hashlib,json,datetime,subprocess
from pathlib import Path
ROOT=Path('/Users/vycdev/code/NoitaEyePuzzle-lane11'); L3=Path('/Users/vycdev/code/NoitaEyePuzzle-lane3'); OUT=ROOT/'results/marathon9_provenance_reconciliation_20261029'; G=OUT/'generated'
def load(p): return json.loads(Path(p).read_text())
def check(path,n,h):
 p=Path(path)
 if not p.is_file(): return 'MISSING',None,None
 data=p.read_bytes(); s=hashlib.sha256(data).hexdigest(); return ('VERIFIED' if len(data)==n and s==h else 'MISMATCH'),len(data),s
def save(name,obj): (OUT/name).write_text(json.dumps(obj,indent=2)+'\n')
manifest=load(L3/'results/marathon9_20261029/GENERATED_MANIFEST.json'); item=next(x for x in manifest['files'] if x['path'].endswith('/pilot_packets.jsonl')); original=L3/item['path']
assert check(original,item['bytes'],item['sha256'])[0]=='VERIFIED'
b=original.read_bytes(); (G/'control_good').write_bytes(b[:128]); (G/'control_mutated').write_bytes(bytes([b[0]^1])+b[1:128]); h=hashlib.sha256(b[:128]).hexdigest()
control={'known_good_manifest_entry':item,'known_good':check(original,item['bytes'],item['sha256'])[0],'dummy_good':check(G/'control_good',128,h)[0],'one_byte_mutation':check(G/'control_mutated',128,h)[0],'missing':check(G/'control_absent',128,h)[0]}
assert [control[x] for x in ('known_good','dummy_good','one_byte_mutation','missing')]==['VERIFIED','VERIFIED','MISMATCH','MISSING'];save('CONTROL.json',control)
protocol=load(L3/'results/marathon9_20261029/PROTOCOL.json'); freeze=load(ROOT/'results/cut_encoder_screen_20261029/FREEZE.json'); prov=load(ROOT/'results/cut_encoder_screen_20261029/PROVENANCE.json'); delivery=load(L3/'results/marathon9_20261029/DELIVERY_CODE_MANIFEST.json')
rows=[]
def add(x,path,source,role):
 status,size,sha=check(path,x['bytes'],x['sha256']);rows.append({'claim':x['path'],'source':source,'role':role,'present_path':str(path),'expected_bytes':x['bytes'],'expected_sha256':x['sha256'],'actual_bytes':size,'actual_sha256':sha,'status':status})
for a,b in zip(protocol['pins'],freeze['historical_pins']):
 assert a['bytes']==b['bytes'] and a['sha256']==b['sha256'],(a['path'],b['path']); add(a,Path(b['path']),'step95 PROTOCOL.json; step116 FREEZE.json','frozen production/input')
assert len(protocol['pins'])==len(freeze['historical_pins'])==50
for x in prov['additional_inputs']:
 path=Path(x['path']); add(x,path if path.is_absolute() else ROOT/path,'step116 PROVENANCE.json','step116 supporting receipt/code')
for x in freeze['own_code']: add(x,Path(x['path']),'step116 FREEZE.json','step116 code')
add(freeze['historical_protocol'],Path(freeze['historical_protocol']['path']),'step116 FREEZE.json; step95 PROTOCOL.sha256','step95 protocol')
assert (L3/'results/marathon9_20261029/PROTOCOL.sha256').read_text().strip()==freeze['historical_protocol']['sha256']
add(item,original,'step95 GENERATED_MANIFEST.json; step116 FREEZE.json','step95 pilot packets')
assert item['sha256']==freeze['historical_pilot']['sha256'] and item['bytes']==freeze['historical_pilot']['bytes']
for x in delivery['files']: add(x,L3/x['path'],'step95 DELIVERY_CODE_MANIFEST.json','delivery code; resume is operational addendum, run/worker production')
for name in ['pilot_completed_scores.jsonl','pilot_scores.jsonl']:
 x=next(x for x in manifest['files'] if x['path'].endswith('/'+name)); add(x,L3/x['path'],'step95 GENERATED_MANIFEST.json','completed score' if 'completed' in name else 'incomplete 36-row initial score; not aggregated')
ref=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2'); rm=load(ref/'results/finite_m_card_s2_20261029/GENERATED_MANIFEST.json')
for name in ['main_packets.jsonl','main_scores.jsonl','pilot_packets.jsonl','pilot_scores.jsonl']:
 x=next(x for x in rm['files'] if x['path'].endswith('/'+name)); add(x,ref/x['path'],'step92 GENERATED_MANIFEST.json; step95 PROTOCOL.json','step92 packet/score reference')
sm=load(ROOT/'results/cut_encoder_screen_20261029/GENERATED_MANIFEST.json')
for name in ['historical_replay.jsonl','historical_replay_jobs.json']:
 x=next(x for x in sm['files'] if x['path'].endswith('/'+name));add(x,ROOT/x['path'],'step116 GENERATED_MANIFEST.json','step116 retained historical replay')
# The step116 worker and scorer load this clone's code, so authenticate those local mirrors too.
for x in freeze['historical_pins']:
 p=Path(x['path'])
 if p.is_relative_to(L3):
  rel=p.relative_to(L3)
  if str(rel).startswith('scripts/') or str(rel).startswith('results/marathon9_20261029/marathon9_'):
   add(x,ROOT/rel,'step95 PROTOCOL.json via step116 FREEZE.json','step116 local production code mirror')
# C6 adapter was introduced outside step95 pins: authenticate the exact delivered step116 commit blob.
adapter='scripts/b_decomposition_20261029.cjs'
blob=subprocess.check_output(['git','show','8e389b398a2f03800383421973a2013a069ed34e:'+adapter],cwd=ROOT)
add({'path':adapter,'bytes':len(blob),'sha256':hashlib.sha256(blob).hexdigest()},ROOT/adapter,'step116 delivered commit 8e389b398a2f03800383421973a2013a069ed34e','step116 C6 adapter')
save('CROSSWALK.json',{'reconstructed_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'rows':rows})
# Stop before inspecting a mismatched or missing branch.
if any(x['status']!='VERIFIED' for x in rows): print('incomplete',[(x['claim'],x['status']) for x in rows if x['status']!='VERIFIED']); raise SystemExit(2)
ids=['CH9','PS','TA','RB','BX'];selected=[]
with original.open('rb') as f:
 for raw in f:
  o=json.loads(raw); id=o['id']
  if id in ids and sum(x['id']==id for x in selected)<4: selected.append({'id':id,'trial':o['trial'],'stage':o['stage'],'line':raw.rstrip(b'\r\n')})
selected.sort(key=lambda x:ids.index(x['id']))
replay=ROOT/'results/cut_encoder_screen_20261029/generated/historical_replay.jsonl'; replay_rows=[json.loads(x) for x in replay.open()];jobs=load(ROOT/'results/cut_encoder_screen_20261029/generated/historical_replay_jobs.json')
checks=[]
for x,z,j in zip(selected,replay_rows,jobs):
 same=z['serialized'].encode()==x['line']; assert same and all(j[k]==x[k] for k in ['id','trial','stage']); checks.append({k:x[k] for k in ['id','trial','stage']}|{'historical_line_sha256':hashlib.sha256(x['line']).hexdigest(),'retained_replay_serialized_exact':same})
assert len(checks)==len(jobs)==len(replay_rows)==20
# Exact first 32 m16 rows in each reference file; compare identifying fields only.
rr=[]
for name in ['pilot_packets.jsonl','pilot_scores.jsonl']:
 found=[]
 with (ref/'results/finite_m_card_s2_20261029/generated'/name).open('rb') as f:
  for raw in f:
   o=json.loads(raw)
   if o.get('law')=='m16' and len(found)<32: found.append({'trial':o.get('trial'),'sha256':hashlib.sha256(raw.rstrip(b'\r\n')).hexdigest()})
 assert len(found)==32;rr.append({'file':name,'rows':found})
assert [x['trial'] for x in rr[0]['rows']]==[x['trial'] for x in rr[1]['rows']]
save('ROW_IDENTITIES.json',{'step116_historical_replay':checks,'step116_first_32_m16_reference':rr})
