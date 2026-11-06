"""Powered-only frozen Eye census, no displayed plaintext or selection."""
from wd1121_stage3 import *
from wd1121_minimize import *
def freeze():
 clock('stage4_freeze_before');power=read(R/'POWER1121.json');assert power['chosen'] and power['PRICED'];assert read(R/'CORE_CONTROLS1121.json')['status']=='PASS';assert read(R/'CORE_FAULT_CONTROLS1121.json')['status']=='PASS'
 files=['scripts/wd1121_common.py','scripts/wd1121_census.cpp','scripts/wd1121_solver.py','scripts/wd1121_models.py','scripts/wd1121_widen.py','scripts/wd1121_sources.py','scripts/wd1121_core_server.cpp','scripts/wd1121_minimize.py','scripts/wd1121_literal.cpp','scripts/wd1121_stage4.py']
 write(R/'FREEZE1121.json',dict(status='FROZEN_BEFORE_EYE_IMPORT',pairs=power['chosen'],cap_seconds=power['per_call_cap'],external_slot_seconds=power['external_slot_seconds'],workers=2,key_cap=KEY_CAP,Eye_null_seeds=list(range(1121300000,1121300004)),null_law='Pinned1084strictkernel: literalcopyspan/border/first49/forklocks, exactperbodyhistograms, no doubles,>=30changes, changedglobalequality; firstlawacceptedchildonly; infeasible children retainedasfailures.',packet_sha256=PACKET_SHA,framing='933/959;c0dropped',prior_all_nine_information='All1117whole-ciphertextemptycensuses and their15finalcores; labellinginvariant lengths/forks/mask/nodoubles; hiddenfamilies selectedtosatisfy thosecores. NoheldoutornewEye-structureclaim.',unexamined_prediction='Fullphysical compatibility of each poweredfrozenhiddenfamily with the entireEye packet; no Eye language or key fitting beforethisfreeze.',verdicts=dict(DEAD='COMPLETEandzero full(h,q,sigma)keys',OPEN='COMPLETEandnonzero full(h,q,sigma)keys',CAPPED='Any time/keycap:UNKNOWN,neverexcludeorselect'),core='Deletionminimal uniquephysicalfacts underallhiddenvalues; exact reusableoracle, then independentforwardliteralUNSATunder everyhiddenvalueand directSATwitnessforeachsingledeletion. Budget480sminimization+300sindependent perpair, subjecttoStage4deadline.',gate='Atmost2OPENpairs,fewestkeysfirst: fresh4plants4nulls,owner98%plusprovenequivalence. No Eye decode unless a fresh gate passes.',pins=[pin(f) for f in files],binaries=[pin(G/n) for n in ['census','core_server','literal']],owner_rule_sha256=read(R/'PINS1121.json')['owner_rule_sha256'],price=power['conservative_two_worker_price_seconds']))
 checkpoint('FREEZE1121 powered hidden rungs caps null seeds and Eye verdicts')
def load_eye_once():
 pushed(R/'FREEZE1121.json');assert not (R/'EYE_READ_STARTED1121.json').exists(),'SINGLE_EYE_IMPORT'
 write(R/'EYE_READ_STARTED1121.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),freeze=pin(R/'FREEZE1121.json'),source_reads=1))
 source=ROOT/'results/c1k1_eye_run_20261102/generated/EYE_INPUT.json'
 if source.exists():raw=source.read_bytes();assert hashlib.sha256(raw).hexdigest()==PACKET_SHA;ct=json.loads(raw)['ciphertext'];mode='Onefrozen933packetbytere ad'
 else:
  source=ROOT/'data/derived/messages.json';raw=source.read_bytes();assert hashlib.sha256(raw).hexdigest()=='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08';data=json.loads(raw)['messages'];ct=[data[n]['values'][1:] for n in ['east1','west1','east2','west2','east3','west3','east4','west4','east5']];mode='Onerawbytere adandexact933framing'
 st=structural(ct);assert st['lengths'] and st['forks']==36 and st['mask49'] and st['doubles']==0 and st['labels']==83
 p=G/'inputs/EYE1121.json';write(p,dict(ciphertext=ct));assert sha(p)==PACKET_SHA
 write(R/'EYE_INPUT_RECEIPT1121.json',dict(status='PASS',source=str(source.relative_to(ROOT)),source_sha256=hashlib.sha256(raw).hexdigest(),source_reads=1,mode=mode.replace('bytere ad','byte read'),packet=pin(p),framing='933/959;c0removed',structure=st,Eye_decode=False,plaintext_shown=False));return ct

def run():
 clock('stage4_before');pushed(R/'FREEZE1121.json');fr=read(R/'FREEZE1121.json')
 for p in fr['pins']+fr['binaries']:assert sha(ROOT/p['path'])==p['sha256']
 ct=load_eye_once();nulls=[]
 for i,seed in enumerate(fr['Eye_null_seeds']):
  try:child,cert=strict_null(ct,seed)
  except ValueError as e:child=None;cert=json.loads(str(e))
  except RuntimeError as e:child=None;cert=dict(status='NULL_BUILD_ATTEMPT_CAP',seed=seed,error=str(e),no_redraw=True)
  ip=G/f'inputs/EYE_null{i}_1121.json';cp=R/f'EYE_NULLCERT_{i}_1121.json';write(ip,dict(ciphertext=child,status=cert.get('status','CERTIFIED')));write(cp,cert);nulls.append(dict(i=i,seed=seed,input=pin(ip),certificate=pin(cp)))
 write(R/'EYE_NULL_INPUTS1121.json',dict(shared_across_pairs=True,nulls=nulls,sealed_before_census=True));checkpoint('stage4 seal single Eye import and four strict parent nulls')
 tasks=[]
 for p in fr['pairs']:
  for kind,i,x in [('Eye',-1,ct)]+[('null',r['i'],read(ROOT/r['input']['path'])['ciphertext']) for r in nulls]:tasks.append((p,kind,i,x))
 def call(task):
  p,kind,i,x=task;tag=f'EYE_{p["family"]}_{p["model"]}_{p["count"]}_{kind}{i}'
  if x is None:return dict(pair=p,kind=kind,i=i,status=read(ROOT/nulls[i]['input']['path'])['status'],keys=None,seconds=0)
  obj,c=solve_wide(p['model'],p['family'],p['count'],x,tag,cap=fr['cap_seconds'],score=False)
  return dict(pair=p,kind=kind,i=i,status=obj['status'],keys=obj['accepted_keys'],seconds=c['seconds'],call=c)
 calls=[]
 with ThreadPoolExecutor(max_workers=2) as pool:
  for c in pool.map(call,tasks):calls.append(c);write(G/'outputs/EYE_partial_calls1121.json',calls)
 write(R/'EYE_CALLS1121.json',dict(status='COMPLETE',calls=calls,Eye_decode=False,plaintext_shown=False));checkpoint('stage4 seal powered Eye and strict-null census counts')
 rows=[]
 for p in fr['pairs']:
  clock('stage4_pair_core_before',model=p['model'],family=p['family']);cc=[x for x in calls if (x['pair']['model'],x['pair']['family'])==(p['model'],p['family'])];ec=next(x for x in cc if x['kind']=='Eye');nc=[x for x in cc if x['kind']=='null'];verdict='DEAD' if ec['status']=='COMPLETE' and ec['keys']==0 else 'OPEN' if ec['status']=='COMPLETE' else 'CAPPED';core=None
  if verdict=='DEAD':
   left=10800-(dt.datetime.now(dt.timezone.utc)-START).total_seconds()
   if left>5:
    proof=minimize_wide(p['model'],p['family'],p['count'],ct,cap_total=min(480,left/2),literal_total=min(300,left/2));cp=R/f'CORE_{p["family"]}_{p["model"]}_1121.json';write(cp,proof);core=dict(status=proof['status'],facts=len(proof['facts']),receipt=pin(cp),seconds=proof['seconds'],type='joint_hidden_step_chart_bijection' if len(proof['facts'])>3 else 'small_physical_cycle_or_opposed_edge')
   else:core=dict(status='INCOMPLETE_STAGE4_TIME_LIMIT',remaining_stage4_seconds=left)
  complete=[x for x in nc if x['status']=='COMPLETE'];constructible=[x for x in nc if x['keys'] is not None];opens=sum(x['keys']>0 for x in complete)
  rows.append(dict(model=p['model'],family=p['family'],count=p['count'],bits=p['bits'],pair_index=p['pair_index'],verdict=verdict,keys=ec['keys'],census_status=ec['status'],seconds=ec['seconds'],call=ec.get('call'),nulls=nc,null_OPEN=opens,null_constructible=len(constructible),null_complete=len(complete),null_OPEN_rate=opens/len(constructible) if constructible else None,core=core,plaintext_shown=False,Eye_decode=False));write(R/'EYE_CENSUS1121.json',dict(status='IN_PROGRESS',rows=rows))
 write(R/'EYE_CENSUS1121.json',dict(status='COMPLETE',rows=rows,OPEN=[r for r in rows if r['verdict']=='OPEN'],DEAD=[r for r in rows if r['verdict']=='DEAD'],CAPPED=[r for r in rows if r['verdict']=='CAPPED'],Eye_decode=False,plaintext_shown=False,shared_null_packets=4))
 clock('stage4_complete',dead=sum(r['verdict']=='DEAD' for r in rows),open=sum(r['verdict']=='OPEN' for r in rows),capped=sum(r['verdict']=='CAPPED' for r in rows));checkpoint('stage4 Eye census verdicts independent hidden-step cores and null rates')
if __name__=='__main__':globals()[sys.argv[1]]()
