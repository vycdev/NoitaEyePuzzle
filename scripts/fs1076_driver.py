"""Serial continuation; gates determine all actual-puzzle calls."""
from fs1076_common import *
def call(script,*args,env=None):
 if script=='fs1076_finnish.py'and args==('eye_nulls',):script='fs1076_fi_eye_resume.py';args=()
 clock('driver_before',script=script,args=args);name='_'.join([script.removesuffix('.py'),*args]);p=G/(name+'.driver.log')
 with p.open('w')as f:r=subprocess.run([PY,str(ROOT/'scripts'/script),*args],stdout=f,stderr=subprocess.STDOUT,env=env)
 print('DRIVER',script,args,r.returncode,flush=True)
 if r.returncode:raise RuntimeError(f'{script} {args} failed;see {p.relative_to(ROOT)}')
def admitted(base):
 p=base/'PILOT1076.json';return [z['model']for z in read(p)['models']if z['passed']]
def eyes(script,base,env=None):
 g=read(base/'GATE1076.json');passed=[z for z in g['models']if z['passed']]
 if passed:
  for name in ['eye_prepare','eye_nulls']:call(script,name,env=env)
  null=read(base/'NULLS1076.json')
  if not all(z['complete']for z in null['models']):
   write(base/'REQUEST_DRAFT_1076_READY.json',dict(status='UNSUBMITTED_NULL_FIRST',models=[z['model']for z in passed],nulls=pin(base/'NULLS1076.json'),parent_calls=0,reason='At least one frozen-budget Eye-parent null census is unresolved;do not mistake its partial set for a silent null.',resume='Retain all input/output pins and completed clock ranges. Any proposed larger budget or class cap needs the appropriate fresh frozen calibration;no new parent-run authorization is inferred.',queue='Lane3 draft only;not submitted.'));checkpoint('unsubmitted null-first oversize request;no parent call');return
  for name in ['eye_census','eye_decode']:call(script,name,env=env)
def numeric_after_pilot():
 base=R/'numeric';models=admitted(base)
 if models:
  call('fs1076_numeric.py','generate','gate',*models);call('fs1076_numeric.py','run','gate');call('fs1076_numeric.py','grade','gate');eyes('fs1076_numeric.py',base)
 clock('numeric_profile_complete',passed_pilots=models)
def aggregate_finnish():
 base=R/'finnish'
 for phase in ['PILOT','GATE','EYE']:
  models=[];grades=[]
  for m in ['WEAVE3','RANK7','FOLD11','ROTATE7']:
   child=base/'cohorts'/m;p=child/f'{phase}1076.json'
   if not p.exists():continue
   x=read(p);models+=x['models'];grades+=x.get('grades',[])
   for q in child.glob(f'{phase}1076_*.json'):shutil.copyfile(q,base/q.name)
  if models:write(base/f'{phase}1076.json',dict(models=models,grades=grades,cohortwise_pushed_seals=True,source='Separate chart cohorts under the same root frozen profile;see cohorts directories for input/output seals.'))
 checkpoint('Finnish per-chart cohort aggregation')
def finnish():
 base=R/'finnish';call('fs1076_finnish.py','controls');call('fs1076_finnish.py','train');call('fs1076_finnish.py','freeze')
 for m in ['WEAVE3','RANK7','FOLD11','ROTATE7']:
  env=dict(os.environ,FS1076_FI_CHART=m);child=base/'cohorts'/m
  call('fs1076_finnish.py','prepare_chart',env=env);call('fs1076_finnish.py','generate','pilot',m,env=env);call('fs1076_finnish.py','run','pilot',env=env);call('fs1076_finnish.py','grade','pilot',env=env)
  if admitted(child):
   call('fs1076_finnish.py','generate','gate',m,env=env);call('fs1076_finnish.py','run','gate',env=env);call('fs1076_finnish.py','grade','gate',env=env);eyes('fs1076_finnish.py',child,env=env)
  aggregate_finnish()
 clock('finnish_profile_complete')
if __name__=='__main__':globals()[sys.argv[1]]()
