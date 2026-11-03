"""Independent saved-output grading plus optional fresh forward-deck census."""
from m66_968_common import *
import m66_968_models as M
import m66_968_search as S
import m66_968_independent as I
from m66_968_verify_delivery import setup as fastsetup
from m66_968_verify import certcheck

def audit(numerical=False):
 clock('stage5_recount_before');pins=read(R/'PINS.json')
 for p,h in pins['files'].items():assert sha(ROOT/p)==h,(p,'HISTORICAL_PIN_CHANGED')
 freeze=read(R/'ENGINE_FREEZE.json')
 for p,h in freeze['files'].items():assert sha(ROOT/p)==h,(p,'ENGINE_PIN_CHANGED')
 for p,h in read(R/'AUXILIARY_FINAL.json')['files'].items():assert sha(ROOT/p)==h,(p,'AUX_PIN_CHANGED')
 for p,h in read(R/'AUXILIARY_FINAL.json')['binaries'].items():assert sha(G/p)==h,(p,'AUX_BINARY_CHANGED')
 for p,h in read(R/'SOURCE_HISTORY_AUDIT.json')['files'].items():assert sha(ROOT/p)==h,(p,'SOURCE_HISTORY_PIN_CHANGED')
 assert all(p['effective_encoder_tuples']==DOMAIN for p in read(R/'KEY_PRICE_CHECK.json')['rows'])
 for p,h in read(R/'PROPOSALS.json')['freeze_sources'].items():assert sha(ROOT/p)==h,(p,'PROPOSAL_PIN_CHANGED')
 # Recheck every synthetic input/answer commitment and matched-null certificate.
 commitment_checks=0;null_certificate_checks=0
 for c in read(R/'PILOT_INPUT_COMMITMENT.json')['rows']:
  name=c['name']
  for key,folder,suffix in [('input_sha256','inputs',''),('null_sha256','inputs','_NULL'),('answer_sha256','answers','')]:assert sha(G/folder/f'{name+suffix}.json')==c[key];commitment_checks+=1
 for c in read(R/'PILOT_NULL_CERTIFICATES.json')['rows']:
  name=c['name'];a=read(G/'inputs'/f'{name}.json')['ciphertext'];b=read(G/'inputs'/f'{name}_NULL.json')['ciphertext'];pairs=read(G/'answers'/f'{name}.json')['source']['pairs'];certcheck(a,b,c['certificate'],pairs);null_certificate_checks+=1
 for m in M.IDS:
  cp=R/f'GATE_{m}_INPUT_COMMITMENT.json'
  if not cp.exists():continue
  obj=read(cp)
  for c in obj['rows']:
   folder='answers'if'answer_sha256'in c else'inputs';field='answer_sha256'if folder=='answers'else'input_sha256';assert sha(G/folder/f'{c["name"]}.json')==c[field];commitment_checks+=1
  for i,c in enumerate(obj['certificates']):
   name=f'GATE_{m}_{i}';a=read(G/'inputs'/f'{name}.json')['ciphertext'];b=read(G/'inputs'/f'{name}_NULL.json')['ciphertext'];pairs=read(G/'answers'/f'{name}.json')['source']['pairs'];certcheck(a,b,c,pairs);null_certificate_checks+=1
 if(R/'EYE_NULL_CERTIFICATES.json').exists():
  parent=read(G/'inputs'/'EYE_PARENT.json')['ciphertext'];assert sha(G/'inputs'/'EYE_PARENT.json')==pins['packet_sha256']
  fr=read(R/'EYE_FREEZE.json');es=read(R/'EYE_OUTPUT_SEAL.json')['rows'];names=[s['name']for s in es]
  for j,m in enumerate(fr['models']):
   eye_name=f'EYE_{m}'
   if eye_name not in names:continue
   ix=names.index(eye_name)
   assert names[ix-4:ix]==[f'EYE_{m}_CONTROL{i}'for i in range(4)]
   for i in range(4):
    o=read(G/'outputs'/f'EYE_{m}_CONTROL{i}.json');assert o['status']=='EXHAUSTIVE'and o['legal']==0
  for c in read(R/'EYE_NULL_CERTIFICATES.json')['rows']:
   m=c['machine'];j=fr['models'].index(m);seed=c['seed'];i=seed-(968900000+4*j);name=f'EYE_{m}_CONTROL{i}'if 0<=i<4 else f'EYE_{m}_REPORT{seed-(968910000+100*j)}';child=read(G/'inputs'/f'{name}.json')['ciphertext'];certcheck(parent,child,c['certificate']);null_certificate_checks+=1
 models=M.IDS;pilot=read(R/'PILOT.json');checks=read(R/'ENGINE_CHECK.json');assert len(checks['rows'])==8 and len(checks['faults'])==48 and all(f['caught']for f in checks['faults']);assert all(len(r['checks'])==4 and r['faults_caught']==6 for r in checks['rows'])
 seals=read(R/'PILOT_OUTPUT_SEAL.json')['rows'][:]
 for m in models:
  p=R/f'GATE_{m}_OUTPUT_SEAL.json'
  if p.exists():seals.extend(read(p)['rows'])
 p=R/'EYE_OUTPUT_SEAL.json'
 if p.exists():seals.extend(read(p)['rows'])
 assert len({s['name']for s in seals})==len(seals),'duplicate census names'
 recount_rows=[];plant_correct=[];gate_grades=[]
 if numerical:fastsetup()
 for seal in seals:
  name=seal['name'];path=G/'outputs'/f'{name}.json';assert sha(path)==seal['sha256'];o=read(path);m=o['machine'];inp=read(G/'inputs'/f'{name}.json');ct=inp['ciphertext'];cands=o['candidates'];keys=[c['key']for c in cands];assert keys==sorted(keys)and len({tuple(k)for k in keys})==len(keys)and len(keys)==o['legal']
  if o['status']=='EXHAUSTIVE':assert o['covered_keys']==o['domain']==DOMAIN
  for c in cands:
   assert M.decode(m,c['key'],ct)==c['plaintext']and digest(c['plaintext'])==c['text_sha256'];assert M.physical_encrypt(m,c['key'],c['plaintext'])==ct
  if numerical and not name.startswith('PILOT'):
   b=I.recount(m,ct,seconds=600);assert b['status']=='EXHAUSTIVE'and b['keys']==keys;write(G/'outputs'/f'{name}_INDEPENDENT_RECOUNT.json',b)
   recount=dict(status=b['status'],domain=b['domain'],covered=b['covered'],legal=b['legal'],seconds=b['seconds'],key_digest=digest(b['keys']))
  elif name.startswith('PILOT'):
   b=read(G/'outputs'/f'{name}_RECOUNT.json');assert b['status']=='EXHAUSTIVE'and b['keys']==keys;recount=dict(status=b['status'],domain=b['domain'],covered=b['covered'],legal=b['legal'],seconds=b['seconds'],key_digest=digest(b['keys']))
  else:
   b=read(G/'outputs'/f'{name}_INDEPENDENT_RECOUNT.json');assert b['status']=='EXHAUSTIVE'and b['keys']==keys;recount=dict(status=b['status'],domain=b['domain'],covered=b['covered'],legal=b['legal'],seconds=b['seconds'],key_digest=digest(b['keys']))
  recount_rows.append(dict(name=name,independent=recount,production_domain=o['domain'],production_covered=o['covered_keys'],legal=o['legal'],seal=seal['sha256']));write(R/'RECOUNT_PROGRESS.json',dict(rows=recount_rows))
  if name.startswith(('PILOT_','GATE_'))and not name.endswith('_NULL'):
   ans=read(G/'answers'/f'{name}.json');pt=ans['source']['plaintext'];correct=sum(a==b for x,y in zip(pt,cands[0]['plaintext'])for a,b in zip(x,y))if cands else 0;plant_correct.append(dict(name=name,correct=correct,exact=correct==1027))
 for r in pilot['rows']:
  m=r['machine']
  for c in r['cases']:
   pc=next(x for x in plant_correct if x['name']==f'PILOT_{m}_{c["case"]}');assert pc['correct']==c['correct']
  assert r['label']=='PILOT_RECOVERS'and all(c['exact']and c['null_legal']==0 and c['plant_status']==c['null_status']=='EXHAUSTIVE'for c in r['cases'])and r['forecast_seconds']<600
 for m in models:
  p=R/f'GATE_{m}_RESULT.json'
  if not p.exists():continue
  g=read(p);n=0
  for c in g['cases']:
   name=f'GATE_{m}_{c["case"]}';o=read(G/'outputs'/f'{name}.json');nn=read(G/'outputs'/f'{name}_NULL.json');correct=next(x['correct']for x in plant_correct if x['name']==name);distinct=len({x['text_sha256']for x in o['candidates']});q=bool(o['candidates']and o['status']=='EXHAUSTIVE'and correct>=math.ceil(.98*1027)and(distinct!=1 or correct==1027));assert q==c['qualifies']and correct==c['correct'];n+=q
   assert nn['legal']==c['null_legal']and nn['status']==c['null_status']
  ok=n>=3 and all(c['null_legal']==0 and c['null_status']=='EXHAUSTIVE'for c in g['cases']);assert ok==(g['label']=='GATE_PASSES');gate_grades.append(dict(machine=m,label=g['label'],qualifying=n))
 eye=read(R/'EYE_RESULTS.json')if(R/'EYE_RESULTS.json').exists()else dict(rows=[])
 for e in eye['rows']:
  if e['eye_calls']:
   g=read(R/f'GATE_{e["machine"]}_RESULT.json');assert g['label']=='GATE_PASSES';assert(R/f'EYE_{e["machine"]}_STARTED.json').exists();assert e['eye_calls']==1
 nulls=sum(1 for r in recount_rows if '_NULL'in r['name']or '_CONTROL'in r['name']or '_REPORT'in r['name'])
 out=dict(label='RECOUNT_PASS',engine_reduced_packets=32,brute_keys_per_packet=3**7,brute_key_trials=32*3**7,injected_faults=48,caught_faults=48,census_count=len(recount_rows),paid_domain_per_census=DOMAIN,summed_domain=sum(r['production_domain']for r in recount_rows),summed_independent_covered=sum(r['independent']['covered']for r in recount_rows),returned_keys=sum(r['legal']for r in recount_rows),plant_exact=sum(c['exact']for c in plant_correct),plants=len(plant_correct),nulls=nulls,gate_grades=gate_grades,eye_calls=sum(e['eye_calls']for e in eye['rows']),eye_legal=sum(e.get('legal',0)for e in eye['rows']),rows=recount_rows,source_pins=True,input_answer_commitment_checks=commitment_checks,null_certificates_rechecked=null_certificate_checks,null_before_eye_order_checked=True,all_legal_texts_reencrypt=True,original_and_current_settings_preserved=True)
 write(R/'RECOUNT.json',out);clock('stage5_recount_checkpoint',censuses=len(recount_rows),gates=len(gate_grades),eye_calls=out['eye_calls'])
if __name__=='__main__':stage('stage5_recount',lambda:audit('--numerical'in sys.argv))
