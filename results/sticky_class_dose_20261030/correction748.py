"""Preserve the excluded first screen and its exact frozen code before redraw."""
from common748 import *
import shutil
def run():
 clock('correction1_before');d=G/'initial_run';d.mkdir(exist_ok=False);pins=[]
 for p in P.iterdir():
  if p.is_file() and p.suffix in ('.json','.md','.jsonl'):
   shutil.copyfile(p,d/p.name);pins.append(pin(d/p.name))
 old=load(P/'PRE_SCREEN_SEAL.json');code=d/'code';code.mkdir()
 for q in old['files']:
  p=pathlib.Path(q['path'])
  if p.suffix not in ('.py','.cjs','.cpp'):continue
  s=p.read_text()
  if p.name=='common748.py':s=s.replace(";z['median']=statistics.median(xs) if xs else None",'')
  elif p.name=='law748.py':s=s.replace('748400000','748010000').replace('748450000','748050000')
  elif p.name=='controls748.py':
   a=s.index('def selector_and_resample_controls():');b=s.index('def seal_controls():');s=s[:a]+s[b:]
   s=s.replace(" names.append(('arithmetic median, inclusive flat rule, minimum dose, ranking and Omega boundary','SELECTOR_CONTROLS.json'))\n",'')
   s=s.replace(" items.append(dict(name='2000 whole-block resampling reducer and independent adapter',**{'class':'DESCRIPTIVE'},status='DONE',receipt='SELECTOR_CONTROLS.json',sha256=sha(P/'SELECTOR_CONTROLS.json')))\n",'')
  elif p.name=='preflight748.py':
   s=s.replace('fixtures,mutants,seal_controls,selector_and_resample_controls','fixtures,mutants,seal_controls')
   s='\n'.join(l for l in s.split('\n') if not l.startswith(" protocol['screen']['base']="))
   s=s.replace('fixtures();mutants();selector_and_resample_controls();powercontrols()','fixtures();mutants();powercontrols()').replace("'adapter_controls_redraw'","'adapter_controls'").replace('adapter_controls_redraw/jobs.json','adapter_controls/jobs.json').replace('748470000','748070000')
  elif p.name=='run748.py':
   s=s.replace("stage='screen_redraw';js=jobs(stage,64,ORDER,0,748500000)","js=jobs('screen',64,ORDER,0,748100000)").replace("worker(stage,js,2200)","worker('screen',js,2200)").replace("save('SCREEN_REDRAW.json',z);",'').replace("bootstrap(rows,ORDER,stage)","bootstrap(rows,ORDER,'screen')").replace("audit(stage,[q['trial'] for q in js[:16]])","audit('screen',[q['trial'] for q in js[:16]])").replace("table_rebuild(rows,ORDER,True,stage)","table_rebuild(rows,ORDER,True,'screen')")
   s=s.replace("assert b==load(P/'PILOT_BOOTSTRAP.json')\n import numpy as np\n assert np.array_equal(np.load(d/'resamples.npy'),np.load(G/'pilot_resamples.npy'),equal_nan=True);assert np.array_equal(np.load(d/'resample_plan.npy'),np.load(G/'pilot_resample_plan.npy'))\n save('PILOT_REBUILD.json',dict(status='PASS',all_tables=True,draws=2000,all_draws_and_plan_identical=True));", "assert b==load(P/'PILOT_BOOTSTRAP.json');save('PILOT_REBUILD.json',dict(status='PASS',all_tables=True,draws=2000));")
  target=code/p.name;target.write_text(s);assert sha(target)==q['sha256'],p.name;pins.append(pin(target))
 for n in ('law_jobs.json','law_keys.jsonl','law_predictions.jsonl','dose_prediction_jobs.json','dose_prediction_keys.jsonl'):
  p=G/n;p.rename(d/n);pins.append(pin(d/n))
 shutil.copytree(G/'fixtures',d/'fixtures')
 rep=load(P/'REPAIRS.json');rep['wrong_value'].append(dict(number=1,stage='before pilot/main',error='Arithmetic median was incorrectly the lower middle order statistic on even cohorts; e.g.[-6,-4] reported-6 instead of-5. Initial automated screen and affected new-key summary cohorts excluded.',fix='statistics.median for point estimates; add actual median/flat-selector/ordering/Omega/resample controls. Laws, sources, dose menu, thresholds, labels and score bound unchanged.',fresh_redraw='K0 law EN748400000+,FI748410000+;dose predictions748450000+;adapter748470000+;screen748500000+',old_screen='generated/screen retained without alteration',initial_controller='Stopped only own run748 session with Ctrl-C during slow audit; no pilot or main generated. Own-process pgrep query failed to obtain any process list; no process intervention via that query.',initial_values='Fraction-below150 and gap means were unaffected by the median bug; nonetheless fresh new-key cohorts replace them prospectively.',scope='Conservatively charged as one of two allowed logic fixes, with fresh redraws'))
 save('REPAIRS.json',rep);save('CORRECTION1.json',dict(status='PRESERVED_AND_REDRAW_REQUIRED',frozen_code_bytes_match_initial_seal=True,files=pins,old_screen_packets=pin(G/'screen/packets.jsonl'),old_screen_rows=pin(G/'screen/rows.jsonl'),choices_retuned=False));clock('correction1_checkpoint')
if __name__=='__main__':run()
