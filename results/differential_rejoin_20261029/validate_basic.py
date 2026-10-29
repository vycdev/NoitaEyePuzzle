import os
for k in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS']:os.environ[k]='1'
import datetime as dt,hashlib,importlib.util,json,math,sys,time
from pathlib import Path
O=Path(__file__).resolve().parent;P=json.loads((O/'PROTOCOL.json').read_text());G=O/'generated'
start=time.monotonic();now=dt.datetime.now(dt.timezone.utc)
with (O/'CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':'independent_validation_before','utc':now.isoformat(),'charged_seconds':(now-dt.datetime.fromisoformat(P['start_utc'])).total_seconds()})+'\n')
p=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/scripts/finite_m_redteam_20261029.py');spec=importlib.util.spec_from_file_location('step98_independent',p);mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
counts={};chars=0;doubles=0
for line in (G/'verification_pairs.jsonl').open():
 q=json.loads(line);k=q['key'];fresh={'D':k['deck'],'R':k['read'],'U':k['actions']};ct=mod.encode(q['pt'],fresh);assert ct==q['ct'];assert mod.decode(ct,fresh)==q['pt'];counts[q['design']]=counts.get(q['design'],0)+1;chars+=sum(map(len,q['pt']));doubles+=sum(a==b for row in ct for a,b in zip(row,row[1:]))
 assert [int(a==b) for a,b in zip(*ct)]==q['patterns']
# Independent closed form for identity-S action-domain cardinality.
tiny=json.loads((O/'TINY.json').read_text());audits=[]
for r in tiny['rows']:
 assert r.get('combined_search_states',0)<=100000000
 if r['S_type']==0:
  n=r['n'];per=n-3 if r['m']==1 else (n-3)*(n-2)+(n-3)*math.comb(n-2,2);assert r['prior']==per**3;audits.append({'n':n,'m':r['m'],'prior':r['prior'],'closed_form_exact':True})
 if r['status']=='EXACT':
  assert r['enumerated_keys']==r['prior']
  for j in range(4):assert r['consistent']['K'][j]<=r['consistent']['E'][j]<=r['consistent']['U'][j]<=r['prior']
  for vals in r['consistent'].values():assert all(a>=b for a,b in zip(vals,vals[1:]))
rows=[]
for line in (G/'plants.jsonl').open():
 q=json.loads(line);k=q['key'];fresh={'D':k['deck'],'R':k['read'],'U':k['actions']};ct=mod.encode(q['pt'],fresh);assert ct==q['ct'];assert mod.decode(ct,fresh)==q['pt'];ch=sum(map(len,q['pt']));chars+=ch;dd=sum(a==b for row in ct for a,b in zip(row,row[1:]));assert dd==0;doubles+=dd
 rows.append({'plant':q['i'],'trial':q['trial'],'language':q['language'],'book':q['book']['id'],'characters':ch,'roundtrip_and_ciphertext_exact':True,'doubles':0})
assert counts=={'m8':1000,'m12':1000,'N1':1000} and doubles==0
pins=[]
for f in [p,p.parents[1]/'results/finite_m_redteam_20261029/PROTOCOL.json',O/'validate_basic.py',O/'TINY.json',G/'verification_pairs.jsonl',G/'plants.jsonl']:
 b=f.read_bytes();pins.append({'path':str(f),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()})
out={'pass':True,'fresh_step98_encode_decode_pairs':counts,'independent_roundtrip_characters':chars,'doubles':doubles,'tiny_identity_closed_form':audits,'tiny_K_subset_E_subset_U':True,'tiny_monotonic_counts':True,'tiny_combined_state_cap_all_cells':True,'tiny_max_combined_states':max(r.get('combined_search_states',0) for r in tiny['rows']),'tiny_second_implementation':json.loads((O/'TINY_SECOND_IMPLEMENTATION.json').read_text()),'plants':rows,'source_pins':pins,'seconds':time.monotonic()-start}
(O/'BASIC_VALIDATION.json').write_text(json.dumps(out,indent=2)+'\n');now=dt.datetime.now(dt.timezone.utc)
with (O/'CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':'independent_validation_after','utc':now.isoformat(),'charged_seconds':(now-dt.datetime.fromisoformat(P['start_utc'])).total_seconds()})+'\n')
print(json.dumps({k:out[k] for k in ['pass','fresh_step98_encode_decode_pairs','independent_roundtrip_characters','doubles','seconds']}))
