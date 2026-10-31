"""Serialized real-consumer controls and independent whole-rule power."""
from base766 import *
import reduce766 as V

def ledger(**kw):
 s=dict(controls_done=True,complete=True,powered=True,failed_control=False,logic_repairs=0,no_value_repairs=0,formatting_repairs=0,scope='control fixtures');s.update(kw);return s

def fixture(rc=20,k2=0,k1=20,kf=20,rn=0,kn=0,n=128):
 out=[];sizes=[2]*41+[3]*17+[4]*35+[5]*18
 for t in range(n):
  block={}
  for a,c in [('R_6_3_W2',rc),('K0_W2',k2),('K0_W1',k1),('K0_F1',kf),('R_6_3_W2_NULL',rn),('K0_W1_NULL',kn),('K0_F1_NULL',kn)]:
   isr=a.startswith('R_6_3');positive=t<c if isr else t>=n-c
   _,w,mode=SPECS[a.removesuffix('_NULL')];lag=[4,0,0,0,8,0,0,0,16]+[0]*7+[32]+[0]*15+[17]+[0]*31
   r=dict(trial=766010000+t,index=t,id=a,w=w,mode=mode,plan_hash=plan_hash(w,mode),stage='fixture',control=a.endswith('_NULL'),language='en'if t%2==0 else'fi',book=1400 if t%2==0 else 11940,source_hash=digest(['source',t,w,mode]),passages=18 if positive else 0,extras=13,closures=69,closure_status='AT_LEAST',noncommuting=119,triangle_agreements=25,triangle_failures=0,doubles=0,lag=lag,bins=[4,8,16,32,17],event_bins=[4,6,13,30,17],S2=60,E8=.2,R=363,J=111,M=252,component_sizes=sizes,class_histogram={'2':41,'3':17,'4':35,'5':18})
   r.update(R.gates(r));r['packet_hash']=digest([t,a,positive]);r['role_seal']=digest([r['trial'],a,r['stage'],r['packet_hash']]);block[a]=r
  for a in ['R_6_3_W2','K0_W1','K0_F1']:block[a+'_NULL']['parent_hash']=block[a]['packet_hash']
  out.extend(block.values())
 return json.loads(canon(out))

def adapter(arr):
 rr,kk,kw,kf,rn,wn,fn=arr
 arms=PRIMARY+['R_6_3_W2_NULL','K0_W1_NULL','K0_F1_NULL'];by=dict(zip(arms,arr));g={a:dict(n=len(v),CM5=int(np.count_nonzero(v)))for a,v in by.items()};p={}
 for a,b in [('R_6_3_W2',x)for x in['K0_W2','K0_W1','K0_F1','R_6_3_W2_NULL']]+[(x,x+'_NULL')for x in['K0_W1','K0_F1']]:
  x=by[a][:len(by[b])];y=by[b];both=int(np.count_nonzero(x&y));cx=int(np.count_nonzero(x));cy=int(np.count_nonzero(y));p[a+':'+b]=paired_counts([len(x)-cx-cy+both,cy-both,cx-both,both])
 return dict(groups=g,pairs=p)

def rehearsal():
 clock('stage0_rehearsal_start');receipts=[];folder=G/'fixtures';folder.mkdir(exist_ok=True)
 cases=[('FAILED_CONTROL',dict(controls_done=False),{}),('INCOMPLETE',dict(complete=False),{}),('UNPOWERED',dict(powered=False),{}),('CLEAN_K0_LEADS',{},dict(rc=0,k1=30,kf=30)),('CLEAN_CONTEXT',{},dict(rc=40,k1=3,kf=3)),('CLEAN_NULL_REACHES',{},dict(rc=40,k1=3,kf=3,rn=40)),('CLEAN_EVEN',{},{}),('CLEAN_UNRESOLVED',{},dict(rc=3,k1=1,kf=1))]
 for label,kw,counts in cases:
  serial=fixture(**counts);save(label+'.json',serial,folder);serial=read(folder/(label+'.json'));seal(ledger(**kw));V.validate(serial,'fixture');z=V.tables(serial,'fixture');actual=V.finalizer(z['decision']);render=V.renderer(z,actual);assert actual==label,(label,actual);receipts.append(dict(label=label,actual=actual,rows_hash=digest(serial),tables_hash=digest(z),render_hash=hashlib.sha256(render.encode()).hexdigest(),validator=True))
 seal(ledger());rr=fixture();z=V.tables(rr);by={a:np.array([V.augment(r)['CM5']for r in rr if r['id']==a])for a in PRIMARY+['R_6_3_W2_NULL','K0_W1_NULL','K0_F1_NULL']};assert canon(z['decision'])==canon(adapter(list(by.values())))
 save('POWER_ADAPTER_CONTROL.json',dict(full_row_summary_hash=digest(z['decision']),array_adapter_summary_hash=digest(adapter(list(by.values()))),identical=True,all_seven_streams=True))
 faults=[]
 def caught(name,fn):
  try:fn();ok=False
  except(AssertionError,KeyError):ok=True
  faults.append(dict(name=name,caught=ok));assert ok,name
 bad=V.augment(rr[0]);bad['largest']=max(bad['class_histogram'].values());caught('histogram_counts_as_sizes',lambda:V.validate([bad]))
 bad=dict(rr[0]);bad['component_sizes']=[1]+bad['component_sizes'];caught('singletons_counted_as_class',lambda:V.validate([bad]))
 bad=dict(rr[0]);bad['R']+=151;caught('openings_included_in_R',lambda:V.validate([bad]))
 bad=json.loads(canon(rr));n=next(r for r in bad if r['id']=='K0_F1_NULL');n['trial']+=1000;caught('unmatched_null',lambda:V.join(bad,'K0_F1','K0_F1_NULL'))
 bad=json.loads(canon(rr));n=next(r for r in bad if r['id']=='K0_F1');n['index']+=1;caught('wrong_trial_pairing',lambda:V.join(bad,'R_6_3_W2','K0_F1'))
 bad=json.loads(canon(rr));bad[0]['stage']='pilot';caught('pilot_pooled_into_main',lambda:V.validate(bad,'main'))
 # The wrong consumer explicitly selects from saved rates. The production best
 # must instead use the supplied fresh summary, with ties to F1.
 z=V.tables(fixture(k1=5,kf=25));wrong=max({'K0_W1':99,'K0_F1':0},key={'K0_W1':99,'K0_F1':0}.get);assert V.best(z['decision'])!=wrong;faults.append(dict(name='K0_best_from_saved_rows',caught=True,wrong=wrong,correct=V.best(z['decision'])))
 bad=json.loads(canon(rr));n=next(r for r in bad if r['id']=='K0_F1_NULL');n['parent_hash']='unmatched';caught('null_win_on_unmatched_blocks',lambda:V.join(bad,'K0_F1','K0_F1_NULL'))
 # Origin and descriptive adapters are exercised before cohorts, with tiny graphs.
 import origin766 as O
 origin=O.links_from_edges([0,1,0],[(0,1),(0,2)])
 assert origin['false_links']==1 and origin['links']==2 and origin['clean_largest']==2
 save('ORIGIN_CONTROL.json',dict(tiny=origin,true_largest=2,expected_false=1,expected_clean_largest=2,passed=True))
 save('FAULTY_CONSUMERS.json',dict(faults=faults,all_caught=True));save('FINALIZER_REHEARSAL.json',dict(fixtures=receipts,frozen_order='trial ascending, R W2, K W2, K W1, K F1, R null, K W1 null, K F1 null',all_labels_reachable=True))
 clock('stage0_rehearsal_complete')

def power(n=4096,reps=10000):
 clock('stage0_power_start',n=n,reps=reps);seal(ledger(scope='whole-rule independent planning power'));rng=np.random.default_rng(766020000+n);cases=[]
 for rates,target in [([.006,.0002,.001,.0013,.0002,.0002,.0002],'CLEAN_CONTEXT'),([.005,.0002,.004,.004,.0002,.0002,.0002],'CLEAN_EVEN')]:
  labels=collections.Counter()
  for k in range(reps):
   bits=[rng.random(n//2 if j==4 else n)<p for j,p in enumerate(rates)];labels[V.finalizer(adapter(bits))]+=1
  hit=labels[target];cases.append(dict(rates=rates,target=target,reps=reps,labels=dict(labels),power=hit/reps,exact95=interval(hit,reps)))
 passed=all(c['power']>=.70 for c in cases);save('POWER_'+str(n)+'.json',dict(n=n,reps=reps,independent_coupling=True,exact_paired_tails_and_intervals=True,real_finalizer=True,cases=cases,passed=passed));clock('stage0_power_complete',n=n,passed=passed);return passed
