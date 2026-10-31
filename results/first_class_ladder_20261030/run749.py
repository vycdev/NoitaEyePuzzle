"""Single serial input-only solver child; inclusive caps and per-cell reveal barrier."""
import subprocess,resource,sys,time
from runtime749 import *
from consumers749 import *
from adapter749 import make_case

def run(tag,stem,cap,mode):
 clock(stem+'_before');before=calibration();w=time.monotonic();c0=resource.getrusage(resource.RUSAGE_CHILDREN)
 proc=subprocess.Popen([PYTHON,'-B',str(ROOT/'solver749.py'),str(tag),stem,str(max(0,cap-0.5)),mode],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
 timeout=False
 try:stdout,stderr=proc.communicate(timeout=cap)
 except subprocess.TimeoutExpired:
  timeout=True;proc.terminate()
  try:stdout,stderr=proc.communicate(timeout=1)
  except subprocess.TimeoutExpired:proc.kill();stdout,stderr=proc.communicate()
 wall=time.monotonic()-w;c1=resource.getrusage(resource.RUSAGE_CHILDREN);cpu=c1.ru_utime+c1.ru_stime-c0.ru_utime-c0.ru_stime
 (ROOT/f'generated/solver/{stem}.log').write_text(stdout+stderr)
 p=ROOT/f'generated/solver/{stem}.output.json'
 if not p.exists():
  q=ROOT/f'generated/solver/{stem}.progress.json';out=json.loads(q.read_text()) if q.exists() else dict(classes=[],complete=False,layers={},active='interpreter_imports',seconds=0,cpu=0)
  out.update(complete=False,censored=True,seconds=wall,cpu=cpu);save(str(p.relative_to(ROOT)),out)
 else:out=json.loads(p.read_text())
 if proc.returncode and not timeout:raise RuntimeError(stderr)
 for v in out['classes']:accept_stamp(v,out['seconds'])
 layer=reduce_layers(out,cpu)
 status=cap_state(out)
 if not out['classes'] and out.get('active') in ['direct_model_construction','cnf_translation']:status='CAPPED_BY_ENCODING'
 row=dict(tag=tag,stem=stem,cap=cap,mode=mode,status=status,classes=len(out['classes']),complete=out['complete'],wall=wall,cpu=cpu,first_class=out['classes'][0]['found_seconds'] if out['classes'] else None,first_class_cpu=out['classes'][0]['found_cpu'] if out['classes'] else None,output=str(p.relative_to(ROOT)),output_sha256=digest(p),active=out.get('active'),timeout=timeout,exhaustion=out['seconds'] if out['complete'] else None,exhaustion_cpu=out.get('cpu') if out['complete'] else None,calibration_before=before,calibration_after=calibration(),**layer)
 save(f'generated/solver/{stem}.seal.json',dict(output=row['output'],sha256=row['output_sha256'],utc=clock(stem+'_sealed')['utc']))
 print(stem,status,len(out['classes']),round(wall,3),flush=True);return row

def generate(cell,N,A,m,scale,count,base):
 rows=[]
 for i in range(count):
  tag=base+i;p,ans,audit=make_case(N,A,m,scale,tag)
  save(f'generated/solver/packet{tag}.input.json',p);save(f'generated/evaluator/packet{tag}.answer.json',ans)
  rows.append(dict(id=f'{cell}:{i}',cell=cell,index=i,tag=tag,status='NOT_RUN',N=N,A=A,m=m,scale=scale,lengths=p['params']['lengths'],L=sum(p['params']['lengths']),input_sha256=digest(ROOT/f'generated/solver/packet{tag}.input.json')))
 return rows

def grade(row,barrier):
 assert barrier['sealed'] and row['tag'] in barrier['ended_tags']
 assert digest(ROOT/row['output'])==row['output_sha256']
 p=read(f'generated/solver/packet{row["tag"]}.input.json');ans=read(f'generated/evaluator/packet{row["tag"]}.answer.json');out=read(row['output']);truth=canon(x for b in ans['plaintext'] for x in b);grades=[]
 for v in out['classes']:
  text=split(v['plaintext'],p['params']['lengths']);assert legal_key(v['key'],p['params']);assert physical(v['key'],text)==p['ciphertext']
  g=grade_text(truth,v['plaintext'],p['params']['a'],p['params']['lengths']);g['plant']=tuple(v['plaintext'])==truth;grades.append(g)
 row['grade']=grades[0] if grades else {};row['plant_in_catalogue']=any(g['plant'] for g in grades);row['graded_after_cell_seal']=True
 save(f'generated/evaluator/{row["stem"]}.grades.json',grades);return row

def production(stage):
 ledger=read('CONTROL_CHECKLIST.json');assert ledger['sealed'] and ledger['status']=='DONE'
 start=clock(f'stage{stage}_before');limit=5100 if stage==2 else 4500
 if stage==2:
  pilot=[]
  for j,(name,N,A,m,s) in enumerate([('EYE',11,4,2,1),('D1',11,3,2,1)]):
   rs=generate('PILOT_'+name,N,A,m,s,1,749100000+j*100);r=rs[0];r.update(run(r['tag'],'pilot_'+name,360,'catalogue'));pilot.append(r)
  cap=min(360,max(240,3*statistics.median(r['wall'] for r in pilot)))
  save('PILOT_OUTPUT_SEAL.json',dict(sealed=True,ended_tags=[r['tag'] for r in pilot],rows=pilot,cap=cap,checkpoint=clock('pilot_checkpoint')))
  # Pilots are calibration only, not part of the six/three fixed production draws.
  for r in pilot:grade(r,read('PILOT_OUTPUT_SEAL.json'))
  save('PILOT_ROWS.json',pilot);save('STAGE2_CAP.json',dict(cap=cap,rule='min(360,max(240,3*median pilot inclusive wall))',pilot_count=2))
  cells=CELLS[:-1]
 else:cap=720;cells=CELLS[-1:]
 allrows=read('ROWS.json') if (ROOT/'ROWS.json').exists() else []
 for ci,(cell,N,A,m,s,count) in enumerate(cells):
  clock(cell+'_stage_check');base=749200000+ci*100 if stage==2 else 749300000
  rows=generate(cell,N,A,m,s,count,base)
  save(cell+'_INPUT_SEAL.json',dict(rows=rows,checkpoint=clock(cell+'_inputs_sealed')))
  for r in rows:
   now=clock(cell+'_case_check');remaining=min(limit-(now['awake_seconds']-start['awake_seconds']),now['remaining_seconds']-1500)
   if remaining<cap+3:r['blocker']=f'Stage{stage} time limit: {remaining:.3f}s cannot grant frozen {cap:.3f}s cap';continue
   r.update(run(r['tag'],f'{cell}_{r["index"]}',cap,'catalogue' if stage==2 else 'ladder'))
   save(cell+'_UNGRaded.json',rows)
  barrier=dict(sealed=True,ended_tags=[r['tag'] for r in rows],outputs=[dict(tag=r['tag'],sha256=r.get('output_sha256'),status=r['status']) for r in rows],checkpoint=clock(cell+'_all_ended_before_grading'))
  save(cell+'_OUTPUT_SEAL.json',barrier)
  for r in rows:
   if r['status']!='NOT_RUN':grade(r,barrier)
  allrows+=rows;save('ROWS.json',allrows);save(cell+'_ROWS.json',rows);clock(cell+'_checkpoint')
 save(f'STAGE{stage}.json',dict(checkpoint=clock(f'stage{stage}_checkpoint'),cap=cap,rows=len(allrows)))
if __name__=='__main__':production(int(sys.argv[1]))
