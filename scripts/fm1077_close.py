"""Independent recount, compact manifest and owned delivery; no solver rerun."""
from fm1077_campaign import *
def packet(p):
 tok=list(map(int,Path(p).read_text().split()));at=1;ct=[]
 for _ in range(tok[0]):n=tok[at];at+=1;ct.append(tok[at:at+n]);at+=n
 assert at==len(tok);return ct

def recount():
 clock('independent_recount_start');calls=[json.loads(s)for s in(G/'CALLS1077.jsonl').read_text().splitlines()];batch=[];seen=set();complete=0;capped=0;keys=0;reused={};tiny=0
 for c in calls:
  assert sha(ROOT/c['output']['path'])==c['output']['sha256'];obj=read(ROOT/c['output']['path']);assert len(obj['witnesses'])==c['witnesses']and obj['status']==c['status'];complete+=obj['status']=='COMPLETE';capped+=obj['status']!='COMPLETE';keys+=len(obj['witnesses'])
  assert c['label']not in seen;seen.add(c['label'])
  if 'eye'in c['label']and not obj['witnesses']:
   reused[c['input']['path']]=c['input'];continue
  assert sha(ROOT/c['input']['path'])==c['input']['sha256']
  if c['machine']=='TINY':tiny+=1;continue
  for w in obj['witnesses']:
   assert 0<=w['key']<DOMAINS[c['machine']]
   assert sorted(naming(w))==list(range(83))
   if c['machine']in ['AQ82','AT82','ABIT82','AQ41']:
    cores=next(z for z in read(ROOT/'results/exact_census_1070_20261105/CONTROLS1070.json')['machines']if z['machine']==c['machine'])['lawful_core_keys'];assert w['key']-w['key']%83 in cores
  if obj['witnesses']:batch.append((c['machine'],packet(ROOT/c['input']['path']),obj['witnesses']))
 rp=G/'replay.txt'
 with rp.open('w')as f:
  f.write(str(len(batch))+'\n')
  for m,ct,ws in batch:
   f.write(f'{m} {len(ws)} {len(ct)}\n')
   for r in ct:f.write(str(len(r))+' '+' '.join(map(str,r))+'\n')
   for w in ws:
    f.write(str(w['key'])+' '+' '.join(map(str,naming(w)))+'\n')
    for r in w['text']:f.write(str(len(r))+' '+' '.join(map(str,r))+'\n')
 subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts/fm1077_replay.cpp'),'-o',str(G/'replay')],check=True)
 with rp.open()as f:p=subprocess.run([str(G/'replay')],stdin=f,text=True,capture_output=True,timeout=600,check=True)
 native=json.loads(p.stdout);grades=[];certrefs=[];null_transports=0;null_prose=0
 for gp in sorted(R.glob('*_GRADE1077.json')):
  grade=read(gp);m=grade['machine'];mode=grade['mode'];stage=grade['cohort'];ins=read(R/f'{m}_{mode}_{stage}_INPUT_SEAL1077.json');outs=read(R/f'{m}_{mode}_{stage}_OUTPUT_SEAL1077.json');successes=0;null_failures=0
  for row,old in zip(ins['cases'],grade['rows']):
   pc=next(c for c in outs['calls']if c['i']==row['i']and c['kind']=='plant');nc=next(c for c in outs['calls']if c['i']==row['i']and c['kind']=='null');obj=read(ROOT/pc['call']['output']['path']);nul=read(ROOT/nc['call']['output']['path']);ans=read(ROOT/row['answer']['path']);ct=read(ROOT/row['plant']['path'])['ciphertext'];w=read(ROOT/pc['selection']['path'])['selected'];fresh=certify(m,obj,w,ans,ct,mode)
   for k in ['success','complete','correct','witnesses','true_class_present','true_class_rank','residuals_certified','residual_certificate']:assert fresh[k]==old[k],(gp.name,row['i'],k)
   certrefs.append(dict(machine=m,mode=mode,cohort=stage,i=row['i'],planted_key=ans['key'],selected_key=w['key']if w else None,planted_naming_sha256=hashlib.sha256(json.dumps(ans['naming']).encode()).hexdigest(),selected_naming_sha256=hashlib.sha256(json.dumps(naming(w)).encode()).hexdigest()if w else None,answer_pin=row['answer'],selection_pin=pc['selection'],residual_coordinates=[dict(**z,true_witness_key=ans['key'],selected_witness_key=w['key'])for z in fresh['residual_certificate']],both_full_packets_reencrypt=fresh['selected_reencrypts']and fresh['planted_reencrypts'],complete_class_set=fresh['complete'],owner_success=fresh['success']))
   successes+=fresh['success'];silent=nul['status']=='COMPLETE'and not nul['witnesses']
   if mode=='free':
    nct=read(ROOT/row['null']['path'])['ciphertext'];sig=[row['null_permutation'][y]for y in ans['naming']];assert physical(m,ans['key'],ans['plaintext'],sig)==nct;assert old['null_contains_planted_prose'];null_prose+=1;silent=False
    assert len(obj['witnesses'])==len(nul['witnesses']);null_transports+=len(nul['witnesses'])
   null_failures+=not silent
   assert silent==old['null_silent']
  assert successes==grade['successes']and null_failures==grade['null_nonsilent_or_unresolved']and grade['passed']==(successes>=3 and null_failures==0)
  grades.append(dict(machine=m,mode=mode,cohort=stage,successes=successes,null_failures=null_failures,cases=4))
 eye=[]
 for p in R.glob('*_EYE_ACCESS1077.json'):
  x=read(p);assert x['runs']in[0,1];m,mode=p.name.removesuffix('_EYE_ACCESS1077.json').rsplit('_',1);gate=read(R/f'{m}_{mode}_gate_GRADE1077.json');assert gate['passed'];eye.append(dict(machine=m,mode=mode,runs=x['runs'],status=x['status']))
 complete_finite_domain=sum((DOMAINS[c['machine']]*(6806 if c['mode']=='affine'else 1))for c in calls if c['machine']!='TINY'and c['mode']!='free'and c['status']=='COMPLETE')
 actual_parent_domain=sum(DOMAINS[c['machine']]*6806 for c in calls if c['label'].endswith('_eye_parent')and c['status']=='COMPLETE')
 result=dict(call_log_final_pin=pin(G/'CALLS1077.jsonl'),complete_finite_nominal_settings_including_repeated_controls=complete_finite_domain,complete_new_eye_parent_nominal_settings=actual_parent_domain,capped_full_domain_credit=0,calls=len(calls),complete_calls=complete,capped_calls=capped,stored_witnesses=keys,native_literal_replay=native,tiny_calls=tiny,cohorts=grades,free_null_class_transports=null_transports,free_null_planted_prose_certificates=null_prose,eye_accesses=eye,new_eye_parent_calls=sum(x['runs']for x in eye),historical_identity_eye_replays=3,zero_witness_eye_input_pins_reused=len(reused),no_zero_eye_packet_reopened=True,gate_rules_independently_recomputed=True)
 write(R/'CERTIFICATE_WITNESS_REFS1077.json',dict(cases=certrefs,proof='Every certified residual is attached to the sealed planted and selected full key/naming witnesses. Both independently re-encrypt all9bodies identically; this proves membership of their plaintext alternatives in the same legal ciphertext-equivalence class. No single-coordinate edit witness is asserted.'))
 write(R/'RECOUNT1077.json',result);clock('independent_recount_complete',calls=len(calls),witnesses=keys);return result,reused

def manifest(reused):
 files=[]
 # Reuse sealed pins for empty Eye inputs; no numerical Eye data is reopened.
 for p in sorted(G.rglob('*')):
  if not p.is_file()or p.name in ['CALLS1077.jsonl']or p.suffix=='.log':continue
  rel=str(p.relative_to(ROOT));files.append(reused[rel]if rel in reused else pin(p))
 chunks=[files[i:i+500]for i in range(0,len(files),500)]
 for i,rows in enumerate(chunks):write(R/f'GENERATED_MANIFEST1077_PART{i:02}.json',dict(files=rows))
 write(R/'GENERATED_MANIFEST1077.json',dict(files=len(files),bytes=sum(p['bytes']for p in files),parts=[pin(R/f'GENERATED_MANIFEST1077_PART{i:02}.json')for i in range(len(chunks))],dependencies='Python3.12,numpy,clang++17 compiler; standard libraries; no package install',regeneration='python scripts/fm1077_regenerate.py (synthetic-only replay from frozen public book bytes and source/seed receipts; verify SOURCE1077raw/normalized hashes when restoring books). Engine commands and binary/source pins are recorded percall. Never repeat consumed Eye calls or regrade historical gates.',public_sources='Per-cohort SOURCE1077 receipts, raw/normalized pins and exact publicURLs',mutable_logs_excluded=True,reused_empty_eye_input_pins=len(reused)))

def main():
 result,reused=recount();manifest(reused);clock('closeout_recount_manifest');checkpoint('independent recount and generated manifest')
if __name__=='__main__':main()
