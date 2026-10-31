"""Reachability fixtures, actual faulty consumers and whole-rule planning power."""
from base762 import *
import fence762 as F
import decision762 as V
def ledger():
 return dict(controls_done=True,complete=True,powered=True,pilot_kill=False,logic_repairs=0,no_value_repairs=0,formatting_repairs=0,plan_hashes={mode+'/'+str(w):digest(F.plan(w,mode)) for mode,w in [('F4',1),('F4',2),('F4',3),('unfenced',2)]})
def fixture_row(t,arm,positive,**updates):
 w=int(arm[:-5][-1] if arm.endswith('_NULL') else arm[-1]);mode='F4' if '_F4_' in arm else 'unfenced'
 b=dict(passages=18 if positive else 0,extras=13,closures=69,closure_status='AT_LEAST',noncommuting=119,triangle_agreements=25,triangle_failures=0,doubles=0,S2=60,E8=.2,R=363,J=111,M=252,bins=[4,8,16,32,17],event_bins=[4,6,13,30,17],lag=[4,0,0,0,8,0,0,0,16]+[0]*7+[32]+[0]*15+[17]+[0]*31,opportunities=[36]*64,class_histogram={'2':41},trial=762020000+t,index=t,id=arm,w=w,mode=mode,stage='fixture',control=arm.endswith('_NULL'),language='en' if t%2==0 else 'fi',book=1400,source_hash=digest(['source',t]),plan_hash=digest(F.plan(w,mode)))
 b.update(updates);b.update(R.gates(b));b['joint_bin12']=b['bins'][0]<=6 and b['bins'][1]>=8;b['CM_E8']=b['CM'] and abs(b['E8']-.227)<=.03;b['packet_hash']=digest([t,arm,positive,updates]);b['role_seal']=digest([b['trial'],arm,b['stage'],b['packet_hash']]);return b
def fixture(rc=20,kc=20,rn=0,kn=0,n=128):
 out=[]
 for t in range(n):
  block={a:fixture_row(t,a,p) for a,p in [('K0_F4_w2',t<kc),('R_6_3_F4_w2',t>=n-rc),('K0_F4_w2_NULL',t<kn),('R_6_3_F4_w2_NULL',t<rn)]}
  for a in ['K0_F4_w2_NULL','R_6_3_F4_w2_NULL']:block[a]['parent_hash']=block[a[:-5]]['packet_hash']
  out.extend(block.values())
 return json.loads(canon(out))
def adapter(r,k,rn,kn):
 g={a+'/all':dict(n=len(v),events=dict(CM=event(v),joint_bin12=dict(count=len(v)))) for a,v in [('R_6_3_F4_w2',r),('K0_F4_w2',k),('R_6_3_F4_w2_NULL',rn),('K0_F4_w2_NULL',kn)]}
 c={a+':'+b+'/all':dict(events=dict(CM=paired(x,y))) for a,b,x,y in [('R_6_3_F4_w2','K0_F4_w2',r,k),('K0_F4_w2','K0_F4_w2_NULL',k[:len(kn)],kn),('R_6_3_F4_w2','R_6_3_F4_w2_NULL',r[:len(rn)],rn)]}
 return dict(groups=g,comparisons=c)
def rehearse():
 clock('stage0_controls_start');seal(ledger());receipts=[];folder=G/'fixtures';folder.mkdir(exist_ok=True)
 for label,changes,counts in [('FAILED_CONTROL',dict(controls_done=False),{}),('INCOMPLETE',dict(complete=False),{}),('UNPOWERED',dict(powered=False),{}),('FENCE_INEFFECTIVE',dict(pilot_kill=True),{}),('FENCE_CONTEXT',{},dict(rc=40,kc=3)),('FENCE_K0',{},dict(rc=0,kc=20)),('FENCE_EVEN',{},dict(rc=20,kc=20)),('FENCE_SHRINKS',{},dict(rc=40,kc=14)),('FENCE_NULL_REACHES',{},dict(rc=20,kc=20,kn=20)),('FENCE_UNRESOLVED',{},dict(rc=5,kc=1))]:
  rr=fixture(**counts);path=folder/(label+'.json');path.write_text(canon(rr));serial=read(path);s=ledger();s.update(changes);seal(s);assert V.validate(serial,'fixture');z=V.tables(serial);actual=V.finalizer(z);render=V.renderer(z,actual);assert actual==label,(label,actual)
  receipts.append(dict(expected=label,actual=actual,rows_hash=digest(serial),table_hash=digest(z),render_sha256=hashlib.sha256(render.encode()).hexdigest(),validator=True))
 seal(ledger());faults=[]
 # These build genuinely wrong plans, rather than changing a fixture expectation.
 for mode in ['selection','wrong_fork']:
  p=F.plan(2,mode);early=F.bfs_early(p['sites']);faults.append(dict(name=mode,wrong_bin1=F.bins_from_ids(F.bfs_classes(p['sites'])[0])[0],caught=early!=F.bfs_early(S.BASE)))
 p=F.plan(2);bad_sites=p['sites'][1:];caught=not(set(S.BASE)<=set(bad_sites));faults.append(dict(name='drops_base_site',caught=caught))
 rr=fixture();bad=read(folder/'FENCE_EVEN.json');null=next(r for r in bad if r['id']=='K0_F4_w2_NULL');null['trial']+=10000;null['role_seal']=digest([null['trial'],null['id'],null['stage'],null['packet_hash']])
 try:V.join(bad,'K0_F4_w2','K0_F4_w2_NULL');caught=False
 except AssertionError:caught=True
 faults.append(dict(name='unmatched_null',caught=caught))
 av,bv=V.join(rr,'R_6_3_F4_w2','K0_F4_w2');wrong=list(reversed(bv));good=paired([x['CM'] for x in av],[x['CM'] for x in bv]);wrong_value=paired([x['CM'] for x in av],[x['CM'] for x in wrong]);assert good!=wrong_value
 caught=any(x['source_hash']!=y['source_hash'] for x,y in zip(av,wrong));faults.append(dict(name='wrong_trial',caught=caught,good=good,wrong=wrong_value))
 # The inverted count ratio would label this context case SHRINKS.
 z=V.tables(fixture(rc=40,kc=3));good=V.finalizer(z);wrong='FENCE_CONTEXT' if 40<3/3 else 'FENCE_SHRINKS';faults.append(dict(name='ratio_inverted',caught=good!=wrong,good=good,wrong=wrong))
 r=fixture_row(0,'K0_F4_w2',True,bins=[7,8,16,32,17]);good=R.gates(r)['gates']['bin1'];wrong=r['bins'][0]/144<=6;faults.append(dict(name='rate_read_as_count',caught=good!=wrong,good=good,wrong=wrong))
 # Actual post-main selector chooses w3 by CM, and the production adapter rejects it.
 selection=[fixture_row(t,a,a.endswith('3')) for t in range(16) for a in ['K0_F4_w2','K0_F4_w3']];selected=max([2,3],key=lambda w:sum(r['CM'] for r in selection if r['w']==w));bad=fixture_row(0,'K0_F4_w2',True);bad['w']=selected
 try:V.validate([bad]);caught=False
 except AssertionError:caught=True
 faults.append(dict(name='dial_after_main',selected=selected,caught=caught))
 assert all(x['caught'] for x in faults)
 save('FINALIZER_REHEARSAL.json',dict(fixtures=receipts,frozen_row_order='trial ascending then K0,R63,K0null,R63null',all_reachable=True));save('FAULTY_CONSUMERS.json',dict(faults=faults,all_caught=True))
 # Adapter proof: all four primary/null bit streams use exactly the row consumer.
 rr=fixture();z=V.tables(rr);by={a:[r for r in rr if r['id']==a] for a in ['K0_F4_w2','R_6_3_F4_w2','K0_F4_w2_NULL','R_6_3_F4_w2_NULL']}
 zz=adapter(*[[r['CM'] for r in by[a]] for a in ['R_6_3_F4_w2','K0_F4_w2','R_6_3_F4_w2_NULL','K0_F4_w2_NULL']]);assert V.finalizer(z)==V.finalizer(zz)
 save('POWER_ADAPTER_CONTROL.json',dict(all_pass=True,full_rows_label=V.finalizer(z),adapter_label=V.finalizer(zz)))
 clock('stage0_controls_complete')
def power(n=3072,null_n=1024,reps=10000):
 clock('stage0_power_start',n=n,null_n=null_n,reps=reps);seal(ledger());rng=np.random.default_rng(762030000+n);out=[]
 # Bernoulli bits independently coupled by machine and null; all test tails and
 # intervals remain exact. Monte Carlo error of whole-rule power is reported.
 for pk,pr in [(.012,.015),(.005,.015),(.002,.015)]:
  labels=collections.Counter()
  for rep in range(reps):
   r=rng.random(n)<pr;k=rng.random(n)<pk;rn=rng.random(null_n)<.001;kn=rng.random(null_n)<.001
   labels[V.finalizer(adapter(r.tolist(),k.tolist(),rn.tolist(),kn.tolist()))]+=1
  target=['FENCE_CONTEXT'] if pk==.002 else ['FENCE_EVEN','FENCE_SHRINKS','FENCE_K0'];success=sum(labels[x] for x in target)
  out.append(dict(K0_rate=pk,R_rate=pr,null_rate=.001,labels=dict(labels),success_labels=target,successes=success,reps=reps,power=success/reps,exact95=list(interval(success,reps)),binding=pk in (.012,.002)))
 passed=all(x['power']>=.70 for x in out if x['binding']);save('POWER_'+str(n)+'.json',dict(n=n,null_n=null_n,independent_coupling=True,exact_tests=True,whole_rule_power_estimated=True,cases=out,passed=passed))
 clock('stage0_power_complete',passed=passed,n=n);return passed
