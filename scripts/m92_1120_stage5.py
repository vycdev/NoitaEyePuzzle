"""Powered-only frozen Eye census, with plaintext output suppressed."""
from m92_1120_sources import *
from m92_1120_core import *
from m92_1120_stage1 import check
from m92_1120_solver import pushed

def freeze():
 clock('stage5_freeze_before');p=read(R/'POWER1120.json');assert p['POWERED'] and p['PRICED'];assert read(R/'COUNT_CONTROLS1120.json')['status']=='PASS'
 files=['common.py','models.py','measure.py','solver.py','sources.py','isoinv.py','count.cpp','core.cpp','core.py','literal.cpp','cert.cpp','stage5.py']
 write(R/'FREEZE1120.json',dict(status='FROZEN_BEFORE_EYE_IMPORT',designs=p['POWERED'],cap_seconds=40,external_call_timeout=45,key_cap=2**20,null_seeds=list(range(1120300000,1120300004)),null_law='Unchanged1084strictblocknulls: first49mask/forks/histograms/all original detected spans and borders/no doubles fixed,>=30changedcells and changed global equality. First law-accepted child, no outcome redraw. Infeasible counts failure.',verdicts=dict(DEAD='COMPLETE zero keys',OPEN='COMPLETE nonzero keys',CAPPED='Any census cap, never an exclusion'),census_output='Countonly: full reset/naming fields streamed, plaintext fields and SELECTOR disabled. No plaintext shown before a fresh gate pass.',core_proof='All unique physical transition/reset facts; chunk deletions then monotone one-pass single deletion. Every retained fact needs a checked SAT witness after deletion, and the whole core needs independent forward-chart literal enumeration UNSAT. Core proof allowance uses remaining Stage5time, initially900seconds/design; any unfinished proof retains UNKNOWN certification.',core_call_caps=[2,10,45,120],core_initial_allowance_seconds=900,stage5_deadline_awake=11100,packet_sha256=PACKET_SHA,packet_source='One frozen results/c1k1_eye_run_20261102/generated/EYE_INPUT.json read, else exact data/derived/messages.json933framing. No other discovery.',unexamined_prediction='Existence of any full key for the entire933Eye packet under each POWERED fixed codebook/chart. Prior all-nine invariant/core exposure is disclosed; this is not held-out evidence.',gate='At most two EyeOPEN designs, fewestkeysfirst: frozen fresh4plant/4strictnull design-hidden gate using1120400000+100*d+case and1120450000+100*d+case;>=3/4 at>=98%with legal ciphertext-equivalence and exact reencryption, no readable nulls. Only then one frozen Eye SELECTOR1076decode per passing design.',long_request='Draft only for a CAPPED census with defensible complete price under40hours; no queue mutation.',pins=[pin('scripts/m92_1120_'+f) for f in files],binaries=[pin(G/f) for f in ['count','core','literal','cert']],POWER=pin(R/'POWER1120.json'),prior_core_screen=pin(R/'PROPOSALS1120.json'),owner_rule_unchanged=True))
 checkpoint('FREEZE1120 powered designs caps strict-null seeds and no-text Eye census')
def load_eye_once():
 pushed(R/'FREEZE1120.json');assert not (R/'EYE_READ_STARTED1120.json').exists(),'SINGLE_EYE_IMPORT'
 write(R/'EYE_READ_STARTED1120.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),freeze=pin(R/'FREEZE1120.json'),source_reads=1))
 source=ROOT/'results/c1k1_eye_run_20261102/generated/EYE_INPUT.json'
 if source.exists():
  raw=source.read_bytes();assert hashlib.sha256(raw).hexdigest()==PACKET_SHA;ct=json.loads(raw)['ciphertext'];mode='One frozen933packet byte read'
 else:
  source=ROOT/'data/derived/messages.json';raw=source.read_bytes();assert hashlib.sha256(raw).hexdigest()=='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
  data=json.loads(raw)['messages'];ct=[data[n]['values'][1:] for n in ['east1','west1','east2','west2','east3','west3','east4','west4','east5']];mode='One raw read plus933framing'
 s=structural(ct);assert s['lengths'] and s['forks']==36 and s['mask49'] and s['doubles']==0 and s['labels']==83
 out=G/'inputs/EYE1120.json';write(out,dict(ciphertext=ct));assert sha(out)==PACKET_SHA
 write(R/'EYE_INPUT_RECEIPT1120.json',dict(status='PASS',source=str(source.relative_to(ROOT)),source_sha256=hashlib.sha256(raw).hexdigest(),source_reads=1,packet=pin(out),mode=mode,structure=s,plaintext_shown=False));return ct

def coreproof(m,ct,allowance):
 began=time.monotonic();facts=physical_facts(ct);original=len(facts);calls=[];necessary={};caps=[2,10,45,120]
 def call(fs,cap=2,engine='cert'):
  remaining=allowance-(time.monotonic()-began)
  if remaining<.1:return dict(status='CAPPED',nodes=0,seconds=0)
  o=check(m,fs,engine,cap=min(cap,remaining));calls.append(dict(engine=engine,facts=len(fs),status=o['status'],nodes=o['nodes'],seconds=o['seconds']));return o
 root=call(facts,10);assert root['status']=='UNSAT',('CORE_ROOT',m,root)
 # Chunk deletion quickly finds a small unsatisfiable subset, with no assertion
 # that a capped trial is satisfiable. Then monotonic singleton deletion.
 gran=2
 while len(facts)>2 and time.monotonic()-began<allowance*.35:
  size=math.ceil(len(facts)/gran);changed=False
  for off in range(0,len(facts),size):
   sub=facts[:off]+facts[off+size:];o=call(sub,1)
   if o['status']=='UNSAT':facts=sub;gran=max(2,gran-1);changed=True;break
  if not changed:
   if gran>=min(len(facts),16):break
   gran=min(len(facts),gran*2)
 for cap in caps:
  for f in facts.copy():
   if f['id'] in necessary:continue
   if time.monotonic()-began>=allowance-45:break
   sub=[g for g in facts if g['id']!=f['id']];o=call(sub,cap)
   if o['status']=='UNSAT':facts=sub
   elif o['status']=='SAT':necessary[f['id']]=o['assignment']
   write(G/f'core_progress_{m}.json',dict(facts=facts,necessary=necessary,calls=calls,seconds=time.monotonic()-began))
  print('CORE',m,'facts',len(facts),'necessary',sum(f['id'] in necessary for f in facts),'seconds',round(time.monotonic()-began,3),flush=True)
  if all(f['id'] in necessary for f in facts):break
 ind=call(facts,max(1,allowance-(time.monotonic()-began)),'literal')
 nec=[dict(deleted_id=f['id'],assignment=necessary[f['id']]) for f in facts if f['id'] in necessary]
 for v in nec:assert literal_witness(m,[f for f in facts if f['id']!=v['deleted_id']],v['assignment'])
 minimal=ind['status']=='UNSAT' and len(nec)==len(facts)
 return dict(status='DELETION_MINIMAL_CERTIFIED' if minimal else 'UNSAT_CORE_PARTIAL_CERTIFICATION',facts=facts,original_facts=original,necessity=nec,independent_literal=ind,checks=calls,seconds=time.monotonic()-began,type='joint_physical_step_chart_bijection'+('_reset' if any(f['edge'][0]==83 for f in facts) else ''),scope='Minimal relative to fixed codebook/chart/injective naming background axioms. Each fact is one unique observed transition/context. Separate core satisfaction in Stage2does not imply satisfaction of this new conjunction.')
def run():
 clock('stage5_before');fr=read(R/'FREEZE1120.json');pushed(R/'FREEZE1120.json')
 for p in fr['pins']+fr['binaries']:assert sha(ROOT/p['path'])==p['sha256']
 ct=load_eye_once();nulls=[]
 for i,seed in enumerate(fr['null_seeds']):
  try:child,cert=strict_null(ct,seed)
  except ValueError as e:child=None;cert=json.loads(str(e))
  except RuntimeError as e:child=None;cert=dict(status='NULL_BUILD_ATTEMPT_CAP',seed=seed,error=str(e),no_redraw=True)
  ip=G/f'inputs/EYE_null{i}_1120.json';cp=R/f'EYE_NULLCERT_{i}_1120.json';write(ip,dict(ciphertext=child,status=cert.get('status','CERTIFIED')));write(cp,cert);nulls.append(dict(i=i,seed=seed,input=pin(ip),certificate=pin(cp)))
 write(R/'EYE_NULL_INPUTS1120.json',dict(nulls=nulls,shared_across_designs=True,sealed_before_calls=True));checkpoint('stage5 seal single Eye import and four shared strict parent nulls')
 rows=[]
 for m in fr['designs']:
  clock('stage5_design_before',model=m);o,c=solve(m,ct,f'EYE_{m}',cap=fr['cap_seconds'],count_only=True);assert not o.get('selected') and not o['witnesses'];verdict='DEAD' if o['status']=='COMPLETE' and o['accepted_keys']==0 else 'OPEN' if o['status']=='COMPLETE' else 'CAPPED'
  ns=[]
  for nr in nulls:
   x=read(ROOT/nr['input']['path'])
   if x['ciphertext'] is None:ns.append(dict(i=nr['i'],status=x['status'],keys=None));continue
   no,nc=solve(m,x['ciphertext'],f'EYE_{m}_null{nr["i"]}',cap=fr['cap_seconds'],count_only=True);ns.append(dict(i=nr['i'],status=no['status'],keys=no['accepted_keys'],call=nc))
  row=dict(model=m,verdict=verdict,keys=o['accepted_keys'],status=o['status'],call=c,nulls=ns,null_OPEN=sum(n['status']=='COMPLETE' and n['keys']>0 for n in ns),null_constructible=sum(n['keys'] is not None for n in ns),plaintext_shown=False,Eye_decode=False)
  row['null_OPEN_rate']=row['null_OPEN']/row['null_constructible'] if row['null_constructible'] else None
  if verdict=='DEAD':
   remaining=11100-(dt.datetime.now(dt.timezone.utc)-START).total_seconds();allow=min(900,max(60,remaining/(len(fr['designs'])-len(rows))-30));proof=coreproof(m,ct,allow);cp=R/f'CORE_{m}_1120.json';write(cp,proof);row['core']=dict(receipt=pin(cp),status=proof['status'],facts=len(proof['facts']),type=proof['type'],independent=proof['independent_literal']['status'])
  rows.append(row);write(R/'EYE_CENSUS1120.json',dict(status='IN_PROGRESS',rows=rows,no_plaintext_display=True,Eye_decodes=0));clock('stage5_design_complete',model=m,verdict=verdict,keys=o['accepted_keys'],core=row.get('core'))
 write(R/'EYE_CENSUS1120.json',dict(status='COMPLETE',rows=rows,OPEN=[r['model'] for r in rows if r['verdict']=='OPEN'],DEAD=[r['model'] for r in rows if r['verdict']=='DEAD'],CAPPED=[r['model'] for r in rows if r['verdict']=='CAPPED'],no_plaintext_display=True,Eye_decodes=0,REQUEST_DRAFT_1120_READY=False))
 clock('stage5_complete',dead=sum(r['verdict']=='DEAD' for r in rows),open=sum(r['verdict']=='OPEN' for r in rows),capped=sum(r['verdict']=='CAPPED' for r in rows));checkpoint('stage5 complete Eye censuses null rates and independent minimal cores')
if __name__=='__main__':globals()[sys.argv[1]]()
