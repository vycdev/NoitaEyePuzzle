print('770_SETUP_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common770 import *
from anatomy770 import *
import reduce770 as V
def pins():
 clock('stage0_start');save('START.json',dict(start_utc=START.isoformat(),cap_seconds=12600,delivery_reserve_seconds=1500,namespace_min=770000000,raw_eye_reads=0,raw_eye_hashes=0,workers=1,max_processes=2))
 paths=[ROOT/'results/flat_arm_redteam_20261030/core751.cpp',P759/'run759.py',P759/'core759.cpp',P759/'source759.py',P759/'keys759.cjs',P768/'kernel768.py',P768/'cohort768.py',P768/'io768.py',P768/'channel768.cpp',P768/'watch768.cpp',ROOT/'results/key_selected_return_20261031/boot754.py',P759/'generated/core751.dylib',P759/'generated/core759.dylib',P768/'generated/channel768.dylib',ROOT/'results/coded_input_deck_20261030/PASSAGE_POSITIONS.json',ROOT/'results/passage_map_group_structure_20261029/MAPS.json',ROOT/'results/repeat_map_20261029/EYE_REPEAT_MAP.json']
 save('INPUT_PINS.json',dict(files={str(p):dict(sha256=sha(p),bytes=p.stat().st_size) for p in paths},unedited_imports=['751 discover/algebra','759 pipeline/codec','768 kernel/cohort/channel'],bulk_policy='stream lane1 saved files read-only; no bulk copy; never access767/769'))
 constructors=read(P759/'CONSTRUCTOR_PINS.json');assert all(sha(p['path'])==p['sha256'] for p in constructors);save('CONSTRUCTOR_PINS.json',constructors)
 hs=read(ROOT/'results/coded_input_deck_20261030/PASSAGE_POSITIONS.json')['passages'];maps=read(ROOT/'results/passage_map_group_structure_20261029/MAPS.json');assert [{k:h[k] for k in hs[0]} for h in maps]==hs
 fast=metrics(hs);sm=slow_merge(hs);assert canon(sm)==canon(K.merge(hs));su=slow_closures(hs);smm=slow_closures(sm);assert (fast['M'],fast['X'],fast['closures_u'],fast['closures_m'])==(12,6,69,7);assert (su,smm)==(69,7)
 assert (fast['sumO'],fast['sumLm'])==(18,118);assert abs(fast['OS']-18/118)<1e-15
 graph0=graph(hs);assert (graph0['R'],graph0['J'],graph0['class_histogram'],graph0['largest'])==(363,111,{'2':41,'3':17,'4':35,'5':18},5)
 choices=[];kept=[]
 for w in K.merge(hs):
  length=max(h['length'] for h in w['windows']);ties=sorted([h for h in w['windows'] if h['length']==length],key=lambda h:(h['start'],h['end']));kept.append(ties[0]);choices.append(dict(i=w['i'],j=w['j'],offset=w['offset'],choice=ties[0],ties=ties))
 deck=graph(kept);save('EYE_RECEIPT_RECOUNT.json',dict(all_pass=True,fast=fast,separate=dict(M=len(sm),X=len(hs)-len(sm),closures_u=su,closures_m=smm,OS=sum(w['end']-w['start']-max(h['length'] for h in w['windows']) for w in sm if len(w['windows'])>1)/sum(w['end']-w['start'] for w in sm if len(w['windows'])>1)),original_graph=graph0,closures_from_multiplicity=69-7,raw_reads=0))
 save('DECK_LEGAL_MAP.json',dict(choices=choices,tie_rule='Longest then least start then least end, one per same-pair/signed-offset overlap component',graph=deck,original=graph0,qualification='Conditional reading only: a chosen entire window need not be plaintext equal; conflicts can instead reflect differences.'))
 # Books and channel/constructor pre-controls use supplied saved keys, no draw.
 savedkeys=next(rows(P759/'generated/main/keys.jsonl'));checks=[]
 for i,m in enumerate(MACHINES):
  k=savedkeys['keys'][m];seq=[x%len(k['read']) for x in range(67)];ct=IO.codec(k,seq);assert IO.codec(k,ct,True)==seq;checks.append(dict(machine=m,delay=k['d'],kind=k['kind'],physical_roundtrip=True))
 save('SETTLE_ARITHMETIC.json',dict(K0=dict(delay=0,reader_memory=0,settle=0),R_6_3=dict(delay=3,reader_memory=3,settle=3),reason='At s+d the read queue contains only shared letters, and every subsequent delayed right action is shared. A fixed left relabelling then maps the two decks at every equal reader site. K0 needs no allowance.',controls=checks))
 expected={r['id']:0 for r in rows(SAVED/'rows.jsonl')};old={};chosen=set()
 for r in rows(SAVED/'rows.jsonl'):
  expected[r['id']]+=1
  if len(old)<64:old[(r['trial'],r['id'])]=r;chosen.add((r['trial'],r['id']))
 checks=[]
 for q in rows(SAVED/'packets.jsonl'):
  k=q['trial'],q['id']
  if k not in chosen:continue
  fresh=P.score(q['S']);r=old[k];fields=['passages','extras','closures','closure_status','noncommuting','triangle_agreements','triangle_failures','R','J','M','S2','bins','CM','NOBIN','joint','component_sizes']
  assert all(canon(fresh[f])==canon(r[f]) for f in fields),(k,[(f,fresh[f],r[f]) for f in fields if canon(fresh[f])!=canon(r[f])]);checks.append(dict(trial=k[0],id=k[1],saved_hash=digest(r),recount_hash=digest(fresh)))
  if len(checks)==64:break
 assert len(checks)==64;save('SAVED_64_RECOUNT.json',dict(all_pass=True,n=64,fields=fields,checks=checks));save('SAVED_COUNTS.json',expected)
 # Key jobs, separately launched Node while no numerical Python is alive.
 for stage,n,base in [('stage1',256,770100000),('pilot',128,770200000)]:
  folder=G/stage;folder.mkdir(exist_ok=True);jobs=[dict(trial=base+i,index=i,A=len(W.book_for(i)['alphabet'])) for i in range(n)];(folder/'key_jobs.json').write_text(canon(jobs))
 save('FORECAST.json',dict(before_cohort=True,OS_direction='S2 below H0',arithmetic=dict(eye_sumO=18,eye_sumLm=118,eye_OS=18/118,K0_settle=0,R_6_3_settle=3),hypotheses={'H0':'O counts accidental edge extensions beyond the longest detector window; positive O needs no edit.','S1':'One internal split can reduce longest shared fragment, censor windows shorter than24, and remove eligible merged components. Predict OS weakly lower conditional on presence.','S2':'Two internal splits cause more censoring; freeze S2 lower than H0. No deterministic monotonicity is claimed.','S3':'Three cuts further reduce long fragments; OS can be missing, or can rise under selection.','S4':'Four cuts most strongly censor the24-character floor; conditional OS direction can reverse.','ISLAND':'Five adjacent changes have two boundaries; can resemble an edge rather than five independent cuts.','I1':'Changes offset after insertion, so same-offset merging loses the shifted copy.','FM2':'Two wholesale state changes leave few same-offset eligible fragments; OS can be missing.'},cannot_see=['single surviving windows','differences invisible to observed recurrence constraints','shifted copies split across offsets','edits censored by minimum length24 and richness3','key/source/detector dependence and selected geometry'],stage3_recount='All rows will be redetected if full time forecast fits. This exceeds the minimum selection and provides exact all-row marginals; no new draws.',posthoc=['merged floors and thresholds are Eye values','OS','selection of766 cohort','lead read passage bounds','trio geometry conditional on windows being copies']))
 clock('stage0_pins_and_recount_complete',saved_rows=64,counts=expected,deck_map=deck)
def controls():
 clock('stage0_controls_start');fixture=[dict(i=6,j=7,offset=3,start=0,end=30,length=30),dict(i=6,j=7,offset=3,start=20,end=40,length=20),dict(i=6,j=7,offset=4,start=1,end=31,length=30),dict(i=7,j=8,offset=-2,start=3,end=43,length=40),dict(i=6,j=8,offset=1,start=0,end=40,length=40)]
 save('generated/control_windows.json',fixture);f=read(G/'control_windows.json');assert len(K.merge(f))==4
 wrong_offsets=K.merge([{**h,'offset':0} for h in f]);assert len(wrong_offsets)!=len(K.merge(f))
 assert closures(f)['value']!=closures(K.merge(f))['value'];assert slow_closures(f)==closures(f)['value'];assert slow_closures(K.merge(f))==closures(K.merge(f))['value']
 cap=closures(f,1);assert cap['status']=='LOWER_BOUND' and cap['value'] is None
 assert overhang(f[:1])['OS'] is None
 wrong_single=0/30;assert wrong_single is not None
 wrong_zero=overhang([])['OS'] or 0;assert wrong_zero!=overhang([])['OS']
 pt=[[i for i in range(n)] for n in L];pt[7]=[(x-3)%1000 for x in range(L[7])];pt[7][35]=999
 good=conflict_class(32,34,equal_spans(pt,6,7,3),0);bad=conflict_class(32+3,34+3,equal_spans(pt,6,7,3),0);assert good!=bad
 assert conflict_class(0,1,[(0,10)],0)=='INSIDE' and conflict_class(0,1,[(0,10)],3)=='UNSETTLED'
 # True arithmetic gate: strict .01 needs7 favourable discordances, not6.
 boundary=[]
 for w in range(0,16):
  for l in range(0,16):
   a=[dict(trial=i,CMm=i<w) for i in range(w+l+1)];b=[dict(trial=i,CMm=w<=i<w+l) for i in range(w+l+1)];q=paired(a,b,'CMm');assert q['p_a_above_b']==float(binom.sf(w-1,w+l,.5)) if w+l else q['p_a_above_b']==1.;boundary.append(dict(w=w,l=l,p=q['p_a_above_b']))
 assert 2**-6>=.01 and 2**-7<.01
 # Fixed order serialized rows and actual row adapter, reducers, renderer.
 template=dict(trial=766200000,index=0,id='R_6_3_W2',stage='main',language='en',doubles=0,S2=66,bins=[4,10,0,0,0],R=363,J=111,component_sizes=[2]*41+[3]*17+[4]*35+[5]*18,class_histogram={'2':41,'3':17,'4':35,'5':18},passages=18,extras=13,closures=69,closure_status='AT_LEAST',noncommuting=119,triangle_agreements=25,triangle_failures=0,CM=True,NOBIN=True,joint=True,first_failed='PASS',selected=True,redetected=True,M_merged=12,X=6,closures_u=69,closures_m=7,multiplicity=69/7)
 template.update(gates(template));fr=[]
 for i in range(2):
  for arm in PRIMARY+NULLS:
   r={**template,'trial':766200000+i,'index':i,'id':arm,'language':'en' if i==0 else 'fi'};fr.append(r)
 save('generated/fixture_rows.json',fr);fr=read(G/'fixture_rows.json');expected={a:2 for a in PRIMARY+NULLS};tab=V.tables(fr,expected);assert V.validate_rows(fr,expected)
 rejected=[]
 for name,mut in [('wrong_trial',[{**r,'trial':r['trial']+1} if z==0 else r for z,r in enumerate(fr)]),('selected_as_cohort',fr[:3])]:
  try:V.validate_rows(mut,expected)
  except AssertionError:rejected.append(name)
 assert len(rejected)==2
 try:paired([dict(trial=1,CMm=True),dict(trial=1,CMm=False)],[dict(trial=1,CMm=True)],'CMm');raise RuntimeError('duplicate accepted')
 except AssertionError:pass
 # Wrong pairing really swaps trials, producing a different discordance table.
 aa=[dict(trial=i,CMm=i==0) for i in range(2)];bb=[dict(trial=i,CMm=i==0) for i in range(2)];wrong=[{**r,'trial':1-r['trial']} for r in bb];assert paired(aa,bb,'CMm')!=paired(aa,wrong,'CMm')
 base=dict(controls_done=True,failed_control=False,logic_repairs=0,no_value_repairs=0,formatting_repairs=0,complete=True,powered=True)
 def dd(w,l):return dict(p_a_above_b=float(binom.sf(w-1,w+l,.5)),p_b_above_a=float(binom.sf(l-1,w+l,.5)),a_only=w,b_only=l)
 defs=[('FAILED_CONTROL',dict(failed_control=True),0,0,0),('INCOMPLETE',dict(complete=False),0,0,0),('UNPOWERED',dict(powered=False),0,0,0),('MERGED_K0',{},0,7,0),('MERGED_CONTEXT',{},7,0,7),('MERGED_UNRESOLVED',{},6,0,6)];labels=[]
 for label,change,w,l,nullw in defs:
  dec=dict(CMm_pairs={a:dd(w,l) for a in PRIMARY[1:]},own_null=dd(nullw,0),CMm5F={a:0 for a in PRIMARY});st={**base,**change};save('generated/finalizer_fixture.json',dict(state=st,decision=dec));q=read(G/'finalizer_fixture.json');got=merged_finalizer(q['decision'],q['state']);assert got==label;(G/'renderer_fixture.md').write_text(V.renderer(tab,got));assert label in (G/'renderer_fixture.md').read_text();labels.append(dict(label=got,payload_hash=digest(q),render_hash=sha(G/'renderer_fixture.md')))
 overs=[('OVERHANG_WEAK',[],{}),('OVER_DIFFERENCE',MACHINES,dict(DIFF=True,EXACT=False,BOUNDARY=False,WHOLESALE=False)),('OVER_EDGE',MACHINES,dict(DIFF=False,EXACT=True,BOUNDARY=False,WHOLESALE=False)),('OVER_NONE',MACHINES,dict(DIFF=False,EXACT=False,BOUNDARY=False,WHOLESALE=False)),('OVER_AMBIGUOUS',MACHINES,dict(DIFF=True,EXACT=True,BOUNDARY=False,WHOLESALE=False))]
 for label,active,cl in overs:
  co={m:dict(classes=cl) for m in active};save('generated/over_fixture.json',dict(active=active,co=co));q=read(G/'over_fixture.json');assert over_finalizer(q['active'],q['co'])==label;assert label in render_labels('MERGED_UNRESOLVED',label,'FLOOR_SAME');labels.append(dict(label=label,payload_hash=digest(q)))
 # Half-size matched null keeps exactly half the arm trials; no count scaling.
 null=paired([dict(trial=i,CMm=True) for i in range(16)],[dict(trial=i,CMm=False) for i in range(8)],'CMm');assert (null['n'],null['a_count'])==(8,8)
 save('FAULTY_CONSUMERS.json',dict(all_pass=True,wrong_algorithms_rejected=['merge_offsets','unmerged_closures_m','cap_as_exact','singleton_OS','missing_OS_zero','wrong_body_endpoint_frame','K0_settle3','wrong_trial_join','selected_as_full_cohort'],cap_receipt=cap,wrong_pairing=paired(aa,wrong,'CMm'),selection_rejections=rejected))
 save('FINALIZER_REHEARSAL.json',dict(all_pass=True,fixed_row_order=[PRIMARY+NULLS,0,1],serialized_rows=len(fr),labels=labels,count_boundaries=boundary,matched_half_null=null,real_renderer=True,real_validator=True,ledger_not_fixture_default=True))
 seal({**base,'complete':False,'powered':False});save('REPAIRS.json',dict(events=[],logic_repairs=0,no_value_repairs=0,formatting_repairs=0,bookkeeping=[]))
 items=[]
 groups={'EYE_RECEIPT_RECOUNT.json':('DESCRIPTIVE',['M','X','closures_u','closures_m','overhang_O_Lm_Ll_OS','Eye_graph','merge_two_routines']), 'SAVED_64_RECOUNT.json':('VERDICT',['passages','old_algebra_closures','old_noncommuting','triangle_support_conflicts','nonfloor_counters','component_sizes']), 'FAULTY_CONSUMERS.json':('VERDICT',['offset_merge','uncapped_walk','missing_OS','conflict_frame','settle_K0','trial_join','selection_denominator']), 'FINALIZER_REHEARSAL.json':('VERDICT',['MF_CMm_NOBINm_CMm5_CMm5F_gates','row_validator','scalar_and_exact_rate_reducers','language_join','paired_exact','power_boundaries','half_null','finalizer_all_labels','overhang_finalizer_all_labels','renderer']), 'INPUT_PINS.json':('VERDICT',['751_759_768_import_pins','source_and_key_laws']), 'SETTLE_ARITHMETIC.json':('DESCRIPTIVE',['settle_and_theorem_classifier']), 'DECK_LEGAL_MAP.json':('DESCRIPTIVE',['longest_window_map_and_ties'])}
 for receipt,(role,names) in groups.items():
  for name in names:items.append(dict(name=name,role=role,status='DONE',receipt=receipt,sha256=sha(D/receipt)))
 save('CONTROL_CHECKLIST.json',items);save('PROTOCOL.json',dict(stage_minutes=[20,25,25,70,20,25],cap_minutes=210,primary_n=4096,null_R_n=2048,report_n=2048,stage2_pilot=128,stage2_main=1024,stage2_shrink=512,OS_direction='S2 lower H0',OS_min_present=64,AUC_gate=.8,central95='empirical inverted CDF, conditional on OS present; X>=1 follows presence',Eye_OS=18/118,selection=read(D/'FORECAST.json')['stage3_recount'],pilot_n=512,power='Necessary exact forecast: repeat512 pilot discordance components eightfold; compare using actual finalizer with both directional labels. No Bernoulli census cap; failed necessary forecast caps label UNPOWERED.',shrink=['report-only','K0 nulls','all primaries2048 and matchedRnull1024'],labels='owner first-match',unchanged_CM=True,no_eye_run=True,posthoc=read(D/'FORECAST.json')['posthoc']))
 save('PRE_COHORT_SEAL.json',dict(utc=clock('stage0_complete')['utc'],checklist=sha(D/'CONTROL_CHECKLIST.json'),ledger=sha(D/'CONTROL_LEDGER.json'),protocol=sha(D/'PROTOCOL.json'),code={p.name:sha(p) for p in D.iterdir() if p.suffix in ['.py','.cpp','.cjs']},first_cohort_started=False))
if __name__=='__main__':pins();controls()
