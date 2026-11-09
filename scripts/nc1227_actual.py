"""Frozen Eye/parent structural minimum calls, never a plaintext decoder."""
from nc1227_engine import *
def trivial_upper(obs,kind,pool):
 V=sorted({c for row in obs for g,h,c in row if g!=h})
 if not set(V)<=set(POOLS[pool]):return None
 lens=GROUPS[kind]or[41,42];key=dict(names=list(range(83)),lens=lens,q=[0]*len(obs),sign=[1]*len(obs));assert witness(obs,key,V)
 return dict(key=key,V=[list(c)for c in V])
def focused_minimum(obs,kind,pool,budget,tag):
 tick=time.monotonic();cs,why=cores(obs,kind);lb,hv=hitting(cs,POOLS[pool]);available=max(.1,budget-5)
 first=available/2 if lb is not None and lb<=6 and kind!='IDENTITY'else available
 r=solve(obs,kind,POOLS[pool],first,known=trivial_upper(obs,kind,pool),tag=tag);decisions=[]
 while r['status']=='UNKNOWN'and r['lower']is not None and r['lower']<=6 and available-(time.monotonic()-tick)>1:
  upper=r.get('upper');limit=6 if upper is None or upper>6 else (r['lower']+upper-1)//2
  m,x,p,v,split=cpmodel(obs,kind,POOLS[pool],cs,capcost=limit);assert not m.validate(),m.validate();s=cp_model.CpSolver();s.parameters.num_search_workers=1;s.parameters.max_time_in_seconds=max(.01,available-(time.monotonic()-tick));s.parameters.random_seed=1227;tt=time.monotonic();st=s.solve(m)
  path=G/f'inputs/{tag}_cost{limit}.pbtxt';m.export_to_file(str(path));decisions.append(dict(cost_cap=limit,status=s.status_name(st),seconds=time.monotonic()-tt,model=pin(path)))
  if st==cp_model.INFEASIBLE:r['lower']=max(r['lower'],limit+1)
  elif st in(cp_model.OPTIMAL,cp_model.FEASIBLE):
   V=sorted(c for c,z in v.items()if s.value(z));key=extract(s,x,p,split,kind);assert witness(obs,key,V)and len(V)>=r['lower'];r.update(upper=len(V),V=[list(c)for c in V],key=key)
  else:break
  if r.get('upper')is not None and r['upper']==r['lower']:r.update(status='OPTIMAL',k_min=r['upper'],proof='Exact conflict/finite lower bound plus frozen tight-cost CP decisions, matched by a scalar-replayed complete legal witness.')
 r['few_decisions']=decisions;r['few_at_most6_refuted']=r['status']=='INFEASIBLE_POOL'or(r['lower']is not None and r['lower']>6);r['seconds']=time.monotonic()-tick
 return r
def count_optima(obs,kind,pool,r,seconds=5):
 if r['status']=='INFEASIBLE_POOL':return dict(status='EXACT',count_capped=0,cap=32)
 if r.get('k_min')is None:return dict(status='MINIMUM_NOT_CERTIFIED',count_capped=None,cap=32)
 if kind=='IDENTITY' or r['k_min']==0:return dict(status='EXACT',count_capped=1,cap=32,reason='Every moved-glyph target is forced for identity; at cost0 only the empty set exists.')
 from pysat.card import CardEnc
 from pysat.solvers import Solver
 from nc1227_finite import decide
 tick=time.monotonic();ids={c:i+1 for i,c in enumerate(POOLS[pool])};k=r['k_min'];formula=[[ids[tuple(c)]for c in core if tuple(c)in ids]for core in r['cores']];formula+=CardEnc.equals(list(ids.values()),bound=k,top_id=len(ids),encoding=1).clauses
 count=1;known=set(map(tuple,r['V']));formula.append([-ids[c]for c in known]);examined=0;solutions=[dict(V=r['V'],key=r['key'])]
 def seal(result):
  p=G/f'outputs/optima_{kind}_{pool}.json';write(p,dict(solutions=solutions,examined=examined))
  sets=[set(map(tuple,a['V']))for a in solutions]
  return result|dict(witnesses=pin(p),observed_union=[list(c)for c in sorted(set.union(*sets))],observed_intersection=[list(c)for c in sorted(set.intersection(*sets))])
 with Solver(name='g3',bootstrap_with=formula)as sat:
  while time.monotonic()-tick<seconds:
   if not sat.solve():return seal(dict(status='EXACT',count_capped=count,cap=32,examined=examined,seconds=time.monotonic()-tick))
   mm=set(sat.get_model());V={c for c,z in ids.items()if z in mm};assert len(V)==k;examined+=1
   legal,key,method=decide(obs,kind,V,min(.15,max(.01,seconds-(time.monotonic()-tick))))
   if legal is None:
    m,x,p,v,split=cpmodel(obs,kind,POOLS[pool],fixedV=V);s=cp_model.CpSolver();s.parameters.num_search_workers=1;s.parameters.max_time_in_seconds=max(.01,min(.3,seconds-(time.monotonic()-tick)));st=s.solve(m)
    if st in(cp_model.OPTIMAL,cp_model.FEASIBLE):key=extract(s,x,p,split,kind);legal=True
    elif st==cp_model.INFEASIBLE:legal=False
    else:break
   if legal:
    assert witness(obs,key,V);count+=1;solutions.append(dict(V=[list(c)for c in sorted(V)],key=key))
    if count>=32:return seal(dict(status='CAPPED_COUNT_CERTIFIED',count_capped=32,cap=32,examined=examined,seconds=time.monotonic()-tick))
   sat.add_clause([-ids[c]for c in V])
 return seal(dict(status='INCOMPLETE_TIME_LIMIT',count_lower=count,count_capped=None,cap=32,examined=examined,seconds=time.monotonic()-tick))
def null_supplement():
 rows=[]
 for kind in GROUPS:
  values=[];restricted=[]
  for i in range(200):
   p=G/f'inputs/null_{kind}_{i}.json'
   if not p.exists():continue
   raw=read(p)['obs'];obs=[[(g,h,tuple(c))for g,h,c in row]for row in raw]
   for pool,out in [('P_ALL',values),('P_S3',restricted)]:
    a=trivial_upper(obs,kind,pool)
    if a is not None:out.append(dict(i=i,cost=len(a['V']),scalar_replay=True))
  rows.append(dict(group=kind,P_ALL=dict(verified=len(values),range=[min((r['cost']for r in values),default=None),max((r['cost']for r in values),default=None)],costs=values),P_S3=dict(verified=len(restricted),range=[min((r['cost']for r in restricted),default=None),max((r['cost']for r in restricted),default=None)],costs=restricted)))
 dump('NULL_UPPER_WITNESSES1227',dict(utc=utc(),rows=rows,method='Universal identity naming and identity transport in every enlarged public group; release exactly targets with a moved-glyph equation. Scalar replay of every retained equation. No optimum, lower bound, original output seal or pilot power changes.'))
 return {r['group']:r for r in rows}
def seal_partial_panels():
 for kind in GROUPS:
  if (R/f'PILOT_{kind}_1227.json').exists():continue
  panels=[];allrows=[];allnull=[]
  for pool in ['P_S3','P_ALL']:
   rr=[read(p)for i in range(200)if(p:=G/f'outputs/pilot_{kind}_{pool}_{i}.json').exists()];nn=[read(p)for i in range(200)if(p:=G/f'outputs/null_{kind}_{pool}_{i}.json').exists()];allrows+=rr;allnull+=nn;power={};maximum={}
   for lang in ['EN','FI']:
    power[lang]={};maximum[lang]={}
    for c in [1,2]:
     chosen=[r for r in rr if r['language']==lang and r['count']==c and r['ordinal']<20];yes=sum(r['localized_in_an_optimal_V']for r in chosen);power[lang][str(c)]=yes;maximum[lang][str(c)]=yes+20-len(chosen)
   lows=sorted(1000000 if r['status']=='INFEASIBLE_POOL'else r['lower']for r in nn)
   panels.append(dict(pool=pool,powered=len(rr)==200 and all(v>=18 for a in power.values()for v in a.values()),power_status='FAILED_POWER'if any(v<18 for a in maximum.values()for v in a.values())else'INCOMPLETE_TIME_LIMIT',localization=power,maximum_possible_localization=maximum,plants=len(rr),planned_plants=200,exact_minima=sum(r['status']=='OPTIMAL'for r in rr),zero_controls=sum(r['count']==0 and r['k_min']==0 for r in rr),upper_bound_controls=sum(r['upper']is not None and r['upper']<=r['count']for r in rr),plant_lower_range=[min((r['lower']for r in rr if r['lower']is not None),default=None),max((r['lower']for r in rr if r['lower']is not None),default=None)],plant_upper_range=[min((r['upper']for r in rr if r['upper']is not None),default=None),max((r['upper']for r in rr if r['upper']is not None),default=None)],nulls=len(nn),planned_nulls=200,null_exact=sum(r['status']=='OPTIMAL'for r in nn),null_pool_infeasible=sum(r['status']=='INFEASIBLE_POOL'for r in nn),null_lower_range=[min((r['lower']for r in nn if r['lower']is not None),default=None),max((r['lower']for r in nn if r['lower']is not None),default=None)],null_upper_range=[min((r['upper']for r in nn if r['upper']is not None),default=None),max((r['upper']for r in nn if r['upper']is not None),default=None)],null_lower_q01=lows[1]if len(nn)==200 else None,null_lower_q05=lows[9]if len(nn)==200 else None))
  bulk=G/f'outputs/panel_{kind}_partial.json';write(bulk,dict(group=kind,rows=allrows,nulls=allnull));dump('PILOT_'+kind+'_1227',dict(group=kind,status='PARTIAL_STAGE1_TIME_LIMIT',panels=panels,bulk=pin(bulk),reason='Original70minute stage budget, with8minutes reserved for the frozen structural actual-input calls. Every completed output is retained; no case is rerun.'))
def freeze():
 clock('stage1_distribution_freeze',True);pushed('PILOT_FREEZE1227');assert read(R/'CORE_ORACLE1227.json')['status']=='PASS';pushed('D83_AMENDMENT1227');seal_partial_panels();supp=null_supplement();panels=[]
 for expected in read(R/'PINS1227.json')['pins']:assert pin(ROOT/expected['path'])==expected
 audit=read(G/'reservation_audit.json');books=read(R/'SOURCES1227.json')['books'];source_rows=[dict(book=b['book'],language=b['language'],previously_reserved=b['book']in(audit['numeric_union']if type(b['book'])is int else audit['strings']))for b in books];source_ok=not any(b['previously_reserved']for b in source_rows)
 dump('SOURCE_QUALIFICATION1227',dict(utc=utc(),status='PASS'if source_ok else'FAILED_FRESH_SOURCE_REQUIREMENT',books=source_rows,explanation='The manually substituted Finnish annual list omitted the reserved-ID filter. Both Radio1927/1928 were already reserved through1226, although their title strings passed the normalization check. Original packets, outputs and reservations are preserved; no fresh-source power or Eye fit label is credited. The public Gutenberg Finnish catalogue was checked for a disjoint replacement; no unreserved listed ID was available in the remaining70minute stage budget.',replacement_catalogue=pin(G/'books/fi_catalog.html')if(G/'books/fi_catalog.html').exists()else None,all_Eye_claims_calibration=True))
 for kind in GROUPS:
  p=R/f'PILOT_{kind}_1227.json'
  if p.exists():
   panel=read(p);panel['original_receipt']=pin(p)
   for row in panel['panels']:
    if supp[kind][row['pool']]['verified']==200:row['null_upper_range']=supp[kind][row['pool']]['range']
    row['diagnostic_power_rule']=row['powered']
    if not source_ok:row['powered']=False;row['power_blocker']='FAILED_FRESH_SOURCE_REQUIREMENT'
   panels.append(panel)
  else:panels.append(dict(group=kind,status='INCOMPLETE_STAGE1_TIME_LIMIT'))
 f=dict(utc=utc(),definition=read(R/'PILOT_FREEZE1227.json'),panels=panels,oracle=pin(R/'ORACLE1227.json'),overlap_oracle=pin(R/'OVERLAP_ORACLE1227.json'),core_oracle=pin(R/'CORE_ORACLE1227.json'),D83_amendment=pin(R/'D83_AMENDMENT1227.json'),source_qualification=pin(R/'SOURCE_QUALIFICATION1227.json'),actual_code=[pin(ROOT/'scripts'/n)for n in ['nc1227_engine.py','nc1227_finite.py','nc1227_actual.py']],Eye_parent_seals=pin(R/'PINS1227.json'),actual_minimum_cap_seconds=min(300,max(5,int((dt.datetime.fromisoformat(read(R/'PILOT_FREEZE1227.json')['stage1_deadline'])-dt.datetime.now(dt.timezone.utc)).total_seconds()-180)//6)),actual_optimum_set_count_cap=32,actual_count_seconds=5,actual_strategy='If the initial sound core bound is <=6, split the available minimization time between optimization and a tight <=6 feasibility decision, then bracket a found <=6 witness while time remains. Otherwise optimize throughout. Every inner model and decision is sealed; this is one bounded structural call, not repeated Eye recovery.',actual_calls=[dict(group=k,pool=p,input='sealed framed Eye')for k in GROUPS for p in ['P_S3','P_ALL']],parents='All eight exact framed direct parents: verify a common S83 glyph conjugacy on all515copy equations in both directions, recompute sound cores, replay any optimum witness, and inherit the equality of minimum costs by the explicit bijection. No independent contrast claim.',no_recovery_gate=True,trivial_upper='Every enlarged group contains identity. Retain exactly the g==h equations under identity naming/identity transports and release every moved-glyph target cell if its pool permits. This supplies a scalar-verified universal upper witness and identical formula supplements the null panels; it changes no lower bound, optimum or pilot power result.',labels='Only powered family/pool panels receive a label. Exact Eye minimum and a certified empirical null quantile comparison required. Unknown bounds are UNKNOWN, never NULLLIKE.',prior_information='All-nine public window geometry and historical group contradictions are calibration; no blind or held-out claim.',access_deviation='An unapproved command opened generated/ck1225/inputs/Eye_mixed_actual_union.pbtxt and piped its output to head before this freeze. It returned only eight variable declarations/domains, no ciphertext relation, assignment or verdict. Opening the Eye-derived model breached the stage input rule. No returned target relation or result was used; all Eye claims are calibration, with no blind or held-out claim.')
 dump('NEARCOPY1227',f);checkpoint('stage1 synthetic distributions and structural Eye freeze');pushed('NEARCOPY1227')
def prepare():
 pushed('NEARCOPY1227');clock('frozen_actual_packet_access',True);old=read(R/'PINS1227.json');ep=old['Eye_inherited_seal'];assert pin(ep['path'])==ep;obj=read(ep['path']);eye=obj.get('ciphertext',obj.get('ct'));assert list(map(len,eye))==L
 pp=[]
 for p in old['parents_inherited_seals']:
  assert pin(ROOT/p['path'])==p;obj=read(ROOT/p['path']);pp.append(obj.get('ct',obj.get('ciphertext')))
  assert list(map(len,pp[-1]))==L and all(0<=g<83 for row in pp[-1]for g in row)
 assert len(pp)==8
 rows=[]
 for i,p in enumerate(pp):
  rename={};inv={}
  for aa,bb in zip(observations(eye),observations(p)):
   assert len(aa)==len(bb)
   for (g,h,c),(gg,hh,cc)in zip(aa,bb):
    assert c==cc
    for a,b in [(g,gg),(h,hh)]:
     assert rename.get(a,b)==b and inv.get(b,a)==a;rename[a]=b;inv[b]=a
  free=iter(sorted(set(range(83))-set(inv)))
  observed=len(rename)
  for g in sorted(set(range(83))-set(rename)):rename[g]=next(free)
  assert sorted(rename.values())==list(range(83))
  rows.append(dict(parent=i,rename=[rename[g]for g in range(83)],bijective=True,copy_equations=515,observed_glyphs=observed,scope='Only the copy-window transport equations, not arbitrary non-copy body cells.'))
 write(G/'inputs/frozen_actual.json',dict(Eye=eye,parents=pp,conjugacies=rows));dump('ACTUAL_ACCESS1227',dict(utc=utc(),input=pin(G/'inputs/frozen_actual.json'),raw_input_allowlist=[ep]+old['parents_inherited_seals'],framing=SK['framing'],conjugacies=rows));print('prepared frozen Eye +8parents',flush=True)
def run(kind):
 pushed('NEARCOPY1227');clock('actual:'+kind,True);data=read(G/'inputs/frozen_actual.json');obs=observations(data['Eye']);panel=next((p for p in read(R/'NEARCOPY1227.json')['panels']if p['group']==kind),None);rows=[]
 for pool in ['P_S3','P_ALL']:
  clock('actual:'+kind+':'+pool,True);r=focused_minimum(obs,kind,pool,read(R/'NEARCOPY1227.json')['actual_minimum_cap_seconds'],'Eye_'+kind+'_'+pool)
  if r['status']=='INFEASIBLE_POOL':
   cc,why=cores(obs,kind);blocked=next((c for c in sorted(cc,key=lambda c:(len(c),c))if not set(c)&set(POOLS[pool])),None)
   r['unreleasable_core']=[list(c)for c in blocked]if blocked else None
   r['pool_certificate']='Every cell in this sound conflict core lies outside the allowed pool.'if blocked else'Complete finite integer model infeasible; no local core certificate.'
  r['optimal_V_sets']=count_optima(obs,kind,pool,r);pp=[]
  for i,parent in enumerate(data['parents']):
   po=observations(parent);cs,why=cores(po,kind);lb,V=hitting(cs,POOLS[pool]);assert lb is None or r['lower']is None or lb<=r['lower']
   pr=dict(parent=i,minimum_cost_equivalence='Explicit common glyph conjugacy on all515copy equations; inverse bijection gives both inequalities.',status=r['status'],k_min=r['k_min'],lower=r['lower'],upper=r['upper'],base_core_lower=lb)
   if r.get('key')and r.get('V')is not None:
    rename=data['conjugacies'][i]['rename'];key=r['key']|dict(names=[rename[g]for g in r['key']['names']]);assert witness(po,key,r['V']);pr['witness_replayed']=True
   pp.append(pr)
  p=next((x for x in panel['panels']if x['pool']==pool),None)if panel else None;label=None
  if p and p['powered']:
   if p['nulls']<200:label='UNKNOWN'
   elif r['status']=='INFEASIBLE_POOL':label='NULLLIKE'
   elif r['k_min']is not None:
    k=r['k_min']
    if k<=6 and k<p['null_lower_q01']:label='FIT_FEW'
    elif k>6 and k<p['null_lower_q05']:label='FIT_MANY'
    elif p['null_exact']+p['null_pool_infeasible']==200:label='NULLLIKE'
    else:label='UNKNOWN'
   else:label='UNKNOWN'
  r.update(pool=pool,powered=p['powered']if p else False,label=label,parents=pp,optimal_V_count_note='Base minimum certificate retains one representative; the separately frozen optimal_V_sets field uses cap32 and reports incomplete counting explicitly.',plaintext_decode=False)
  full=G/f'outputs/Eye_{kind}_{pool}.json';write(full,r);compact={k:v for k,v in r.items()if k!='cores'};compact['full_receipt']=pin(full);rows.append(compact);dump('EYE_'+kind+'_1227',dict(group=kind,rows=rows));print('Eye',kind,pool,r['status'],r['lower'],r['upper'],label,round(r['seconds'],2),flush=True)
 dump('EYE_'+kind+'_1227',dict(group=kind,rows=rows))
def queue():
 pushed('NEARCOPY1227');todo=list(GROUPS);active={};last=0;deadline=dt.datetime.fromisoformat(read(R/'PILOT_FREEZE1227.json')['stage1_deadline'])
 try:
  while todo or active:
   while todo and len(active)<2 and dt.datetime.now(dt.timezone.utc)<deadline:
    kind=todo.pop(0);clock('actual_launch:'+kind,True);log=(G/f'logs/actual_{kind}.log').open('w');p=subprocess.Popen([PY,'scripts/nc1227_actual.py',kind],stdout=log,stderr=subprocess.STDOUT,cwd=ROOT,env=os.environ.copy());active[kind]=(p,log,time.monotonic());event('CHILDREN1227',dict(action='actual_launch',kind=kind,pid=p.pid))
   if dt.datetime.now(dt.timezone.utc)>=deadline:
    for kind in todo:dump('EYE_'+kind+'_1227',dict(group=kind,rows=[],status='NOT_RUN_STAGE1_TIME_LIMIT'))
    todo=[]
   for kind,(p,log,tick)in list(active.items()):
    if p.poll()is None and dt.datetime.now(dt.timezone.utc)>=dt.datetime.fromisoformat(read(R/'PILOT_FREEZE1227.json')['stage1_deadline']):p.terminate()
    if p.poll()is not None:
     code=p.wait();log.close();event('CHILDREN1227',dict(action='actual_reaped',kind=kind,pid=p.pid,code=code,seconds=time.monotonic()-tick));print('actual finished',kind,code,flush=True);del active[kind]
   if time.monotonic()-last>30:clock('actual_queue');print('actual workers',[(k,round(time.monotonic()-v[2]))for k,v in active.items()],flush=True);last=time.monotonic()
   if active:time.sleep(1)
 finally:
  for k,(p,log,t)in active.items():
   if p.poll()is None:p.terminate()
   try:p.wait(timeout=5)
   except subprocess.TimeoutExpired:p.kill();p.wait()
   log.close()
if __name__=='__main__':
 {'freeze':freeze,'prepare':prepare,'queue':queue}.get(sys.argv[1],lambda:run(sys.argv[1]))()
