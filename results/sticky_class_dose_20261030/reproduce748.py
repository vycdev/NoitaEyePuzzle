"""Clock-neutral replay into a fresh owned ignored directory; no Eye loader."""
from common748 import *
from study748 import jobs,nullcheck,resamples,physical
from final748 import report
import subprocess,shutil
def closure():
 for r in load(P/'AUTHENTICATION.json')['files']:
  if 'destination' not in r:continue
  dst=ROOT/r['destination']
  if not dst.is_relative_to(G):continue
  if dst.exists():assert sha(dst)==r['sha256'];continue
  src=pathlib.Path(r['source']);assert src.exists(),str(src);assert sha(src)==r['sha256'];dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dst)
 for n in ('tmp','cache'):(G/n).mkdir(exist_ok=True)
 subprocess.run(['clang++','-O2','-std=c++17','-dynamiclib',str(P/'instrument748.cpp'),'-o',str(G/'instrument748.dylib')],env=env(),check=True)
def regenerate(stage,n,arms,nulls,base,dest,partial=False):
 out=dest/stage;out.mkdir();js=jobs(stage,n,arms,nulls,base);save('jobs.json',js,out)
 with (out/'worker.log').open('w') as f:subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(P/'machine748.cjs'),'run',str(out/'jobs.json'),str(out/'packets.jsonl'),str(time.time()+3600)],check=True,env=env(),stdout=f,stderr=f)
 original=load(P/(stage.upper()+'_RUN.json'));trial_ids={q['trial'] for q in js}
 if partial:
  expected=[p for p in stream(G/stage/'packets.jsonl') if p['trial'] in trial_ids];assert list(stream(out/'packets.jsonl'))==expected
 else:assert sha(out/'packets.jsonl')==original['packets']['sha256']
 rows=[];parents={};trial=None
 with (out/'rows.jsonl').open('w') as f:
  for p in stream(out/'packets.jsonl'):
   if p['trial']!=trial:parents={};trial=p['trial']
   if p['control']:nullcheck(p,parents[p['parent_id']])
   else:parents[p['id']]=p;physical(p)
   r=score(p);rows.append(r);f.write(canonical(r)+'\n')
 validate(rows,js)
 if partial:
  expected_rows=[r for r in stream(G/stage/'rows.jsonl') if r['trial'] in trial_ids];assert rows==expected_rows
  return dict(stage=stage,blocks=n,packets=len(rows),all_physical=True,all_packet_objects_exact=True,all_rows_exact=True,scope='smoke subset, no new statistical cohort')
 assert sha(out/'rows.jsonl')==original['rows_pin']['sha256']
 if stage=='screen_redraw':
  z=select(rows);assert z==load(P/'SCREEN.json');save('SCREEN.json',z,out)
  from run748 import curve
  assert curve(z)==load(P/'CURVES.json')
 else:
  cells=[a for a in arms if a not in ('K0','R_6_3')];z=report(rows,cells,out,stage.upper(),allocation=js);assert z==load(P/(stage.upper()+'.json'))
 b=resamples(rows,arms,out);assert b==load(P/(stage.upper()+'_BOOTSTRAP.json'))
 manifest={r['path']:r for r in load(P/'GENERATED_MANIFEST.json')['files']}
 for name in ('resamples.npy','resample_plan.npy'):
  expected=manifest.get(str(G/(stage+'_'+name)))
  if expected:assert sha(out/name)==expected['sha256']
 return dict(stage=stage,blocks=n,packets=len(rows),all_physical=True,packet_hash_exact=True,row_hash_exact=True,tables_exact=True,all2000_resamples_exact=True)
def keys(dest):
 from law748 import prediction
 import numpy as np
 out=dest/'key_law';out.mkdir();js=[dict(trial=748400000+(0 if lang=='en' else 10000)+i,A=A,arms=['K0']) for lang,A in [('en',27),('fi',30)] for i in range(4096)];save('jobs.json',js,out)
 with (out/'worker.log').open('w') as f:subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(P/'machine748.cjs'),'keys',str(out/'jobs.json'),str(out/'keys.jsonl')],env=env(),check=True,stdout=f,stderr=f)
 freq=load(P/'FREQUENCIES.json');opp=np.array([sum(max(0,n-g) for n in L) for g in range(2,65)]);vals=collections.defaultdict(list);pred=[]
 for q in stream(out/'keys.jsonl'):
  lang='en' if q['A']==27 else 'fi';p=prediction(q['key'],np.array(freq[lang]['pi']));total=float(np.array(p[:11])@opp[:11]);vals[lang].append(total);pred.append(p)
 original=load(P/'KEY_LAW_LEVEL.json')['results']
 for lang,xs in vals.items():
  assert event(sum(x<150 for x in xs),len(xs))==original[lang]['fraction_below150'];assert dict(**dist(xs),mean=statistics.mean(xs))==original[lang]['predicted_total']
 assert (np.mean(pred,axis=0)*opp).tolist()==original['pooled']['predicted_gap_means'];return dict(stage='key_law',keys=8192,all_fixed_key_powers=True,summary_exact=True)
def run():
 dest=G/(sys.argv[1] if len(sys.argv)>1 else 'replay_valid');assert dest.resolve().is_relative_to(G.resolve());dest.mkdir(exist_ok=False);closure();state=load(P/'RESULT_STATE.json');selected=load(P/'SELECTION.json')['selected'];done=[]
 if '--smoke' in sys.argv:
  done.append(regenerate('main',8,['K0',*selected],8,748300000,dest,partial=True));save('REPLAY.json',dict(status='PASS',cohorts=done,clock_neutral=True,raw_Eye_reads=0),dest);print(canonical(dict(status='PASS',cohorts=done)));return
 done.append(keys(dest));done.append(regenerate('screen_redraw',64,ORDER,0,748500000,dest))
 if (P/'PILOT_RUN.json').exists():done.append(regenerate('pilot',128,['K0','R_6_3',*selected],32,748200000,dest))
 if state.get('main_complete'):done.append(regenerate('main',state['n'],['K0',*selected],state['nulls'],748300000,dest))
 save('REPLAY.json',dict(status='PASS',cohorts=done,clock_neutral=True,raw_Eye_reads=0),dest);print(canonical(dict(status='PASS',cohorts=done)))
if __name__=='__main__':run()
