import os,sys,json,time,subprocess,importlib.util,datetime,hashlib
from pathlib import Path
O=Path(__file__).resolve().parent;G=O/'generated'; B=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/tc_late_onset_20261029');ROOT=O.parents[1]
for v in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE']:os.environ[v]='1'
os.environ.update(NOITA_DATA_ROOT='/Users/vycdev/code/NoitaEyePuzzle',TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1',EDIT_NAMESPACE='121000000')
sys.dont_write_bytecode=True
sys.path.insert(0,str(ROOT/'results/canonical_saved_card_census_20261029'))
import counters as C
sys.path.insert(0,'/Users/vycdev/code/NoitaEyePuzzle-lane2/scripts')
import marathon8b_card_20261029 as card
sp=importlib.util.spec_from_file_location('onset', B/'onset.py');onset=importlib.util.module_from_spec(sp);sp.loader.exec_module(onset)
sp=importlib.util.spec_from_file_location('independent',B/'independent.py');ind=importlib.util.module_from_spec(sp);sp.loader.exec_module(ind)
rows=[json.loads(s) for s in (B/'generated/confirm_packets.jsonl').open()]
sel=[]
for arm in ['TB3','TB6']:
 for lang in ['en','fi']:
  sel += [q for q in rows if q['id']==arm and q['language']==lang][:4]
assert len(sel)==16
jobs=[{k:q[k] for k in ['id','trial','m','level','c','stage']} for q in sel]
(G/'replay_jobs.json').write_text(json.dumps(jobs))
subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(O/'worker_234.cjs'),'batch',str(G/'replay_jobs.json'),str(G/'replay_packets.jsonl'),str(time.time()+600)],check=True,timeout=600)
new=[json.loads(s) for s in (G/'replay_packets.jsonl').open()];refs={(q['id'],q['trial']):q for q in map(json.loads,(B/'generated/confirm_scores.jsonl').open())};check=[];maxerr=0
for a,b in zip(sel,new):
 rejected=b.pop('rejected_plans');assert len(rejected)==a['rejections']['opening_tree'];assert a==b,(a['id'],a['trial'])
 assert ind.decode(b)==b['pt']; h=card.score(b)[0];r=refs[b['id'],b['trial']];o=onset.recount(b['S']);direct=C.lag_count(b['S']);assert o['lag_counts']==direct['lag_counts'] and o['opportunities']==direct['opportunities'];assert o['S2']==r['S2'] and o['E8']==r['E8']
 for k,v in h.items():
  if isinstance(v,float): maxerr=max(maxerr,abs(v-r[k]));assert abs(v-r[k])<1e-9,(k,v,r[k])
  else:assert v==r[k],(k,v,r[k])
 check.append({'id':b['id'],'trial':b['trial'],'language':b['language'],'plans':b['structural_attempts'],'source_key_ciphertext_plan_card_64_lags':'PASS'})
(O/'REPLAY.json').write_text(json.dumps({'status':'PASS','checks':check,'max_error':maxerr,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()},indent=2)+'\n')
print('PASS',len(check),maxerr)
