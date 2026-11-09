"""Fresh balanced near-copy panels and clause-pattern matched nulls."""
from nc1227_plants import *
def freeze():
 clock('stage1_start',True)
 f=dict(utc=utc(),stage1_deadline=(dt.datetime.now(dt.timezone.utc)+dt.timedelta(minutes=70)).isoformat(),code=[pin(p)for p in sorted((ROOT/'scripts').glob('nc1227_*.py'))],sources=pin(R/'SOURCES1227.json'),seeds=read(R/'RESERVATIONS1227.json')['seeds'],groups=list(GROUPS),families=FAMILIES,pools={k:[list(c)for c in v]for k,v in POOLS.items()},pilot_per_group_per_pool=dict(EN=100,FI=100,counts=[0,1,2,4],each_count_per_language=25,localization_first_n=20),power_rule='All zero-variant minima zero; legal witness proves k_min <= planted count on every plant; first20 per language at counts1 and2 each have >=18 cases whose planted V itself is certified optimal. Unknown localization is a failure, never silently dropped.',nulls=dict(count=200,source='Fresh clean source-tied structural packets, alternating EN/FI. Relabel each window target independently by a uniform fresh S83 permutation; preserve its isomorph pattern and window coordinates. Same actual target cell is one cost variable.',physical_limit='Independent window target relabels generally assign inconsistent glyphs to shared physical cells. These are exactly the requested clause-pattern nulls, not claimed to be realizable full-body texts.'),minimum_certificate='MaxSAT necessary conflict-core lower bound matching scalar-replayed legal witness, or finite integer CP-SAT optimum. Capped bounds remain UNKNOWN.',optimal_V_count_cap=1,count_scope='min(number of distinct optimal V sets,1): one certified representative only, no uniqueness claim.',per_case_caps=dict(plant_seconds=2,null_seconds=2),null_quantiles='Order statistics index1 and9 (lower empirical 1% and5% on200). Bounds retained; no exact label from unresolved bounds.',labels=dict(FIT_FEW='Powered, exact Eye k<=6 and strictly below exact/null lower-bound1% quantile',FIT_MANY='Powered, exact Eye k>6 and below exact/null lower-bound5% quantile',NULLLIKE='Powered and exact comparison places Eye at or above5% quantile; otherwise UNKNOWN'),Eye_calls='After pushed NEARCOPY1227, one minimization per unique group/pool on sealed framed Eye; direct parents use verified common-conjugacy witnesses plus independent cost/witness replay. No plaintext recovery authorized by structural membership.',development_excluded='Exploratory smoke controls used seeds3122700000+[0,1,2,4], no future panel reuses them; fresh panel starts at3122710000.',model_scope='Structural plants use body entrance potentials and source-class sites, not independent random window keys or a full letter encoder; full hidden-transport decoder would need a separate language recovery pilot and owner gate.')
 dump('PILOT_FREEZE1227',f);checkpoint('stage1 prospective near-copy pilot and exact small oracle')
def run(kind):
 pushed('PILOT_FREEZE1227');clock('pilot:'+kind,True);j=list(GROUPS).index(kind);rows=[];nulls=[]
 for pi,pool in enumerate(['P_S3','P_ALL']):
  for i in range(200):
   if i%10==0:clock('pilot:'+kind+':'+pool)
   lang=('EN','FI')[i%2];count=[0,1,2,4][(i//2)%4];ordinal=i//8;seed=3122710000+j*1000+pi*200+i+(7000 if kind=='D83'else 0)
   if kind=='D83':pushed('D83_AMENDMENT1227')
   obs,a=plant(lang,seed,kind,count,pool);ip=G/f'inputs/pilot_{kind}_{pool}_{i}.json';ap=G/f'answers/pilot_{kind}_{pool}_{i}.json';write(ip,dict(obs=obs,language=lang,seed=seed));write(ap,a)
   r=solve(obs,kind,POOLS[pool],2,known=a);assert r['upper']is not None and r['upper']<=count;assert count!=0 or r['k_min']==0
   r.update(i=i,language=lang,count=count,ordinal=ordinal,seed=seed,pool=pool,planted_V=a['V'],localized_in_an_optimal_V=r['status']=='OPTIMAL'and r['k_min']==count,input=pin(ip),answer=pin(ap));write(G/f'outputs/pilot_{kind}_{pool}_{i}.json',r);rows.append(r)
   if i%20==19:print(kind,pool,'plants',i+1,'exact',sum(x['status']=='OPTIMAL'for x in rows),flush=True)
 # Shared nulls for both pools, a genuinely new clean packet for every null.
 for i in range(200):
  if i%10==0:clock('null:'+kind)
  lang=('EN','FI')[i%2];obs,a=plant(lang,3122800000+j*1000+i,kind,0);no=null(obs,3122810000+j*1000+i);ip=G/f'inputs/null_{kind}_{i}.json';write(ip,dict(obs=no,seed=3122810000+j*1000+i,language=lang))
  for pool in ['P_S3','P_ALL']:
   r=solve(no,kind,POOLS[pool],2);r.update(i=i,pool=pool,input=pin(ip));write(G/f'outputs/null_{kind}_{pool}_{i}.json',r);nulls.append(r)
  if i%20==19:print(kind,'nulls',i+1,flush=True)
 panels=[]
 for pool in ['P_S3','P_ALL']:
  rr=[x for x in rows if x['pool']==pool];nn=[x for x in nulls if x['pool']==pool];power={}
  for lang in ['EN','FI']:
   power[lang]={str(c):sum(x['localized_in_an_optimal_V']for x in rr if x['language']==lang and x['count']==c and x['ordinal']<20)for c in [1,2]}
  panels.append(dict(pool=pool,powered=all(v>=18 for a in power.values()for v in a.values()),localization=power,plants=200,exact_minima=sum(x['status']=='OPTIMAL'for x in rr),zero_controls=50,upper_bound_controls=200,plant_lower_range=[min(x['lower']for x in rr),max(x['lower']for x in rr)],plant_upper_range=[min(x['upper']for x in rr),max(x['upper']for x in rr)],nulls=200,null_exact=sum(x['status']=='OPTIMAL'for x in nn),null_pool_infeasible=sum(x['status']=='INFEASIBLE_POOL'for x in nn),null_lower_range=[min((x['lower']for x in nn if x['lower']is not None),default=None),max((x['lower']for x in nn if x['lower']is not None),default=None)],null_upper_range=[min((x['upper']for x in nn if x['upper']is not None),default=None),max((x['upper']for x in nn if x['upper']is not None),default=None)],null_lower_q01=sorted(1000000 if x['status']=='INFEASIBLE_POOL'else x['lower']for x in nn)[1],null_lower_q05=sorted(1000000 if x['status']=='INFEASIBLE_POOL'else x['lower']for x in nn)[9]))
 write(G/f'outputs/panel_{kind}.json',dict(group=kind,panels=panels,rows=rows,nulls=nulls));dump('PILOT_'+kind+'_1227',dict(group=kind,panels=panels,bulk=pin(G/f'outputs/panel_{kind}.json')));print('DONE',kind,panels,flush=True)
if __name__=='__main__':freeze()if sys.argv[1]=='freeze'else run(sys.argv[1])
