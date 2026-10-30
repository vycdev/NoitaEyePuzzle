from common704 import *
from counters704 import *
from independent704 import independent_returns,independent_graph,independent_flats,independent_structure
import summary704 as C
from audit_summary704 import rebuild,equal
import copy

def allocation(packets,jobs):
 expected=[(q['trial'],role) for q in jobs for a in ARMS for role in ([a,a+'_NULL'] if q['null'] else [a])]
 assert [(q['trial'],q['id']) for q in packets]==expected,'role/order allocation'
 for p in packets:
  if not p['control']:assert p['key']['id']==p['id'] and p['key']['trial']==p['trial'],'key law role binding'

def planted_return_vectors(signal):
 # A coherent36-pair binary event table. first/risk are derived, never independently edited.
 v=[[False]*64 for _ in range(36)]
 if signal:
  for i in range(4):v[i][i]=True
  for i in range(4,12):v[i][4:8]=[True]*4
  v[12][8:21]=[True]*13
 else:
  for i in range(12):v[i][0]=True
 lc=[sum(x[k] for x in v) for k in range(64)];fc=[0]*64;risk=[0]*64;runs=[]
 for x in v:
  first=next((k for k,b in enumerate(x) if b),None)
  if first is not None:fc[first]+=1
  for k in range(64):risk[k]+=first is None or first>=k
  runs.extend(len(list(g)) for b,g in itertools.groupby(x) if b)
 early=sum(fc[:4])/sum(risk[:4]);late=sum(fc[4:8])/sum(risk[4:8])
 return dict(lag_counts=lc,opportunities=[36]*64,first_counts=fc,risk_counts=risk,S2=sum(lc[:32]),E8=sum(lc[:8])/sum(lc[:32]),occupancy=[sum(lc[a:b])/(36*(b-a)) for a,b in BINS],H=fraction_ratio(late,early),Lmax=max(runs),run13=max(runs)>=13,run_lengths=runs)

def plant_row(t,role,signal):
 R,J,M=(365,112,253) if signal else (361,110,251)
 r=dict(trial=t,id=role,stage='counter_sensitivity',language='en' if t%9<3 else 'fi',book={'book':t%9,'language':'en' if t%9<3 else 'fi'},status='SUCCESS',control=role.endswith('_NULL'),R=R,J=J,M=M,component_histogram={'1':1027-R,'3':100,'5':11,'10':1} if signal else {'1':1027-R,'3':100,'6':9,'7':1},passages=18 if signal else 17,extras=13 if signal else 12,closures=69 if signal else 68,closure_status='AT_LEAST' if signal else 'EXACT',noncommuting=119 if signal else 118,triangle_agreements=25 if signal else 24,triangle_conflicts=0,doubles=0,passage_histogram={'25':18 if signal else 17},flatness=100 if signal else 90,b=110 if signal else 90,bc=90 if signal else 80)
 r.update(planted_return_vectors(signal));r.update(events(r));assert r['M']==r['R']-r['J'];assert r['E']==(r['Q'] and r['corner']);return r

def fixtures():
 receipts=[]
 # Exhaustive tiny graph edge subsets: four bipartite sites /4 possible edges.
 S=[[0,1],[2,3]]
 for mask in range(16):
  H=[]
  for a,b in itertools.product(range(2),repeat=2):
   if mask>>(2*a+b)&1:H.append(dict(i=0,j=1,start=a,end=a+1,other_start=b,other_end=b+1,length=1))
  equal(graph(S,H),independent_graph(S,H));receipts.append({'graph_mask':mask})
 # Exhaust every binary sequence pair length0..5; exact tiny lag and risk arrays.
 seq=[list(w) for n in range(6) for w in itertools.product(range(2),repeat=n)]
 for a in seq:
  for b in seq:
   z=returns([a,b]);oracle=independent_returns([a,b])
   for k,v in oracle.items():assert z[k]==v,(a,b,k)
 # Exact rational flatness, empty b/bc, no-return missing and infinity hazards.
 for S in ([[0,1,0,1]],[[0]*30,[1]*30],[[],[]]):equal(flatness(S,[]),dict(**{k:v for k,v in flatness(S,[]).items()}))
 from fractions import Fraction
 assert flatness([[0,1,0,1]],[])['flatness']==162
 assert flatness([[],[]],[])['flatness'] is None
 assert fraction_ratio(0,0) is None and fraction_ratio(1,0)=='INF'
 assert C.nq([0]*39+[1],.975)==0 and C.nq([0]*38+[1]*2,.975)==1
 for n in range(1,101):
  for k in range(n+1):
   vals=[0]*(n-k)+[1]*k;assert C.nq(vals,.975)==int(k>n-math.ceil(.975*n))
 # Threshold ties, UNKNOWN and conflict handling.
 r=plant_row(704000001,'EDGE_SUM',True);assert all(r['hits'].values()) and r['E']
 for f in FLOORS:
  x=copy.deepcopy(r);x[f]-=1;assert not events(x)['hits'][f]
 x=dict(r,closure_status='UNKNOWN');assert not events(x)['joint'];x=dict(r,triangle_conflicts=1);assert not events(x)['joint']
 for S2 in (45,95):assert events(dict(r,S2=S2))['corner']
 for S2 in (44,96):assert not events(dict(r,S2=S2))['corner']
 # Genuine wrong implementations: functions execute on unchanged separate oracles.
 faults=[];tiny=[[0,1,2,3,4,5,6],[0,1,4,3,7],[0,1,5,8,4,5]];expected=independent_returns(tiny)
 for name in ('wrong_pair','lag_order','denominator'):
  actual=returns(tiny,name);assert any(actual[k]!=expected[k] for k in ('lag_counts','opportunities','first_counts','risk_counts')),name;faults.append(name)
 assert events(dict(r,corner=False,S2=44),'Q_for_E')['E']!=events(dict(r,S2=44))['E'];faults.append('Q_for_E')
 def faulty_endpoint(xs,p):return sorted(xs)[min(len(xs)-1,math.ceil(p*len(xs)))]
 assert faulty_endpoint([0]*39+[1],.975)==1!=C.nq([0]*39+[1],.975);faults.append('quantile_endpoint_C40_E1')
 # Measured raw-return effect: true counters feed256 allocated row records.
 low=[[0,1,2]+list(range(3,70)),[0,1,4]+[(x+10)%83 for x in range(3,70)]]
 high=[low[0],low[1][:3]+low[0][3:16]+low[1][16:]]
 for s in (low,high):
  a=returns(s);b=independent_returns(s)
  for k,v in b.items():assert a[k]==v
 assert returns(high)['Lmax']>=13 and returns(high)['S2']>returns(low)['S2']
 save('COUNTER_FIXTURES.json',dict(status='PASS',graph_subsets=16,sequence_pairs=len(seq)**2,nearest_rank_boundaries=sum(n+1 for n in range(1,101)),faults_detected=faults,measured_raw_return_effect=dict(low_S2=returns(low)['S2'],high_S2=returns(high)['S2'],low_run13=returns(low)['run13'],high_run13=returns(high)['run13']),scope='Tiny exact graph/lag/risk fixtures, rational flatness, empty masks, threshold ties, empty corners, missing and infinite ratios; full allocation coherent compact-row structural/map/return injection below.'))
 return r

def run():
 clock('controls_before');fixtures();node('lock_controls704.cjs',timeout=120)
 # Run wrong physical implementations in JS against a separate Python moving chart oracle.
 specs=[]
 for arm in ARMS[:2]:
  k=dict(id=arm,n=83,A=27,deck=list(range(83)));w=[1,24,26,0,25,1,2];specs.append(dict(key=k,w=w,expected=physical(k,w)))
 save('physical_oracles.json',specs,G)
 script="const fs=require('fs'),P=require('./physical704.cjs'),z=JSON.parse(fs.readFileSync(process.argv[1]));let out=[];for(const x of z){if(!P.same(P.codec(x.key,x.w).out,x.expected))throw Error('physical oracle');for(const fault of ['update_timing',...(x.key.id==='EDGE_FOLD'?['fold_modulus']:[])]){if(P.same(P.codec(x.key,x.w,false,fault).out,x.expected))throw Error('undetected '+fault);out.push({arm:x.key.id,fault});}}fs.writeFileSync(process.argv[2],JSON.stringify(out));"
 subprocess.run(['node','--single-threaded','--v8-pool-size=1','-e',script,str(G/'physical_oracles.json'),str(D/'PHYSICAL_FAULTS.json')],cwd=D,check=True,env=env())
 # Wrong role router on a fixed legal paired trial, validated by production allocation consumer.
 trial=704000010;jobs=[dict(trial=trial,null=False)];packets=[dict(trial=trial,id=a,control=False,key=dict(id=a,trial=trial)) for a in ARMS]
 allocation(packets,jobs)
 def wrong_router(packets):return [packets[1],packets[0],packets[2]]
 try:allocation(wrong_router(packets),jobs)
 except AssertionError:pass
 else:raise AssertionError('undetected same-trial role swap')
 save('ROLE_FAULT.json',dict(status='DETECTED',fault='same-trial legal role router swaps SUM/FOLD',oracle='preallocated role order and key law/seed binding, unchanged legal packet fixtures'))
 # Full fixed allocation n256, all three originals and64-block own nulls.
 path=G/'sensitivity';path.mkdir(exist_ok=False);trials=balanced(704010000,256);rs=[]
 for index,t in enumerate(trials):
  for a in ARMS:
   rs.append(plant_row(t,a,a=='EDGE_SUM'))
   if index<64:rs.append(plant_row(t,a+'_NULL',False))
 jsonlines(path/'rows.jsonl',rs);tick=time.monotonic();z=C.run(rs,path,True);production=time.monotonic()-tick;tick=time.monotonic();rebuild(rows(path/'rows.jsonl'),path,True);independent=time.monotonic()-tick
 assert z['all']['EDGE_SUM']['events']['joint']['count']==256 and z['all']['EDGE_SUM']['events']['E']['count']==256
 assert z['all']['EDGE_FOLD']['events']['E']['count']==z['all']['K0']['events']['E']['count']==0
 metrics=load(path/'POINT_METRICS.json');assert metrics['all/EDGE_SUM-minus-K0/E']==1 and metrics['all/EDGE_FOLD-minus-K0/E']==0
 assert metrics['all/EDGE_SUM-minus-EDGE_SUM_NULL/E']==1
 # All-capped arm: sharp completion bounds and no success-only denominator.
 caps=[dict(r,status='CAP') if r['id']=='K0_NULL' else r for r in rs];cz=C.summarize(caps)['all']['K0_NULL'];assert cz['events']['E']['completion_rate_bounds']==[0,1] and cz['allocated']==64 and cz['features']['J']['overall']==[None]*3
 save('SENSITIVITY.json',dict(status='PASS',n=256,original_rows=768,null_rows=192,production_seconds=production,independent_seconds=independent,draws=2000,structural_effect_joint=[256,0],map_effect_Q=[256,0],combined_E=[256,0],run13_effect=[256,0],zero_effect='EDGE_FOLD identical to K0, paired every metric zero where defined',own_null_subset=64,cap_bounds=[0,1],path='generated/sensitivity/',scope='Known coherent structural/map coordinates and36-pair return-vector compact rows, through actual JSON/Markdown/paired/bootstrap/rebuild path; measured raw carrier return effect separately. Descriptive count/bound sensitivity, not a study power estimate.'))
 clock('controls_checkpoint')
if __name__=='__main__':run()
