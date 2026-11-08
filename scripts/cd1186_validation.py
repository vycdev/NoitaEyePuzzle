"""Conditional selected M1 ladder/gate with sealed outputs and equal caps."""
from cd1186_stage2 import *
def null_grade(o,cfg,ct):
 check(o,cfg,ct)
 if o['status']=='UNSAT':return dict(success=True,readable=False)
 if o['status']!='SAT':return dict(success=False,readable=None)
 from cd1186_readability import score
 s=score(o['plaintext']);return dict(success=not s['accepted_v3'],readable=s['accepted_v3'],score=s)

def selected_validation(r,powered):
 if not powered:return dict(pilot_powered=False,ladder='NOT_RUN_UNPOWERED',gate='NOT_RUN_UNPOWERED',Lstar=None)
 # Each full call retains600s. Budget is a genuine hard limit and no cap is
 # shortened to fit. Preserve3900s for13equal first-death calls + closeout.
 rows=[];pp=[plant(1186100002+i,r,f'ladder_r{r}_{i}','EN'if i==0 else'FI')for i in range(2)]
 write(R/'DECODER_FREEZE1186.json',dict(config=config(r),code=[pin(p)for p in sorted((ROOT/'scripts').glob('cd1186_*'))],binary=pin(G/'cd1186_solver'),caps=600,rungs=['C24','C12','R'],gate_rule='>=3of4>=1007/1027with exact legal equivalent reencryption; all4nullscomplete/noA27v3readable',gate_seeds=[1186400000,1186400003],null_seeds=[1186450000,1186450003],separation='Procedural files only; single executor, not independent or OS enforced.'))
 checkpoint('selected DECODER_FREEZE1186 before fresh ladder solves')
 for rung in('C24','C12','R'):
  outs=[];inputs=[]
  for isnull in(False,True):
   for i,p in enumerate(pp):
    a=read(ROOT/p['answer']['path']);ct=null(a['ciphertext'],1186150002+i)if isnull else a['ciphertext'];s=dict(config=config(r),ct=ct)
    if rung!='R':s['crib']=[[v if t<int(rung[1:])else -1 for t,v in enumerate(row)]for row in a['plaintext']]
    inputs.append((a,ct,isnull))
    if(dt.datetime.now(dt.timezone.utc)-START).total_seconds()+610>7500:outs.append(dict(status='UNRUN_TIME_LIMIT'))
    else:outs.append(call(s,600,f'ladder_{rung}_r{r}_{i}'+('_null'if isnull else'')))
  write(R/f'LADDER_SEAL_{rung}1186.json',dict(outputs=outs,all4sealed_before_grading=True))
  gs=[null_grade(o,config(r),ct)if isnull else grade(o,a)for o,(a,ct,isnull)in zip(outs,inputs)];passed=all(g.get('success',g.get('gate_success',False))for g in gs);rows.append(dict(rung=rung,outputs=outs,grades=gs,passed=passed));write(R/'LADDER1186.json',dict(rows=rows))
 Lstar=next((h for h in('R','C12','C24')if any(x['rung']==h and x['passed']for x in rows)),None)
 if Lstar is None:return dict(pilot_powered=True,ladder=rows,gate='NOT_RUN_NO_POWERED_RUNG',Lstar=None)
 write(R/'GATE_FREEZE1186.json',dict(r=r,rung=Lstar,cap_each=600,plant_seeds=list(range(1186400000,1186400004)),null_seeds=list(range(1186450000,1186450004)),rule='>=3of4>=1007/1027plus exact legal reencryption; all4matchednullscompleteandnotreadable. All8outputs sealed before grading.'))
 checkpoint('GATE_FREEZE1186 before reserved plants')
 gp=[plant(1186400000+i,r,f'gate_r{r}_{i}','EN'if i%2==0 else'FI')for i in range(4)];outs=[];inputs=[]
 for isnull in(False,True):
  for i,p in enumerate(gp):
   a=read(ROOT/p['answer']['path']);ct=null(a['ciphertext'],1186450000+i)if isnull else a['ciphertext'];s=dict(config=config(r),ct=ct)
   if Lstar!='R':s['crib']=[[v if t<int(Lstar[1:])else -1 for t,v in enumerate(row)]for row in a['plaintext']]
   inputs.append((a,ct,isnull))
   outs.append(dict(status='UNRUN_TIME_LIMIT')if(dt.datetime.now(dt.timezone.utc)-START).total_seconds()+610>7500 else call(s,600,f'gate_r{r}_{i}'+('_null'if isnull else'')))
 write(R/'GATE_OUTPUT_SEAL1186.json',dict(outputs=outs,all8sealed_before_grading=True));gs=[null_grade(o,config(r),ct)if isnull else grade(o,a)for o,(a,ct,isnull)in zip(outs,inputs)];passed=sum(g.get('gate_success',False)for g in gs[:4])>=3 and all(g.get('success',False)for g in gs[4:]);write(R/'OWNER_GATE1186.json',dict(status='PASS'if passed else'FAIL',grades=gs,outputs=outs,Lstar=Lstar))
 return dict(pilot_powered=True,ladder=rows,gate='PASS'if passed else'FAIL',Lstar=Lstar)
