from analysis739 import *
from second739 import verify
from slow739 import slow_detect,slow_floors,slow_lags
import copy

def primitive(case,arm='FRAME_SUM_c41',c=100,hi=None,n=512):
 out=[]
 for id in ('K0',arm,arm+'_NULL'):
  for i in range(n):
   yes=id==arm and i<c;high=yes and i>=(c//2 if hi is None else c-hi)
   if case=='NONE':yes=False
   if case=='NULL_REACHES':yes=id==arm+'_NULL' and i<10;high=False
   if case=='PARTIAL':high=False
   J,M=(112,254) if high else (110,250)
   s2=120 if case=='MAP_TRADEOFF' and not yes else 80
   lag=[0]*64
   for k in range(s2):lag[8+k%24]+=1
   lag[0]=4;lag[4]=11;lag[8]-=15
   # avoid negative cell by explicit counts across 1..32
   lag=[0]*64;lag[0]=4;lag[4]=11
   for k in range(s2-15):lag[8+k%24]+=1
   floors={k:v for k,v in T.FLOORS.items()};floors['passages']-=int(not yes)
   components=[2]*(J-1)+[J+M-2*(J-1)]
   out.append(dict(id=id,trial=739060000+i,language='en' if i%2==0 else 'fi',primitive_floors=floors,primitive_components=components,lag_counts=lag,opportunities=[36]*64,closure_status='AT_LEAST',triangle_failures=0,doubles=0,gap_counts=[20]*11,book={'id':0},stage='fixture',control=id.endswith('_NULL')))
 return [adapt(p) for p in out]

def adapt(p):
 r=copy.deepcopy(p);r.update(r['primitive_floors']);r['closure_status']='UNKNOWN' if r['closure_status']=='UNKNOWN' else 'AT_LEAST' if r['closures']>=69 else 'EXACT';sizes=r['primitive_components'];r.update(R=sum(sizes),J=len(sizes),M=sum(sizes)-len(sizes));r['hits']={k:r[k]>=v and not(k=='closures' and r['closure_status']=='UNKNOWN') and not(k=='triangle_agreements' and r['triangle_failures']) for k,v in T.FLOORS.items()};r['joint']=joint_reduce(r);r['S2']=sum(r['lag_counts'][:32]);r['E8']=sum(r['lag_counts'][:8])/r['S2'] if r['S2'] else None
 for b,(lo,hi) in zip(T.BINS,((0,4),(4,8),(8,16),(16,32),(32,64))):r['occupancy_'+b]=sum(r['lag_counts'][lo:hi])/sum(r['opportunities'][lo:hi])
 r['group_corner']=corner_reduce(r);r['point']=all(r[k]>=v for k,v in TARGET.items());r['E']=E_reduce(r);r['O']=sum(r['gap_counts'][1::2]);r['V']=sum(r['gap_counts'][::2]);r['Omega']=r['O']/(r['O']+r['V']);return r

def coherent(r):
 z=adapt(r)
 for k in ('R','J','M','hits','joint','S2','E8','group_corner','point','E','Omega','O','V',*[f'occupancy_{b}' for b in T.BINS]):assert r[k]==z[k],k
 if 'gap_total' in r:assert r['gap_total']==r['O']+r['V']
 if 'return_run_histogram' in r:assert r['run13']==any(int(k)>=13 and v for k,v in r['return_run_histogram'].items()) and r['run13_count']==sum(v for k,v in r['return_run_histogram'].items() if int(k)>=13)
 assert r['R']==r['J']+r['M'] and all(0<=h<=o for h,o in zip(r['lag_counts'],r['opportunities']))

def run():
 clock('stage2_controls_before');mass=load(D/'MASS_CONTROLS.json');assert mass[0]['id']=='K0' and not mass[0]['MASS_GAP_KILL'] and mass[1]['id']=='R_6_3' and mass[1]['MASS_GAP_KILL']
 node('native739.cjs',G/'NATIVE.json');native=load(G/'NATIVE.json');chars=sum(verify(p) for p in native['fixtures'])
 mutants=[]
 def reject(name,wrong,right,fixtures):
  assert any(wrong(x)!=right(x) for x in fixtures),name;mutants.append(name)
 base=primitive('CANDIDATE',ARMS[0]);good=next(r for r in base if r['E']);bad=base[0]
 # Coherent fixtures computed from primitive counts, never hand-set predicate flags.
 fs=[]
 for field in T.FLOORS:
  p=copy.deepcopy(good);p['primitive_floors'][field]-=1;fs.append(adapt(p))
 reject('joint_any_instead_of_all',lambda r:any(r['hits'].values()),joint_reduce,fs)
 reject('corner_OR_instead_of_AND',lambda r:r['joint'] or 45<=r['S2']<=95 or r['occupancy_1_4']<=6/144 or r['occupancy_5_8']>=8/144,corner_reduce,fs)
 reject('E_OR_point_instead_of_conjunction',lambda r:corner_reduce(r) or all(r[k]>=v for k,v in TARGET.items()),E_reduce,[bad,good,*base])
 for field in T.FLOORS:reject('floor_strict_'+field,lambda r,f=field:r[f]>T.FLOORS[f],lambda r,f=field:r['hits'][f],[good])
 # Boundary fixtures preserve the R=J+M identity and derive flags again.
 for J,M in [(110,253),(112,251),(111,252)]:
  p=copy.deepcopy(good);p['primitive_components']=[2]*(J-1)+[J+M-2*(J-1)];fs.append(adapt(p))
 reject('E_any_coordinate',lambda r:corner_reduce(r) and any(r[k]>=v for k,v in TARGET.items()),E_reduce,fs)
 reject('S2_64lag_instead_of32',lambda r:sum(r['lag_counts']),lambda r:r['S2'],[adapt({**good,'lag_counts':good['lag_counts'][:32]+[1]*32})])
 reject('E8_wrong_denominator',lambda r:sum(r['lag_counts'][:8])/sum(r['opportunities'][:32]),lambda r:r['E8'],[good])
 reject('occupancy_wrong_opportunities',lambda r:sum(r['lag_counts'][4:8])/sum(r['opportunities'][:8]),lambda r:r['occupancy_5_8'],[good])
 def gap_wrong(b,kind):
  if kind=='cross':b=[sum(b,[])]
  gs=range(1,12) if kind=='offbyone' else range(2,13);cnt=[sum(s[t]==s[t+g] for s in b for t in range(max(0,len(s)-g))) for g in gs];O=sum(cnt[1::2]);V=sum(cnt[::2]);return (V,O) if kind=='swap' else (O,V)
 gapfixtures=[[[0,1,0,2,0]],[[0,1],[0,1]],[[1,2,3,1,2,4,1]]]
 for kind in ('offbyone','swap','cross'):reject('Omega_'+kind,lambda b,k=kind:gap_wrong(b,k),lambda b:(gaps(b)['O'],gaps(b)['V']),gapfixtures)
 reject('mass_strict_majority',lambda n:n>32,lambda n:n>=32,[31,32,33]);reject('mass_Omega_inclusive',lambda q:q<=.2,lambda q:q<.2,[.19,.2,.21])
 reject('NO_DOUBLE_all_blocks',lambda z:all(z),lambda z:any(z),[[0,1],[0,0]])
 reject('MAP_inclusive_minus10',lambda z:z<=-10,lambda z:z<-10,[-11,-10,-9]);reject('BAND_exclusive',lambda z:45<z<95,lambda z:45<=z<=95,[44,45,95,96])
 reject('FLOOR_inclusive_half',lambda q:2*q[0]<=q[1] and q[2]<.01,lambda q:2*q[0]<q[1] and q[2]<.01,[(50,100,.001),(49,100,.001)])
 reject('paired_p_inclusive',lambda p:p<=.01,lambda p:p<.01,[.01,.009])
 reject('GAP_undoubled',lambda p:p<=.02,lambda p:2*p<=.02,[.015,.01])
 reject('graph_counts_singletons',lambda H:sum(int(k)*v for k,v in graph(H)['component_histogram'].items()),lambda H:graph(H)['R'],[[]])
 reject('graph_M_is_R',lambda H:graph(H)['R'],lambda H:graph(H)['M'],[[dict(i=0,j=1,start=30,other_start=30,length=35)]])
 # Independent native detector and primitive floors on a designed length24 passage.
 demo=[[0,1,2,3,4,5,6]*3+[0,1,2],[(x+20)%83 for x in [0,1,2,3,4,5,6]*3+[0,1,2]],*[[40+i] for i in range(7)]]
 hh=slow_detect(demo);assert any(h['length']==24 for h in hh)
 reject('detector_minimum25',lambda S:[h for h in slow_detect(S) if h['length']>=25],slow_detect,[demo])
 # Actual detector adapter via owned copied661; source not loaded.
 z=subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(D/'detector661.cjs')],input=json.dumps([demo]),text=True,capture_output=True,check=True,env=env());assert json.loads(z.stdout)[0]==hh
 Sx=[[t%83 for t in range(n)] for n in L]
 for i,s in enumerate(Sx):s[2]=20+i
 hit,opp=slow_lags(Sx);assert hit==opp==[36]*64;assert C.lag_count(Sx)['S2']==1152
 reject('lag0_included',lambda S:[sum(a[C.lcp(a,b)+k]==b[C.lcp(a,b)+k] for a,b in itertools.combinations(S,2)) for k in range(64)],lambda S:slow_lags(S)[0],[Sx])
 # All verdict paths use actual serialized finalizer/Markdown in the fixed arm order.
 cases=[];total=0
 for arm in ARMS:
  for case in ('FAILED_CONTROL','NO_ELIGIBLE_ARM','KILLED','NULL_REACHES','UNPOWERED_COHORT','CANDIDATE','PARTIAL','MAP_TRADEOFF','NONE'):
   rr=json.loads(json.dumps(primitive(case,arm),sort_keys=True));[coherent(r) for r in rr];total+=len(rr)
   status=case if case in ('FAILED_CONTROL','NO_ELIGIBLE_ARM','KILLED','UNPOWERED_COHORT') else None
   v=finalizer(rr,[arm],status,instrument=True);assert v['all']['verdict']==case,(case,v['all']['verdict']);md=markdown(v);assert case in md and md==markdown(finalizer(list(reversed(rr)),[arm],status,instrument=True));cases.append(dict(arm=arm,case=case,rendered=md))
 for r in fs:coherent(r)
 assert paired([True]*6,[False]*6)['p']>.01 and paired([True]*7,[False]*7)['p']<.01
 bounds=[]
 for c,hi,band,vv in [(40,1,False,'PARTIAL'),(40,2,True,'NONE'),(40,3,True,'CANDIDATE'),(100,2,False,'PARTIAL'),(100,3,True,'CANDIDATE')]:
  rr=primitive('CANDIDATE',ARMS[0],c,hi);v=finalizer(rr,[ARMS[0]])['all']['arms'][ARMS[0]];assert v['flags']['map_band']==band and v['verdict']==vv,(c,hi,v);bounds.append([c,hi,band,vv])
 for c in range(1,2049):
  for p in (.025,.975):
   at=math.ceil(c*p)
   for lo in (max(0,at-1),at,min(c,at+1)):
    a=[0]*lo+[1]*(c-lo);assert quant(a,p)==a[at-1]
 save('FINALIZER_CONTROLS.json',dict(status='PASS',cases=cases,coherent_serialized_rows=total,row_order=ORDER,quantile_count_census=2048,boundaries=bounds))
 save('CONTROLS.json',dict(status='PASS',constructor_attempts=native['attempts'],constructor_accepted=native['accepted'],native_physical_fixtures=len(native['fixtures']),native_physical_characters=chars,actual_faulty_consumers=mutants,generic_coherence_audit='PASS every finalizer fixture and boundary fixture derived from primitive floors, lag counts, graph component sizes and gap counts',no_natural_blocks_yet=True,reference_mass_control=True))
 names=['constructor','physical_codec','detector661','R_J_M','five_floor_joint','combined_corner','E_conjunction','S2','E8','five_occupancies','raw_gap_counts','Omega','mass_kill','NO_DOUBLE_KILL','GAP_KILL','MAP_KILL','BAND_KILL','FLOOR_KILL','paired_exact_p','all_verdict_branches','Markdown_renderer','native_validation_adapter','fixture_coherence','quantile_boundaries','report_consumer']
 save('CONTROL_CHECKLIST.json',dict(status='DONE_BEFORE_FIRST_NATURAL_BLOCK',items=[dict(name=n,status='DONE',receipt='CONTROLS.json' if n not in ('all_verdict_branches','Markdown_renderer','quantile_boundaries','report_consumer') else 'FINALIZER_CONTROLS.json') for n in names],deferred_statistical_instrument='Fresh natural R63 MAP and independentK0 control run after complete consumer controls, before arm screen; not a missing adapter.',counter_names=list(T.FLOORS)+['triangle_failures','R','J','M','S2','E8','occupancy1_4','occupancy5_8','occupancy9_16','occupancy17_32','occupancy33_64','O','V','Omega','first_counts','risk_counts','run13','exact_mask']))
 seal('PRE_BLOCK_SEAL.json');clock('stage2_checkpoint')
if __name__=='__main__':run()
