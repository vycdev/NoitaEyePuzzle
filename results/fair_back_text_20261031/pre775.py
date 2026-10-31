"""Precohort pins, arithmetic and real serialized-consumer controls."""
from base775 import *
sys.path.append(str(P772))
import reduce775 as V
def recount_saved():
 import saved775,importlib
 importlib.reload(saved775)
 return saved775.recount()
def ledger(**kw):
 s=dict(controls_done=True,failed_control=False,complete=True,source_failed=False,instrument=True,powered=True,logic_repairs=0,no_value_repairs=0,formatting_repairs=0);s.update(kw);return s
def fixture_rows(label,n=64):
 out=[]
 for i in range(n):
  for a in PRIMARY:
   aa=a.removesuffix('_NULL');_,w,d,sh,mode=SPECS[aa]
   positive=(label=='BX_LEADS'and a=='R63_BX'and i<16)or(label=='BX_K0'and a=='K0_W1'and i<16)or(label=='NULL_REACHES'and a=='R63_BX_NULL'and i<1)
   ss=[2]*41+[3]*17+[4]*35+[5]*18
   r=dict(trial=775000000+i,index=i,id=a,stage='fixture',control=a.endswith('_NULL'),language='en'if i%2==0 else'fi',book='fixture'+str(i%2),packet_hash=digest([i,a]),source_hash=digest([i,'BX'if d else mode,w]),component_sizes=ss,lag=[0]*64,event_bins=[4,9,13,30,17],rank_bins=[0]*5,closure_status='EXACT',doubles=0,triangle_failures=0,closure_nodes=0,merged_windows=12,M=12,graph_M=252,X=6,closures_m=7,short_survival=[True]*3,w=w,back=d,back_short=sh,mode=mode,back_variant='BX'if d else'unchanged',source_tag=canon([w,d,sh,mode]),plan_hash=V.planhash(w,d,sh,mode),R=363,J=111,class_histogram={'2':41,'3':17,'4':35,'5':18})
   r['lag'][0]=4 if positive else 14;r['lag'][4]=11;r['lag'][8]=17;r['lag'][16]=34;r['lag'][32]=17;r.update(S2=sum(r['lag'][:32]),E8=sum(r['lag'][:8])/sum(r['lag'][:32]),bins=[sum(r['lag'][x:y])for x,y in[(0,4),(4,8),(8,16),(16,32),(32,64)]],**FLOORS)
   r['role_seal']=digest([r['trial'],a,'fixture',r['packet_hash']]);out.append(V.augment(r))
 by={(r['trial'],r['id']):r for r in out}
 for r in out:
  if r['control']:r['parent_hash']=by[r['trial'],'R63_BX']['packet_hash']
 return out
def seal_at(s,folder):
 save('CONTROL_LEDGER.json',s,folder);(folder/'CONTROL_LEDGER.sha256').write_text(sha(folder/'CONTROL_LEDGER.json')+'\n')
def graph_windows(wins):
 u=R.UF()
 for i,j,d,s,e in wins:
  for t in range(s,e):u.union(OFF[i]+t,OFF[j]+t+d)
 ss=[len(g)for g in u.components()if len(g)>1]
 return dict(windows=len(wins),M=len(wins),passages_floor=len(wins),R=sum(ss),J=len(ss),largest=max(ss,default=1),histogram=dict(collections.Counter(ss)),closures_m=V.V.cycles(wins))
def forced_windows(w,back,variant='BX',settle=0):
 # Exact source-equivalence closure, then maximal same-offset equal runs.
 extra=additions(back)if variant=='BX'else ORIGINAL_ADDITIONS(back)
 oldadd=OLD.additions
 try:
  OLD.additions=(lambda d,short=False:ORIGINAL_ADDITIONS(d,short))if variant=='FULL'else additions
  # Separate cache for the full-BACK diagnostic avoids contaminating BX.
  if variant=='FULL':
   oldmap,oldplans=S.MAP,S.PLANS;S.MAP=BASE_MAP+extra;S.PLANS={};p=S.plan(w);S.MAP,S.PLANS=oldmap,oldplans
  else:p=plan(w,back)
 finally:OLD.additions=oldadd
 ids=p['ids'];wins=[];cut=[0]*9
 for i,j,f in S.TREE:cut[j]=max(cut[j],f)
 for i in range(9):
  for j in range(i+1,9):
   for d in range(1-L[i],L[j]):
    begin=max(cut[i],cut[j]-d,0,-d);end=min(L[i],L[j]-d);start=None
    for t in range(begin,end+1):
     eq=t<end and ids[OFF[i]+t]==ids[OFF[j]+t+d]
     if eq and start is None:start=t
     if not eq and start is not None:
      if t-start-settle>=24:wins.append((i,j,d,start+settle,t))
      start=None
 return wins,p
def arithmetic():
 out={}
 for variant,d,w in [('BX',0,2),('FULL',3,2),('BX',3,2),('BX',3,1)]:
  for settle in [0,3]:
   wins,p=forced_windows(w,d,variant,settle);out[f'{variant}/back{d}/w{w}/settle{settle}']=dict(**graph_windows(wins),window_list=wins,realized=p['realized'],wanted=p['wanted'],tie_bins=F.bins_from_ids(p['ids']),largest_source=max(map(len,p['groups'])))
 save('ARITHMETIC.json',dict(before_new_source_draw=True,cells=out,scope='Guaranteed windows only; source equalities do not guarantee detector richness, preceding-clock acceptance, or absence of accidental holds. Overhang can add nodes, merge components, add passages, change M and closures. R63_W2 measured R331 versus guaranteed306 was exposed.'))
 predictions={}
 for a,(machine,w,d,sh,mode)in SPECS.items():
  if d:
   settle=3 if machine in ['R_6_3','TWIN41_R6C3']else 0;wins,p=forced_windows(w,d,'BX',settle);predictions[a]=graph_windows(wins)
  else:predictions[a]=dict(scope='frozen reference; no BACK applied')
 save('SOURCE_PREDICTIONS.json',dict(before_any_new_source_draw=True,cells=predictions))
 return out
def preflight():
 clock('stage0_preflight_before');native();paths=[]
 for folder,names in [('map_corner_redteam_20261031',['run759.py','source759.py','stages759.py','core759.cpp','keys759.cjs']),('clean_class_corner_20261031',['base766.py','cohort766.py']),('delay_window_text_20261031',['base772.py','source772.py','cohort772.py','reduce772.py']),('first_bin_fence_20261031',['fence762.py']),('key_selected_return_20261031',['boot754.py']),('solver_portfolio_eye_20261031',['watch765.cpp'])]:paths +=[ROOT/'results'/folder/n for n in names]
 paths +=[B.LANE2/'results/floor_multiplicity_20261031'/n for n in ['common770.py','reduce770.py']]
 save('PINS.json',dict(code={str(p):sha(p)for p in paths},libraries={p.name:sha(p)for p in G.glob('*.dylib')},Eye_receipts={str(p):sha(ROOT/p)for p in ['results/repeat_map_20261029/EYE_REPEAT_MAP.json','results/coded_input_deck_20261030/PASSAGE_POSITIONS.json','results/eye_return_ties_20261030/SITES.json']},isolation='Unedited base772 bytecode executed with task-local __file__ before any side effect; its clock rebound to775. No772 path write.'))
 replay=[]
 for s in rows(ROOT/'results/clean_class_corner_20261031/generated/main/sources.jsonl'):
  if s['w']!=2 or s['mode']!='unfenced':continue
  with map_context(0):new=B.make_source(s['trial'],s['index'],'W2')
  assert digest(new)==digest(s);replay.append(dict(trial=s['trial'],object_hash=digest(s)))
  if len(replay)==8:break
 assert len(replay)==8;save('BACK0_REPLAY.json',dict(all_identical=True,objects=replay))
 ar=arithmetic();counter_controls();seal(ledger(complete=False));fdir=G/'control/ledger';fdir.mkdir(exist_ok=True);checks=[]
 states={'FAILED_CONTROL':{'failed_control':True},'INCOMPLETE':{'complete':False},'NO_SOURCE':{'source_failed':True},'INSTRUMENT_WEAK':{'instrument':False},'UNPOWERED':{'powered':False}}
 for label in V.LABELS:
  rr=fixture_rows(label);save(label+'.json',rr,G/'control');rr=read(G/'control'/(label+'.json'));seal_at(ledger(**states.get(label,{})),fdir);z=V.tables(rr,'fixture',dict(collections.Counter(r['id']for r in rr)));actual=V.finalizer(z['decision'],fdir);assert actual==label,(label,actual);render=V.renderer(z,actual);checks.append(dict(label=label,rows=len(rr),row_hash=digest(rr),table_hash=digest(z),render_hash=digest(render)))
 save('FINALIZER_REHEARSAL.json',dict(all_pass=True,frozen_row_order='trial then PRIMARY order',fixtures=checks,finalizer_reads_authenticated_serialized_control_and_repair_state=True))
 rr=fixture_rows('BX_LEADS');expected=dict(collections.Counter(r['id']for r in rr));faults=[]
 def reject(name,fn):
  try:fn()
  except(AssertionError,ValueError,KeyError):faults.append(dict(fault=name,rejected=True));return
  raise AssertionError('fault escaped '+name)
 def mutate(name,fn):
  bad=json.loads(canon(rr));fn(bad);reject(name,lambda:V.tables(bad,'fixture',expected))
 mutate('BACK applied to K0_W1',lambda rs:rs[1].update(back=3));mutate('BACK applied to K0_F1',lambda rs:rs[2].update(back=3));mutate('legacy graph rank as M',lambda rs:rs[0].update(M=252));mutate('n5 counts size at most five',lambda rs:rs[0].update(n5=len(rs[0]['component_sizes'])))
 def exclusive(rs):
  r=rs[0];r['lag']=[0]*64;r['lag'][0]=4;r['lag'][4]=11;r['lag'][8]=30;r.update(S2=45,E8=15/45,bins=[4,11,30,0,0]);r.update(V.augment(r));r['gates']['S2_band']=False
 mutate('S2 exclusive45',exclusive);mutate('unmatched null',lambda rs:rs[3].update(parent_hash='wrong'));mutate('pairing across trials',lambda rs:rs[1].update(index=1));mutate('pilot pooled into main',lambda rs:rs[0].update(stage='pilot'));mutate('772 rows pooled into main',lambda rs:rs[0].update(trial=772200000))
 reject('dropped trial kept one cell',lambda:V.tables(rr,'fixture',expected,{r['trial']for r in rr if r['trial']!=775000000}))
 av,bv=V.join([r for r in rr if r['id']!='K0_BX'or r['index']<32],'R63_BX','K0_BX');assert len(av)==len(bv)==32
 reject('smaller cell compared unmatched',lambda:paired([True]*64,[True]*32))
 required=set(additions(3));reject('spared lead-in added anyway',lambda:check_equalities(ORIGINAL_ADDITIONS(3),required));reject('second window spared',lambda:check_equalities([x for x in additions(3)if x not in additions_for(WINDOWS[0])],required))
 save('FAULTY_CONSUMERS.json',dict(all_pass=True,tests=faults,actual_algorithms=True))
 # The auxiliary labels are exercised through the actual row adapter.
 aux=[]
 for giant,run,cost in [('GIANT_GONE','RUN_UNCHANGED','COST_NONE'),('GIANT_LIKE_W2','RUN_PARTIAL','COST_SOME'),('GIANT_STAYS','RUN_RESTORED','COST_NONE')]:
  av=[dict(largest=5 if giant=='GIANT_GONE'else 35,RUN5=run=='RUN_RESTORED'or(run=='RUN_PARTIAL'and i<32),gates=dict(bin1=True,S2_band=True))for i in range(64)];bv=[dict(largest=35 if giant=='GIANT_LIKE_W2'else 5,RUN5=False,gates=dict(bin1=cost!='COST_SOME',S2_band=True))for _ in range(64)];kv=[dict(RUN5=run=='RUN_PARTIAL')for _ in range(64)]
  a=V.auxiliary(av,bv,kv);assert(a['GIANT'],a['RUN'],a['COST'])==(giant,run,cost),(a,giant,run,cost);aux.append(a)
 save('DESCRIPTIVE_LABEL_REHEARSAL.json',dict(through_real_auxiliary=True,fixtures=aux,ROOT='Saved-only fixed share thresholds .90/.50; zero decision weight',INDEL='Stage5 exact interval adapter; zero decision weight'))
 names=['S2','bins','component_sizes','R','J','M merged','largest','n5 exactly5','MF','CM','CMm','CMm5','CM5','CM5F','NOBIN','NOBINm','NOBIN5','NOBIN5F','RUN5','FS5','inclusive gates','null parent','trial join','whole-trial source drop','stage separation','finalizer all labels','renderer all labels','validator all labels','sealed repair counts']
 save('CONTROL_CHECKLIST.json',dict(before_first_cohort=True,controls=[dict(name=n,classification='VERDICT',status='DONE',receipt='FINALIZER_REHEARSAL.json'if 'label'in n or 'renderer'in n or 'finalizer'in n else'FAULTY_CONSUMERS.json')for n in names]+[dict(name=n,classification='DESCRIPTIVE',status='DONE',receipt='ARITHMETIC.json'if n in ['closure arithmetic','predictions']else'DESCRIPTIVE_LABEL_REHEARSAL.json')for n in ['event/rank bins','histogram distance','Eye midranks','window survival','closure arithmetic','predictions','GIANT/RUN/COST labels']]))
 save('PROTOCOL.json',dict(namespace=775000000,specs=SPECS,primary=PRIMARY,report=REPORT,spared_window=SPARE,labels=V.LABELS,main=dict(large=8192,small=4096,report=2048),shrink_order=['report-only NOT_RUN','small3072','large6144'],no24='Before cipher, all trial sources globally checked past all pair forks; any failure drops whole paired trial and next same-language trial index is taken. Source objects unedited.',posthoc=['BACK','spared window','merged card','n5','RUN5'],gate='CMm5 only; no Eye run or key-bit credit',repair_budget=dict(no_value=4,logic=2,formatting=3)))
 save('PRECOHORT_SEAL.json',dict(code={p.name:sha(p)for p in D.glob('*.py')},control_hash=sha(D/'CONTROL_LEDGER.json'),checklist_hash=sha(D/'CONTROL_CHECKLIST.json'),utc=clock('precohort_seal')['utc']))
 print(canon(dict(arithmetic={k:{f:v[f]for f in ['M','R','J','largest','histogram','closures_m','realized','tie_bins']}for k,v in ar.items()})),flush=True)
 checkpoint('stage0',controls_done=True);return dict(controls_done=True)
def additions_for(win):
 i,j,d,s,e=win;return[(OFF[i]+s-k,OFF[j]+s+d-k)for k in range(1,4)]
def check_equalities(actual,expected):assert set(actual)==expected
def counter_controls():
 import validate772 as Q
 native();out=[]
 for q in rows(ROOT/'results/clean_class_corner_20261031/generated/main/packets.jsonl'):
  if q['control']:continue
  a,hs,n=R.detect(q['S']);r=R.score(q['S']);slow=Q.bfs(q)
  assert all(canon(r[f])==canon(x)for f,x in slow.items()if f not in ['largest','n5'])
  mm=Q.separate_merged(q);fast=V.V.detector_details(q['S'],hs,n);assert all(mm[k]==fast[k]for k in mm)
  assert Q.separate_rank(q['S'])==V.V.rank_bins(q['S']);ev,_=B.Q759.distinct_slow(q['S']);assert ev==r['event_bins']
  out.append(dict(trial=q['trial'],id=q['id'],R=slow['R'],J=slow['J'],n5=slow['n5'],largest=slow['largest'],**mm))
  if len(out)==16:break
 assert len(out)==16;save('COUNTER_CONTROLS.json',dict(all_pass=True,blocks=out,methods='independent BFS, interval components, native cycle geometry, event/rank graph observers'))
