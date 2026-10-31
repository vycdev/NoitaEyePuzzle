from law751 import *
from reduce751 import *
import subprocess,random,copy

def balanced(base,n):
 # Full9-book quota: allocate EN half over3 andFI half over6, then interleave.
 en=[];fi=[];t=base
 while len(en)<n//2 or len(fi)<n//2:
  if t%9<3:
   if len(en)<n//2:en.append(t)
  else:
   if len(fi)<n//2:fi.append(t)
  t+=1
 return [t for p in zip(en,fi) for t in p]

def physical_parent(q):
 k=q['key'];legal(k)
 assert [codec(k,s) for s in q['pt']]==q['S']
 assert [codec(k,s,physical=True) for s in q['S']]==q['pt']
 assert [codec(k,s,True) for s in q['S']]==q['pt']
 assert all(x!=y for s in q['S'] for x,y in zip(s,s[1:]));return 1027

def physical_null(q,parent):
 P=q['null_receipt']['P'];assert sorted(P)==list(range(83));transports=[];restored=[]
 for i,(s,t) in enumerate(zip(parent['S'],q['S'])):
  assert collections.Counter(s)==collections.Counter(t) and all(x!=y for x,y in zip(t,t[1:]))
  opening=max(lcp(s,v) for j,v in enumerate(parent['S']) if j!=i);assert t[:opening+1]==s[:opening+1]
  by=collections.defaultdict(collections.deque)
  for j,x in enumerate(s):by[x].append(j)
  perm=[by[x].popleft() for x in t];assert sorted(perm)==list(range(len(s)));inv=[0]*len(s)
  for j,old in enumerate(perm):inv[old]=j
  recovered=[t[inv[j]] for j in range(len(s))];assert recovered==s;restored.append(recovered);transports.append(perm)
 for h in parent['H']:
  for body,at in [(h['i'],h['start']),(h['j'],h['other_start'])]:assert q['S'][body][at:at+h['length']]==[P[x] for x in parent['S'][body][at:at+h['length']]]
 assert [codec(parent['key'],s,physical=True) for s in restored]==parent['pt']
 # Reapply the independently recorded occurrence transport to separately encoded parent.
 enc=[codec(parent['key'],s) for s in parent['pt']];assert [[s[p] for p in perm] for s,perm in zip(enc,transports)]==q['S']
 return dict(characters=1027,transport_hash=digest(transports))

def seal_ledger(**updates):
 p=D/'CONTROL_LEDGER.json';v=json.loads(p.read_text()) if p.exists() else {};v.update(updates);v['sealed_utc']=clock('ledger_seal')['utc'];save('CONTROL_LEDGER.json',v);(D/'CONTROL_LEDGER.sha256').write_text(hashlib.sha256(p.read_bytes()).hexdigest()+'\n');return v

def certify():
 clock('stage1_low_accepted_keys_start');jobs=[dict(arm='K0_LOW',A=27 if i%2==0 else 30,language='en' if i%2==0 else 'fi',trial=751080000+i) for i in range(1024)]
 lowpath,sec=run_node('lowkeys',jobs,'accepted_low_keys');lowrows=[];draws=0;acceptseconds=0
 for row in map(json.loads,open(lowpath)):
  k=row['key'];p=predict(k,row['language']);assert p['total']<150 and abs(p['total']-k['predicted_total'])<1e-10;legal(k);draws+=k['draws'];acceptseconds+=k.get('accept_seconds',0);lowrows.append(row)
 save('LOW_ALLOCATION_TIMING.json',dict(accepted=len(lowrows),draws=draws,draws_per_key=draws/len(lowrows),seconds=sec,seconds_per_accepted=sec/len(lowrows),allocated_main=1024,allocated_pilot=128,forecasts_seconds={'main_low_only':sec,'pilot_low_only':sec/8},strict_prediction_check=True))
 clock('stage1_prime_certificates_start');selected=collections.defaultdict(list)
 for row in map(json.loads,open(G/'law_keys.jsonl')):
  key=row['arm'],row['language']
  if len(selected[key])<4:selected[key].append(row)
 for row in lowrows:
  key='K0_LOW',row['language']
  if len(selected[key])<4:selected[key].append(row)
 receipts=[]
 for (arm,lang),v in sorted(selected.items()):
  for row in v:
   k=row['key'];r=random.Random(row['trial']);pt=[r.randrange(len(k['read'])) for _ in range(1027)];out=codec(k,pt);assert codec(k,out,True)==pt and codec(k,out,physical=True)==pt and all(x!=y for x,y in zip(out,out[1:]));pi=list(range(83));r.shuffle(pi);deck=[pi[x] for x in k['deck']];assert codec(k,pt,deck=deck)==[pi[x] for x in out]
   receipts.append(dict(arm=arm,language=lang,trial=row['trial'],characters=1027,roundtrip=True,no_doubles=True,arbitrary_deck_covariance=True))
 assert len(receipts)==40
 save('PRIME_CERTIFICATES.json',{'status':'DONE','N':83,'certificates':receipts});clock('stage1_certificates_complete')

def freeze_controls():
 checks=['detector','within_body_raw_gaps','opening_removed_gaps','S2','E8','b','occupancy','R','J','M','five_floors','C5','C5_b','C5B15','TRIPLE','E','runs13','paired_exact_tests','paired_hold_bound','Omega_OUT','K0_LOW_prediction_filter','key_factory_law','physical_encoder','physical_decoder','null_transport','arm_join','nine_body_score','whole_cohort_validator','finalizer_all_labels','renderer','bootstrap2000','power_reducer','pinned_constructors','Omega_and_J_boundaries']
 receipt={
  'key_factory_law':'KEY_FACTORY_LAW.json','K0_LOW_prediction_filter':'LOW_ALLOCATION_TIMING.json','physical_encoder':'SAVED_PHYSICAL_LEGALITY.json','physical_decoder':'SAVED_PHYSICAL_LEGALITY.json','R':'GRAPH_CONTROLS.json','J':'GRAPH_CONTROLS.json','M':'GRAPH_CONTROLS.json','detector':'SAVED_DISCREPANCIES.json','within_body_raw_gaps':'SAVED_DISCREPANCIES.json','opening_removed_gaps':'SAVED_DISCREPANCIES.json','S2':'SAVED_DISCREPANCIES.json','E8':'SAVED_DISCREPANCIES.json','b':'SAVED_DISCREPANCIES.json','occupancy':'SAVED_DISCREPANCIES.json','five_floors':'SAVED_DISCREPANCIES.json','C5':'CONSUMER_CONTROLS.json','C5_b':'SAVED_DISCREPANCIES.json','C5B15':'CONSUMER_CONTROLS.json','TRIPLE':'CONSUMER_CONTROLS.json','E':'CONSUMER_CONTROLS.json','runs13':'SAVED_DISCREPANCIES.json','paired_exact_tests':'CONSUMER_CONTROLS.json','paired_hold_bound':'SAVED_LABEL_REPLICATION.json','Omega_OUT':'SAVED_LABEL_REPLICATION.json','arm_join':'CONSUMER_CONTROLS.json','nine_body_score':'SAVED_DISCREPANCIES.json','whole_cohort_validator':'PRE_STAGE2_PIPELINE.json','finalizer_all_labels':'CONSUMER_CONTROLS.json','renderer':'CONSUMER_CONTROLS.json','null_transport':'PRE_STAGE2_PIPELINE.json','bootstrap2000':'PRE_STAGE2_PIPELINE.json'}
 receipt['power_reducer']='POWER_CONTROLS.json';receipt['pinned_constructors']='AUTHENTICATION.json';receipt['Omega_and_J_boundaries']='BOUNDARY_CONTROLS.json'
 for file in set(receipt.values()):assert (D/file).exists(),file
 entries={name:{'role':'DESCRIPTIVE' if name in ['C5_b','E','TRIPLE','bootstrap2000','runs13'] else 'VERDICT','status':'DONE','receipt':receipt[name]} for name in checks}
 for scope,branches in json.loads((D/'PROTOCOL.json').read_text())['labels'].items():
  for branch in branches:entries[scope+':'+branch]={'role':'VERDICT','status':'DONE','receipt':'CONSUMER_CONTROLS.json'}
 for floor in FLOORS:entries['floor:'+floor]={'role':'VERDICT','status':'DONE','receipt':'SAVED_DISCREPANCIES.json'}
 save('CONTROL_CHECKLIST.json',{'first_stage2_block':False,'entries':entries})
 pins={str(p.relative_to(D)):hashlib.sha256(p.read_bytes()).hexdigest() for p in D.iterdir() if p.suffix in ['.py','.cpp','.cjs','.json'] and p.name not in ['CONTROL_LEDGER.json','REPAIRS.json','START.json']}
 save('PRE_STAGE2_SEAL.json',{'utc':clock('before_first_stage2_block')['utc'],'pins':pins,'factory_independent':True,'producer_measurement_imports':False})
 repairs=json.loads((D/'REPAIRS.json').read_text())
 seal_ledger(controls_done=True,logic_repairs=repairs.get('pre_main_logic',0)+repairs['post_main_logic'],no_value_repairs=repairs['post_main_no_value'],formatting_repairs=repairs['formatting'],complete=False,numeric_fault=False,instrument=False,powered=True,two_sided_run=True,checklist_hash=hashlib.sha256((D/'CONTROL_CHECKLIST.json').read_bytes()).hexdigest())

def stage(name,base,n,nulls,low_n=None):
 clock(name+'_before');stage_start=time.monotonic();low_n=n if low_n is None else low_n;stage_cap=1200 if name=='pilot' else 3600;dest=G/name;dest.mkdir(exist_ok=False);ts=balanced(base,n);jobs=[]
 for i,t in enumerate(ts):jobs.append(dict(trial=t,language='en' if t%9<3 else 'fi',arms=[a for a in ARMS if a!='K0_LOW' or i<low_n]))
 src,elapsed=run_node('bases',jobs,name+'_bases',timeout_seconds=stage_cap-180);physical=0;rows=[];expected={};hashes=[];null_input=dest/'null_parents.jsonl';packetpath=dest/'packets.jsonl';nullparent={};bfschecks=0
 with packetpath.open('w') as packets,null_input.open('w') as nf:
  for i,b in enumerate(map(json.loads,open(src))):
   assert time.monotonic()-stage_start<stage_cap,'stage awake cap';t=b['trial'];s=b['source'];lang='en' if t%9<3 else 'fi';assert s['A']==(27 if lang=='en' else 30)
   for arm in ARMS:
    if arm not in b['keys']:continue
    k=b['keys'][arm];assert k['id']==arm;q=dict(trial=t,id=arm,language=lang,control=False,source_hash=digest(s['pt']),key_hash=digest(k),pt=s['pt'],key=k,stage=name,book=s['book'],dose=k.get('dose',{'realized':0}))
    if arm=='K0_LOW':assert predict(k,lang)['total']<150
    q['S']=[codec(k,p) for p in q['pt']];physical+=physical_parent(q);r,H=score(q);q['H']=H;q['role_seal']=digest([t,arm,q['key_hash'],q['source_hash']]);r['role_seal']=q['role_seal'];r['book']=q['book'];rows.append(r);expected[t,arm]=(q['key_hash'],q['source_hash']);packets.write(canon(q)+'\n')
    if i<16:assert graph(H)==graph(H,True);bfschecks+=1
    if i<nulls and arm!='R_6_3':nf.write(canon(q)+'\n');nullparent[t,arm]=q
   hashes.append(dict(trial=t,object_hash=digest(b)))
   if (i+1)%32==0:print(name,'original blocks',i+1,flush=True)
 # Null generation is sequential; the Python controller waits while the one Node worker runs.
 env=os.environ.copy();env.update(UV_THREADPOOL_SIZE='1',TMPDIR=str(G/'tmp'),NOITA_DATA_ROOT=str(ROOT/'results/sticky_class_dose_20261030/generated/public'),EDIT_NAMESPACE='751000000')
 nullpath=dest/'nulls.jsonl';subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(D/'null751.cjs'),str(null_input),str(nullpath)],env=env,check=True,timeout=max(1,stage_cap-(time.monotonic()-stage_start)-30))
 for q in map(json.loads,open(nullpath)):
  parent=nullparent[q['trial'],q['parent_id']];physical_null(q,parent);r,H=score(q);r['role_seal']=digest([r['trial'],r['id'],r['key_hash'],r['source_hash']]);r['book']=q['book'];rows.append(r);expected[r['trial'],r['id']]=(r['key_hash'],r['source_hash'])
 validate_identity(rows,expected)
 with (dest/'rows.jsonl').open('w') as f:
  for r in rows:f.write(canon(r)+'\n')
 save(name.upper()+'_VALIDATION.json',dict(n=n,low_n=low_n,nulls=nulls,rows=len(rows),original_physical_characters=physical,null_composite_characters=len(nullparent)*1027,bfs_packet_checks=bfschecks,all_key_low_predictions_strict=True,whole_cohort_validator='DONE',source_object_hashes=hashes[:8],source_object_manifest=digest(hashes)))
 save('generated/'+name+'_hashes.json',hashes)
 z=complete_tables(rows);save(name.upper()+'_TABLES.json',z);save(name.upper()+'_TIMING.json',dict(seconds=time.monotonic()-stage_start,base_generation_seconds=elapsed,n=n,nulls=nulls));clock(name+'_checkpoint');return rows,z

if __name__=='__main__':
 import sys
 if sys.argv[1]=='certify':certify()
 elif sys.argv[1]=='freeze':freeze_controls()
