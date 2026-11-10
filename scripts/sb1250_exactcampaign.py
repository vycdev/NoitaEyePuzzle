"""Corrected exact-support plants; unchanged frozen numerical solver."""
from sb1250_campaign import call
from sb1250_model import *
def freeze():
 clock('exact_stage4_freeze')
 dump('EXACT_FREEZE1250',dict(utc=utc(),generator_amendment=pin(R/'GENERATOR_AMENDMENT1250.json'),implementation=[pin(p)for p in sorted((ROOT/'scripts').glob('sb1250_*.py'))]+[pin(ROOT/'scripts/sb1250_consensus.cpp'),pin(G/'consensus')],source=pin(R/'SOURCES1250.json'),encoder=pin(R/'ENCODER1250.json'),probes=pin(R/'PROBES1250.json'),settings=read(R/'FREEZE1250.json')['settings'],pilot_tree=read(R/'FREEZE1250.json')['pilot_tree'],success_rule='Pilot2/2 legal keys and full replay; highest pilot pass and one levelup full4plants+2nulls,3/4 and no certified readable null. K text/q supplied: no text-discovery claim.',seeds=[1250001300000,1250001999999],no_initial_variant_credit=True,source_book_selection='Each four-plant cohort alternates the two reserved books within each language by seed parity.',no_gate_or_Eye_call=True))
 checkpoint('freeze exact support generator fresh seeds and unchanged sparse solver')
def cohort(s,role,count=2,budget=300):
 clock('exact_before_'+role+str(s));items=[];offset={'pilot':1300000,'full':1400000}[role]
 for i in range(count):
  lang='EN'if i%2==0 else'FI';seed=1250000000000+offset+s*100+[0,1,3,4][i];p,a=plant(lang,seed,s);tag=f'exact_{role}_s{s}_{i}';ap=G/'answers'/(tag+'.json');write(ap,a);items.append((tag,p,ap))
 if role=='full':
  for i in range(2):
   tag=f'exact_{role}_s{s}_null{i}';p,cert=matched_null(items[i][1],1250001500000+s*100+i);ap=G/'answers'/(tag+'.json');write(ap,dict(null=True,certificate=cert));items.append((tag,p,ap))
 dump('EXACT_INPUTS_'+role+str(s),dict(utc=utc(),answers=[pin(ap)for _,_,ap in items],s=s,role=role))
 receipts=[call(p,tag,budget)for tag,p,_ in items]
 dump('EXACT_SEAL_'+role+str(s),dict(utc=utc(),outputs=[r['output']for r in receipts],sealed_before_grade=True))
 rows=[]
 for tag,p,ap in items:
  a=read(ap);o=read(G/'outputs'/(tag+'.json'));valid=False
  if o.get('key'):
   try:valid=verify(p,o['key'])
   except AssertionError:valid=False
  null=a.get('null',False);row=dict(tag=tag,null=null,status=o['status'],valid=valid,seconds=o.get('seconds'))
  if null:row['null_clear']=not valid
  else:row.update(correct_characters=sum(x==y for rr,ss in zip(o['key']['plaintext'],a['plaintext'])for x,y in zip(rr,ss))if valid else None,total_characters=1027,owner_pass=valid)
  rows.append(row)
 r=dict(utc=utc(),s=s,role=role,rows=rows,passed=sum(x.get('owner_pass',False)for x in rows),nulls_clear=all(x.get('null_clear',True)for x in rows));dump('EXACT_GRADE_'+role+str(s),r);checkpoint('exact support sealed '+role+' s'+str(s));return r
def main():
 if sys.argv[1]=='freeze':freeze();return
 assert (R/'LADDER1250.json').exists(),'INITIAL_OWN_CONTROLLER_MUST_FINISH_AND_REAP_BEFORE_NEW_SOLVERS';clock('exact_stage4_start');s=4;passed=[];history=[];tree=read(R/'EXACT_FREEZE1250.json')['pilot_tree']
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
   if (DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()<6*603+600:break
   r=cohort(level,'full',4,600);full.append(r)
   if r['passed']>=3 and r['nulls_clear']:sstar=level if sstar is None else max(sstar,level)
 dump('EXACT_LADDER1250',dict(utc=utc(),pilots=history,full=full,s_star_K=sstar,lowest_rung='K not powered'if sstar is None else'K',status='STOP_S2_FAILED'if not passed else'COMPLETE_K',lower_rungs='NOT_ELIGIBLE'if sstar is None else'PENDING',no_Eye_run=True))
 clock('exact_stage4_complete');checkpoint('exact support K ladder outcome')
if __name__=='__main__':main()
