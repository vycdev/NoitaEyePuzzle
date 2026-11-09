"""Separately frozen owner gates and authorized actual puzzle legality calls."""
from m108_1216_engine import *
from m108_1216_sources import source_packet
def source_refresh():
 clock('reservation_refresh_before_gate');subprocess.run(['git','fetch','origin','main'],check=True)
 commit=subprocess.check_output(['git','rev-parse','origin/main'],text=True).strip();names=subprocess.check_output(['git','ls-tree','-r','--name-only',commit],text=True).splitlines();ids={x['book'] for x in read(R/'SOURCES1216.json')['books']};hits=[];meta=[]
 paths=[p for p in names if p.startswith('results/') and re.search(r'(?<!\d)12(?:0[4-9]|1[0-5])(?!\d)',p) and p.endswith('.json') and re.search(r'(?:^|_)RESERVATIONS?(?:\d|_|\.)',Path(p).name,re.I)]
 def visit(x,path):
  if isinstance(x,dict):
   if type(x.get('book')) in (int,str) and x['book'] in ids:hits.append(dict(path=path,book=x['book'],role=x.get('role')))
   for k,v in x.items():
    if not any(w in k.lower() for w in ('metadata','prior','excluded','inherited','conflict','hits','audit')):visit(v,path+'/'+k)
  elif isinstance(x,list):
   for j,v in enumerate(x):visit(v,path+'/'+str(j))
 for p in paths:
  raw=subprocess.check_output(['git','show',commit+':'+p]);visit(json.loads(raw),p);meta.append(dict(path=p,sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw)))
 dump('SOURCE_REFRESH1216',dict(utc=utc(),origin_commit=commit,status='PASS' if not hits else 'CONFLICT',hits=hits,metadata=meta,scope='Explicit book/work fields in the requested1204–1215 reservation metadata; no other-lane implementation/data. Postpilot, before fresh gate inputs.'))
 assert not hits,('SOURCE_RESERVATION_CONFLICT',hits)
def gate(d,pilot,not_after=None):
 from m108_1216_null import matched
 clock('stage4_gate_freeze:'+d['name']);slow=max(x['seconds'] for x in pilot['plants']);cap=8*slow
 dump('GATE_FREEZE1216_'+d['name'],dict(utc=utc(),host=d['name'],rung='R',cap_seconds=cap,slower_pilot=slow,cap_rule='Exactly8times slower successful pilot; equal caps all8cases',stage4_deadline=not_after.isoformat() if not_after else None,seeds=[1216500000+d['index']*100+j for j in range(4)],plants=['EN','EN','FI','FI'],nulls=4,rule='>=3/4plants>=1007/1027, residuals jointly certified by two independent complete legal reencryptions, recovered key exact every body, all4nulls completeUNSAT',solver=pin(ROOT/'scripts/m108_1216_solver.py'),model=pin(ROOT/'scripts/m108_1216_models.py'),pilot=pin(R/'PILOT1216.json')))
 checkpoint('stage4 fresh four plus four gate freeze '+d['name'])
 entries=[];answers={}
 for j,l in enumerate(('EN','EN','FI','FI')):
  seed=1216500000+d['index']*100+j;books=[x['book'] for x in read(R/'SOURCES1216.json')['books'] if x['language']==l and x['role']=='gate'];book=books[j%2];p,prov=source_packet(l,seed,book=book);k,s=draw(seed+9000000,d);ct=encode(d,k,s,p);tag=f'gate_{d["name"]}_{j}';ap=G/f'answers/{tag}.json';write(ap,dict(host=d,key=k,sigma=s,plaintext=p,ciphertext=ct,provenance=prov,book=book));answers[tag]=pin(ap);entries.append((tag,dict(host=d,ct=ct),cap))
  n=matched(ct,seed+10000);assert n['status']=='PASS';write(G/f'answers/{tag}_null_certificate.json',n['certificate']);entries.append((tag+'_null',dict(host=d,ct=n['ciphertext']),cap))
 dump('GATE_INPUT_SEAL1216_'+d['name'],dict(utc=utc(),answers=answers,input_hashes={tag:hashlib.sha256(json.dumps(spec,sort_keys=True).encode()).hexdigest() for tag,spec,c in entries}))
 outs=wave(entries,'gate_'+d['name'],not_after);dump('GATE_OUTPUT_SEAL1216_'+d['name'],dict(utc=utc(),outputs={t:pin(G/f'outputs/{t}.json') for t in outs},all_outputs_sealed_before_answers=True))
 grades=[];nulls=[]
 for tag,spec,c in entries:
  if tag.endswith('_null'):nulls.append(dict(tag=tag,status=outs[tag]['status'],seconds=outs[tag]['seconds']))
  else:grades.append(dict(tag=tag,**grade(outs[tag],d,read(ROOT/answers[tag]['path']),cap)))
 passed=sum(g['success'] for g in grades)>=3 and all(n['status']=='UNSAT' for n in nulls);incomplete=any(x['status'].startswith('UNRUN') for x in grades+nulls);rec=dict(name=d['name'],cap_seconds=cap,plants=grades,nulls=nulls,status='PASS' if passed else 'INCOMPLETE_TIME_LIMIT' if incomplete else 'FAIL',successes=sum(g['success'] for g in grades));dump('GATE1216_'+d['name'],rec);checkpoint('stage4 sealed gate verdict '+d['name']);return rec
def actual(d,stage,not_after=None):
 from m108_1216_root import load_packets
 clock('stage'+str(stage)+'_freeze:'+d['name']);cap=3600 if stage==4 else 1800
 prior=[p.name for p in R.glob('SEAL_Eye_'+d['name']+'*.json')];assert not prior,(d['name'],'ONE_EYE_CALL_ONLY',prior)
 contrast_pins=read(R/('CONTROLS1216_'+d['name']+'.json'))['contrasts'] if stage==4 else []
 # Pin existing seals without reading payloads; public actual payload import is
 # only after this concrete call freeze is committed and pushed.
 old=ROOT/'results/pfxsplit_1209_20261108';sealnames=['Eye_PFXWORD7']+[f'Eye_PFXWORD7_parent{j}' for j in range(4 if stage==4 else 2)]
 dump(('FREEZE1216_' if stage==4 else 'TAIL_FREEZE1216_')+d['name'],dict(utc=utc(),host=d['name'],stage=stage,rung='R' if stage==4 else 'exact legality, no plaintext/language objective',cap_seconds=cap,equal_caps=True,one_Eye_call=True,seals=[pin(old/f'SEAL_{n}.json') for n in sealnames],contrasts=contrast_pins,solver=pin(ROOT/'scripts/m108_1216_solver.py'),root=pin(ROOT/'scripts/m108_1216_root.py'),model=pin(ROOT/'scripts/m108_1216_models.py'),authorization='Owner taskStage5 exact legality' if stage==5 else 'Fresh owner gatePASS',prior_exposure='All9root screened as disclosed design selection; not held-out Eye evidence'))
 checkpoint('stage'+str(stage)+' frozen exact Eye and comparison calls '+d['name'])
 packets=load_packets(sealnames);entries=[('Eye_'+d['name'],dict(host=d,ct=packets[0][1]),cap)]
 for j in range(4 if stage==4 else 2):entries.append((f'Eye_{d["name"]}_parent{j}',dict(host=d,ct=packets[j+1][1]),cap))
 for j,c in enumerate(contrast_pins):
  a=read(ROOT/c['artifact']['path']);entries.append((f'Eye_{d["name"]}_contrast{j}',dict(host=d,ct=a['ciphertext']),cap))
 outs=wave(entries,('eye' if stage==4 else 'tail')+'_'+d['name'],not_after);rows=[]
 for tag,spec,c in entries:
  o=outs[tag];r=dict(tag=tag,status=o['status'],seconds=o['seconds'],cap_seconds=c,stage=stage)
  if o['status']=='SAT':
   assert independent(d,o['key'],o['sigma'],o['plaintext'])==spec['ct'];r.update(independent_reencryption=True,legal_complete_key=True,plaintext=[''.join(ABC[a] for a in row) for row in o['plaintext']]);print('SAT_TEXT',tag,flush=True)
   for text in r['plaintext']:print(text,flush=True)
  rows.append(r)
 dump(('EYE1216_' if stage==4 else 'TAIL1216_')+d['name'],dict(utc=utc(),name=d['name'],rows=rows,scope='CompleteUNSAT excludes only this frozen finite host/framing; CAPPED/UNRUN isUNKNOWN. Necessary root survival is not a legal source witness.'))
 checkpoint('stage'+str(stage)+' exact Eye and comparison receipts '+d['name']);return rows
def tail_batch(ds):
 """Freeze the whole finite tail first, then give each host one Eye slot.

The common queue avoids leaving a worker idle while a third comparison for a
host runs; all comparisons retain the same1800s cap as their Eye packet.
"""
 from m108_1216_root import load_packets
 if not ds:return []
 cap=1800;old=ROOT/'results/pfxsplit_1209_20261108';names=['Eye_PFXWORD7','Eye_PFXWORD7_parent0','Eye_PFXWORD7_parent1']
 dump('TAIL_FREEZE1216',dict(utc=utc(),hosts=[d['name'] for d in ds],rung='Exact legality; no supplied source, naming, crib, language score or plaintext prior',cap_seconds=cap,workers=2,one_Eye_call_each=True,controls=[pin(R/f'CONTROLS1216_{d["name"]}.json') for d in ds],
  queue='One Eye for each host in frozen proposal order, then parent0 for each, then parent1 for each; all equal1800s caps. Launch only if the full cap and25minute closeout fit the four-hour budget.',
  authorization='Explicit owner TASKStage5, including unpowered hosts',inputs=[pin(old/f'SEAL_{n}.json') for n in names],solver=pin(ROOT/'scripts/m108_1216_solver.py'),root=pin(ROOT/'scripts/m108_1216_root.py'),model=pin(ROOT/'scripts/m108_1216_models.py'),prior_exposure='Stage2 disclosed roots, not held-out Eye evidence'))
 checkpoint('stage5 batch freeze one exact Eye and two parents per eligible host')
 packets=load_packets(names);entries=[]
 for j in range(3):
  for d in ds:
   tag='Eye_'+d['name']+('' if j==0 else '_parent'+str(j-1));entries.append((tag,dict(host=d,ct=packets[j][1]),cap))
 outs=wave(entries,'tail1216');rows=[]
 for tag,spec,c in entries:
  o=outs[tag];r=dict(tag=tag,status=o['status'],seconds=o['seconds'],cap_seconds=c,stage=5)
  if o['status']=='SAT':
   d=spec['host'];assert independent(d,o['key'],o['sigma'],o['plaintext'])==spec['ct'];r.update(independent_reencryption=True,legal_complete_key=True,plaintext=[''.join(ABC[a] for a in row) for row in o['plaintext']]);print('SAT_TEXT',tag,flush=True)
   for text in r['plaintext']:print(text,flush=True)
  rows.append(r)
 dump('TAIL1216',dict(utc=utc(),rows=rows,scope='Exact finite-host exclusions only on completeUNSAT; caps and unrun casesUNKNOWN.'))
 checkpoint('stage5 batched exact Eye and parent legality receipts');return rows
def main():
 clock('stage4_start');source_refresh();ds=read(R/'HOSTS1216.json')['hosts'];pil=read(R/'PILOT1216.json');gates=[];actuals=[]
 strict=read(R/'STRICT_LABELLING1216.json');passed={r['name'] for r in strict['rows'] if r['status']=='PASS'};provisional=read(R/'ADMISSION1216.json')['admitted'];admitted=[n for n in provisional if n in passed]
 dump('ADMISSION_COMPLETION1216',dict(utc=utc(),provisional=provisional,admitted=admitted,withdrawn_pending_strict_witness=[n for n in provisional if n not in passed],retained=[n for n in read(R/'ROOT1216.json')['retained'] if n in admitted],strict_labelling=pin(R/'STRICT_LABELLING1216.json'),qualification='Initialrootselectionprecededcompletionofinheritedchi-squarethreshold;originalreceiptsretained.No newly promoted host or regraded language panel/pilot. Only fully qualified hosts proceed.'))
 # Six admitted hosts can require three30minute Eye waves. Reserve those90
 # minutes,25minutecloseout and5minutecontrol/I/Omargin inside the same4hours.
 # This allocation is frozen before any new gate plant is generated; it never
 # changes a case cap or converts an unrun control into a gate failure/success.
 stage4_deadline=DEADLINE-dt.timedelta(minutes=120)
 dump('STAGE4_BUDGET1216',dict(utc=utc(),stage4_deadline=stage4_deadline.isoformat(),reserved_seconds=7200,reason='Within4hourcap, reserve90minutes for one1800sEyelegalityslot per6admittedhosts at2workers,25minutecloseout and5minutequalification/I/Omargin; parents use remaining tail slots. Fullcall caps are never shortened.',PASS_priority='A completed fresh gatePASS releases the tail reservation for its authorized3600sEyeR/comparisons; a qualified recovery attempt has priority over ungated legality calls.',no_gate_inputs_yet=True))
 checkpoint('stage4 budget freeze reserves mandatory actual Eye tail slots')
 ordered=sorted(pil['rows'],key=lambda p:(max((x['seconds'] for x in p['plants']),default=float('inf')) if p['POWERED'] else float('inf'),NAMES.index(p['name'])))
 dump('GATE_QUEUE1216',dict(utc=utc(),order=[p['name'] for p in ordered if p['POWERED']],rule='Ascend the predeclared8xslowerpilot gatecap, then frozen proposalorder; prioritize completing a whole gate and Eye call within the remaining budget. No model/scorer/source change.'))
 for p in ordered:
  if not p['POWERED'] or p['name'] not in admitted:continue
  d=next(d for d in ds if d['name']==p['name']);g=gate(d,p,stage4_deadline);gates.append(g)
  if g['status']=='PASS':actuals.extend(actual(d,4))
 dump('STAGE4_1216',dict(utc=utc(),gates=gates,actual_calls=actuals,POWERED=pil['POWERED']));checkpoint('stage4 gate and authorized recovery stage complete')
 clock('stage5_start');root=read(R/'ROOT1216.json');tail=[]
 eligible=[d for d in ds if d['name'] in admitted and not (R/f'SEAL_Eye_{d["name"]}.json').exists()]
 from m108_1216_stage3 import controls
 supplemental=[]
 for d in eligible:
  if not (R/f'CONTROLS1216_{d["name"]}.json').exists():
   clock('stage5_supplemental_controls:'+d['name']);c=controls(d);supplemental.append(dict(name=d['name'],status=c['status'],reduced_sets=12));print('TAIL_CONTROLS',d['name'],c['status'],flush=True)
 dump('TAIL_CONTROLS1216',dict(utc=utc(),rows=supplemental,scope='Unretained admitted hosts receive the same12reduced oracles/full-key/fault/mutant/legal-contrast qualification before any exact Eye call'))
 if (DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()>=1800+1500:tail=tail_batch(eligible)
 done={x['tag'][4:] for x in actuals+tail if '_parent' not in x['tag'] and '_contrast' not in x['tag'] and x['status']!='UNRUN_TIME_LIMIT'}
 unrun=[n for n in admitted if n not in done]
 dump('STAGE5_1216',dict(utc=utc(),rows=tail,admitted_hosts_without_Eye_call=unrun,eligible_unretained_root_screen='All admitted and eligible hosts already root-screened inStage2; no repeat exposure needed',time_limit_seconds=14400,absorbing_tail_end='Queue exhausted' if not unrun else 'Cannot launch full1800s call and reserve25min closeout under four-hour cap'))
 dump('REQUEST_DRAFT_1216',dict(utc=utc(),submitted=False,long_job=False,reason='No long job authorized; any unresolved exact legality caps remainUNKNOWN',hosts_needing_more=[r['tag'] for r in actuals+tail if r['status']=='CAPPED']))
 checkpoint('stage5 absorbing legality tail and unsubmitted request draft')
if __name__=='__main__':main()
