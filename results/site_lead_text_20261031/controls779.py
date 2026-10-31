print('779_CONTROLS_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from base779 import *
import reduce779 as V
def ledger(**kw):
 s=dict(controls_done=True,failed_control=False,complete=True,source_failed=False,instrument=True,powered=True,logic_repairs=0,no_value_repairs=0,formatting_repairs=0,no_value_rate_failed=False,removed_edges={},dropped_trials={},repairs=[]);s.update(kw);return s
def fixture_rows(label,n=64):
 out=[]
 for i in range(n):
  for a in PRIMARY:
   aa=a.removesuffix('_NULL');_,bx,scope,w,mode=SPECS[aa]
   positive=(label=='SB3_LEADS'and a==PRIMARY[0]and i<16)or(label=='SB3_K0'and a==PRIMARY[1]and i<16)or(label=='NULL_REACHES'and a==PRIMARY[3]and i==0)or(label=='SB3_EVEN'and((a==PRIMARY[0]and i<12)or(a in PRIMARY[1:3]and i>=n-12)))
   sizes=[2]*41+[3]*17+[4]*35+[5]*18
   r=dict(trial=779000000+i,index=i,id=a,stage='fixture',control=a.endswith('_NULL'),language='en'if i%2==0 else'fi',book='fixture'+str(i%2),packet_hash=digest([i,a]),source_hash=digest([i,text_tag(aa)]),component_sizes=sizes,lag=[0]*64,event_bins=[4,9,13,30,17],rank_bins=[0]*5,closure_status='EXACT',doubles=0,triangle_failures=0,closure_nodes=0,merged_windows=12,M=12,graph_M=252,X=6,closures_m=7,short_survival=[True]*3,w=w,back=3 if bx else 0,back_short=False,mode=mode,back_variant='BX'if bx else'unchanged',source_tag=text_tag(aa),text_tag=text_tag(aa),site_scope=scope,plan_hash=V.expected_hash(aa),R=363,J=111,class_histogram={'2':41,'3':17,'4':35,'5':18},fork={m:dict(exact=False,prefix=[False]*k,first_return=None)for m,k in [('MASK1',25),('MASK2',22)]})
   r['fork']['both4']=False
   for j,x in zip([0,4,8,16,32],[4 if positive else 14,11,17,34,17]):r['lag'][j]=x
   r.update(S2=sum(r['lag'][:32]),E8=sum(r['lag'][:8])/sum(r['lag'][:32]),bins=[sum(r['lag'][x:y])for x,y in [(0,4),(4,8),(8,16),(16,32),(32,64)]],**FLOORS)
   r['role_seal']=digest([r['trial'],a,'fixture',r['packet_hash']]);out.append(V.augment(r))
 by={(r['trial'],r['id']):r for r in out}
 for r in out:
  if r['control']:r['parent_hash']=by[r['trial'],PRIMARY[0]]['packet_hash']
 return out
def assert_recipe(arm,sites,back,scope):
 # Counterfactual consumer checks the complete set, not just a metadata tag.
 p=plan779(arm);assert set(map(tuple,sites))==set(map(tuple,p['sites'])),'wrong equality edges'
 assert(back,scope)==SPECS[arm][1:3],'unequal machine assignment'
def wrong_plan(scope='ALL',sbforward=False,sbearly=False):
 with text_context(True,scope):
  if scope!='SB3L':return S.plan(2)['sites']
  bases=L32 if sbearly else[h for h in L32 if h[2]-S.FORK[h[:2]]>=4]
  wanted=sorted({(i,j,x)for i,j,t in bases for x in range(max(S.FORK[i,j]+1,t-3),min(L[i],L[j],t+(2 if sbforward else 1)))})
  selected=[]
  for h in bases+[h for h in wanted if h not in bases]:
   if not S.feasible(S.closure(selected+[h])):selected.append(h)
  return selected
def preflight():
 clock('stage0_controls_before');native();paths=[]
 names={'map_corner_redteam_20261031':['run759.py','source759.py','stages759.py','core759.cpp','keys759.cjs','validate759.py'],'clean_class_corner_20261031':['base766.py','cohort766.py','reduce766.py'],'floor_multiplicity_20261031':['common770.py','reduce770.py'],'delay_window_text_20261031':['base772.py','source772.py','reduce772.py','validate772.py'],'fair_back_text_20261031':['base775.py','reduce775.py','pre775.py','stages775.py'],'first_bin_fence_20261031':['base762.py','fence762.py'],'key_selected_return_20261031':['boot754.py'],'solver_portfolio_eye_20261031':['watch765.cpp']}
 for folder,nn in names.items():paths +=[ROOT/'results'/folder/n for n in nn]
 save('PINS.json',dict(code={str(p.relative_to(ROOT)):sha(p)for p in paths},libraries={str(p.resolve()):sha(p)for p in G.glob('*.dylib')},Eye_receipts={p:sha(ROOT/p)for p in ['results/repeat_map_20261029/EYE_REPEAT_MAP.json','results/coded_input_deck_20261030/PASSAGE_POSITIONS.json','results/eye_return_ties_20261030/SITES.json']},watch_adapter='765 mechanism via776 child-own-clock heartbeat adapter, task-local path; no ps/libproc',isolation='775 and772 bytecode execute with task-local __file__; every inherited clock rebound before use'))
 save('REPAIRS.json',dict(precohort_no_value=[dict(issue='Isolated smoke import required task entry sys.path; FAR_PART fixture had nonsignificant32:20 discordances and was corrected to40:12 before first cohort; no cipher cohort values produced')],no_value=[],logic=[],formatting=[],bookkeeping=[]))
 replay=[];seen=collections.defaultdict(set)
 for slot in [0,1]:
  for s in rows(LANE1/'results/fair_back_text_20261031/generated/main'/('part'+str(slot))/'sources.jsonl'):
   # Source tags identify the two unchanged775 recipes; stream, never copy bulk.
   for arm,tag in [('R63_BX',canon([2,3,False,'unfenced'])),('K0_W1',canon([1,0,False,'unfenced']))]:
    if s['source_tag']!=tag or len(seen[arm])>=8 or s['trial']in seen[arm]:continue
    z=OLD775.source(s['trial'],s['index'],arm);assert digest(z)==digest(s),(arm,s['trial']);seen[arm].add(s['trial']);replay.append(dict(arm=arm,trial=s['trial'],index=s['index'],hash=digest(z)))
   if all(len(seen[a])==8 for a in ['R63_BX','K0_W1']):break
  if all(len(seen[a])==8 for a in ['R63_BX','K0_W1']):break
 assert all(len(seen[a])==8 for a in ['R63_BX','K0_W1']);save('775_OBJECT_REPLAY.json',dict(passed=True,objects=replay))
 # Independent component and merged/rank counter checks on16 saved blocks.
 import validate772 as Q
 counters=[]
 for q in rows(LANE1/'results/fair_back_text_20261031/generated/main/part0/packets.jsonl'):
  if q['control']:continue
  r=R.score(q['S']);slow=Q.bfs(q);_,hs,n=R.detect(q['S']);mm=Q.separate_merged(q)
  assert all(r[k]==x for k,x in slow.items()if k not in ['largest','n5'])
  assert Q.separate_rank(q['S'])==V.V775.V.rank_bins(q['S'])
  assert mm=={k:V.V775.V.detector_details(q['S'],hs,n)[k]for k in mm}
  ev,_=B.Q759.distinct_slow(q['S']);assert r['event_bins']==ev;counters.append(dict(trial=q['trial'],id=q['id'],**slow,**mm))
  if len(counters)==16:break
 assert len(counters)==16;save('COUNTER_CONTROLS.json',dict(passed=True,blocks=counters))
 folder=G/'controls';folder.mkdir(exist_ok=True);fledger=folder/'ledger';fledger.mkdir(exist_ok=True);checks=[]
 states={'FAILED_CONTROL':{'failed_control':True},'INCOMPLETE':{'complete':False},'NO_TEXT':{'source_failed':True},'INSTRUMENT_WEAK':{'instrument':False},'UNPOWERED':{'powered':False}}
 for label in V.LABELS:
  rr=fixture_rows(label);save(label+'.json',rr,folder);rr=read(folder/(label+'.json'));seal(ledger(**states.get(label,{})),fledger)
  z=V.tables(rr,'fixture',dict(collections.Counter(r['id']for r in rr)));actual=V.finalizer(z['decision'],fledger);assert actual==label,(label,actual)
  checks.append(dict(label=label,row_count=len(rr),row_hash=digest(rr),table_hash=digest(z),render_hash=digest(V.renderer(z,actual)),state_hash=sha(fledger/'CONTROL_LEDGER.json')))
 save('FINALIZER_REHEARSAL.json',dict(passed=True,frozen_order='trial then PRIMARY',fixtures=checks,all_consumers_real=True))
 rr=fixture_rows('SB3_LEADS');expected=dict(collections.Counter(r['id']for r in rr));faults=[]
 def reject(name,f):
  try:f()
  except(AssertionError,ValueError,KeyError):faults.append(dict(fault=name,rejected=True));return
  raise AssertionError('fault escaped '+name)
 def mutate(name,f):
  bad=copy.deepcopy(rr);f(bad);reject(name,lambda:V.tables(bad,'fixture',expected))
 reject('far sites kept in L32',lambda:assert_recipe('R63_BXL2',wrong_plan(),True,'L32'))
 reject('forward tie in SB3L',lambda:assert_recipe('R63_SB3L',wrong_plan('SB3L',sbforward=True),True,'SB3L'))
 reject('lag1 or3 tied in SB3L',lambda:assert_recipe('R63_SB3L',wrong_plan('SB3L',sbearly=True),True,'SB3L'))
 mutate('L32 given to only one machine',lambda x:x[1].update(site_scope='ALL'))
 mutate('BACK applied to K0 reference',lambda x:x[1].update(back=3))
 mutate('legacy graph rank as M',lambda x:x[0].update(M=252))
 mutate('n5 counts class size at most5',lambda x:x[0].update(n5=len(x[0]['component_sizes'])))
 def exclusive(x):
  r=x[0];r['lag']=[0]*64;r['lag'][0]=4;r['lag'][4]=11;r['lag'][8]=30;r.update(S2=45,E8=15/45,bins=[4,11,30,0,0]);r.update(V.augment(r));r['gates']['S2_band']=False
 mutate('S2 exclusive45',exclusive);mutate('unmatched null',lambda x:x[3].update(parent_hash='wrong'));mutate('pair across trials',lambda x:x[1].update(index=999));mutate('pilot pooled into main',lambda x:x[0].update(stage='pilot'))
 reject('dropped trial retained in one cell',lambda:V.tables(rr,'fixture',expected,{r['trial']for r in rr if r['trial']!=779000000}))
 # Real wrong EVEN branch: all-block share wrongly substitutes discordance share.
 even=fixture_rows('SB3_EVEN');seal(ledger(),fledger);ez=V.tables(even,'fixture');correct=V.finalizer(ez['decision'],fledger)
 wrong='SB3_EVEN'if all(ez['decision']['groups'][PRIMARY[0]]['CMm5']['count']>=.4*ez['decision']['groups'][a]['CMm5']['n']for a in PRIMARY[1:3])else'SB3_LEAN'
 assert correct=='SB3_EVEN'and wrong!=correct;faults.append(dict(fault='EVEN40pct on all blocks',rejected=True,wrong=wrong,correct=correct))
 save('FAULTY_CONSUMERS.json',dict(passed=True,tests=faults,wrong_code_executed=True))
 far=[]
 for label,na,nb,ma,mb in [('FAR_CURES',32,8,40,40),('FAR_PART',40,12,20,40),('FAR_NONE',8,8,40,40)]:
  rr2=[]
  for i in range(64):
   for arm,nn,mn in [('R63_BXL2',na,ma),('R63_BX',nb,mb)]:rr2.append(dict(trial=779000000+i,index=i,id=arm,stage='fixture',book='fixture',language='en'if i%2==0 else'fi',text_tag=arm,largest=5 if(i<nn if arm=='R63_BXL2'else i>=64-nn)else 10,MF=i<mn))
  save(label+'.json',rr2,folder);v=V.far_label(read(folder/(label+'.json')));assert v['label']==label,(label,v);far.append(v)
 save('DESCRIPTIVE_REHEARSAL.json',dict(passed=True,FAR=far))
 names=['S2','E8','raw bins','event bins','rank bins','R','J','M merged_windows','graph_M','X','passages','closures','closures_m','component histogram','largest','n5 exactly5','histogram distance','floor gates','merged floor gates','all CM variants','MF','RUN5','FS5','LATE4','first failure old','first failure merged','MF chain','Eye midranks','corner histograms and bins','fork exact masks','fork prefixes','first return histograms','both at4','common band2x2','paired exact joins','source plan assignment','global drops','no value drops','pilot/main separation','authenticated ledger and repairs','all label branches','renderer','validation adapter','FAR labels']
 descriptive={'E8','raw bins','event bins','rank bins','X','histogram distance','LATE4','Eye midranks','corner histograms and bins','fork exact masks','fork prefixes','first return histograms','both at4','FAR labels'}
 save('CONTROL_CHECKLIST.json',dict(before_first_cohort=True,items=[dict(name=n,classification='DESCRIPTIVE'if n in descriptive else'VERDICT',status='DONE',receipt='DESCRIPTIVE_REHEARSAL.json'if n=='FAR labels'else'COUNTER_CONTROLS.json'if n in ['event bins','rank bins','closures_m']else'FINALIZER_REHEARSAL.json')for n in names]))
 seal(ledger(complete=False));save('PROTOCOL.json',dict(namespace=779000000,specs=SPECS,primary=PRIMARY,report=REPORT,labels=V.LABELS,main=dict(primary=6144,null=3072,report=1024),shrink_order=['report512','primary4096/null2048'],posthoc=['L32','SB3L','BACK3X','spared window','merged card','n5','RUN5','40pct'],no24='775 pinned source feasibility then whole-trial global filter, next same-language index',no_value='whole pair dropped; >1pct cell INCOMPLETE',repair_budget=dict(no_value=4,logic=2,formatting=3),weights='lead applies after review; no Eye run/key bits/gate credit'))
 save('PRE_COHORT_SEAL.json',dict(code={p.name:sha(p)for p in D.glob('*.py')},checklist_hash=sha(D/'CONTROL_CHECKLIST.json'),utc=clock('stage0_seal')['utc']))
 checkpoint('stage0',passed=True)
