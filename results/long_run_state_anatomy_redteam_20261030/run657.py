import redteam as R, consumer657 as C
import json, pathlib, time, itertools, collections, subprocess, os, sys, hashlib, datetime
P=R.P; G=R.G; ROOT=R.ROOT
START=time.monotonic(); DEADLINE=START+10800
ENV=dict(os.environ,OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',VECLIB_MAXIMUM_THREADS='1',NUMEXPR_NUM_THREADS='1',PYTHONDONTWRITEBYTECODE='1',EDIT_NAMESPACE='597000000',NOITA_DATA_ROOT=str(ROOT),XDG_CACHE_HOME=str(G/'cache'),TMPDIR=str(G/'tmp'))
(G/'tmp').mkdir(exist_ok=True)
def check(s):
 R.clock(s); assert time.monotonic()<DEADLINE-1200, 'budget reserve reached'
def writer(status,records=None,packets=None):
 if status!='PASS': return {'status':status,'cells':[],'runs':[]}
 v=R.consumer(records,packets);v['status']='PASS' if v['runs'] else 'EMPTY';return v
def tracepair(p,i,j,inverse=False):
 _,left=R.machine(p['key'],p['pt'][i],inverse,True);_,right=R.machine(p['key'],p['pt'][j],inverse,True);out=[]
 for t,(a,b) in enumerate(zip(left,right)):
  inv=[0]*len(a['deck'])
  for s,v in enumerate(a['deck']):inv[v]=s
  rel=[inv[v] for v in b['deck']]; fixed=[s for s,v in enumerate(rel) if s==v]
  eq=a['output']==b['output']; pred=rel[b['effective']]==a['effective'];assert eq==pred
  state=all(a[k]==b[k] for k in ('deck','history','queue','last'))
  out.append({'tick':t,'left':a,'right':b,'relative':rel,'fixed':fixed,'source_equal':a['source']==b['source'],'raw_equal':a['raw']==b['raw'],'effective_equal':a['effective']==b['effective'],'deck_equal':a['deck']==b['deck'],'state_equal':state,'output_equal':eq,'predicate':pred})
 return out

def control():
 R.fixtures()
 # Rehearse the actual independent report consumer on the 832-carrier shape.
 fake=[]
 for z in range(832):
  bodies=[[v]*n for v,n in enumerate(R.LENS)];bodies[1][0]=0;bodies[1][1]=1
  bodies[1][2:]=[1]*(len(bodies[1])-2)
  if z==0:bodies[1][2:13]=[0]*11
  fake.append({'study':'fixture','id':'plant','trial':z,'language':'en','S':bodies})
 raw=R.collect(fake);d=G/'consumer_preflight';d.mkdir(exist_ok=True)
 (d/'raw').write_text(''.join(json.dumps(x)+'\n' for x in raw));(d/'inventory').write_text(json.dumps(fake))
 res=C.consume(d/'raw',d/'inventory',d/'positive.json');assert len(res['runs'])==1 and res['runs'][0]['start']==2 and res['runs'][0]['end']==12
 (d/'empty').write_text('');assert C.consume(d/'empty',d/'inventory',d/'empty.json')['status']=='EMPTY'
 assert C.consume(d/'missing',d/'inventory',d/'missing.json')['status']=='MISSING_INPUT'
 for status in ('DISCREPANCY','FAILED_CONTROL','BUDGET_STOP'):
  assert C.consume(d/'raw',d/'inventory',d/(status+'.json'),status)['status']==status
 for status in ('MISSING_INPUT','FAILED_CONTROL','DISCREPANCY','BUDGET_STOP'):
  assert writer(status)['status']==status
 assert writer('PASS',[],[])['status']=='EMPTY'
 # Small exact manually enumerated physical example: pull rotates a three-site deck.
 k={'deck':[0,1,2,3], 'read':[0,1], 'spare':3,'S':[1,2,3,0], 'actions':[[1,2,3,0],[1,2,3,0]], 'kind':'K0','d':0,'guard':True}
 o,t=R.machine(k,[0,1],capture=True);assert o==[0,2] and [x['effective'] for x in t]==[0,1]
 # Hand-enumerated legal five-card LF4 cases, all checked at tick 3.
 small={'deck':[0,1,2,3,4],'read':[0,1,2],'spare':4,'S':[0,1,2,3,4], 'actions':[[1,0,2,3,4],[0,2,1,3,4],[0,1,3,2,4]],'kind':'LF4','d':0,'guard':True}
 def tick(word):return R.machine(small,word,capture=True)[1][3]
 x=tick([0,0,0,0]);diffsite=tick([0,0,1,2]);same_deck=tick([0,1,1,0]);fixed=tick([0,1,2,0]);moved=tick([0,0,1,1])
 assert (x['effective'],diffsite['effective'],x['output'],diffsite['output'])==(0,2,1,1)
 assert x['deck']==same_deck['deck'] and x['history']!=same_deck['history']
 assert x['effective']==fixed['effective']==0 and x['deck']!=fixed['deck'] and x['output']==fixed['output']
 assert x['effective']==moved['effective']==0 and x['output']!=moved['output']
 # Equal deck but unequal history means full states differ; output equality can arise at unequal sites.
 L=[0,1,2,3]; B=[1,0,2,3]; inv=[0,1,2,3]; rel=[inv[v] for v in B]
 assert B[1]==L[0] and rel[1]==0 and 1!=0 and rel[2]==2 and rel[0]!=0
 assert L==L[:] and ([1]!=[0])
 # Execute faulty unshifted window and faulty cross-pair concatenation on literal witnesses.
 def wrong_window(a,b):
  d=next(i for i,(x,y) in enumerate(zip(a,b)) if x!=y)
  return [i for i in range(d,min(len(a),len(b),d+64)) if a[i]==b[i]]
 def wrong_join(bits):
  out=[];pos=0
  for value,g in itertools.groupby(itertools.chain.from_iterable(bits)):
   n=sum(1 for _ in g)
   if value:out.append(n)
   pos+=n
  return out
 a=[0]*80;b=[0,1]+[1]*63+[0]*15
 assert R.scan(a,b)[1]==[(65,65)] and wrong_window(a,b)==[]
 separate=[[True]*6,[True]*5]; assert wrong_join(separate)==[11] and max(map(len,separate))==6
 # Positive and empty invoke the real table writer.
 assert writer('PASS',[{'study':'toy','family':'toy','language':'en','pair':['E1','W1'],'length':11}], [{'study':'toy','id':'toy','language':'en'}])['status']=='PASS'
 packets=R.load()
 for study,blocks,fams in [('597',64,{'K0','LF4_TC6','QT_K0_2','QT_TC6_2','QT_TC6_3'}),('598',256,{'K0','LF4_TC6'})]:
  subset=[p for p in packets if p['study']==study];groups=collections.defaultdict(set)
  for p in subset:groups[p['trial']].add(p['id'])
  assert len(groups)==blocks and all(x==fams for x in groups.values())
  assert sum(p['language']=='en' for p in subset)==sum(p['language']=='fi' for p in subset)
 by={(p['study'],p['trial'],p['id']):p for p in packets}
 inst=by['598',598100202,'LF4_TC6']; qt=next(p for p in packets if p['study']=='597' and p['id']=='QT_TC6_2')
 faults={}
 for name,p in [('history',inst),('guard',inst),('immediate',qt)]:
  got=R.machine(p['key'],p['pt'][0])[0];bad=R.machine(p['key'],p['pt'][0],fault=name)[0]; diff=[i for i,(x,y) in enumerate(zip(got,bad)) if x!=y];assert diff;faults[name]={'first_tick':diff[0],'correct':got[diff[0]],'fault':bad[diff[0]],'differences':len(diff),'trial':p['trial']}
 T=tracepair(inst,6,8); invT=tracepair(inst,6,8,True);assert T==invT
 wrong=[]
 for t in T:
  a,b=t['left'],t['right'];inv=[0]*len(b['deck'])
  for ix,x in enumerate(b['deck']):inv[x]=ix
  rev=[inv[x] for x in a['deck']];bad=rev[b['effective']]==a['effective']
  if bad!=t['output_equal']:wrong.append(t['tick'])
 assert wrong;faults['reversed_composition']={'first_tick':wrong[0],'count':len(wrong)}
 R.save('CONTROLS.json',{'status':'PASS','prior_failure':'FAILED_CONTROLS.md','correction':'W1 run positions 2..12 initialized to zero; original fix only changed other roles','full_shape_scanners_and_consumer':'PASS, 832 packets, one planted interval','tiny_key':'outputs [0,2], sites [0,1]; five-card LF4 hand-enumerated witnesses in run657.py','relative_examples':{'different_sites_equal_outputs':[0,1],'fixed_site':2,'moved_site':0,'equal_deck_different_history':True},'faults':faults,'window_and_cross_pair':'PASS','writer_statuses':['EMPTY','PASS','DISCREPANCY','MISSING_INPUT','FAILED_CONTROL','BUDGET_STOP'],'physical_instrument':'598100202 direct/inverse all 113 ticks'})
 return packets

def block_trials(packets,study,n):
 out=[]
 for p in packets:
  if p['study']==study and p['trial'] not in out:out.append(p['trial'])
 return out[:n]
def regen(study,trials,tag,packets):
 d=G/tag/study;d.mkdir(parents=True,exist_ok=False)
 if study=='597':
  (d/'jobs.json').write_text(json.dumps({'trials':trials,'stage':'main'}));cmd=['node','--single-threaded','--v8-pool-size=1',str(ROOT/'results/qt_locked_cells_independent_replication_20261030/generate597.cjs'),str(d/'jobs.json'),str(d/'packets.jsonl')]
 else:
  jobs=json.loads((R.BASES['598']/'generated/main/jobs.json').read_text());(d/'jobs.json').write_text(json.dumps([x for x in jobs if x['trial'] in trials]));cmd=['node','--single-threaded','--v8-pool-size=1','-e','require(process.argv[1]).run(process.argv[2],process.argv[3],process.argv[4],false)',str(P/'worker582.cjs'),str(d/'jobs.json'),str(d/'packets.jsonl'),str(time.time()+max(1,DEADLINE-time.monotonic()-1200))]
 env=dict(ENV,EDIT_NAMESPACE='597000000' if study=='597' else '582000000')
 with (d/'log.txt').open('w') as log:subprocess.run(cmd,cwd=ROOT,env=env,stdout=log,stderr=log,check=True)
 originals={(p['id'],p['trial']):{k:v for k,v in p.items() if k!='study'} for p in packets if p['study']==study and p['trial'] in trials}
 got=[json.loads(x) for x in (d/'packets.jsonl').read_text().splitlines()];assert len(got)==len(originals)
 for p in got:assert p==originals[p['id'],p['trial']],(study,p['trial'],p['id'])
 return len(got)

def physical(packets):
 chars=0
 for p in packets:
  for pt,ct in zip(p['pt'],p['S']):
   direct,_=R.machine(p['key'],pt);inverse,_=R.machine(p['key'],pt,True)
   assert direct==ct and inverse==ct,(p['study'],p['trial'],p['id']);chars+=len(pt)
 return chars

def main():
 check('continuation_start');R.auth();check('authentication');packets=control();check('controls_passed')
 subset=[p for p in packets if p['trial'] in block_trials(packets,p['study'],4)];t=time.monotonic();records=R.collect(subset);n=physical(subset);rr=writer('PASS',records,subset)
 instrument=next(p for p in packets if p['study']=='598' and p['trial']==598100202 and p['id']=='LF4_TC6');assert tracepair(instrument,6,8)==tracepair(instrument,6,8,True)
 regen_counts={s:regen(s,block_trials(packets,s,4),'pilot',packets) for s in ('597','598')};dt=time.monotonic()-t
 forecast=2*(dt*832/28)+1200;remaining=DEADLINE-time.monotonic();pilot={'elapsed_seconds':dt,'carriers':len(subset),'physical_characters':n,'regeneration':regen_counts,'instrument_ticks':113,'double_forecast_seconds_with_reserve':forecast,'remaining_seconds':remaining,'feasible':forecast<=5400 and forecast<=remaining};R.save('PILOT.json',pilot);check('pilot');assert pilot['feasible'],pilot
 check('main_start');records=R.collect(packets); result=writer('PASS',records,packets);chars=physical(packets)
 with (G/'intervals.jsonl').open('w') as f:
  for r in records:f.write(json.dumps(r,sort_keys=True)+'\n')
 (G/'census.json').write_text(json.dumps(result,sort_keys=True)+'\n')
 # Reconstruct and persist full traces before looking at target coordinates.
 traced=[]
 by={(p['study'],p['trial'],p['id']):p for p in packets}
 for r in result['runs']:
  p=by[r['study'],r['trial'],r['family']];i,j=r['indices'];a=tracepair(p,i,j);b=tracepair(p,i,j,True);assert a==b
  name=f"trace_{r['study']}_{r['trial']}_{i}_{j}.json";(G/name).write_text(json.dumps(a,sort_keys=True)+'\n');traced.append({'run':r,'file':name,'ticks':len(a),'suffix_start':r['end']+1,'suffix_end':len(a)-1,'deck_equal_suffix':[x['tick'] for x in a[r['end']+1:] if x['deck_equal']],'state_equal_suffix':[x['tick'] for x in a[r['end']+1:] if x['state_equal']]})
 R.save('OBSERVED.json',{'runs':result['runs'],'carriers':len(packets),'pairs_compared':len(packets)*36,'intervals_all_lengths':len(records),'characters_each_route':chars,'traces':traced});check('main_complete')
 # Test exposed targets only after reconstruction.
 expected=[('597',597100003,['E1','W1'],24,28,38),('598',598100202,['E4','E5'],20,24,37)]
 observed=[(x['study'],x['trial'],x['pair'],x['fork'],x['start'],x['end']) for x in result['runs']]; assert observed==expected,(observed,expected)
 a=json.loads((G/traced[0]['file']).read_text());b=json.loads((G/traced[1]['file']).read_text())
 for x in b[24:38]:assert x['source_equal'] and x['raw_equal'] and not x['deck_equal'] and len(x['fixed'])==62 and not x['left']['selected_guard'] and not x['right']['selected_guard'] and x['left']['raw']==x['left']['effective'] and x['right']['raw']==x['right']['effective']
 for x in a[28:39]:assert len(x['fixed'])==64
 assert a[31]['left']['selected_guard'] and a[31]['right']['selected_guard'];assert a[39]['source_equal'] and a[39]['raw_equal'] and not a[39]['output_equal']
 check('target_claims_passed');replay={}
 for s in ('597','598'):
  trials=block_trials(packets,s,8);replay[s]={'trials':trials,'packets':regen(s,trials,'validation',packets)}
 # Explicitly regenerate witness blocks if absent.
 for s,t in [('597',597100003),('598',598100202)]:
  if t not in replay[s]['trials']:replay[s]['witness_extra_packets']=regen(s,[t],'witness',packets)
 # Consumer rebuild from retained raw records.
 raw=[json.loads(x) for x in (G/'intervals.jsonl').read_text().splitlines()];assert writer('PASS',raw,packets)==json.loads((G/'census.json').read_text())
 R.save('VALIDATION.json',{'status':'PASS','physical_direct_and_inverse_characters_each':chars,'pair_scanner_comparisons':len(packets)*36,'complete_trace_independent_route_equality':True,'claimed_predicates':'PASS','regeneration':replay,'consumer_canonical_rebuild':'PASS','limits':'shared source/key generators and public books; exposed selection; 597/598 provenance and historical control-order corrections remain'})
 R.save('CENSUS.json',result);R.save('VERDICT.json',{'verdict':'ANATOMY_REPLICATES','complete_intervals':True,'claimed_predicates':True});check('validation_complete')
if __name__=='__main__': main()
