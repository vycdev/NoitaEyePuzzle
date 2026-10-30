"""Frozen pilot, 8+4 fresh cohort, output seal, independent replay, report."""
import datetime,hashlib,json,os,sys,time
from pathlib import Path
from pipeline418 import (R,clock,generate,packet_path,answer_path,output_path,read,save,
 seals,verify_seal,null,run,catalogue_paths,grade,grade_null,regenerate,canonical,text_report,replay_certificate,rebuild_native)
from finalizer418 import PLANTS,NULLS,finalize

CODE=['pipeline418.py','campaign418.py','physical418.py','finalizer418.py','solver418.py','rehearsal418.py','rehearsal_replay418.py','preflight418.py','fault_controls418.py','finite418.py','endpoint418.py','precheck418.py','test_finalizer418.py','SOURCE_MANIFEST.json','V4_PROTOCOL.json']
CODE += [str(p.relative_to(R)) for p in sorted((R/'source').iterdir()) if p.is_file()]
CODE += ['generated/search349']

def hash_file(p):return hashlib.sha256((R/p).read_bytes()).hexdigest()
def freeze():
 for name in ['PRECHECK.json','FINALIZER_CONTROL.json','FINITE_CONTROLS.json','ENDPOINT_CONTROL.json','FAULT_CONTROLS.json','REHEARSAL.json','PREFLIGHT418.json']:
  if json.loads((R/name).read_text())['status']!='PASS':raise RuntimeError('binding preflight failure '+name)
 protocol=dict(pilot=dict(plant=418010000,null=418011000,seeds=[418020000,418020001]),
  main=dict(plants=PLANTS,nulls=NULLS,plant_seeds=list(range(418110000,418110008)),null_seeds=list(range(418111000,418111004))),
  source='step 349 make_case(9,4,tag), 476 symbols, nine resets',
  null='random.Random(tag), preserve each first seven cells; each later value x+(x>=previous), x=randrange(8); no redraw',
  budgets=dict(native_seconds=60,min_seeds=2,max_seeds=4,whole_case_seconds=420,delivery_reserve_seconds=1200),
  selection='step 349 v4 grouped Fraction pool; bootstrap same selected ball >=0.8 after 2/3/4 else pooled maximum at 4; lexicographic ties; positive source legal centre',
  success='>=6/8 with >=98% correct and legal two-witness residual certificates, <=1 DISCOVERY/NOISE/UNRESOLVED misses; zero accepted nulls and all four complete',
  missing='timeout/not-run prevents REPLICATES and null rejection certification',
  segregation='procedural paths and access log; no OS isolation claim',
  reconstruction='fresh source and null regeneration, physical checks, certificate, sealed catalogue pooling, deterministic rows and prose; no new timed search',
  checkpoint=clock('freeze_before_pilot'))
 save('PROTOCOL418.json',protocol)
 pins={x:hash_file(x) for x in CODE+['PROTOCOL418.json']}
 save('FREEZE418.json',dict(pins=pins,checkpoint=clock('freeze_complete')))

def check_pins():
 pins=json.loads((R/'FREEZE418.json').read_text())['pins']
 for p,h in pins.items():
  if hash_file(p)!=h:raise ValueError('frozen file modified '+p)

def create_set(name,plants,nulls):
 for tag in plants:generate(tag)
 for tag,parent in zip(nulls,plants):save(packet_path(tag),null(read(packet_path(parent),'null_generation_input'),tag))
 paths=[R/packet_path(t) for t in plants+nulls]+[R/answer_path(t) for t in plants]
 seals(name+'_inputs',paths)
 print(name+' inputs sealed',flush=True)

def run_set(name,plants,nulls,seeds):
 tags=plants+nulls;stems=[f'{name}{t}' for t in tags];done=[];remaining=[]
 for tag,seed,stem in zip(tags,seeds,stems):
  check_pins();state=clock(stem+'_budget_check')
  if state['remaining_seconds']<420+1200+300:
   save(output_path(stem),dict(tag=tag,return_status='NOT_RUN',accepted=False,selected_text=None,selected_key=None,seconds=0,stats={},classes=[],replicate_stems=[]))
   save(f'generated/solver/{stem}.execution.json',dict(tag=tag,seed=seed,status='NOT_RUN',seconds=0))
   remaining.append(tag)
  else:
   run(tag,seed,stem);done.append(tag)
  save(f'generated/{name}_progress.json',dict(done=done,not_run=remaining,checkpoint=clock(stem+'_checkpoint')))
 paths=[]
 for stem in stems:paths+=catalogue_paths(stem)
 seals(name+'_outputs',paths)
 print(name+' outputs sealed',flush=True)
 return stems

def score(name,plants,nulls,stems,certificate=True):
 verify_seal(name+'_inputs');verify_seal(name+'_outputs')
 rows=[];nullrows=[]
 for t,stem in zip(plants,stems):
  r=read(output_path(stem),'grading_status')
  if r.get('return_status')=='NOT_RUN':rows.append(dict(tag=t,status='NOT_RUN'))
  else:rows.append(grade(t,stem,certificate))
 for t,parent,stem in zip(nulls,plants,stems[len(plants):]):
  r=read(output_path(stem),'grading_status')
  if r.get('return_status')=='NOT_RUN':nullrows.append(dict(tag=t,status='NOT_RUN'))
  else:nullrows.append(grade_null(t,stem,parent))
 return rows,nullrows

def reconstruct(name,plants,nulls,stems,rows,nullrows,science=None):
 check_pins();verify_seal(name+'_inputs');verify_seal(name+'_outputs')
 namespace='rebuild_'+name
 (R/'generated'/namespace).mkdir(parents=True,exist_ok=False)
 for t in plants:regenerate(t,namespace)
 for t,parent in zip(nulls,plants):
  p=read(packet_path(parent),'reconstruction_parent');q=null(p,t)
  save(f'generated/{namespace}/null{t}.json',q)
  if q!=read(packet_path(t),'reconstruction_null'):raise ValueError('null regeneration mismatch')
 for t,stem in zip(plants+nulls,stems):
  packet=read(packet_path(t),'native_reconstruction_input');out=read(output_path(stem),'native_reconstruction_output')
  for rep in out.get('replicate_stems',[]):rebuild_native(packet,rep)
 newrows,newnull=score(name,plants,nulls,stems,False)
 if canonical(newrows)!=canonical(rows) or canonical(newnull)!=canonical(nullrows):raise ValueError('grade reconstruction mismatch')
 for row,stem in zip(rows,stems):
  if row.get('certified'):
   cert=read(f'generated/certificates/{stem}.json','certificate_replay');packet=read(packet_path(row['tag']),'certificate_input');answer=read(answer_path(row['tag']),'certificate_answer');out=read(output_path(stem),'certificate_output')
   if replay_certificate(cert,packet,answer,out)!=row['certificate_sha256']:raise ValueError('certificate hash mismatch')
 if science is not None:
  rebuilt=finalize(newrows,newnull)
  if canonical(rebuilt)!=canonical(science):raise ValueError('science reconstruction mismatch')
  if text_report(rebuilt)!=text_report(science):raise ValueError('prose reconstruction mismatch')
  save(f'generated/{namespace}/science.json',rebuilt)
  (R/f'generated/{namespace}/science.txt').write_text(text_report(rebuilt))
 else:
  rebuilt={'plants':newrows,'nulls':newnull}
  if canonical(rebuilt)!=canonical(read('generated/pilot_science.json','pilot_report_replay')):raise ValueError('pilot report reconstruction mismatch')
  prose='Pilot synthetic measurements\n'+json.dumps(rebuilt,sort_keys=True,indent=2)+'\n'
  if prose!=(R/'generated/pilot_science.txt').read_text():raise ValueError('pilot prose reconstruction mismatch')
  save(f'generated/{namespace}/science.json',rebuilt)
  (R/f'generated/{namespace}/science.txt').write_text(prose)
 save(f'{name.upper()}_RECONSTRUCTION.json',dict(status='PASS',input_regeneration=len(plants),null_regeneration=len(nulls),catalogue_repooling=True,physical_replay=True,certificate_count=sum(r.get('certified',False) for r in rows),scientific_prose_equal=True,checkpoint=clock(name+'_reconstruction')))
 print(name+' reconstruction PASS',flush=True)

def inventory():
 files={}
 for p in sorted((R/'generated').rglob('*')):
  if p.is_file():files[str(p.relative_to(R))]=dict(bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
 save('GENERATED_MANIFEST.json',dict(files=files,total_bytes=sum(x['bytes'] for x in files.values()),file_count=len(files)))

def main():
 freeze();check_pins();beg=time.monotonic()
 pilotp=[418010000];pilotn=[418011000]
 create_set('pilot',pilotp,pilotn);stems=run_set('pilot',pilotp,pilotn,[418020000,418020001]);rows,nrows=score('pilot',pilotp,pilotn,stems)
 pilot_science={'plants':rows,'nulls':nrows}
 save('generated/pilot_science.json',pilot_science)
 (R/'generated/pilot_science.txt').write_text('Pilot synthetic measurements\n'+json.dumps(pilot_science,sort_keys=True,indent=2)+'\n')
 reconstruct('pilot',pilotp,pilotn,stems,rows,nrows)
 if any(x['status']!='COMPLETE' for x in rows+nrows):
  save('PILOT418.json',dict(status='PILOT_STOP',reason='pilot pipeline did not complete',plants=rows,nulls=nrows,checkpoint=clock('pilot_stop')));inventory();return
 observed=time.monotonic()-beg;maxcase=max(x['seconds'] for x in rows+nrows)
 conservative=max(12*420,24*maxcase)+max(300,observed)+1200
 remaining=clock('pilot_forecast')['remaining_seconds'];fit=conservative<remaining
 save('PILOT418.json',dict(status='PASS' if fit else 'PILOT_STOP',plants=rows,nulls=nrows,observed_complete_seconds=observed,max_case_seconds=maxcase,forecast_seconds=conservative,remaining_seconds=remaining,forecast_rule='max(12*420, 24*max case) + max(300, pilot complete time) + 1200 delivery',checkpoint=clock('pilot_complete')))
 print(json.dumps({'pilot':'PASS' if fit else 'PILOT_STOP','forecast_seconds':conservative,'remaining_seconds':remaining}),flush=True)
 if not fit:inventory();return
 create_set('main',PLANTS,NULLS)
 seeds=list(range(418110000,418110008))+list(range(418111000,418111004))
 stems=run_set('main',PLANTS,NULLS,seeds)
 rows,nrows=score('main',PLANTS,NULLS,stems);science=finalize(rows,nrows)
 save('SCIENCE418.json',science);(R/'SCIENCE418.txt').write_text(text_report(science))
 reconstruct('main',PLANTS,NULLS,stems,rows,nrows,science)
 if (R/'SCIENCE418.txt').read_text()!=text_report(json.loads((R/'SCIENCE418.json').read_text())):raise ValueError('serialized prose mismatch')
 save('FINAL_STATUS.json',dict(verdict=science['verdict'],science_sha256=hash_file('SCIENCE418.json'),prose_sha256=hash_file('SCIENCE418.txt'),checkpoint=clock('main_complete')))
 inventory();print(json.dumps({'verdict':science['verdict'],'successes':science['successes'],'null_accepted':science['null_accepted']}),flush=True)

if __name__=='__main__':main()
