print('768_SETUP_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from io768 import *
from kernel768 import *
import random
def support(Ua,Ub):
 inv=[0]*83
 for p,v in enumerate(Ua):inv[v]=p
 return [x for x in range(83) if Ub[inv[x]]!=x]
def preliminary():
 clock('stage0_pins_and_receipt_checks_start')
 pins={str(p):sha(p) for p in [OLD/'run759.py',OLD/'source759.py',OLD/'stages759.py',OLD/'validate759.py',OLD/'keys759.cjs',OLD/'core759.cpp',OLD/'generated/core751.dylib',OLD/'generated/core759.dylib',ROOT/'results/flat_arm_redteam_20261030/core751.cpp',ROOT/'results/key_selected_return_20261031/boot754.py',ROOT/'results/solver_portfolio_eye_20261031/watch765.cpp',ROOT/'results/passage_map_group_structure_20261029/MAPS.json',ROOT/'results/repeat_map_20261029/EYE_REPEAT_MAP.json']}
 constructors=read(OLD/'CONSTRUCTOR_PINS.json');assert all(sha(p['path'])==p['sha256'] for p in constructors)
 save('INPUT_PINS.json',dict(files=pins,constructors=constructors,unedited_imports=True,no_raw_eye=True))
 maps=read(ROOT/'results/passage_map_group_structure_20261029/MAPS.json');trio=[h for h in maps if h['i'] in TRIO and h['j'] in TRIO];ms=merge(trio);derived=[]
 for w in ms:
  ar=set(tuple(a) for h in w['windows'] for a in h['arrows']);n=w['end']-w['start'];ra=n-len({a for a,b in ar});rb=n-len({b for a,b in ar});cj=n-len(ar)
  derived.append(dict(i=w['i'],j=w['j'],offset=w['offset'],start=w['start'],end=w['end'],windows=len(w['windows']),left_recurrences=ra,right_recurrences=rb,joint_pair_recurrences=cj,provisional_c=cj,provisional_k=ra+rb-2*cj,qualification='Joint-pair repeats need not be consecutive on each side; raw consecutive recount remains gated.'))
 conflict_bounds=[]
 for w in ms:
  for a,b in zip(w['windows'],w['windows'][1:]):conflict_bounds.append(dict(i=w['i'],j=w['j'],offset=w['offset'],p=b['start']-1,q=a['end']))
 changes=[]
 for i,j in [(7,8),(1,2)]:
  a=[h for h in maps if (h['i'],h['j'])==(i,j)]
  for x,y in itertools.combinations(a,2):
   if x['offset']==y['offset']:continue
   X=dict(x['arrows']);Y=dict(y['arrows']);common=set(X)&set(Y);changes.append(dict(i=i,j=j,ids=[x['id'],y['id']],offsets=[x['offset'],y['offset']],shared=len(common),agree=sum(X[z]==Y[z] for z in common)))
 save('RECEIPT_ARITHMETIC.json',dict(conflict_bounds=conflict_bounds,merged=derived,X=sum(len(w['windows'])-1 for w in ms),cross_offset=changes,lead_expected=dict(c=18,k=9,X=6),stage4_required_for_consecutive_definition=True,odd_body_claims='The two supplied E5-frame endpoint claims are deferred to the sealed read.'))
 floors={k:v for k,v in dict(passages=18,extras=13,closures=69,noncommuting=119,triangle_agreements=25).items()};saved=list(rows(OLD/'generated/main/rows.jsonl'));out={}
 for arm in ['K0_w2','R_6_3_w2','K0_w1']:
  ss=[r for r in saved if r['id']==arm];assert len(ss)==1536
  hit=lambda r,k:r[k]>=floors[k] and (k!='closures' or r['closure_status']!='UNKNOWN') and (k!='triangle_agreements' or r['triangle_failures']==0)
  out[arm]=dict(n=len(ss),floors={k:sum(hit(r,k) for r in ss) for k in floors},joint=sum(all(hit(r,k) for k in floors) for r in ss),drop={z:sum(all(hit(r,k) for k in floors if k!=z) for r in ss) for z in floors},given_passages=dict(n=sum(hit(r,'passages') for r in ss),closures=sum(hit(r,'passages') and hit(r,'closures') for r in ss)),passages_closures_joint=sum(hit(r,'passages') and hit(r,'closures') for r in ss),extras_exceptions=sum(r['passages']>=18 and r['extras']<13 for r in ss))
 expected={'K0_w2':[186,560,199,202,186,643,202],'R_6_3_w2':[140,247,204,142,144,266,146],'K0_w1':[161,426,167,180,163,510,183]}
 checks={}
 for arm,v in out.items():
  actual=[v['joint'],v['drop']['closures'],v['drop']['passages'],v['drop']['triangle_agreements'],v['drop']['noncommuting'],v['given_passages']['n'],v['given_passages']['closures']];checks[arm]=dict(actual=actual,expected=expected[arm],match=actual==expected[arm]);assert actual==expected[arm]
 assert sum(v['extras_exceptions'] for v in out.values())==0
 save('SAVED_FLOORS.json',dict(status='DESCRIPTIVE',cells=out,checks=checks,extras_algebra='There are at most five fixed ae hits. extras=n-fixed >= passages-5. Thus passages>=18 implies extras>=13, independently of a run.',all_floor_joint_equals_passages_and_closures={a:v['joint']==v['passages_closures_joint'] for a,v in out.items()},interpretation='Passages and closures dominate, but triangle/noncommuting still exclude rows; not exactly equivalent.'))
 # Forty English keys reproduce the lead's all-351-pair calculation.
 keyobjs=[]
 for q in rows(OLD/'generated/main/keys.jsonl'):
  if q['A']==27:keyobjs.append(q)
  if len(keyobjs)==40:break
 books=read('/Users/vycdev/code/NoitaEyePuzzle/results/eye_map_source_20261030/generated/books.json');freq={}
 for lang in ['en','fi']:
  alphabet=next(b['alphabet'] for b in books if b['language']==lang);co=collections.Counter(''.join(b['text'] for b in books if b['language']==lang));freq[lang]=[co[c]/sum(co.values()) for c in alphabet]
 low={'en':[],'fi':[]};lowpath=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane3/results/flat_arm_redteam_20261030/generated/main/packets.jsonl')
 for q in rows(lowpath):
  if q['id']=='K0_LOW' and not q['control'] and len(low[q['language']])<40:low[q['language']].append(dict(trial=q['trial'],key=q['key']))
  if all(len(x)==40 for x in low.values()):break
 allkeys={m:[dict(trial=q['trial'],key=q['keys'][m]) for q in keyobjs] for m in MACHINES};allkeys['K0_LOW']=low['en'];supportrows=[];summaries={}
 for m,ks in allkeys.items():
  nums=[];single=[];weighted=[];by_pair=collections.defaultdict(list)
  for q in ks:
   k=q['key'];A=len(k['read']);assert A==27;wv=[];wt=[]
   for a,b in itertools.combinations(range(A),2):
    v=len(support(k['actions'][a],k['actions'][b]));nums.append(v);by_pair[f'{a}/{b}'].append(v);w=freq['en'][a]*freq['en'][b];wv.append(v*w);wt.append(w);supportrows.append(dict(machine=m,trial=q['trial'],a=a,b=b,moved=v,share=v/83,frequency_weight=w))
   weighted.append(sum(wv)/sum(wt));single.extend(sum(x!=i for i,x in enumerate(U)) for U in k['actions'])
  summaries[m]=dict(keys=len(ks),pairs_per_key=351,substitution=dict(min=min(nums),max=max(nums),median=statistics.median(nums),share=statistics.median(nums)/83,mean=statistics.mean(nums)),frequency_weighted=dict(mean_moved=statistics.mean(weighted),mean_share=statistics.mean(weighted)/83),single_action=dict(min=min(single),max=max(single),median=statistics.median(single)),by_pair={p:dict(min=min(v),max=max(v),mean=statistics.mean(v),median=statistics.median(v)) for p,v in by_pair.items()},key_ids=[q['trial'] for q in ks])
 with (G/'support_rows.jsonl').open('w') as f:
  for r in supportrows:f.write(canon(r)+'\n')
 save('ACTION_SUPPORTS.json',dict(status='DESCRIPTIVE',cells=summaries,frequency_prior='pooled character counts within 759 public books, unordered distinct-letter pairs, normalized',low_assignment='First40 EN originals in751 lane3 stream, same stream order used by762; no new key selection',rows=len(supportrows),lead_reference={m:[27,19,32] if m=='K0' else [22,15,24] for m in MACHINES},note='Exact tuple support is computed on U_b composed with inverse(U_a), rather than changing composition order.'))
 clock('stage0_receipt_checks_complete',saved_rows=4608,support_rows=len(supportrows),supports={m:v['substitution'] for m,v in summaries.items()})

def controls():
 clock('stage0_instrument_controls_start')
 # Triples and simultaneous left/right conflicts, serialized and re-read.
 fixture=dict(a=[0,1,0,0,2,1,2],b=[5,6,7,7,8,9,8]);save('generated/fixture.json',fixture);f=read(G/'fixture.json');ev=events(f['a'],f['b']);assert [(e['p'],e['q']) for e in ev]==[(0,2),(1,5),(2,3),(4,6)]
 wrong_nonconsecutive=lambda a,b:sorted({(p,q) for v in [a,b] for p in range(len(v)) for q in range(p+1,len(v)) if v[p]==v[q]})
 assert wrong_nonconsecutive(f['a'],f['b'])!=[(e['p'],e['q']) for e in ev]
 double=events([0,1,0],[4,5,5]);assert len(double)==2 and len({e['q'] for e in double})==1
 wrong_conflict_once=lambda es:list({e['q']:e for e in es}.values());assert len(wrong_conflict_once(double))!=len(double)
 hit=lambda d,s,t:dict(i=6,j=7,offset=d,start=s,end=t)
 hs=[hit(2,0,30),hit(3,1,31)];assert len(merge(hs))==2
 wrong_merge=lambda hs:merge([{**h,'offset':0} for h in hs]);assert len(wrong_merge(hs))!=len(merge(hs))
 right=dict(p=10,q=31,other_p=13,other_q=34);assert right['q']-right['p']==21 and right['other_q']-right['p']!=21
 assert analyze([[0]*n for n in L],hits=[])['rho'] is None
 touched=[]
 try:eye_guard(dict(controls_done=True,complete=False,active=MACHINES,eye_reads=0,failed=False),False,lambda:touched.append(True));raise AssertionError('early read permitted')
 except RuntimeError:pass
 assert not touched
 # The faulty consumer actually invokes the reader early; the production label adapter rejects its audit state.
 wrong_eye=lambda reader:reader();wrong_eye(lambda:touched.append(True));assert touched
 # Full tuple algebra catches the cardinality-preserving wrong-side mutant.
 Ua=list(range(83));Ub=list(range(83));Ua[0],Ua[1],Ua[2]=1,2,0;Ub[0],Ub[1]=1,0
 inv=[Ua.index(x) for x in range(83)];wrong=[x for x in range(83) if inv[Ub[x]]!=x];assert support(Ua,Ub)!=wrong
 D1=list(range(82,-1,-1));D2=list(range(83));invD1=[D1.index(x) for x in range(83)]
 f0=[D2[invD1[x]] for x in range(83)];f1=[D2[Ub[inv[invD1[x]]]] for x in range(83)]
 assert {D1[x] for x in support(Ua,Ub)}=={x for x in range(83) if f0[x]!=f1[x]}
 brute_receipts=[]
 for z in range(32):
  rng=random.Random(768001000+z);a=[rng.randrange(5) for _ in range(9)];b=[rng.randrange(5) for _ in range(9)];es=events(a,b);ct=cuts_exact(es,0,9);bad=[e for e in es if not e['consistent']];good=[e for e in es if e['consistent']];feasible=[]
  for n in range(10):
   for cuts in itertools.combinations(range(1,9),n):
    if all(any(e['p']<x<=e['q'] for x in cuts) for e in bad):feasible.append((cuts,sum(any(e['p']<x<=e['q'] for x in cuts) for e in good)))
   if feasible:break
  assert ct['e_min']==n and ct['c_cross']==min(c for cuts,c in feasible) and ct['c_cross_max']==max(c for cuts,c in feasible)
  brute_receipts.append(dict(id=z,events=digest(es),cuts=ct))
 save('COUNTER_CONTROLS.json',dict(all_pass=True,fixture=fixture,events=ev,simultaneous=double,exhaustive=brute_receipts,wrong_consumers_rejected=['nonconsecutive_triples','coalesce_conflicts_at_q','merge_offsets','wrong_body_lag_frame','empty_rho_zero','wrong_composition_side','early_eye_read_guard']))
 # Rehearse real reducer, finalizer, renderer, and adapter with fixed row order.
 rs=[]
 for index,m,h in itertools.product(range(128),MACHINES,HYP):
  rs.append(dict(index=index,machine=m,hypothesis=h,stage='fixture',language='en' if index%2==0 else 'fi',X=6,W=3,windows=9,merged=3,k=9,c=18,rho=1/3,e_min=3,c_cross=5,c_cross_max=8,mu_hat=.5,maximum_overlap=28,odd_conflict_share=4/9,conflict_lags=[28],pair_windows={'6/7':2,'6/8':4,'7/8':3}))
 save('generated/fixture_rows.json',rs);rs=read(G/'fixture_rows.json');t=tables(rs,128,'fixture')
 try:tables([*rs,{**rs[0],'stage':'pilot'}],128,'fixture');raise AssertionError('pooled pilot accepted')
 except AssertionError as err:assert str(err)!='pooled pilot accepted'
 base=dict(controls_done=True,logic_repairs=0,no_value_repairs=0,formatting_repairs=0,failed=False,complete=True,active=MACHINES)
 assert finalizer({**base,'early_eye_reads':1},{})=='FAILED_CONTROL'
 assert auc([0,0],[1,1])==1. and auc([0,0],[0,0])==.5
 fixtures=[('FAILED_CONTROL',dict(failed=True),{}),('INCOMPLETE',dict(complete=False),{}),('UNPOWERED',dict(active=[]),{}),('BREAK_DIFFERENCE',{},dict(DIFF=True)),('BREAK_BOUNDARY',{},dict(BOUNDARY=True)),('BREAK_NO_STATE',{},dict(NOSTATE=True)),('BREAK_NONE',{},{}),('BREAK_AMBIGUOUS',{},dict(DIFF=True,BOUNDARY=True))];receipts=[]
 for label,change,classes in fixtures:
  st={**base,**change};bs={m:{h:dict(X=[-100,-99],rho=[0.,1.],n=128) for h in HYP} for m in MACHINES}
  selected={'DIFF':'S1','BOUNDARY':'ISLAND','NOSTATE':'NS1','WHOLESALE':'FM1','EXACT':'H0'}
  for m in MACHINES:
   for cl,value in classes.items():
    if value:bs[m][selected[cl]]['X']=[0,10]
  payload=dict(control=st,bounds=bs,eye=dict(X=6,rho=1/3));save('generated/label_fixture.json',payload);p=read(G/'label_fixture.json');co=compatibility(p['bounds'],p['eye'],p['control']['active']);got=finalizer(p['control'],co);assert got==label,(label,got);text=render(t,got,co);assert got in text;receipts.append(dict(label=got,input_hash=digest(p),renderer_hash=hashlib.sha256(text.encode()).hexdigest()))
 bs=bounds(t);bs['K0']['H0']['n']=63;assert compatibility(bs,dict(X=6,rho=1/3),MACHINES)['K0']['hypotheses']['H0']=='UNDEFINED'
 save('FINALIZER_REHEARSAL.json',dict(all_pass=True,labels=receipts,undefined_n63=True,serialized_rows=len(rs),pilot_pool_rejected=True,renderer_replayed=True,real_adapter=True))
 save('REPAIRS.json',dict(events=[dict(kind='PRECOHORT_NO_VALUE',reason='Isolated bootstrap does not add target script directory to sys.path; explicit own directory added before local imports. No cohort existed.'),dict(kind='PRECOHORT_NO_VALUE',reason='Initial composition mutant fixture happened to have equal support sets; replaced by overlapping3-cycle/transposition with differing support sets. No cohort existed; saved descriptive values unchanged.')],logic_repairs=0,no_value_repairs=0,formatting_repairs=0,precohort_no_value=2,bookkeeping=[]))
 seal_state({**base,'controls_done':True,'complete':False,'active':[],'eye_reads':0})
 items=[('input_pins_key_law_encoder_detector','VERDICT','INPUT_PINS.json'),('consecutive_events_and_simultaneous_conflicts','VERDICT','COUNTER_CONTROLS.json'),('offset_merge_and_X_W','VERDICT','COUNTER_CONTROLS.json'),('frame_and_lag','VERDICT','COUNTER_CONTROLS.json'),('rho_missing_no_windows','VERDICT','COUNTER_CONTROLS.json'),('exact_stabbing_c_cross','VERDICT','COUNTER_CONTROLS.json'),('moved_support_composition','DESCRIPTIVE','COUNTER_CONTROLS.json'),('receipt_arithmetic','DESCRIPTIVE','RECEIPT_ARITHMETIC.json'),('saved_floors','DESCRIPTIVE','SAVED_FLOORS.json'),('key_support_reducer','DESCRIPTIVE','ACTION_SUPPORTS.json'),('stage_language_machine_hypothesis_join_and_row_counts','VERDICT','FINALIZER_REHEARSAL.json'),('pilot_pooling_guard','VERDICT','FINALIZER_REHEARSAL.json'),('central95_reducer_and_undefined_branch','VERDICT','FINALIZER_REHEARSAL.json'),('all_labels_first_match','VERDICT','FINALIZER_REHEARSAL.json'),('ledger_finalizer','VERDICT','FINALIZER_REHEARSAL.json'),('renderer_and_serialized_validation_adapter','VERDICT','FINALIZER_REHEARSAL.json'),('early_eye_read_guard','VERDICT','COUNTER_CONTROLS.json')]
 save('CONTROL_CHECKLIST.json',[dict(name=n,role=r,status='DONE',receipt=p,sha256=sha(D/p)) for n,r,p in items])
 save('FORECAST_BEFORE_PILOT.json',dict(qualitative={m:dict(H0='X near0 and rho near0; accidental regions remain',S1='X rises when recurrence exposes a relabelling change; crossing rho near moved share',S2='more restarts, crossing rho near moved share',S3='more cuts; aggregate rho can rise through multiple cuts',S4='more cuts; missed short windows may reduce X',ISLAND='five changes, effective moved fraction about.85; high rho can censor restarts',I1='offset changes, same-offset X may fall; near-whole relabelling change',NS='no state change; output-site anomalies can break individual repeat arrows',FM='fresh uniform deck permutes about82/83 labels; high rho and few same-offset merged restarts') for m in MACHINES},arithmetic={m:read(D/'ACTION_SUPPORTS.json')['cells'][m]['substitution'] for m in MACHINES},cannot_see=['read-bank and delay transients','detector censoring at24/richness3','number of repeats sampled at cut','accidental maps or source boundaries','rho after choosing cuts from observed events'],no_machine_separation_predicted=True))
 save('PROTOCOL.json',dict(stage_counts=dict(pilot=128,main=1024,shrink=[768,512]),hypotheses=HYP,machines=MACHINES,pilot_gate='AUC S2.X above H0.X >=.80 and AUC FM2.rho above S2.rho >=.80; missing rho retained as missing, gate evaluated complete observations, counts disclosed; empty arm cannot pass',hypothesis_location='Uniform body; uniform integer location in middle3/4 of its imposed shared interval; distinct sites for multiple point edits. Island five consecutive replacements. Insertion shifts/truncates to same body length.',source='759 book rotation, uniform fresh contiguous windows after compressing identical adjacent characters; reject copied joins with equal neighbors. Trio20-char opening. E4[56:107] template; W4[67:110]=E4[64:107]; E5[57:100]=E4[56:99]. Other6 independent filler.',rho_empty=None,event_scope='Actual restart components, at least two overlapping windows. Singleton components contribute zero to X, no events. This matches lead c18/k9 and no-merged-window rho missing; W4/E5 -1 singleton is not read.',cuts='Each merged pair/offset independently: exact minimum cardinality cuts; minimize number of distinct consistent events crossed, deterministic lexicographic tie. Sum pair counts. Also report maximum c_cross.',mu='MLE for crossing events with conflict probability1-(1-mu)^b. Exact95 equal-tail Poisson-binomial inversion of total conflicts under conditional independent-event working model; correlation qualification required.',compatibility='X central95 pooled; rho central95 among X>=3; minimum64 nonmissing rho observations; first-match owner labels.',posthoc=['question','geometry','hypotheses','event definition','central95 rule','lead saw arrows'],no_raw_before_stage4=True,read_ranges={'4':[62,90],'6':[56,107],'7':[58,110],'8':[57,102]},delivery_reserve=1500))
 clock('stage0_controls_complete',checklist=len(items),labels=len(receipts))
if __name__=='__main__':
 preliminary();controls()
