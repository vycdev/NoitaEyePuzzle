"""Sealed synthetic pilots and owner gates; no Eye file is opened here."""
from sd1151_backtrack import *
from sd1151_consumer import consumer
from sd1151_reference import reference,verify
from sd1151_nulls import strict_null
import sd1151_readability as lm
SOURCE_CAP=60;SOLVER_CAP=15

def seal(paths,target,**kw):
 write(target,dict(files=[pin(p) for p in paths],utc=dt.datetime.now(dt.timezone.utc).isoformat(),**kw))

def held_key_proof(name,key):
 if not name.startswith('CK_'):return None
 v=name[3:];B=PD['bank'](0)
 if v=='CT_FIRST' and (-key[0])%83 not in B:return dict(status='EXACT_UNSAT_FIXED_KEY_G_FREE',reason='Common first source letters force the first emitted glyph0, but this key has no A27preimage for0at opening dial0.',key_feasibility_probability='27/83',key_conditioning_bits=-math.log2(27/83))
 if v=='CT_LAST':
  for b in range(8):
   p=(L[b]-1-[54,57,60,50,52,54,56,58,60][b])%49;target=PD['chart'](b).index(0)
   if (target-key[p])%83 not in B:return dict(status='EXACT_UNSAT_FIXED_KEY_G_FREE',reason='Common source openings force every preceding final ciphertext0; this body-final dial has no A27preimage for0.',body=b,dial=p,key_feasibility_probability='(27/83)^8',key_conditioning_bits=-8*math.log2(27/83))
 if v in ('ROTATE_LENGTH','PT_REPLAY','CT_REPLAY_ONE'):
  shifts=[0]+[(sum(L[:b]) if v=='ROTATE_LENGTH' else L[b-1] if v=='PT_REPLAY' else 1)%49 for b in range(1,9)]
  cells=[(i,j,t) for i,j,f in TREE for t in range(f)]+[(0,1,t) for t,e in enumerate(MASK) if e]
  for i,j,t in cells:
   p=(t+shifts[i])%49;q=(t+shifts[j])%49
   if key[p]!=key[q]:return dict(status='EXACT_UNSAT_FIXED_KEY_G_FREE',reason='An equal source opening/mask cell would require two different paid dial values to agree.',bodies=[i,j],clock=t,dials=[p,q])
 return None

def build_plant(name,seed,bid,path):
 tick=time.monotonic();key=draw(name,seed);attempts=[];truth_path=G/'answers'/path.name;write(truth_path,dict(name=name,seed=seed,book=bid,key=key,status='KEY_DRAWN_BEFORE_CONSTRUCTION'))
 proof=held_key_proof(name,key)
 if proof:return dict(status='WALL',where='EXACT_UNSAT_HELD_KEY',seed=seed,book=bid,answer_seal=pin(truth_path),source_seconds=time.monotonic()-tick,source_attempts=[],proof=proof,qualification='A certified impossible held-key source draw; no key redraw and no whole-design rejection.')
 for restart in range(12):
  left=SOURCE_CAP-(time.monotonic()-tick)
  if left<=0:break
  z,r=construct(name,key,[bid],seconds=min(15,left),seed=seed+100000000+restart,leaf_limit=4);attempts.append(r)
  if z:
   verify(z);write(truth_path,z|dict(seed=seed,book=bid,source_attempts=attempts));write(path,dict(name=name,ciphertext=z['ciphertext']));return dict(status='BUILT',seed=seed,book=bid,input=pin(path),answer_seal=pin(truth_path),source_seconds=time.monotonic()-tick,source_attempts=attempts)
 return dict(status='WALL',where='SOURCE_CONSTRUCTION',seed=seed,book=bid,answer_seal=pin(truth_path),source_seconds=time.monotonic()-tick,source_attempts=attempts,qualification='The uniform key was drawn once and never replaced. The capped source query supplies no impossible-design claim.')

def prepare_workspace():
 import shutil
 work=G/'solver_workspace';wg=work/'generated/sd1151';wp=wg/'pinned'
 own=['common','models','sourcesat','backtrack','consumer','linear','reference','nulls','readability','power']
 files=[]
 for stem in own:
  src=ROOT/f'scripts/sd1151_{stem}.py';dst=work/'scripts'/src.name;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst);files.append(pin(dst))
 for stem in ('matching','metrics'):
  src=ROOT/f'scripts/sd1151_{stem}.cpp';dst=work/'scripts'/src.name;shutil.copy2(src,dst);files.append(pin(dst))
 refs=['scripts/m97_1149_models.py','scripts/pd1143_models.py','scripts/pd1143_drive_models.py','scripts/m81_1054_model.py','scripts/cy1135_measure.py','scripts/rt1065_native.cpp','scripts/m97_1149_verify.py','scripts/ck1144_models.py','scripts/m86_1084_nulls.py','scripts/fs1076_readability.py','scripts/m74g_1014_v3.py','results/free_select_1076_20261105/SCORER1076.json','results/phasedrive_1143_20261106/PROPOSALS_DRIVE1143.json']
 for path in refs:
  src=pinned_extra(path);dst=wp/path;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst);files.append(pin(dst))
 for bid in (11,84):
  dst=wg/f'books/TRAIN{bid}.txt';dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(G/f'books/TRAIN{bid}.txt',dst);files.append(pin(dst))
 for lib in ('matching.dylib','metrics.dylib'):
  if (G/lib).exists():shutil.copy2(G/lib,wg/lib);files.append(pin(wg/lib))
 return dict(path=str(work.relative_to(ROOT)),files=files,qualification='Only frozen code, public training/scorer references and the current ciphertext input are exported. Evaluator answers remain outside this solver workspace. Frozen standalone code receives no case seed, case book, key or answer packet. This is a data-flow boundary, without OS-enforced secrecy or independent-human blinding.')

def standalone(inp,out):
 import shutil
 tick=time.monotonic();work=G/'solver_workspace';ip=work/'input.json';op=work/'output.json';shutil.copyfile(inp,ip)
 if op.exists():op.unlink()
 try:
  proc=subprocess.run([PY,str(work/'scripts/sd1151_power.py'),'consume',str(ip),str(op)],cwd=work,timeout=SOLVER_CAP+8,capture_output=True,text=True)
  if proc.returncode:write(out,dict(status='WALL',complete=False,error=proc.stderr[-2000:],seconds=time.monotonic()-tick))
  else:shutil.copyfile(op,out)
 except subprocess.TimeoutExpired:write(out,dict(status='WALL',complete=False,where='OWN_CHILD_WATCHDOG',seconds=time.monotonic()-tick))
 return read(out)

def grade(name,truth,out,ct):
 if out['status']!='SAT':return dict(status=out['status'],correct=None,total=1027,pass_owner=False)
 key=out['key'];pt=out['plaintext'];assert reference(name,key,pt)==ct;assert encode(name,key,pt)==ct
 correct=sum(a==b for rr,ss in zip(pt,truth['plaintext']) for a,b in zip(rr,ss));residuals=[dict(body=b,clock=t,planted=a,recovered=c) for b,(rr,ss) in enumerate(zip(truth['plaintext'],pt)) for t,(a,c) in enumerate(zip(rr,ss)) if a!=c]
 assert reference(name,truth['key'],truth['plaintext'])==ct
 return dict(status='SAT',correct=correct,total=1027,pass_owner=correct>=math.ceil(.98*1027),ciphertext_equivalence_certified=True,residual_count=len(residuals),residuals=residuals,certificate='Both complete legal keys independently re-encrypt their complete plaintexts to this exact ciphertext. Therefore every residual belongs to the same ciphertext-equivalence class; any nontrivial residual itself proves the class is nontrivial.',A27_v3=lm.score(pt))

def draft(name,reason,where,measured,proof=None):
 p=R/'REQUEST_DRAFT_1151_READY.json';doc=read(p) if p.exists() else dict(status='UNSUBMITTED',requests=[])
 doc['requests'].append(dict(id=name,reason=reason,where=where,measured_seconds=measured,fixed_key_certificate=proof,proposed_next_budget=dict(numerical_workers=1,source_seconds_per_case=0 if where=='EXACT_UNSAT_HELD_KEY' else 120,solver_seconds_per_case=0 if where=='EXACT_UNSAT_HELD_KEY' else 60,additional_case_seconds=0 if where=='EXACT_UNSAT_HELD_KEY' else 180),estimated_additional_worker_minutes=0 if where=='EXACT_UNSAT_HELD_KEY' else 3,submitted=False,qualification='A priced local draft only. No request was sent, no gate credit and no model rejection.'))
 write(p,doc)

def cohort(name,index,gate=False):
 role='gate' if gate else 'pilot';count=4 if gate else 2;books=read(R/'SOURCESAT_SPEC1151.json')['gate_book_ids' if gate else 'pilot_book_ids'];base=1151400000 if gate else 1151100000+100*index;nullbase=1151450000 if gate else 1151150000+100*index;receipts=[];inputs=[];truths=[]
 for case in range(count):
  clock('stage4_'+role+'_plant_before',id=name,case=case);p=G/f'inputs/{name}_{role}_{case}.json';r=build_plant(name,base+case,books[case%len(books)],p);receipts.append(r)
  if r['status']=='WALL':
   draft(name,'The held uniform key is certified incompatible with the source contract; more CPU cannot repair this draw.' if r.get('proof') else 'Held-key natural-window constructor exhausted its frozen cap.',r['where'],r['source_seconds'],proof=r.get('proof'));write(R/f'{name}_{role.upper()}_SOURCE_WALL1151.json',dict(receipts=receipts));return dict(id=name,status='WALL',where=r['where'],cases=receipts,correct_counts=[],outputs_sealed=False)
  inputs.append(p);truths.append(G/'answers'/p.name)
 null_inputs=[];null_receipts=[];parent=read(inputs[0])['ciphertext']
 for case in range(4):
  try:child,cert=strict_null(parent,nullbase+case)
  except Exception as e:
   draft(name,str(e),'STRICT_NULL_CONSTRUCTION',0);return dict(id=name,status='WALL',where='STRICT_NULL_CONSTRUCTION',cases=receipts,error=str(e),correct_counts=[],outputs_sealed=False)
  p=G/f'inputs/{name}_{role}_null{case}.json';write(p,dict(name=name,ciphertext=child));null_inputs.append(p);null_receipts.append(cert)
 seal(inputs+null_inputs,R/f'{name}_{role.upper()}_INPUT_SEAL1151.json',role=role,id=name,seeds=list(range(base,base+count)),null_seeds=list(range(nullbase,nullbase+4)),truth_files_sealed=[pin(p) for p in truths]);checkpoint(f'stage4 {name} {role} input seal before standalone solve')
 outputs=[];outpaths=[];first_wall=False
 for j,p in enumerate(inputs+null_inputs):
  out=G/f'outputs/{p.name}';outpaths.append(out)
  if first_wall:write(out,dict(status='NOT_RUN_FIRST_PLANT_WALL',complete=False));outputs.append(read(out));continue
  z=standalone(p,out);outputs.append(z)
  if j==0 and z['status']=='WALL':first_wall=True;draft(name,'First standalone plant consumer hit its frozen cap.','CONSUMER',z.get('seconds',SOLVER_CAP))
 seal(outpaths,R/f'{name}_{role.upper()}_OUTPUT_SEAL1151.json',role=role,id=name,before_grading=True);checkpoint(f'stage4 {name} {role} output seal before answer grading')
 if first_wall:return dict(id=name,status='WALL',where='CONSUMER',cases=receipts,correct_counts=[],outputs_sealed=True)
 grades=[grade(name,read(tp),out,read(ip)['ciphertext']) for tp,ip,out in zip(truths,inputs,outputs[:count])];nulls=[]
 for case,z in enumerate(outputs[count:]):
  if z['status']=='SAT':
   ct=read(null_inputs[case])['ciphertext'];assert reference(name,z['key'],z['plaintext'])==ct;f=lm.score(z['plaintext']);nulls.append(dict(status='SAT',A27_v3=f,readable=bool(f['accepted_v3'])))
  else:nulls.append(dict(status=z['status'],readable=False if z['status']=='UNSAT' else None))
 passed=sum(g['pass_owner'] for g in grades);null_ok=all(z['readable'] is False for z in nulls);threshold=3 if gate else 2;ok=passed>=threshold and null_ok and all(g['status']=='SAT' for g in grades)
 result=dict(id=name,status=('GATE_PASS' if gate else 'FULL_POWERED') if ok else ('GATE_FAIL' if gate else 'NOT_FULL_POWERED'),correct_counts=[g['correct'] for g in grades],owner_passes=passed,threshold=threshold,nulls=nulls,grades=grades,cases=receipts,null_receipts=null_receipts,outputs_sealed=True,marginal=gate and passed==3,source_cap=SOURCE_CAP,solver_cap=SOLVER_CAP)
 write(R/f'{name}_{role.upper()}_GRADE1151.json',result);return result

def freeze():
 clock('stage4_before');assert read(R/'CONSUMER_CONTROLS1151.json')['status']=='PASS';lm.prepare();workspace=prepare_workspace();ad=read(R/'ADMISSION1151.json');names=ad['selected']
 write(R/'POWER_FREEZE1151.json',dict(status='FROZEN_BEFORE_PLANTS',models=names,solver_workspace=workspace,source_grammar=GRAMMAR,source='Held uniform key drawn before construction; exact backtracking over all declared natural windows, with up to12seeded witness restarts inside60elapsed seconds. No key redraw. First source/consumer WALL stops that design.',pilot=dict(plants=2,seed='1151100000+100*scopeindex+case0/1',null='1151150000+100*scopeindex+case0..3',success='2/2 >=98% plus exact ciphertext-equivalence certificates and both literal re-encryptions; all4strictnulls unreadable; unique plaintext implies exact.'),gate=dict(plants=4,seeds=list(range(1151400000,1151400004)),null_seeds=list(range(1151450000,1151450004)),success='>=3/4 >=98% plus certified equivalence of every residual; all4strictnulls unreadable. Exactly3/4is marked marginal.'),solver='FullA27physical legality, no supplied key or source answer; canonical deterministic first legal key. Source-copy geometry is a plant-builder prior and is not imposed by the full-legality consumer.',null='Unchanged1084strict block shuffle of the first plant; preserves every detected parent span/border, all36forks, first49E1/W1mask, exact per-body histograms and no doubles; >=30changes and changed global equality. Four correlated nulls, no exchangeability claim.',source_cap_seconds=SOURCE_CAP,solver_cap_seconds=SOLVER_CAP,standalone_watchdog_seconds=SOLVER_CAP+8,code=[pin(p) for p in (ROOT/'scripts').glob('sd1151_*') if p.suffix in ('.py','.cpp')],blinding='Separate input/answer/output paths and standalone solver processes; inputs sealed/pushed before solve, all outputs sealed/pushed before grading. Same executor procedural separation, no OS secrecy or independent-human blinding claim.',Eye_imports=0))
 checkpoint('stage4 freeze source solver nulls budgets and owner rule before fresh plants')
 return names

def main():
 names=freeze();scope=read(R/'SOURCESAT_SPEC1151.json')['scope_order'];pilots=[];gates=[]
 for name in names:
  p=cohort(name,scope.index(name));pilots.append(p);write(R/'PILOT1151.json',dict(rows=pilots))
  if p['status']=='FULL_POWERED':gates.append(cohort(name,scope.index(name),True));write(R/'OWNER_GATE1151.json',dict(rows=gates))
 write(R/'OWNER_GATE1151.json',dict(rows=gates));clock('stage4_complete',pilots=len(pilots),powered=sum(p['status']=='FULL_POWERED' for p in pilots),gates=len(gates),passed=sum(p['status']=='GATE_PASS' for p in gates));checkpoint('stage4 pilots owner gates and first-wall request drafts')
if __name__=='__main__':
 if len(sys.argv)>1 and sys.argv[1]=='consume':
  inp=read(sys.argv[2]);z=consumer(inp['name'],inp['ciphertext'],float(sys.argv[4]) if len(sys.argv)>4 else SOLVER_CAP);write(sys.argv[3],z)
 else:main()
