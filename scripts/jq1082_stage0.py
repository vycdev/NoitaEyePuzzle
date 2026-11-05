from jq1082_common import *
STEPS={1004,*range(1006,1083)}
DENY=['joint_long','jl964','longjob','long_job','long-job','lj1050','1045','1050','tt1015','tolerant','cl_census_anneal_1035','/generated/','/raw/','/truth/','/answers/']
def main():
 clock('stage0_before');status('stage0');checks=[];groups={}
 def check(p,h=None):
  p=Path(p);p=p if p.is_absolute()else ROOT/p;z=pin(p)
  if h:assert z['sha256']==h,('PIN_MISMATCH',str(p),h,z['sha256'])
  checks.append(z);return z
 queue=read(TP/'JOBQUEUE1078.json');check(TP/'JOBQUEUE1078.json')
 for label in ['1021','09','m69','collector','scorer']:
  n=len(checks)
  try:
   if label=='1021':
    row=queue['items'][0];check(row['request']['path'],row['request']['sha256']);d=read(ROOT/row['request']['path'])
    for p,h in d['hashes'].items():check(p,h)
    pkg=read(ROOT/'results/jobqueue_1056_20261105/PACKAGE1056.json')
    for group in ['metadata','payload_hashes']:
     for p,h in pkg[group].items():check(p,h)
    for c in read(ROOT/pkg['paths']['replay_list'])['calls']:
     for k in ['input','output']:check(c[k+'_path'],c[k+'_sha256'])
   elif label=='09':
    row=queue['items'][1]
    for k in ['coverage_receipt','nulls','request','resume_helper']:check(row[k]['path'],row[k]['sha256'])
    fr=read(TP/'CENSUS_FREEZE1078.json')
    for k in ['controller','helper','nulls','previous']:check(fr[k]['path'],fr[k]['sha256'])
    for p in ['scripts/tp1078_common.py','scripts/tp1078_census.py','scripts/cp1072_audit.py','results/copy_premise_1072_20261105/NULL_PUSH1072.json','results/copy_premise_1072_20261105/NULLS1072_M69-09.json']:check(p)
    for k in ['output','seal']:
     x=read(TP/'EYE1078_M69-09.json')[k];check(x['path'],x['sha256'])
    null=read(ROOT/'results/copy_premise_1072_20261105/NULLS1072_M69-09.json')
    for x in null['rows']:
     for k in ['input','output']:check(x[k]['path'],x[k]['sha256'])
   elif label=='m69':
    d=read(OLD/'REQUEST_DRAFT_989.json');check(OLD/'REQUEST_DRAFT_989.json',queue['items'][2]['request']['sha256']);check(OLD/'FREEZE989.json');check(OLD/'GATE_RESULTS989.json',d['gate_results_sha256'])
    fr=read(OLD/'FREEZE989.json')
    for p,h in fr['code_hashes'].items():check(p,h)
    for name,h in fr['binaries'].items():check(OLD/'generated'/name,h)
    for x in d['required_ignored_inputs']:check(x['path'],x['sha256'])
    rows=[]
    for id in ['M69-03','M69-10','M69-04']:
     x=next(x for x in d['rows']if x['id']==id);assert x['status']=='GATED'and x['gate_exact']==4;rows.append(x)
    write(R/'FROZEN_COMMANDS1082.json',dict(rows=rows,gate=pin(OLD/'GATE_RESULTS989.json')))
   elif label=='collector':
    x=queue['collector'];check(x['path'],x['sha256']);d=read(ROOT/x['path'])
    check('scripts/m69r1064_collect1009.py',d['collector_sha256']);check('scripts/lj1050_canonical.py',d['canonicalizer_sha256'])
   else:
    check('results/a27_speed_20261102/READABILITY_V3.md','cc6867808a675554dfbcc516044727363b94fe4041ea63567a3fab7da863dd69');check('results/a27_speed_20261102/MODEL_PINS.json')
    d=read(ROOT/'results/m69run_1064_20261105/HIT_PROTOCOL1064.json')
    check('scripts/a27_speed946_v3collect.py',d['independent_scorer_sha256'])
    for x in d['files']:check(x['path'],x['sha256'])
   groups[label]=dict(status='PASS',checks=len(checks)-n)
  except (AssertionError,FileNotFoundError)as e:groups[label]=dict(status='STOP_STAGE_PIN_FAILURE',error=str(e),checks=len(checks)-n)
 write(R/'PINS1082.json',dict(groups=groups,checks=checks,workers=1,protected1009_access=False,start_utc=START.isoformat()))
 node=next(n for n in ast.parse((ROOT/'scripts/an1063_stage0.py').read_text()).body if isinstance(n,ast.FunctionDef)and n.name=='audit')
 src=ast.unparse(node).replace("'-e', '\"reserved_or_used_book_ids\"'","'-e', '\"reserved_or_used_book_ids\"', '-e', '\"books\"'")
 exec(compile(src,'corrected1066_audit1082','exec'),globals());inv=globals()['audit']('1082')
 write(R/'RESERVATIONS1082.json',dict(status='AUDITED_BEFORE_CALLS',audit={k:v for k,v in inv.items()if k not in ['ids','hashes']},inherited_used_or_reserved_ids=inv['ids'],reserved_ids=[],used_ids=[],books=[],requested_steps=sorted(STEPS),seeds='1082xxxxxx; inherited frozen989null seeds unchanged',source='No new book: frozen puzzle menus and integer seed laws only.',protected_policy=DENY))
 clock('stage0_checkpoint',groups=groups,checks=len(checks),observations=inv['observations'])
if __name__=='__main__':main()
