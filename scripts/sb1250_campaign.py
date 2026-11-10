"""Frozen sequential, foreground-owned solver calls, sealed before grading."""
from sb1250_model import *
def call(p,tag,budget):
 clock('before_call_'+tag);ip=G/'inputs'/(tag+'.json');op=G/'outputs'/(tag+'.json');assert not op.exists(),'NO_RERUN';write(ip,p);log=G/'outputs'/(tag+'.log');start=time.monotonic()
 with log.open('wb')as f:
  child=subprocess.Popen([PY,'-B',str(ROOT/'scripts/sb1250_solver.py'),str(ip),str(op),str(budget)],stdout=f,stderr=subprocess.STDOUT)
  try:code=child.wait(timeout=budget)
  except subprocess.TimeoutExpired:
   child.kill();code=child.wait();pp=G/'outputs'/(tag+'_progress.json');partial=read(pp)if pp.exists()else{};write(op,dict(partial,status='CAPPED',cause='inclusive foreground child budget',seconds=time.monotonic()-start))
 elapsed=time.monotonic()-start
 if not op.exists():write(op,dict(status='ERROR',returncode=code,seconds=elapsed))
 receipt=dict(tag=tag,pid=child.pid,returncode=code,seconds=elapsed,budget=budget,input=pin(ip),output=pin(op),log=pin(log),reaped=True);dump('CALL_'+tag,receipt);clock('after_call_'+tag);return receipt
def cohort(s,role,count=2,budget=300):
 clock('before_cohort_'+role+str(s));items=[]
 offset={'pilot':300000,'full':400000}[role]
 for i in range(count):
  lang='EN'if i%2==0 else'FI';seed=1250000000000+offset+s*100+i;p,a=plant(lang,seed,s);tag=f'{role}_s{s}_{i}';ap=G/'answers'/(tag+'.json');write(ap,a);items.append((tag,p,ap))
 if role=='full':
  for i in range(2):
   tag=f'{role}_s{s}_null{i}';p,cert=matched_null(items[i][1],1250000500000+s*100+i);write(G/'answers'/(tag+'.json'),dict(null=True,certificate=cert));items.append((tag,p,G/'answers'/(tag+'.json')))
 dump('INPUTS_'+role+str(s),dict(utc=utc(),inputs=[pin(G/'answers'/(tag+'.json'))for tag,_,_ in items],s=s,role=role))
 receipts=[call(p,tag,budget)for tag,p,_ in items]
 # All outputs committed to a single seal before any planted answers are loaded.
 dump('SEAL_'+role+str(s),dict(utc=utc(),outputs=[r['output']for r in receipts],sealed_before_grade=True))
 rows=[]
 for tag,p,ap in items:
  answer=read(ap);out=read(G/'outputs'/(tag+'.json'));valid=False
  if out.get('key'):
   try:valid=verify(p,out['key'])
   except AssertionError:valid=False
  null=answer.get('null',False);row=dict(tag=tag,null=null,status=out['status'],valid=valid,seconds=out.get('seconds'),key_present=bool(out.get('key')))
  if not null:
   row['correct_characters']=sum(x==y for rr,ss in zip(out['key']['plaintext'],answer['plaintext'])for x,y in zip(rr,ss))if valid else None;row['total_characters']=1027;row['owner_pass']=valid and row['correct_characters']>=1007
  else:row['null_clear']=not valid
  rows.append(row)
 result=dict(utc=utc(),s=s,role=role,rows=rows,passed=sum(r.get('owner_pass',False)for r in rows),nulls_clear=all(r.get('null_clear',True)for r in rows));dump('GRADE_'+role+str(s),result);checkpoint('sealed '+role+' support'+str(s));return result
def freeze():
 clock('stage4_freeze');pins=[pin(p)for p in sorted((ROOT/'scripts').glob('sb1250_*.py'))]+[pin(ROOT/'scripts/sb1250_consensus.cpp'),pin(G/'consensus')]
 dump('FREEZE1250',dict(utc=utc(),implementation=pins,novelty=pin(ROOT/'notes/TCBAND_NOVELTY1250_20261110.md'),source=pin(R/'SOURCES1250.json'),information=pin(R/'INFORMATION1250.json'),controls=[pin(R/(x+'.json'))for x in('ENCODER1250','EXHAUSTIVE1250','SUPPLIED_COMPLETION1250')],settings=dict(pilot_seconds=300,full_seconds=600,robust_fraction=.20,fixed_base_fraction=.30,unfixed_base_fraction=.50,max_power=48,initial_constraints='shortest max16orN unique word equations',refinement_batch=32,workers=1),pilot_tree={'4':{'pass':16,'fail':2},'16':{'pass':32,'fail':8},'32':{'pass':48,'fail':24},'2':'terminal','8':'terminal','24':'terminal','48':'terminal'},clarification='This explicit tree resolves the ordinary-binary-search wording in the novelty note; fixed before any pilot. Passing pilots require2/2; full cohort3/4plus2clear nulls. Highest pilot passing s and one level above receive full cohorts. No extrapolated monotonicity claim.',owner_rule='All text supplied atK, so certification measures legal key completion and exact replay, not blind text recovery. Supplied text is never reported as newly readable. No gate or Eye call.',time_limit=DEADLINE.isoformat()))
 checkpoint('freeze sparse common move solver and pilot tree before plants')
def main():
 if sys.argv[1]=='freeze':freeze();return
 clock('stage4_start');s=4;passed=[];history=[];tree=read(R/'FREEZE1250.json')['pilot_tree']
 while True:
  r=cohort(s,'pilot');ok=r['passed']==2;history.append(dict(s=s,passed=r['passed'],needed=2))
  if ok:passed.append(s)
  step=tree[str(s)]
  if step=='terminal':break
  s=step['pass'if ok else'fail']
 full=[];sstar=None
 if passed:
  top=max(passed);grid=[2,4,8,16,24,32,48];levels=[top]+([grid[grid.index(top)+1]]if top<48 else[])
  for level in levels:
   if(DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()<6*603+600:break
   r=cohort(level,'full',4,600);full.append(r)
   if r['passed']>=3 and r['nulls_clear']:sstar=level if sstar is None else max(sstar,level)
 dump('LADDER1250',dict(utc=utc(),pilots=history,full=full,s_star_K=sstar,lowest_rung='K not powered'if sstar is None else'K',status='STOP_S2_FAILED'if not passed else'COMPLETE_K',lower_rungs='NOT_ELIGIBLE'if sstar is None else'PENDING',no_Eye_run=True))
 clock('stage4_complete');checkpoint('K support ladder outcome')
if __name__=='__main__':main()
