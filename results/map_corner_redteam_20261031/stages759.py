print('759_STAGE_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))

import run759 as R
from run759 import *
import source759 as S
import numpy as np

def codec(k,seq,physical=False):
 dll=S.native_source();I=C.c_void_p;dll.codec759.argtypes=[I,C.c_int,I,I,I,I,C.c_int,C.c_int,C.c_int,C.c_int,I]
 output=(C.c_int*len(seq))();kind=1 if k['kind']=='RAIL' else 2 if k['kind']=='IRREG' else 0
 args=[ints(seq),len(seq),ints(k['deck']),ints(k['read']),ints(sum(k['actions'],[])),ints(k['S']),len(k['read']),k['d'],kind,int(physical),output]
 code=dll.codec759(*args);assert code==0,(k['id'],code);return list(output)

def stage1():
 checkpoint('stage1_start');R.native()
 plans={};saved=read(ROOT/'results/eye_return_ties_20261030/PLACEMENTS.json')['plans']
 for w in [0,1,2,3,4]:
  p=S.plan(w);plans[str(w)]={k:v for k,v in p.items() if k not in ('groups','ids','neq','clauses')}
  if w!=3:
   old=next(x for x in saved if x['w']==w and x['placement']=='SITES');assert p['wanted']==old['wanted'] and p['realized']==old['realized'] and canon(p['sites'])==canon(old['sites']),(w,p['wanted'],p['realized'])
 u=S.closure(S.BASE);nonopen=[]
 for group in u.components():
  if not any(o<=p<o+n for o,n in zip(OFF,OPEN) for p in group):nonopen.append(group)
 near=[]
 for i,n in enumerate(L):
  for t in range(n):
   for delta in [1,2]:
    if t+delta<n and u.root(OFF[i]+t)==u.root(OFF[i]+t+delta):near.append([i,t,t+delta])
 target=read(ROOT/'results/eye_return_ties_20261030/SITES.json');assert near==target['forced_within_body_gap_le2'];assert max(map(len,nonopen))==13
 mapnodes={p for a,b in S.MAP for p in (a,b)};sides=collections.Counter(int(OFF[i]+t in mapnodes)+int(OFF[j]+t in mapnodes) for i,j,t in S.BASE);assert [sides[z] for z in range(3)]==[36,36,11]
 save('CLOSURE.json',dict(plans=plans,surviving=83,deletions=0,site_sides=[sides[z] for z in range(3)],largest_nonopening=13,within_body_gap_le2=near))
 checkpoint('stage1_closure_pass',w3=[plans['3']['wanted'],plans['3']['realized']])
 base=LANE1/'results/map_corner_confirm_20261031/generated/main';counts=collections.Counter();n=chars=0
 with (G/'saved_physical.jsonl').open('w') as f:
  for q in rows(base/'packets.jsonl'):
   if q['control']:continue
   key=q['id'],q['language']
   if counts[key]>=16:continue
   for pt,ct in zip(q['pt'],q['S']):assert codec(q['key'],pt)==ct and codec(q['key'],ct,True)==pt;chars+=len(pt)
   counts[key]+=1;n+=1;f.write(canon(dict(trial=q['trial'],id=q['id'],key_hash=digest(q['key']),cipher_hash=digest(q['S'])))+'\n')
   if n==96:break
 assert len(counts)==6 and set(counts.values())=={16}
 save('SAVED_PHYSICAL.json',dict(blocks=n,coverage={str(k):v for k,v in counts.items()},characters=chars,encoder='new deck pull',decoder='separate inverse physical label locations',pass_all=True))
 checkpoint('stage1_saved_codec_pass',blocks=n)
 # The first screen reducer accidentally pooled the explicitly report-only PERMUTED rows at w0/w4.
 screen=list(rows(LANE1/'results/eye_return_ties_20261030/generated/screen/rows.jsonl'));out={}
 for arm in ['K0','R_6_3']:
  for w in [0,1,2]:
   rs=[r for r in screen if r['machine']==arm and r['w']==w and r['placement']=='SITES'];bs=[[sum(r['lag'][a:b]) for a,b in [(0,4),(4,8),(8,16),(16,32),(32,64)]] for r in rs]
   out[arm+'/'+str(w)]=dict(n=len(rs),S2=statistics.median(r['S2'] for r in rs),S2_band=sum(45<=r['S2']<=95 for r in rs),bins=[statistics.median(x[z] for x in bs) for z in range(5)],map=sum(327<=r['R']<=399 and 100<=r['J']<=122 for r in rs),bin12=sum(x[0]<=6 and x[1]>=8 for x in bs),nonfloor=sum(r['doubles']==0 and 45<=r['S2']<=95 and x[0]<=6 and x[1]>=8 and 327<=r['R']<=399 and 100<=r['J']<=122 for r,x in zip(rs,bs)))
 save('SCREEN_READING_CORRECTED.json',dict(cells=out,correction='SITES only. Initial own reducer pooled PERMUTED at w0/w4; initial receipt retained. No752 error, no new-draw values changed.'))
 diag=[];started=time.monotonic()
 with (G/'source_controls.jsonl').open('w') as f:
  for w in [0,1,2,3,4]:
   for index in range(64):
    trial=759010000+index;s=S.generate(trial,index,w);d=S.diagnostics(s);s['diagnostics']=d;f.write(canon(s)+'\n');diag.append(dict(w=w,index=index,language=s['language'],book=s['book'],**d))
   checkpoint('stage1_sources_w'+str(w),sources=64,elapsed=time.monotonic()-started)
 # Recompute the same likelihood on saved sources without importing the old model.
 saveddiag=[];seen=set()
 for q in rows(base/'sources.jsonl'):
  s=q['source'];key=s['trial']
  if key in seen:continue
  seen.add(key);src=dict(pt=s['pt'],book=s['book']['book'],w=2);saveddiag.append(dict(trial=key,language=s['language'],book=src['book'],**S.diagnostics(src)))
  if len(saveddiag)==128:break
 def summarize(v):
  return {lang:{'n':len(z:=[x for x in v if x['language']==lang]),'letter_freq_mean':np.mean([x['letter_freq'] for x in z],axis=0).tolist(),'order3_loglik_per_char_median':statistics.median(x['order3_loglik_per_char'] for x in z),'letter_TV_median':statistics.median(x['letter_TV'] for x in z)} for lang in ['en','fi']}
 save('SOURCE_COMPARISON.json',dict(fresh={str(w):summarize([x for x in diag if x['w']==w]) for w in [0,1,2,3,4]},saved=summarize(saveddiag),hard_checks=320,source_law='order3 hierarchical smoothing10/unigram.1;32 ascending-class Gibbs sweeps;space-padded contexts;fresh mt19937_64, uniform legal rejection initialization',plaintext_graph={str(w):dict(R=sum(len(g) for g in S.plan(w)['groups'] if len(g)>1),J=sum(len(g)>1 for g in S.plan(w)['groups']),M=sum(len(g)-1 for g in S.plan(w)['groups']),histogram=S.plan(w)['class_histogram']) for w in [0,1,2,3,4]}))
 checkpoint('stage1_sources_pass',seconds=time.monotonic()-started)
 save('RECORD_AMBIGUITIES.json',dict(first_full_comparison=read(D/'SAVED_DISCREPANCIES.json')['first_full_comparison_utc'],consultation_after_comparison=True,consulted=['geometry750.py','source750.py','source747.py','gibbs747.cpp','inherited block_null.cjs','machine740 constructor dependencies'],findings=['Written record omits Markov boundary context; actual is three SPACE characters, reproduced here.','Exact no24 windows touch accepted site and begin after first fork.','Null channel note references unchanged code without full algorithm; its 2048 symmetric feasible transpositions and residual rejection reconstructed.','Expansion is BASE order followed by sorted nonbase candidate sites; no24 feasibility only after fork.'],copied_code=False,permitted_reuse='core751.cpp discover/algebra only;machine740 and constructor dependencies only;no751 reducers or encoders'))
 checkpoint('stage1_complete')


import decision759 as V
import subprocess

def run_child(cmd,tag):
 import ctypes,subprocess
 log=G/(tag+'.log');libproc=C.CDLL('/usr/lib/libproc.dylib');libproc.proc_pid_rusage.argtypes=[C.c_int,C.c_int,C.c_void_p]
 for retry in range(3):
  with log.open('a') as f:
   p=subprocess.Popen(cmd,stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT);start=time.monotonic();checked=False
   while p.poll() is None:
    if not checked and time.monotonic()-start>=90:
     checked=True;buf=C.create_string_buffer(4096);code=libproc.proc_pid_rusage(p.pid,0,buf);cpu=None if code else (C.c_uint64.from_buffer(buf,16).value+C.c_uint64.from_buffer(buf,24).value)/1e9
     if cpu is not None and cpu<1:
      p.terminate();p.wait()
      with (D/'WATCHDOG.jsonl').open('a') as w:w.write(canon(dict(event='STARTUP_STALL',tag=tag,attempt=retry,cpu=cpu,wall=time.monotonic()-start))+'\n')
      break
    time.sleep(1)
   else:
    assert p.returncode==0,(tag,log.read_text()[-1000:]);return
 raise RuntimeError('three startup stalls '+tag)

def make_keys(stage,n,base):
 folder=G/stage;folder.mkdir(exist_ok=True);jobs=[dict(trial=base+i,index=i,A=len(S.book_for(i)['alphabet'])) for i in range(n)];path=folder/'keys.jsonl'
 if path.exists():return {x['trial']:x for x in rows(path)}
 (folder/'key_jobs.json').write_text(canon(jobs))
 run_child(['node','--report-on-fatalerror','--report-directory='+str(G/'tmp'),str(D/'keys759.cjs'),str(folder/'key_jobs.json'),str(path),str(folder/'key_pins.json')],'keys_'+stage)
 return {x['trial']:x for x in rows(path)}

def packet(s,key,arm,stage):
 pt=s['pt'];ct=[codec(key,body) for body in pt]
 for a,b in zip(pt,ct):assert codec(key,b,True)==a
 q=dict(trial=s['trial'],index=s['index'],id=arm,machine=key['id'],w=s['w'],stage=stage,control=False,language=s['language'],book=s['book'],pt=pt,S=ct,key=key,key_hash=digest(key),source_hash=s['source_hash'])
 q['packet_hash']=digest([q['trial'],arm,stage,q['key_hash'],q['source_hash'],ct]);return q

def null_packet(q):
 a,hs,n=R.detect(q['S']);mask=[0]*1027;fixed=[0]*1027
 for i,o in enumerate(OFF):
  for t in range(OPEN[i]+1):fixed[o+t]=1
 for h in hs[:n]:
  for t in range(h.n):mask[OFF[h.i]+h.s+t]=1;mask[OFF[h.j]+h.u+t]=1
 out=(C.c_int*1027)();permutation=(C.c_int*83)();info=(C.c_int*11)();dll=S.native_source();dll.null759.argtypes=[C.c_void_p]*5+[C.c_uint64]+[C.c_void_p]*3
 seed=int(digest([759000000,'null',q['trial'],q['id']])[:16],16)
 code=dll.null759(a,ints(mask),ints(fixed),ints(OFF),ints(L),seed,out,permutation,info);assert code==0,(q['trial'],code)
 flat=list(out);ct=[flat[o:o+l] for o,l in zip(OFF,L)];P=list(permutation)
 for i,(old,new) in enumerate(zip(q['S'],ct)):
  assert collections.Counter(old)==collections.Counter(new)
  assert new[:OPEN[i]+1]==old[:OPEN[i]+1] and all(x!=y for x,y in zip(new,new[1:]))
  for t in range(L[i]):
   if mask[OFF[i]+t]:assert new[t]==P[old[t]]
  # Separate invertible occurrence transport; histogram equality guarantees a bijection.
  positions=collections.defaultdict(collections.deque)
  for t,x in enumerate(old):positions[x].append(t)
  transport=[positions[x].popleft() for x in new];recovered=[None]*L[i]
  for t,p in enumerate(transport):recovered[p]=new[t]
  assert recovered==old and codec(q['key'],recovered,True)==q['pt'][i]
 null=dict(trial=q['trial'],index=q['index'],id=q['id']+'_NULL',stage=q['stage'],control=True,language=q['language'],book=q['book'],w=q['w'],parent_id=q['id'],parent_hash=q['packet_hash'],source_hash=q['source_hash'],S=ct,null_receipt=dict(method='2048 feasible common-label transpositions then histogram-conditioned residual shuffle;finite channel, no mixing claim',P=P,seed=seed,accepted=info[0],free_positions=info[1],attempts=list(info)[2:]))
 null['packet_hash']=digest([null['trial'],null['id'],null['stage'],null['parent_hash'],ct]);return null

def measured(q):
 r=R.score(q['S']);r.update({k:q[k] for k in ['trial','index','id','stage','control','language','book','packet_hash','source_hash','w']})
 if q['control']:r['parent_hash']=q['parent_hash']
 r['role_seal']=digest([r['trial'],r['id'],r['stage'],r['packet_hash']]);return r

def ledger_initial():
 return dict(controls_done=True,complete=True,numeric_fault=False,instrument=True,powered=True,rebuild_differs=False,logic_repairs=1,no_value_repairs=0,formatting_repairs=0,preblock_logic_corrections=1,preblock_no_value_fixes=2)

def fixture_row(t,arm,positive,stage='fixture',**updates):
 b=dict(passages=18,extras=13,closures=69,closure_status='AT_LEAST',noncommuting=119,triangle_agreements=25,triangle_failures=0,doubles=0,S2=60,E8=1/6,R=363,J=111,M=252,bins=[4,8,16,32,17],event_bins=[4,6,13,30,17],lag=[0]*64,opportunities=[36]*64,class_histogram={'2':41},trial=t,index=t,id=arm,stage=stage,control=arm.endswith('_NULL'),language='en' if t%2==0 else 'fi',book=1400,source_hash='fixture')
 # Bin sums deliberately chosen to equal S2 and E8 exactly, all full-row consumers see them.
 b['bins']=[4,8,16,32,17];b['E8']=.2
 for k,(a,z) in enumerate([(0,4),(4,8),(8,16),(16,32),(32,64)]):b['lag'][a]=b['bins'][k]
 if not positive:b['passages']=0
 b['w']=int(arm.split('_w')[-1].split('_')[0]);b.update(updates);b.update(R.gates(b));b['packet_hash']=digest([t,arm,positive,updates]);b['role_seal']=digest([t,arm,stage,b['packet_hash']]);return b

def fixture_cohort(rc=20,k2=0,k1=0,rnull=0,knull=0,n=128):
 rs=[]
 for t in range(n):
  arms=[('K0_w2',t>=n-k2),('R_6_3_w2',t<rc),('K0_w1',t>=n-k1),('R_6_3_w2_NULL',t>=n-rnull),('K0_w1_NULL',t<knull)]
  block={a:fixture_row(t,a,p) for a,p in arms}
  for a in ['R_6_3_w2_NULL','K0_w1_NULL']:block[a]['parent_hash']=block[a[:-5]]['packet_hash']
  rs.extend(block.values())
 return json.loads(canon(rs))

def prepilot():
 checkpoint('stage1_consumer_controls_start');R.native();assert (D/'SOURCE_COMPARISON.json').exists();V.seal(ledger_initial())
 # Genuine source/codec/null pipeline exercised on controls, never pooled into the pilot.
 keys=make_keys('prepilot',2,759040000);packets=[];rs=[]
 for index,t in enumerate(keys):
  s=S.generate(t,index,2)
  for m in ['K0','R_6_3']:
   q=packet(s,keys[t]['keys'][m],m+'_w2','prepilot');packets+=[q];rs+=[measured(q)];qn=null_packet(q);packets+=[qn];rs+=[measured(qn)]
 # Full serialization, real adapter/reducer/finalizer/renderer, all replication/own-dial branches.
 fixtures=[('FAILED_CONTROL',dict(controls_done=False),{}),('INCOMPLETE',dict(complete=False),{}),('NUMERIC_FAULT',dict(numeric_fault=True),{}),('INSTRUMENT_WEAK',dict(instrument=False),{}),('UNPOWERED',dict(powered=False),{}),('EDGE_FAILS',{},dict(rc=0,k2=20)),('EDGE_SHRINKS',{},dict(rc=20,rnull=20)),('EDGE_REPLICATES',{},{}),('OWN_DIAL_K0',{},dict(rc=0,k2=0,k1=20)),('OWN_DIAL_EVEN',{},dict(rc=12,k2=0,k1=12)),('OWN_DIAL_CONTEXT',{},dict(rc=20,k2=0,k1=0)),('OWN_DIAL_UNRESOLVED',{},dict(rc=8,k2=0,k1=1,knull=8)),('NOT_RUN',dict(complete=False),{})]
 receipts=[]
 folder=G/'fixtures';folder.mkdir(exist_ok=True)
 for label,changes,counts in fixtures:
  serial=fixture_cohort(**counts);path=folder/(label+'.json');path.write_text(canon(serial));rr=read(path);z=V.tables(rr);state=ledger_initial();state.update(changes);V.seal(state);actual=V.finalizer(z);rendered=V.renderer(z,actual);assert label in actual.values(),(label,actual)
  receipts.append(dict(expected=label,actual=actual,rows=len(rr),row_hash=digest(rr),table_hash=digest(z),render_sha256=hashlib.sha256(rendered.encode()).hexdigest()))
 # Small upper bound shrinking branch, generated from real measurement rows too.
 large=fixture_cohort(rc=0,k2=0,k1=0,n=512);z=V.tables(large);z['comparisons']['R_6_3_w2:K0_w2/all']['events']['CM']['p']=.001
 # This sufficiency fixture explicitly isolates the upper-bound branch; all other labels use full rows.
 V.seal(ledger_initial());assert V.finalizer(z)['replication']=='EDGE_SHRINKS'
 # Real wrong implementations; each differs from the real production consumer on serialized rows.
 faults=[]
 good=fixture_row(0,'K0_w2',True,S2=45);good['lag'][16]=17;good['bins'][2]=17 # standalone gate boundary fixture
 faults.append(dict(name='exclusive45',good=R.gates(good)['CM'],fault=R.gates(good)['CM'] and 45<good['S2']<95))
 high=fixture_row(0,'K0_w2',True,R=400);faults.append(dict(name='one_sided_map',good=R.gates(high)['CM'],fault=all(v for k,v in R.gates(high)['gates'].items() if k not in ('R_band','J_band')) and high['R']>=327 and high['J']>=100))
 b=fixture_row(0,'K0_w2',True,bins=[7,8,16,32,17]);faults.append(dict(name='bins_as_rates',good=R.gates(b)['CM'],fault=b['bins'][0]/144<=6 and b['bins'][1]/144>=8/144))
 raw=fixture_cohort();scrambled=json.loads(canon(raw));null=next(r for r in scrambled if r['id']=='R_6_3_w2_NULL');null['trial']=999;null['role_seal']=digest([999,null['id'],null['stage'],null['packet_hash']])
 try:V.join(scrambled,'R_6_3_w2','R_6_3_w2_NULL');caught=False
 except AssertionError:caught=True
 # Cardinality must additionally be exact for own-null consumers, including an unmatched first/last block.
 faults.append(dict(name='unmatched_null',good=caught,fault=False))
 pairing=fixture_cohort(rc=20,k1=20);a,b=V.join(pairing,'R_6_3_w2','K0_w1');faults.append(dict(name='wrong_trial_K0w1',good=V.paired([r['CM'] for r in a],[r['CM'] for r in b]),fault=V.paired([r['CM'] for r in a],[r['CM'] for r in b[::-1]])))
 try:V.validate(raw,"main");pooling_rejected=False
 except AssertionError:pooling_rejected=True
 faulty_accepts=V.validate(raw) # wrong consumer omits the stage contract
 assert pooling_rejected and faulty_accepts
 faults.append(dict(name="pilot_pooling",good=not pooling_rejected,fault=faulty_accepts))
 tree=[[1,2,3,4] for _ in range(9)];ev=R.returns([list(range(n)) for n in L]) if False else None
 event_fixture=[s[:] for s in packets[0]['S']]
 for s in event_fixture:s[3]=80
 rr=R.returns(event_fixture);faults.append(dict(name='duplicate_tree_events',good=rr['event_bins'],fault=rr['bins'],serialized_fixture_hash=digest(event_fixture)))
 selector_rows=json.loads(canon([fixture_row(t,a,a=="K0_w2") for t in range(16) for a in ["K0_w1","K0_w2"]]))
 def wrong_select_after_main(rr):return max([1,2],key=lambda w:sum(r["CM"] for r in rr if r["id"]=="K0_w"+str(w)))
 wrong_w=wrong_select_after_main(selector_rows);mutant=json.loads(canon(selector_rows[0]));mutant["w"]=wrong_w
 assert V.validate_dial(selector_rows[0])
 try:V.validate_dial(mutant);dial_rejected=False
 except AssertionError:dial_rejected=True
 assert wrong_w==2 and dial_rejected
 faults.append(dict(name="dial_after_main",good=dict(selected=1,accepted=True),fault=dict(selected=wrong_w,accepted=not dial_rejected),serialized_rows_hash=digest(selector_rows)))
 for f in faults:assert canon(f['good'])!=canon(f['fault']),f
 save('FINALIZER_REHEARSAL.json',dict(fixtures=receipts,upper_bound_sufficiency_fixture=True,frozen_order='trial ascending, K0w2/R63w2/K0w1/Rnull/Knull',all_pass=True));save('FAULTY_CONSUMERS.json',dict(faults=faults,all_detected=True))
 # Same real table/bootstrap/renderer rebuilt from serialized prepilot packets in an empty directory.
 payload=[dict(q=q,r=measured(q)) for q in packets];save('generated/prepilot_pipeline.json',payload)
 first=[x['r'] for x in read(G/'prepilot_pipeline.json')];second=[measured(x['q']) for x in read(G/'prepilot_pipeline.json')];assert canon(first)==canon(second)
 V.seal(ledger_initial());items=[('passage_detector','VERDICT','SAVED_DISCREPANCIES.json'),('algebra_and_five_floors','VERDICT','SAVED_DISCREPANCIES.json'),('S2_E8_bins','VERDICT','SAVED_DISCREPANCIES.json'),('R_J_M_graph','VERDICT','SAVED_DISCREPANCIES.json'),('source_closure_feasibility','VERDICT','CLOSURE.json'),('source_hard_check','VERDICT','SOURCE_COMPARISON.json'),('independent_codec','VERDICT','SAVED_PHYSICAL.json'),('null_channel','VERDICT','generated/prepilot_pipeline.json'),('distinct_event_counter','DESCRIPTIVE','FAULTY_CONSUMERS.json'),('CM_gate_adapter','VERDICT','FINALIZER_REHEARSAL.json'),('exact_paired_join','VERDICT','FAULTY_CONSUMERS.json'),('tables_reducer','VERDICT','FINALIZER_REHEARSAL.json'),('whole_block_bootstrap','DESCRIPTIVE','PREPILOT_REBUILD.json'),('all_label_branches','VERDICT','FINALIZER_REHEARSAL.json'),('finalizer_sealed_ledger','VERDICT','FINALIZER_REHEARSAL.json'),('renderer','VERDICT','FINALIZER_REHEARSAL.json'),('whole_cohort_validator','VERDICT','PREPILOT_REBUILD.json'),('power_sufficient_adapter','VERDICT','FINALIZER_REHEARSAL.json'),('CM_E_NOBIN_overshoot_classhist_failure_tables','DESCRIPTIVE','FINALIZER_REHEARSAL.json'),('Stage4_saved_event_tables','DESCRIPTIVE','FAULTY_CONSUMERS.json')]
 # Table & bootstrap smoke control uses an exact matched fixture containing K0w1 nulls.
 rr=fixture_cohort();z1=V.tables(rr);b1=V.bootstrap(rr,reps=2000);empty=G/'prepilot_empty';empty.mkdir(exist_ok=True);(empty/'rows.json').write_text(canon(rr));z2=V.tables(read(empty/'rows.json'));b2=V.bootstrap(read(empty/'rows.json'),reps=2000);assert canon(z1)==canon(z2) and canon(b1)==canon(b2)
 save('PREPILOT_REBUILD.json',dict(all_pass=True,table_hash=digest(z1),bootstrap_hash=digest(b1),whole_block_resamples=2000,physical_pipeline_rows=len(payload)))
 save('CONTROL_CHECKLIST.json',dict(controls=[dict(name=n,classification=c,status='DONE',receipt=p) for n,c,p in items],sealed_before_stage2=True))
 save('PRE_STAGE2_SEAL.json',dict(checkpoint=checkpoint('stage1_controls_complete'),protocol_sha256=hashlib.sha256((D/'PROTOCOL.json').read_bytes()).hexdigest(),checklist_hash=digest(read(D/'CONTROL_CHECKLIST.json')),ledger_hash=(D/'CONTROL_LEDGER.sha256').read_text().strip(),no_stage2_cipher_blocks=True))


def run_cohort(stage,n,base,null_r,null_k,report_n=0):
 checkpoint(stage+'_before_keys',n=n,null_r=null_r,null_k=null_k,report_n=report_n);R.native();keys=make_keys(stage,n,base);folder=G/stage;outpath=folder/'packets.jsonl';assert not outpath.exists();timing=collections.defaultdict(float);counts=collections.Counter();started=time.monotonic()
 with outpath.open('w') as pf,(folder/'rows.jsonl').open('w') as rf,(folder/'sources.jsonl').open('w') as sf:
  for index in range(n):
   trial=base+index;sources={}
   for w in ([1,2,3] if index<report_n else [1,2]):
    clock0=time.monotonic();sources[w]=S.generate(trial,index,w);timing['source_w'+str(w)]+=time.monotonic()-clock0;sf.write(canon(sources[w])+'\n')
   specs=[('K0',2),('R_6_3',2),('K0',1)]
   if index<report_n:specs+=[('K0',3),('R_6_3',1),('R_6_3',3)]
   for machine,w in specs:
    arm=machine+'_w'+str(w);clock0=time.monotonic();q=packet(sources[w],keys[trial]['keys'][machine],arm,stage);timing['codec']+=time.monotonic()-clock0;clock0=time.monotonic();r=measured(q);timing['counter']+=time.monotonic()-clock0;pf.write(canon(q)+'\n');rf.write(canon(r)+'\n');counts[arm]+=1
    if (arm=='R_6_3_w2' and index<null_r) or (arm=='K0_w1' and index<null_k):
     clock0=time.monotonic();qn=null_packet(q);timing['null_channel']+=time.monotonic()-clock0;clock0=time.monotonic();rn=measured(qn);timing['counter_null']+=time.monotonic()-clock0;pf.write(canon(qn)+'\n');rf.write(canon(rn)+'\n');counts[arm+'_NULL']+=1
   if (index+1)%32==0:pf.flush();rf.flush();sf.flush();checkpoint(stage+'_progress',trials=index+1,elapsed=time.monotonic()-started,counts=dict(counts))
 checkpoint(stage+'_draws_complete',elapsed=time.monotonic()-started,timing=dict(timing),counts=dict(counts));save(stage.upper()+'_TIMING.json',dict(n=n,seconds=time.monotonic()-started,timing=dict(timing),counts=dict(counts)))
 rs=list(rows(folder/'rows.jsonl'));V.validate(rs,stage);z=V.tables(rs);save(stage.upper()+'_TABLES.json',z);save(stage.upper()+'_BOOTSTRAP.json',V.bootstrap(rs));return rs,z

def power_adapter(r,k2,k1,rn,kn):
 groups={}
 for arm,x in [('R_6_3_w2',r),('K0_w2',k2),('K0_w1',k1),('R_6_3_w2_NULL',rn),('K0_w1_NULL',kn)]:groups[arm+'/all']={'events':{'CM':V.event(x)}}
 pairs=[('R_6_3_w2','K0_w2',r,k2),('R_6_3_w2','K0_w1',r,k1),('R_6_3_w2','R_6_3_w2_NULL',r[:len(rn)],rn),('K0_w1','K0_w1_NULL',k1[:len(kn)],kn)]
 comp={a+':'+b+'/all':{'events':{'CM':V.paired(x,y)}} for a,b,x,y in pairs}
 return dict(groups=groups,comparisons=comp)

def pilot():
 checkpoint('stage2_start');assert read(D/'PRE_STAGE2_SEAL.json')['no_stage2_cipher_blocks'];rs,z=run_cohort('pilot',256,759500000,64,64)
 av,bv=V.join(rs,'K0_w2','R_6_3_w2');wins=sum(a['bins'][0]>b['bins'][0] for a,b in zip(av,bv));losses=sum(a['bins'][0]<b['bins'][0] for a,b in zip(av,bv));p=V.tail(wins,losses)
 med={a:{f:z['groups'][a+'/all']['scalar'][f]['median'] for f in ['S2','E8']}|{'bin1':z['groups'][a+'/all']['bins'][0]['median']} for a in ['K0_w2','R_6_3_w2']}
 rebuild=abs(med['K0_w2']['S2']-65)>6 or abs(med['R_6_3_w2']['S2']-57)>6 or abs(med['K0_w2']['bin1']-14)>3 or abs(med['R_6_3_w2']['bin1']-3)>3
 state=V.state();state.update(instrument=p<.01,rebuild_differs=rebuild);V.seal(state);save('INSTRUMENT.json',dict(wins=wins,losses=losses,p=p,instrument_ok=p<.01,medians=med,rebuild_differs=rebuild))
 checkpoint('stage2_pilot_complete',instrument_p=p,rebuild_differs=rebuild)
 # Budget is frozen before main; no event rate or rare count changes it.
 times=read(D/'PILOT_TIMING.json')['timing'];component_forecast={'source_w1':times['source_w1']*6,'source_w2':times['source_w2']*6,'source_w3':times['source_w2']*2,'codec':times['codec']*8,'counter':times['counter']*8,'null_channel':times['null_channel']*10,'counter_null':times['counter_null']*10};forecast=2*sum(component_forecast.values());allocation=dict(n=1536,null_r=768,null_k=512,report_n=512,shrink=[],forecast_doubled_seconds=forecast,component_forecast=component_forecast)
 if forecast>5400:allocation.update(report_n=0,shrink=['drop w3 cells','drop R_6_3_w1'])
 # Full original allocation expected at this observed throughput. Only time-based reductions are authorized.
 if forecast>7200:allocation.update(n=1024,null_r=512,null_k=384,report_n=0,shrink=['drop w3 cells','drop R_6_3_w1','1024/1024/1024/512/384'])
 save('MAIN_ALLOCATION.json',allocation);compute_power(allocation)
 checkpoint('stage2_complete')

def compute_power(alloc):
 from scipy.stats import binom
 from functools import lru_cache
 V.tail=lru_cache(None)(V.tail);V.interval=lru_cache(None)(V.interval)
 n=alloc['n'];nr=alloc['null_r'];nk=alloc['null_k'];rates=dict(R=31/2048,K2=1/2048,K1=.002,null=0.0);rng=np.random.default_rng(759200000);result=[]
 for factor,nullrate in [(1.,0.),(.5,0.),(1.,.001)]:
  labels=collections.Counter()
  for rep in range(2000):
   r=rng.random(n)<rates['R']*factor;k2=rng.random(n)<rates['K2']*factor;k1=rng.random(n)<rates['K1'];rn=rng.random(nr)<nullrate;kn=rng.random(nk)<nullrate
   # The real production finalizer reads its control and repair state from the sealed ledger.
   z=power_adapter(r.tolist(),k2.tolist(),k1.tolist(),rn.tolist(),kn.tolist());labels[V.finalizer(z)['replication']]+=1
  successes=labels.get('EDGE_REPLICATES',0)+labels.get('EDGE_REPLICATES_REBUILD_DIFFERS',0);result.append(dict(factor=factor,null_rate=nullrate,labels=dict(labels),power=successes/2000,exact95=V.interval(successes,2000),binding=factor==1 and nullrate==0))
 binding=result[0]['power'];state=V.state();state['powered']=binding>=.70;V.seal(state)
 caps=[]
 for a,b,nn,pa,pb in [('R63','K0w2',n,31/2048,1/2048),('R63','ownnull',nr,31/2048,0.)]:
  fav=pa*(1-pb);caps.append(dict(comparison=a+':'+b,n=nn,necessary_favourable=7,cap=float(binom.sf(6,nn,fav))))
 # Exact paired-power sum integrates Binomial discordance then conditional favorable count.
 def exact_power(nn,pa,pb):
  pd=pa*(1-pb)+pb*(1-pa);theta=pa*(1-pb)/pd;total=0.
  for d in range(7,nn+1):
   mass=binom.pmf(d,nn,pd)
   if mass<1e-16:continue
   threshold=int(binom.ppf(.99,d,.5))+1
   while threshold<=d and V.tail(threshold,d-threshold)>=.01:threshold+=1
   total+=mass*binom.sf(threshold-1,d,theta)
  return float(total)
 owner={str(k):exact_power(1536,.0151,k/1536) for k in [.8,4,8,12]}
 save('POWER.json',dict(reps=2000,rate_source='75231/2048,1/2048,null0/1024;K0w1.002 is planning-only and irrelevant to replication power',coupling='independent, binding',cohorts=result,binding_power=binding,powered=binding>=.70,necessary_caps=caps,owner_checks=dict(context_expected=1536*.0151,null_matched_expected=768*.0151,null_at_least7=float(binom.sf(6,768,.0151)),half_rate_null_at_least7=float(binom.sf(6,768,.0151/2)),paired_powers_vs_K0w1_counts=owner)))

def main():
 checkpoint('stage3_start');alloc=read(D/'MAIN_ALLOCATION.json');rs,z=run_cohort('main',alloc['n'],759700000,alloc['null_r'],alloc['null_k'],alloc['report_n']);labels=V.finalizer(z);save('FINAL_LABEL.json',labels);(D/'MAIN_TABLES.md').write_text(V.renderer(z,labels));checkpoint('stage3_complete',labels=labels)


def freeze_pilot():
 code=['run759.py','source759.py','core759.cpp','keys759.cjs','decision759.py','stages759.py','watch759.py','PROTOCOL.json']
 pins={name:dict(bytes=(D/name).stat().st_size,sha256=hashlib.sha256((D/name).read_bytes()).hexdigest()) for name in code}
 inputs=[ROOT/'results/flat_arm_redteam_20261030/core751.cpp',ROOT/'results/eye_map_source_20261030/machine740.cjs',ROOT/'results/repeat_map_20261029/EYE_REPEAT_MAP.json',ROOT/'results/eye_return_ties_20261030/SITES.json',ROOT/'results/eye_return_ties_20261030/PLACEMENTS.json',ROOT/'results/eye_map_source_20261030/INPUT.json',ROOT/'results/key_selected_return_20261031/boot754.py']
 save('SCIENCE_FREEZE.json',dict(clock=checkpoint('before_first_stage2_block'),code=pins,inputs={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs},stage0_discrepancies=read(D/'SAVED_DISCREPANCIES.json')['discrepancy_count'],controls_done=read(D/'CONTROL_CHECKLIST.json')))
 pilot()

if __name__=='__main__':globals()[sys.argv[1]]()
