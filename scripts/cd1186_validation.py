"""Conditional selected M1 ladder/gate with sealed outputs and equal caps."""
from cd1186_stage2 import *
def null_grade(o,cfg,ct):
 check(o,cfg,ct)
 if o['status']=='UNSAT':return dict(success=True,readable=False)
 if o['status']!='SAT':return dict(success=False,readable=None)
 from cd1186_readability import score
 s=score(o['plaintext']);return dict(success=not s['accepted_v3'],readable=s['accepted_v3'],score=s)

def diagnostic_spec(kind,r,i,spec):
 path=G/f'inputs/diagnostic_packet_{kind}_r{r}_{i}.json';assert read(path)==spec
 frozen=next(x['input']for x in read(R/'FREEZE1186.json')['diagnostic_inputs']if x['kind']==kind and x['r']==r and x['plant']==i);assert pin(path)==frozen
 return spec

def diagnose_H(r):
 pilot=read(R/'PILOT1186.json');rr=next(x for x in pilot['rows']if x['r']==r and x['rung']=='R')
 if all(x.get('exact',False)for x in rr['grades']):return dict(status='NOT_NEEDED_R_EXACT')
 pp=read(R/'PILOT_INPUT_SEAL1186.json')['packets'][str(r)];out=[];given=[]
 for i,p in enumerate(pp):
  a=read(ROOT/p['answer']['path']);given.append(a)
  if(dt.datetime.now(dt.timezone.utc)-START).total_seconds()+610>8400:out.append(dict(status='UNRUN_TIME_LIMIT'));continue
  out.append(call(diagnostic_spec('H',r,i,dict(config=config(r),ct=a['ciphertext'],tau=a['key']['tau'])),600,f'H_r{r}_{i}'))
 write(R/'H_OUTPUT_SEAL1186.json',dict(outputs=out,both_sealed_before_grading=True));gs=[grade(o,a)for o,a in zip(out,given)];diagnostics=[]
 for i,a in enumerate(given):
  if gs[i]['exact']:continue
  if(dt.datetime.now(dt.timezone.utc)-START).total_seconds()+130>8400:diagnostics.append(dict(plant=i,status='UNRUN_TIME_LIMIT'));continue
  o=call(diagnostic_spec('G_H',r,i,dict(config=config(r),ct=a['ciphertext'],supplied={k:v for k,v in a['key'].items()if k!='tau'},tau=a['key']['tau'])),120,f'G_H_r{r}_{i}');diagnostics.append(grade(o,a)|dict(plant=i,output=o.get('output')))
 name_given=[]
 for i,a in enumerate(given):
  if(dt.datetime.now(dt.timezone.utc)-START).total_seconds()+130>8400:name_given.append(dict(plant=i,status='UNRUN_TIME_LIMIT'));continue
  o=call(diagnostic_spec('G_N',r,i,dict(config=config(r),ct=a['ciphertext'],supplied={k:v for k,v in a['key'].items()if k!='tau'},sigma=a['sigma'])),120,f'G_N_r{r}_{i}');name_given.append(grade(o,a)|dict(plant=i,output=o.get('output')))
 result=dict(AF_and_naming_supplied_tau_hidden=name_given,H_tau_supplied_naming_hidden=gs,outputs=out,AF_and_tau_supplied_naming_hidden=diagnostics,interpretation='H success with R failure isolates added reusable-tau search cost within this exposure. H capped remains UNKNOWN; exact G_H shows naming can be solved with AF coordinates andtau supplied, so joint mechanical enumeration/search is the remaining practical bottleneck, not a proof of complexity. G_N supplies AF plus naming and hides tau, with the same120s component cap as G_H; paired outcomes separate naming-only from tau-only difficulty conditional on true AF coordinates.')
 write(R/'H_DIAGNOSIS1186.json',result);return result

def selected_validation(r,powered):
 if not powered:return dict(pilot_powered=False,ladder='NOT_RUN_UNPOWERED',gate='NOT_RUN_UNPOWERED',Lstar=None)
 # Each full call retains120s. Budget is a genuine hard limit and no cap is
 # shortened to fit. Preserve3900s for13equal first-death calls + closeout.
 rows=[]
 write(R/'DECODER_FREEZE1186.json',dict(config=config(r),code=[pin(p)for p in sorted((ROOT/'scripts').glob('cd1186_*'))],binary=pin(G/'cd1186_solver'),caps=120,rungs=['C24','C12','R'],gate_rule='>=3of4>=1007/1027with exact legal equivalent reencryption; all4nullscomplete/noA27v3readable',gate_seeds=[1186400000,1186400003],null_seeds=[1186450000,1186450003],separation='Procedural files only; single executor, not independent or OS enforced.'))
 checkpoint('selected DECODER_FREEZE1186 before fresh ladder generation')
 pp=[plant(1186100002+i,r,f'ladder_r{r}_{i}','EN'if i==0 else'FI')for i in range(2)]
 write(R/'LADDER_INPUT_SEAL1186.json',dict(packets=pp,null_seeds=[1186150002,1186150003],null_law='Preserve first49glyphs and perbodyhistogram; independently shuffle eachbodytail49onward; deterministic seed replay.'))
 for rung in('C24','C12','R'):
  outs=[];inputs=[]
  for isnull in(False,True):
   for i,p in enumerate(pp):
    a=read(ROOT/p['answer']['path']);ct=null(a['ciphertext'],1186150002+i)if isnull else a['ciphertext'];s=dict(config=config(r),ct=ct,first_death=(rung=='R'))
    if rung!='R':s['crib']=[[v if t<int(rung[1:])else -1 for t,v in enumerate(row)]for row in a['plaintext']]
    inputs.append((a,ct,isnull))
    if(dt.datetime.now(dt.timezone.utc)-START).total_seconds()+130>9600:outs.append(dict(status='UNRUN_TIME_LIMIT'))
    else:outs.append(call(s,120,f'ladder_{rung}_r{r}_{i}'+('_null'if isnull else'')))
  write(R/f'LADDER_SEAL_{rung}1186.json',dict(outputs=outs,all4sealed_before_grading=True))
  gs=[null_grade(o,config(r),ct)if isnull else grade(o,a)for o,(a,ct,isnull)in zip(outs,inputs)];passed=all(g.get('success',g.get('gate_success',False))for g in gs);rows.append(dict(rung=rung,outputs=outs,grades=gs,passed=passed));write(R/'LADDER1186.json',dict(rows=rows))
 Lstar=next((h for h in('R','C12','C24')if any(x['rung']==h and x['passed']for x in rows)),None)
 if Lstar is None:return dict(pilot_powered=True,ladder=rows,gate='NOT_RUN_NO_POWERED_RUNG',Lstar=None)
 write(R/'GATE_FREEZE1186.json',dict(r=r,rung=Lstar,cap_each=120,plant_seeds=list(range(1186400000,1186400004)),null_seeds=list(range(1186450000,1186450004)),rule='>=3of4>=1007/1027plus exact legal reencryption; all4matchednullscompleteandnotreadable. All8outputs sealed before grading.'))
 checkpoint('GATE_FREEZE1186 before reserved plants')
 gp=[plant(1186400000+i,r,f'gate_r{r}_{i}','EN'if i%2==0 else'FI')for i in range(4)];write(R/'GATE_INPUT_SEAL1186.json',dict(packets=gp,null_seeds=list(range(1186450000,1186450004)),before_any_decode=True));outs=[];inputs=[]
 for isnull in(False,True):
  for i,p in enumerate(gp):
   a=read(ROOT/p['answer']['path']);ct=null(a['ciphertext'],1186450000+i)if isnull else a['ciphertext'];s=dict(config=config(r),ct=ct,first_death=(Lstar=='R'))
   if Lstar!='R':s['crib']=[[v if t<int(Lstar[1:])else -1 for t,v in enumerate(row)]for row in a['plaintext']]
   inputs.append((a,ct,isnull))
   outs.append(dict(status='UNRUN_TIME_LIMIT')if(dt.datetime.now(dt.timezone.utc)-START).total_seconds()+130>9600 else call(s,120,f'gate_r{r}_{i}'+('_null'if isnull else'')))
 write(R/'GATE_OUTPUT_SEAL1186.json',dict(outputs=outs,all8sealed_before_grading=True));gs=[null_grade(o,config(r),ct)if isnull else grade(o,a)for o,(a,ct,isnull)in zip(outs,inputs)];passed=sum(g.get('gate_success',False)for g in gs[:4])>=3 and all(g.get('success',False)for g in gs[4:]);write(R/'OWNER_GATE1186.json',dict(status='PASS'if passed else'FAIL',grades=gs,outputs=outs,Lstar=Lstar))
 return dict(pilot_powered=True,ladder=rows,gate='PASS'if passed else'FAIL',Lstar=Lstar)
