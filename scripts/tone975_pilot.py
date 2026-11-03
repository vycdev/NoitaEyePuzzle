"""Power ladder: fixed caps, old970 plants; seal all outputs before grading."""
from tone975_run import *

def oldfront(tag,p,cap):
 inp=G/'inputs'/f'{tag}.json';out=G/'outputs'/f'{tag}.json';assert not out.exists();write(inp,p)
 tic=time.monotonic();timeout=False
 with out.with_suffix('.log').open('w') as f:
  try:subprocess.run([sys.executable,'-B',str(ROOT/'scripts/tone975_frontend.py'),str(inp),str(out),'--cap',str(max(1,cap-2))],stdout=f,stderr=f,timeout=cap,check=True)
  except subprocess.TimeoutExpired:
   timeout=True
   if not out.exists():write(out,dict(status='UNKNOWN_CAP',seconds=time.monotonic()-tic,key=None,plaintext=[],reason='enclosing startup/build/search cap'))
 secs=time.monotonic()-tic;charge(tag,secs)
 write(out.with_suffix('.SEAL.json'),dict(input=pin(inp),output=pin(out),solver=pin(ROOT/'scripts/tone975_frontend.py'),outer_cap_seconds=cap,wall_seconds=secs,enclosing_cap=timeout,tag=tag))
 return read(out)

def main():
 boundary('stage2_start');assert read(D/'CONTROLS.json')['status']=='PASS'
 rows=read(OLD/'CRIB_INPUTS.json');plants=[r for r in rows if r['family']==0 and r['rung'] in (1,2) and r['kind']=='plant'];wrongs=[r for r in rows if r['family']==0 and r['rung'] in (1,2) and r['kind']=='wrong']
 protocol=dict(caps=[60,300,900],plants=[r['input'] for r in plants],wrong_cap=60,wrong_inputs=[r['input'] for r in wrongs],ladder_cap_rule='Smallest of60,300,600 at which both2x truths have finished; use600 if no eligible cap. 600 is inferred only if both900 runs solve by600; no900 solve=>SOLVER_TOO_SLOW.',solver=pin(G/'solver'),seed_recipe='975200000+100*rung+replicate',frozen_before_calls=True)
 write(D/'CAP_PROTOCOL.json',protocol);calls=[]
 for cap in (60,300,900):
  for j,r in enumerate(plants):
   boundary(f"stage2_{cap}_{j}");p=read(ROOT/r['input']['path']);tag=f"F3_P_{cap}_{r['tag']}"
   x=run(tag,p,cap,seed=975200000+100*r['rung']+j)
   calls.append(dict(tag=tag,cap=cap,source=r,input=pin(G/'inputs'/f'{tag}.json'),output=pin(G/'outputs'/f'{tag}.json')))
   write(D/'CAP_CHECKPOINT.json',dict(completed=calls,checkpoint=boundary(f'completed_{tag}')))
   print(tag,x['status'],x['seconds'],flush=True)
 for j,r in enumerate(wrongs):
  p=read(ROOT/r['input']['path']);tag=f"F3_W_{r['tag']}";x=run(tag,p,60,seed=975250000+j)
  calls.append(dict(tag=tag,cap=60,source=r,input=pin(G/'inputs'/f'{tag}.json'),output=pin(G/'outputs'/f'{tag}.json')))
  print(tag,x['status'],x['seconds'],flush=True)
 # Seal check before any answer values are revealed to this pilot evaluator.
 for r in calls:
  seal=read(G/'outputs'/f"{r['tag']}.SEAL.json");assert pin(ROOT/seal['output']['path'])==seal['output']
 for r in calls:
  p=read(ROOT/r['input']['path']);x=read(ROOT/r['output']['path']);a=read(OLD/f"generated/answers/{r['source']['answer_id']}.json")['source']['pt'];r['grade']=grade(p,x,a)
 both=lambda cap,deadline: all(any(r['cap']==cap and r['source']['tag']==p['tag'] and r['grade']['valid'] and r['grade']['seconds']<=deadline for r in calls) for p in plants if p['rung']==2)
 frozen=next((c for c in (60,300,600) if both(c if c!=600 else 900,c)),600)
 slow=not any(r['cap']==900 and r['source']['rung']==2 and r['grade']['valid'] for r in calls)
 write(D/'CAP_RESULTS.json',dict(rows=calls,frozen_cap_seconds=frozen,label='SOLVER_TOO_SLOW' if slow else 'POWER_PRESENT',all_sealed_before_grade=True))
 write(D/'LADDER_CAP.json',dict(cap_seconds=frozen,solver=pin(G/'solver'),source=pin(D/'CAP_RESULTS.json'),utc=dt.datetime.now(dt.timezone.utc).isoformat()))
 others=[]
 for fam in (2,3,4):
  boundary(f'stage2_frontend_{fam}');r=next(r for r in rows if r['family']==fam and r['rung']==2 and r['kind']=='plant')
  p=read(ROOT/r['input']['path']);tag=f'BUDGET_{NAMES[fam]}'
  if frozen==60 and (G/'outputs'/f'{tag}.SEAL.json').exists():
   seal=read(G/'outputs'/f'{tag}.SEAL.json');assert seal['outer_cap_seconds']==60 and pin(ROOT/seal['input']['path'])==seal['input'];x=read(G/'outputs'/f'{tag}.json')
  else:
   tag=f'BUDGET_FINAL_{frozen}_{NAMES[fam]}';x=oldfront(tag,p,frozen)
  valid=False;correct=0
  if x.get('key'):
   k=x['key'];legal(k);family_legal(fam,k);assert encrypt(k,x['plaintext'])==p['cipher'];valid=True
   a=read(OLD/f"generated/answers/{r['answer_id']}.json")['source']['pt'];correct=sum(u==v for a,b in zip(a,x['plaintext']) for u,v in zip(a,b))
  others.append(dict(family=NAMES[fam],status=x['status'],seconds=x['seconds'],build_seconds=x.get('build_seconds'),valid=valid,correct=correct,total=1027,label='BUDGET_ARTEFACT' if valid and correct/1027>=.98 else 'STILL_WALLED',output=pin(G/'outputs'/f'{tag}.json')))
  write(D/'OTHER_FAMILIES.json',others);print(tag,others[-1]['label'],flush=True)
 write(D/'STAGE2.json',dict(checkpoint=boundary('stage2_complete'),label='SOLVER_TOO_SLOW' if slow else 'POWER_PRESENT',cap=frozen));print('STAGE2_COMPLETE',flush=True)
if __name__=='__main__':main()
