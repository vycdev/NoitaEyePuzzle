from analysis710 import *
from second710 import verify
from slow710 import slow_detect,slow_floors,slow_lags

def fixture(case,arm='PAIR_CAGE',c=100,hi=None,n=512):
 out=[]
 for id in ('K0',arm,arm+'_NULL'):
  for i in range(n):
   corner=id==arm and i<c;high=corner and i>=(c//2 if hi is None else c-hi)
   R,J,M=(366,112,254) if high else (360,110,250)
   if case=='PARTIAL':high=False;R,J,M=360,110,250
   if case=='NONE':corner=False;high=False
   if case=='NULL_REACHES':corner=id==arm+'_NULL' and i<10;high=False
   S2=120 if case=='MAP_TRADEOFF' and not corner else 80
   out.append(dict(id=id,trial=i,language='en' if i%2==0 else 'fi',joint=corner,group_corner=corner,E=corner and high,R=R,J=J,M=M,S2=S2,occupancy_1_4=4/144,occupancy_5_8=11/144))
 return out

def controls():
 clock('stage3_before_controls');checkseal('STAGE2_FREEZE.json')
 node('controls710.cjs',G/'NATIVE_FIXTURES.json',timeout=600)
 native=load(G/'NATIVE_FIXTURES.json');chars=sum(verify(p) for p in native['fixtures']);assert chars==8216
 # Hand-derived aligned lag fixture: all36 pairs diverge at2 and agree at all64 later lags.
 Sx=[[t%83 for t in range(n)] for n in L]
 for i,s in enumerate(Sx):s[2]=20+i
 hit,opp=slow_lags(Sx);assert hit==opp==[36]*64
 lag=C.lag_count(Sx);assert lag['lag_counts']==hit and lag['S2']==1152 and lag['E8']==.25
 def wrong_lags(S):
  out=[0]*64
  for a,b in itertools.combinations(S,2):
   d=C.lcp(a,b)
   for k in range(64):out[k]+=a[d+k]==b[d+k]
  return out
 assert wrong_lags(Sx)!=hit
 # Hand graph:35 independent edges connect70 nodes, rank35.
 H=[dict(i=0,j=1,start=30,end=65,other_start=30,other_end=65,length=35)]
 g=graph(H);assert (g['R'],g['J'],g['M'])==(70,35,35);assert graph([])['R']==0
 def wrong_singletons(H):
  g=graph(H);return sum(int(k)*v for k,v in g['component_histogram'].items())
 assert wrong_singletons([])!=graph([])['R']
 def wrong_rank(H):return graph(H)['R']
 assert wrong_rank(H)!=g['M']
 # Separately enumerate the detector and every floor on a fixed synthetic fixture.
 save('detector_input.json',[Sx],G);r=subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(D/'detector661.cjs')],input=json.dumps([Sx]),capture_output=True,text=True,check=True,env=env())
 hh=json.loads(r.stdout)[0];assert hh==slow_detect(Sx);sf=slow_floors(Sx,hh);cf=C.structure_count(Sx,hh)
 for f in (*T.FLOORS,'triangle_failures'):assert sf[f]==cf[f],(f,sf[f],cf[f])
 def wrong_detector(S):return [h for h in slow_detect(S) if h['length']>=25] # silently raises24 minimum
 # Distinct literal fixture of length24 with3 repeats under a nonidentity substitution.
 A=[0,1,2,3,4,5,6]*3+[0,1,2];B=[(x+20)%83 for x in A]
 # Nine rows of length24, no openings between first2. Other rows shorter than24.
 demo=[A,B,*[[40+i] for i in range(7)]];dh=slow_detect(demo);assert any(h['length']==24 for h in dh) and wrong_detector(demo)!=dh
 def wrong_floor_hits(z):return all(z[f]>v for f,v in T.FLOORS.items())
 literal=dict(T.FLOORS);assert all(literal[f]>=v for f,v in T.FLOORS.items()) and not wrong_floor_hits(literal)
 cases=[]
 for arm in ARMS:
  for case in ('FAILED_CONTROL','NO_ELIGIBLE_ARM','KILLED','NULL_REACHES','UNPOWERED_COHORT','CANDIDATE','PARTIAL','MAP_TRADEOFF','NONE'):
   source=fixture(case,arm);serialized=json.dumps(source,sort_keys=True);rr=json.loads(serialized);status=case if case in ('FAILED_CONTROL','NO_ELIGIBLE_ARM','KILLED','UNPOWERED_COHORT') else None
   v=finalizer(rr,[arm],status,instrument=True);assert v['all']['verdict']==case,(case,v['all']['verdict'])
   md=markdown(v);assert md==markdown(finalizer(list(reversed(rr)),[arm],status,instrument=True));assert case in md
   cases.append(dict(arm=arm,case=case,expected=case,rendered=md))
 assert paired([False]*8,[False]*8)['p']==1 and paired([True]*6,[False]*6)['p']>.01 and paired([True]*7,[False]*7)['p']<.01
 # Exact endpoints through the REAL row finalizer; C40/high1 must fail upper band.
 boundaries=[]
 for c,hi,expectedBand,expectedV in [(40,1,False,'PARTIAL'),(40,2,True,'NONE'),(40,3,True,'CANDIDATE'),(100,2,False,'PARTIAL'),(100,3,True,'CANDIDATE')]:
  rr=fixture('CANDIDATE',c=c,hi=hi);z=finalizer(json.loads(json.dumps(rr)),[ARMS[0]])['all']['arms'][ARMS[0]]
  assert z['flags']['map_band']==expectedBand and z['verdict']==expectedV,(c,hi,z)
  boundaries.append(dict(corners=c,high=hi,map_band=expectedBand,verdict=expectedV))
 # Independent integer quantile endpoint audit, all C1..8192 with legalR=J+M values.
 counts=[]
 for c in range(1,8193):
  low_need=math.ceil(c*.025);high_need=c-math.ceil(c*.975)+1
  for low,high in [(max(0,low_need-1),c-max(0,low_need-1)),(low_need,c-low_need),(c-max(0,high_need-1),max(0,high_need-1)),(c-high_need,high_need)]:
   vals=[-1]*low+[1]*high
   # Compare nearest-rank result to direct integer order index, not a surrogate gate.
   assert quant(vals,.025)==vals[max(0,math.ceil(c/40)-1)]
   assert quant(vals,.975)==vals[max(0,math.ceil(39*c/40)-1)]
  counts.append((low_need,high_need))
 # MAP/BAND/FLOOR boundary consumers use real row-based pilot_kills.
 def killrows(loss=-10,s2=80,kj=100,aj=100):
  out=[]
  for id in ['K0',*ARMS]:
   for i in range(256):out.append(dict(id=id,trial=i,joint=i<(kj if id=='K0' else aj),J=100 if id=='K0' else 100+loss,S2=s2 if id!='K0' else 80,doubles=0))
  return out
 assert all(z['kill'] is None for z in pilot_kills(killrows()).values())
 assert all(z['kill']=='MAP_KILL' for z in pilot_kills(killrows(-11)).values())
 for s2 in (45,95):assert all('BAND_KILL' not in z['all_triggers'] for z in pilot_kills(killrows(s2=s2)).values())
 for s2 in (44,96):assert all('BAND_KILL' in z['all_triggers'] for z in pilot_kills(killrows(s2=s2)).values())
 assert all('FLOOR_KILL' not in z['all_triggers'] for z in pilot_kills(killrows(aj=50)).values())
 assert all('FLOOR_KILL' in z['all_triggers'] for z in pilot_kills(killrows(aj=49)).values())
 # Faulty consumers are actual wrong predicates, exercised on unchanged fixtures.
 def wrong_map(loss):return loss<=-10
 def wrong_band(s):return 45<s<95
 def wrong_floor(a,k,p):return 2*a<=k and p<.01
 assert wrong_map(-10) and not (-10< -10)
 assert not wrong_band(45) and 45<=45<=95
 assert wrong_floor(50,100,2**-50) and not(2*50<100 and 2**-50<.01)
 # Real renderer fixed row order must be stable under arbitrary stored row order.
 assert all(ORDER.index(a)<ORDER.index(a+'_NULL') for a in ARMS)
 save('FINALIZER_CONTROLS.json',dict(status='PASS',cases=cases,boundaries=boundaries,count_quantile_census=8192,zero_discordance_p=1,strict_p_boundary=[6,7],all_verdict_branches=True,serialized_before_consumption=True,row_order=ORDER))
 save('CONTROLS.json',dict(status='PASS',native_physical_characters=chars,native_fixtures=len(native['fixtures']),actual_native_mutants=native['mutants'],other_actual_mutants=['lag0offbyone','detector minimum25','singleton counting','rankRnotR-J','strict floor>','MAP<=-10','exclusiveS2band','FLOOR<=half'],hand_lag_counts=hit,hand_graph=g,detector_passages=len(hh),slow_floor_values=sf,logic_repairs_used=1,second_faults=0,source_groups_generated=0))
 save('ADAPTER_CLARIFICATION.json',dict(description='Pinned632 source/K0/null and661 detector/corner/E counters copied by pin. Python uses pinned548 score then exact599 six-to-five-floor reduction, own graph identical685/661 definition. Unused arbitrary output-class diagnostic omitted; no scored field changes.',floor_names=T.FLOORS,protocol_wording='The PROTOCOL phrase crossing_offsets>=13 means inherited extras>=13 (P/X floors); max_offsets is the removed sixth floor. This is a label clarification with identical code and values, before any natural group.'))
 seal('PRE_PILOT_SEAL.json');clock('stage3_checkpoint')
if __name__=='__main__':controls()
