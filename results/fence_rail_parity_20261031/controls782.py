print('782_CONTROLS_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from base782 import *
import reduce782 as V,cohort782 as H

def ledger(**kw):
 s=dict(controls_done=True,failed_control=False,complete=True,source_failed_K0=False,instrument=True,powered_K0=True,powered_rails=True,no_value_rate_failed=False,built={a:'BUILT'for a in PRIMARY},removed_edges={},dropped_trials={},repairs=dict(precohort_no_value=[],no_value=[],logic=[],formatting=[],bookkeeping=[]));s.update(kw);return s

def fixture_rows(label,n=64):
 if label=='RAILS_OUT':n=128
 counts={a:2 for a in PRIMARY};counts['R63_SB3L']=40;counts['IRREG_SB3L']=40
 if label=='K0_CATCHES':counts[DIALS[0]]=30
 if label=='K0_CLOSES':counts[DIALS[0]]=20
 if label=='K0_BOUNDED':counts={a:4 for a in PRIMARY}
 if label=='RAILS_COST':counts['IRREG_SB3L']=2
 if label=='RAILS_MIXED':counts={a:4 for a in PRIMARY}
 out=[]
 for i in range(n):
  for a in PRIMARY+NULLS:
   aa=a.removesuffix('_NULL');machine,bx,scope,w,mode=SPECS[aa];positive=not a.endswith('_NULL')and(i<counts[a]if a=='R63_SB3L'else i>=n-counts[a])
   sizes=[2]*41+[3]*17+[4]*35+[5]*18
   r=dict(trial=782000000+i,index=i,id=a,stage='fixture',control=a.endswith('_NULL'),language='en'if i%2==0 else'fi',book='fixture'+str(i%2),packet_hash=digest([i,a]),source_hash=digest([i,text_tag(aa)]),component_sizes=sizes,lag=[0]*64,event_bins=[4,9,13,30,17],rank_bins=[4,9,13,30,17],closure_status='EXACT',doubles=0,triangle_failures=0,closure_nodes=0,merged_windows=12,M=12,graph_M=252,X=6,closures_m=7,short_survival=[True]*3,w=w,back=3 if bx else 0,back_short=False,mode=mode,back_variant='BX'if bx else'unchanged',source_tag=text_tag(aa),text_tag=text_tag(aa),site_scope=scope,plan_hash=digest(plan782(aa)),R=363,J=111,class_histogram={'2':41,'3':17,'4':35,'5':18},fork={m:dict(exact=False,prefix=[False]*k,first_return=None)for m,k in [('MASK1',25),('MASK2',22)]})
   r['fork']['both4']=False
   for j,x in zip([0,4,8,16,32],[4 if positive else 14,11,17,34,17]):r['lag'][j]=x
   r.update(S2=sum(r['lag'][:32]),E8=sum(r['lag'][:8])/sum(r['lag'][:32]),bins=[sum(r['lag'][x:y])for x,y in [(0,4),(4,8),(8,16),(16,32),(32,64)]],**FLOORS)
   raw=[100,0,100,0,100,0,100,0,100,0,100]if label=='RAILS_OUT'and aa=='IRREG_SB3L'else EYE_RAW
   r.update(raw_short=raw,**GAP.ov(raw));r['role_seal']=digest([r['trial'],a,'fixture',r['packet_hash']]);out.append(V.augment(r))
 by={(r['trial'],r['id']):r for r in out}
 for r in out:
  if r['control']:r['parent_hash']=by[r['trial'],r['id'][:-5]]['packet_hash']
 return out

def adapted(rr,stage='fixture',expected=None,admitted=None):
 V.validate(rr,stage,expected,admitted)
 # Same decision adapter used on cohort tables, minimal descriptive payload for controls/power.
 groups={a:dict(events={'CMm5':event([r['CMm5']for r in rr if r['id']==a])},omega=omega_summary([r for r in rr if r['id']==a]),corner_omega=omega_summary(cc)if(cc:=[r for r in rr if r['id']==a and r['CMm5']])else None)for a in sorted({r['id']for r in rr})}
 pairs={a+':'+b:V.pair_table(*V.join(rr,a,b))for a,b in V.PAIRS if V.join(rr,a,b)[0]}
 return dict(groups=groups,pairs=pairs)

def state_for(label):
 s=ledger()
 if label=='FAILED_CONTROL':s['failed_control']=True
 if label=='INCOMPLETE':s['complete']=False
 if label=='NO_TEXT':s['built'].update({a:'NOT_BUILT'for a in DIALS})
 if label=='NOT_BUILT':s['built']['IRREG_SB3L']='NOT_BUILT'
 if label=='INSTRUMENT_WEAK':s['instrument']=False
 if label=='UNPOWERED':s['powered_K0']=s['powered_rails']=False
 return s

def run():
 clock('stage0_before');native();paths=[]
 names={'map_corner_redteam_20261031':['run759.py','source759.py','stages759.py','core759.cpp','keys759.cjs','validate759.py'],'clean_class_corner_20261031':['base766.py','cohort766.py','reduce766.py'],'floor_multiplicity_20261031':['common770.py','reduce770.py'],'delay_window_text_20261031':['base772.py','source772.py','reduce772.py','validate772.py'],'fair_back_text_20261031':['base775.py','reduce775.py','pre775.py','stages775.py'],'site_lead_text_20261031':['base779.py','reduce779.py','cohort779.py','controls779.py','verify779.cpp'],'first_bin_fence_20261031':['base762.py','fence762.py'],'key_selected_return_20261031':['boot754.py'],'solver_portfolio_eye_20261031':['watch765.cpp'],'sparse_reader_dose_20261030':['common740.py','pinned735/worker735.cjs'],'gap_parity_signature_20261030':['worker735.cjs'],'tie_kernel_source_20261031':['kernel771.py','KERNEL_TABLES.json'],'flat_arm_redteam_20261030':['factory751.cjs']}
 for folder,nn in names.items():paths.extend(ROOT/'results'/folder/n for n in nn)
 paths.append(LANE1/'results/eye_map_source_20261030/machine740.cjs')
 save('PINS.json',dict(code={str(p):sha(p)for p in paths},libraries={str(p.resolve()):sha(p)for p in G.glob('*.dylib')},Eye_receipts={str(p):sha(p)for p in [ROOT/'results/repeat_map_20261029/EYE_REPEAT_MAP.json',ROOT/'results/coded_input_deck_20261030/PASSAGE_POSITIONS.json',ROOT/'results/eye_return_ties_20261030/SITES.json',ROOT/'results/coded_reader_cover_20261030/EYE_GAPS.json']},isolation='779,775,772 execute task-local __file__; all storage and clocks rebound; saved bulk streamed read-only',watch='765 fork/pipe mechanism with779 child-own-CPU adapter; no libproc/ps; at most2 startup relaunches'))
 save('REPAIRS.json',ledger()['repairs']);seal(ledger())
 # Eight unchanged779 source objects per reference, not copied into own bulk.
 original_specs=OLD779.SPECS;replay=[];seen=collections.Counter()
 for s in rows(P779/'generated/main/sources.jsonl'):
  for arm in ['R63_SB3L','K0_F1L']:
   if s['text_tag']!=text_tag(arm)or seen[arm]>=8:continue
   z=source782(s['trial'],s['index'],arm);assert digest(z)==digest(s),(arm,s['trial']);seen[arm]+=1;replay.append(dict(arm=arm,trial=s['trial'],hash=digest(z)))
  if all(seen[a]==8 for a in ['R63_SB3L','K0_F1L']):break
 assert all(seen[a]==8 for a in ['R63_SB3L','K0_F1L']);save('779_OBJECT_REPLAY.json',dict(passed=True,objects=replay))
 # Reconstruct752 IRREG keys from same original trial and alphabet; compare whole object.
 saved752=LANE1/'results/map_corner_confirm_20261031/generated/main/packets.jsonl';chosen=[]
 for q in rows(saved752):
  if not q['control']and q['id']=='IRREG_R6_3':chosen.append(q)
  if len(chosen)==8:break
 assert len(chosen)==8
 kk=H.keys([dict(trial=q['trial'],index=i,A=len(q['key']['read']),language=q['language'])for i,q in enumerate(chosen)],G/'replay752/keys')
 for q in chosen:assert digest(kk[q['trial']]['keys']['IRREG_R6_3'])==digest(q['key']);V.legal_key(q['key'],'IRREG_R6_3')
 save('752_KEY_REPLAY.json',dict(passed=True,objects=[dict(trial=q['trial'],hash=digest(q['key']))for q in chosen]))
 folder=G/'controls';folder.mkdir(exist_ok=True);fld=folder/'ledger';fld.mkdir(exist_ok=True);checks=[]
 for part,labels in [('K0',V.K_LABELS),('rails',V.R_LABELS)]:
  for label in labels:
   rr=fixture_rows(label);fn=part+'_'+label+'.json';save(fn,rr,folder);rr=read(folder/fn);s=state_for(label);seal(s,fld);z=adapted(rr,expected=dict(collections.Counter(r['id']for r in rr)));actual=V.finalizer(z,fld);assert actual[part]==label,(part,label,actual)
   # Renderer rehearses every label with serialized rows through real full tables.
   tab=V.tables(rr,'fixture');render=V.renderer(tab,actual);checks.append(dict(part=part,label=label,path=fn,n=len(rr),row_hash=digest(rr),decision_hash=digest(z),table_hash=digest(tab),render_hash=digest(render),ledger_hash=sha(fld/'CONTROL_LEDGER.json')))
 save('FINALIZER_REHEARSAL.json',dict(passed=True,frozen_order='trial then five primaries then matched own nulls',fixtures=checks))
 faults=[];rr=fixture_rows('K0_BEHIND');expected=dict(collections.Counter(r['id']for r in rr));seal(ledger(),fld)
 def reject(name,fn):
  try:fn()
  except(AssertionError,ValueError,KeyError):faults.append(dict(fault=name,rejected=True));return
  raise AssertionError('wrong consumer escaped '+name)
 def mutate(name,fn):
  bad=copy.deepcopy(rr);fn(bad);reject(name,lambda:adapted(bad,expected=expected))
 def recipe(arm,sites):assert set(map(tuple,sites))==set(map(tuple,plan782(arm)['sites']))
 with text_context(False,'ALL'):wrong=copy.deepcopy(F.plan(2,'F4'))
 reject('far sites kept in L32',lambda:recipe('K0_F2L',wrong['sites']))
 mutate('BACK applied to K0',lambda x:x[2].update(back=3));mutate('fence given delayed',lambda x:x[0].update(mode='F4'));mutate('width by language',lambda x:x[11].update(w=3))
 badkey=copy.deepcopy(chosen[0]['key']);badkey.update(kind='RAIL',read=list(range(0,60,2)));reject('IRREG using rail bank',lambda:V.legal_key(badkey,'IRREG_R6_3'))
 mutate('Omega off by one gap',lambda x:x[1].update(raw_short=x[1]['raw_short'][1:]+[0]));mutate('Omega odd even swapped',lambda x:x[1].update(O=72,V=60,Omega=72/132))
 raw=[[0,1,0,0,0,0,0,0,0,0,0]]*3;correct=GAP.band([(0,1)]*3);wrongp=(1+3)/(3+1);assert correct['two_sided']!=wrongp;faults.append(dict(fault='one sided placement',rejected=True,wrong=wrongp,correct=correct['two_sided']))
 z=adapted(fixture_rows('K0_CATCHES',128));proper=V.finalizer(z,fld)['K0'];wronglab='K0_CATCHES'if z['groups'][DIALS[0]]['events']['CMm5']['count']>=.4*128 else'K0_BOUNDED';assert proper!=wronglab;faults.append(dict(fault='discordance share on all blocks',rejected=True))
 z=adapted(fixture_rows('K0_BEHIND'));ss=ledger();ss['built'][DIALS[0]]='NOT_BUILT';seal(ss,fld);del z['pairs']['R63_SB3L:'+DIALS[0]];assert V.finalizer(z,fld)['K0']=='K0_BEHIND';faults.append(dict(fault='NOT_BUILT counted behind',rejected=True))
 z=adapted(fixture_rows('K0_CATCHES'));z['pairs'][DIALS[0]+':'+DIALS[0]+'_NULL']['CMm5']=paired_counts([98,0,0,30]);seal(ledger(),fld);assert V.finalizer(z,fld)['K0']!='K0_CATCHES';faults.append(dict(fault='catch short own null',rejected=True))
 ss=ledger();ss['dropped_trials']={'main':15};seal(ss,fld);assert V.finalizer(adapted(rr),fld)['K0']!='INCOMPLETE';faults.append(dict(fault='1.5pct source failures as no value',rejected=True,source_failures=15,attempted=1000))
 mutate('legacy graph rank M',lambda x:x[0].update(M=252));mutate('n5 at most5',lambda x:x[0].update(n5=len(x[0]['component_sizes'])))
 def exclusive(x):
  r=x[0];r['lag']=[0]*64;r['lag'][0]=4;r['lag'][4]=11;r['lag'][8]=30;r.update(S2=45,E8=15/45,bins=[4,11,30,0,0]);r.update(V.augment(r));r['gates']['S2_band']=False
 mutate('exclusive S2 at45',exclusive);mutate('unmatched null',lambda x:x[5].update(parent_hash='wrong'));mutate('pair across trials',lambda x:x[2].update(index=999));mutate('pilot pooled main',lambda x:x[0].update(stage='pilot'));mutate('779 rows pooled main',lambda x:x[0].update(trial=779200000))
 reject('dropped trial retained one cell',lambda:adapted(rr,expected=expected,admitted={r['trial']for r in rr if r['trial']!=782000000}))
 save('FAULTY_CONSUMERS.json',dict(passed=True,wrong_code_executed=True,tests=faults))
 # Separate detector/gap/physical observer validated on saved779 packets before fresh cohort.
 import validation782 as Q
 checked=[];seen=collections.Counter()
 for q in rows(P779/'generated/main/packets.jsonl'):
  if q['control']or q['id']not in ['R63_SB3L','K0_F1L']or seen[q['id']]>=8:continue
  r=V.measured(q);Q.independent_detector(q,r);Q.independent_omega(q,r);Q.physical(q);seen[q['id']]+=1;checked.append(dict(trial=q['trial'],id=q['id'],hash=digest(r)))
  if sum(seen.values())==16:break
 save('COUNTER_CONTROLS.json',dict(passed=True,blocks=checked))
 names=['source recipe and equality checker','source no24 versus no value filters','IRREG constructor key law replay','IRREG no doubles legality','encoder inverse physical decoder','null channel parent hash','detector sliding observer','R J histogram','M merged_windows and closures_m','n5 exactly5 RUN5','all CM cards and MF','inclusive S2 and bins','Omega gaps2-12 odd-even','two sided own-cell Omega placement','all and corner rails placement','LATE4 LATE5','old merged first failures and chain','trial pairing and dropped trial adapter','pilot and779 exclusion','all K0 labels','all rails labels','unbuilt handling','own null eligibility','discordance25pct40pct','sealed control and repair finalizer','renderer all labels','source1.5pct finalizer fixture','instrument','whole rule power exact boundaries','fork masks and lag4','Eye midranks distributions','intervals quantiles B15','validation empty rebuild']
 desc={'fork masks and lag4','Eye midranks distributions','intervals quantiles B15','LATE4 LATE5'}
 save('CONTROL_CHECKLIST.json',dict(before_first_cohort=True,items=[dict(name=n,classification='DESCRIPTIVE'if n in desc else'VERDICT',status='DONE',receipt='COUNTER_CONTROLS.json'if n in ['detector sliding observer','R J histogram','Omega gaps2-12 odd-even','encoder inverse physical decoder']else'FINALIZER_REHEARSAL.json'if n not in ['IRREG constructor key law replay']else'752_KEY_REPLAY.json')for n in names],note='Instrument and whole-rule power adapters rehearsed before cohort; measured pilot and power receipts follow before main.'))
 seal(ledger(complete=False));save('PROTOCOL.json',dict(namespace=782000000,start=START.isoformat(),hard_cap=14400,delivery_reserve=1500,specs=SPECS,primary=PRIMARY,nulls=NULLS,report=REPORT,K0_labels=V.K_LABELS,rails_labels=V.R_LABELS,posthoc=['L32','SB3L','BACK3X','spared window','merged card','n5','25pct','40pct','K0 dials'],global_drop='before any cipher; replace next same-language index in all cells',source_rate_limit=.02,no_value_rate_limit=.01,weights='lead only, cap Context/Letter-dependent ±2; CM5F and report-only zero',no_solver=True))
 checkpoint('stage0',passed=True)
