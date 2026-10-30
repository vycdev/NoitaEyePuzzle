#!/Users/vycdev/eyeloop/venv/bin/python
import csv,json,math,hashlib
from pathlib import Path
R=Path(__file__).resolve().parent; G=R/'generated';p484=Path('/Users/vycdev/code/NoitaEyePuzzle-lane7/results/key_source_calibrated_window_fresh_run_20261030');p419=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/structured_key_dose_frontier_20261030');p503=R.parent/'calibrated_key_source_independent_audit_20261030'
x=json.loads((G/'sealed_result.json').read_text());data=json.loads((G/'score_projection.json').read_text());diff=[];checks={}
def check(group,name,a,b):
 checks[group]=checks.get(group,0)+1
 if isinstance(a,(int,float)) and isinstance(b,(int,float)): ok=math.isclose(a,b,rel_tol=0,abs_tol=1e-9)
 elif isinstance(a,list) and isinstance(b,list): ok=len(a)==len(b) and all(math.isclose(i,j,rel_tol=0,abs_tol=1e-9) for i,j in zip(a,b))
 else: ok=a==b
 if not ok:diff.append({'group':group,'field':name,'own':a,'historical':b})
for stage in ('pilot','main'):
 hist=json.loads((p484/(stage.upper()+'.json')).read_text());post=json.loads((p503/'POSTSEAL_COMPARISON.json').read_text())['threshold_sign'][stage]
 for arm,c in x['cells']['484'+stage].items():
  h=hist['cells'][arm]
  for f in ('n','joint','corner'):check('484 aggregates',stage+'/'+arm+'/'+f,c[f],h[f])
  for f in ('S2','E8'):check('484 aggregates',stage+'/'+arm+'/'+f,c[f],h[f]['median'])
  for f,hf in (('joint_CI','joint95_CP'),('floor_hits','floors')):check('484 aggregates',stage+'/'+arm+'/'+f,c[f],h[hf])
  for f in ('events','risk','H'):check('484 aggregates',stage+'/'+arm+'/'+f,c[f],h['first_return'][f])
 for name,t in x['tests']['484'+stage].items():
  for field in ('raw_p','holm_p'):
   check('484 producer sign',stage+'/'+name+'/'+field,t[field],hist['holm_E8_tests'][name][field]);check('503 postseal sign',stage+'/'+name+'/'+field,t[field],post[name][field])
 if stage=='main':
  for f,hf in (('best','best'),('escape','escaping'),('verdict','verdict')):check('484 decision',f,x['decision'][f],hist[hf])
 with (p484/(stage.upper()+'_GROUPS.csv')).open() as f: groups={(int(r['trial']),r['id']):r for r in csv.DictReader(f)}
 for r in data['484'+stage]:
  h=groups[(r['trial'],r['id'])];name=str((r['trial'],r['id']));
  for f in ('S2','E8','passages','extras','max_offsets','closures','noncommuting','triangle_agreements','triangle_failures'):
   check('484 rows',name+'/'+f,r[f],float(h[f]))
  for f in ('language','closure_status'):check('484 rows',name+'/'+f,r[f],h[f])
  for f in ('joint','corner'):
   fromval=all(r[k]>=v for k,v in {'passages':18,'extras':13,'max_offsets':4,'closures':69,'noncommuting':119,'triangle_agreements':25}.items()) and r['closure_status']!='UNKNOWN' and r['triangle_failures']==0
   if f=='corner':fromval=fromval and 55<=r['S2']<=80 and r['E8'] is not None and r['E8']<=.227
   check('484 rows',name+'/'+f,fromval,h[f].lower()=='true')
hist=json.loads((p419/'PILOT.json').read_text());power=json.loads((p419/'POWER.json').read_text()); verdict=json.loads((p419/'STAGE3_NOT_RUN.json').read_text())
for arm,c in x['cells']['419pilot'].items():
 h=hist['cells'][arm]
 for f in ('n','joint'):check('419 aggregates',arm+'/'+f,c[f],h[f])
 for f in ('S2','E8'):check('419 aggregates',arm+'/'+f,c[f],h[f]['median'])
 check('419 aggregates',arm+'/floors',c['floor_hits'],h['floor_hits'])
with (p419/'PILOT_CASES.csv').open() as f: groups={(int(r['trial']),r['id']):r for r in csv.DictReader(f)}
for r in data['419pilot']:
 h=groups[(r['trial'],r['id'])];name=str((r['trial'],r['id']))
 for f in ('S2','E8','passages','extras','max_offsets','closures','noncommuting','triangle_agreements','triangle_failures'):check('419 rows',name+'/'+f,r[f],float(h[f]))
 for f in ('language','closure_status'):check('419 rows',name+'/'+f,r[f],h[f])
check('419 stop','K0 joint',x['419_stop']['K0_joint'],power['K0_joint']);check('419 stop','power',power['pass_'],False)
out={'checks':checks,'differences':diff,'419_shared_power_checks':power['checks'],'419_stage3_receipt':verdict,'notes':'Independent bootstrap endpoints intentionally not compared; 419 injected witness and endpoint power are shared receipts.'}
(R/'COMPARISON.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print('checks',checks,'diff',len(diff));print(diff[:8])
