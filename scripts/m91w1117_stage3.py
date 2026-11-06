"""Frozen, powered-only Eye census. No Eye plaintext is displayed or selected."""
from m91w1117_sources import *
from m91w1117_solver import pushed
from m91w1117_core import *
def freeze():
 clock('stage3_freeze_before');p=read(R/'POWER1117.json');assert p['POWERED'] and p['PRICED']
 files=['scripts/m91w1117_census.cpp','scripts/m91w1117_solver.py','scripts/m91w1117_models.py','scripts/m91w1117_core.cpp','scripts/m91w1117_core.py','scripts/m91w1117_sources.py','scripts/m91w1117_stage3.py']
 write(R/'FREEZE1117.json',dict(status='FROZEN_BEFORE_EYE_ACCESS',recipes=p['POWERED'],recipe_order=p['POWERED'],cap_seconds=p['per_call_cap'],external_call_timeout=25,key_cap=2**20,passage_equations=False,charts_steps='Public fixed1114tables; no fitting.',Eye_null_seeds=list(range(1117300000,1117300004)),null_law='Unchanged1084strictblockkernel from1114, including literal spans/borders/first49/forks/histograms/no-doubles; first seed-law-accepted child only; no solver-output redraw.',census_verdicts=dict(DEAD='COMPLETE and zero full(q,sigma)keys',OPEN='COMPLETE and at least one full(q,sigma)key',CAPPED='Any time/storage cap; never excludes recipe or permits selection'),null_OPEN_rate='Number of constructible strictnull children with COMPLETE nonempty census divided by constructible children; caps/infeasible children separately.',core='Deletion-minimal unique physical edge/reset facts relative to fixed chart/step/bijection axioms; independent Python literal finite assignment enumeration must prove UNSAT and every singleton deletion must have a literal SAT witness. Deterministic chunk deletion then single deletion,180seconds native plus60seconds reference per recipe.',Eye_packet_sha256=PACKET_SHA,Eye_packet_source='Exact933generated/EYE_INPUT.json if present in this lane; otherwise one rawdata/derived/messages.json import with original c0removed and933checks. No other source search.',prior_all_nine_information='All sixteen recipes were selected to admit published whole-nine labelling-invariant facts, forks, first49mask, F/F2 and the certified core collection; clock49and public body charts are invented. This is an all-nine model census, not a new held-out test or discovered key law.',unexamined_prediction='Whether any complete legal(q,sigma)key exists for the entire frozen Eye packet under each powered fixed recipe. No Eye plaintext will be decoded/selected here.',long_request='Only if a capped census has a defensible measured extrapolation below40hours; no queue mutation.',no_decode_before_fresh_gate=True,pins=[pin(f) for f in files],binaries=[pin(G/'census'),pin(G/'core')],owner_rule_unchanged=True))
 checkpoint('FREEZE1117 powered recipes caps null seeds and Eye verdict rules')
def load_eye_once():
 pushed(R/'FREEZE1117.json');assert not (R/'EYE_READ_STARTED1117.json').exists(),'SINGLE_EYE_IMPORT'
 write(R/'EYE_READ_STARTED1117.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),freeze=pin(R/'FREEZE1117.json'),source_reads=1))
 source=ROOT/'results/c1k1_eye_run_20261102/generated/EYE_INPUT.json'
 if source.exists():
  raw=source.read_bytes();assert hashlib.sha256(raw).hexdigest()==PACKET_SHA;ct=json.loads(raw)['ciphertext'];mode='One frozen933packet byte read'
 else:
  source=ROOT/'data/derived/messages.json';raw=source.read_bytes();assert hashlib.sha256(raw).hexdigest()=='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
  data=json.loads(raw)['messages'];ct=[data[n]['values'][1:] for n in ['east1','west1','east2','west2','east3','west3','east4','west4','east5']];mode='One raw byte read and exact933framing'
 s=structural(ct);assert s['lengths'] and s['forks']==36 and s['mask49'] and s['doubles']==0 and s['labels']==83
 out=G/'inputs/EYE1117.json';write(out,dict(ciphertext=ct));assert sha(out)==PACKET_SHA
 write(R/'EYE_INPUT_RECEIPT1117.json',dict(status='PASS',source=str(source.relative_to(ROOT)),source_sha256=hashlib.sha256(raw).hexdigest(),source_reads=1,mode=mode,packet=pin(out),framing='933/959originalc1onward,dropc0',structure=s,selection_or_plaintext_display=False));return ct
def run():
 clock('stage3_before');fr=read(R/'FREEZE1117.json');pushed(R/'FREEZE1117.json')
 for p in fr['pins']+fr['binaries']:assert sha(ROOT/p['path'])==p['sha256']
 ct=load_eye_once();nulls=[]
 for i,seed in enumerate(fr['Eye_null_seeds']):
  try:child,cert=strict_null(ct,seed)
  except ValueError as e:child=None;cert=json.loads(str(e))
  except RuntimeError as e:child=None;cert=dict(status='NULL_BUILD_ATTEMPT_CAP',seed=seed,error=str(e),no_redraw=True)
  ip=G/f'inputs/EYE_null{i}_1117.json';cp=R/f'EYE_NULLCERT_{i}_1117.json';write(ip,dict(ciphertext=child,status=cert.get('status','CERTIFIED')));write(cp,cert);nulls.append(dict(i=i,seed=seed,input=pin(ip),certificate=pin(cp)))
 write(R/'EYE_NULL_INPUTS1117.json',dict(shared_across_recipes=True,nulls=nulls,sealed_before_census=True));checkpoint('stage3 seal Eye import and strict parent nulls before calls')
 rows=[]
 for m in fr['recipes']:
  clock('stage3_recipe_before',model=m);obj,call=solve(m,ct,f'EYE_{m}',cap=fr['cap_seconds'],score=False)
  verdict='DEAD' if obj['status']=='COMPLETE' and obj['accepted_keys']==0 else 'OPEN' if obj['status']=='COMPLETE' else 'CAPPED'
  core=None
  if verdict=='DEAD':
   proof=minimize(m,ct);cp=R/f'CORE_{m}_1117.json';write(cp,proof);core=dict(receipt=pin(cp),status=proof['status'],facts=len(proof['facts']),type=proof['type'],independent=proof['independent_literal']['status'])
  ncalls=[]
  for nr in nulls:
   x=read(ROOT/nr['input']['path'])
   if x['ciphertext'] is None:ncalls.append(dict(i=nr['i'],status=x['status'],keys=None,seconds=0));continue
   no,nc=solve(m,x['ciphertext'],f'EYE_{m}_null{nr["i"]}',cap=fr['cap_seconds'],score=False);ncalls.append(dict(i=nr['i'],status=no['status'],keys=no['accepted_keys'],seconds=nc['seconds'],call=nc))
  complete=[n for n in ncalls if n['status']=='COMPLETE'];constructible=[n for n in ncalls if n['keys'] is not None];opens=sum(n['keys']>0 for n in complete)
  row=dict(model=m,verdict=verdict,keys=obj['accepted_keys'],census_status=obj['status'],seconds=call['seconds'],call=call,core=core,nulls=ncalls,null_OPEN=opens,null_constructible=len(constructible),null_complete=len(complete),null_OPEN_rate=opens/len(constructible) if constructible else None,plaintext_shown=False,Eye_decode=False)
  rows.append(row);write(R/'EYE_CENSUS1117.json',dict(status='IN_PROGRESS',rows=rows,no_plaintext_display=True,Eye_decodes=0))
  clock('stage3_recipe_complete',model=m,verdict=verdict,keys=obj['accepted_keys'],core=core)
 write(R/'EYE_CENSUS1117.json',dict(status='COMPLETE',rows=rows,OPEN=[r['model'] for r in rows if r['verdict']=='OPEN'],DEAD=[r['model'] for r in rows if r['verdict']=='DEAD'],CAPPED=[r['model'] for r in rows if r['verdict']=='CAPPED'],no_plaintext_display=True,Eye_decodes=0,long_job_request=False))
 clock('stage3_complete',dead=sum(r['verdict']=='DEAD' for r in rows),open=sum(r['verdict']=='OPEN' for r in rows),capped=sum(r['verdict']=='CAPPED' for r in rows));checkpoint('stage3 powered Eye key censuses independent cores and matched null rates')
if __name__=='__main__':globals()[sys.argv[1]]()
