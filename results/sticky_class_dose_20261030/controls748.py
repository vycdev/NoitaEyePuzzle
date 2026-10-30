from common748 import *
from final748 import *
def fixture(trial,arm,c5=True,J=70,omega_out=False):
 sizes=[3]*J;hist={'1':1027-3*J,'3':J};lag=[1]*4+[3]*4+[2]*8+[2]*16+[0]*32
 if not c5:lag=[0]*64
 z=dict(trial=trial,id=arm,control=arm.endswith('_NULL'),book={'id':1400},language='en' if trial%2==0 else 'fi',source_hash=str(trial),key_hash=arm+str(trial),component_histogram=hist,R=3*J,J=J,M=2*J,S2=sum(lag[:32]),E8=sum(lag[:8])/sum(lag[:32]) if sum(lag) else None,lag_counts=lag,opportunities=[36]*64,occupancy_1_4=sum(lag[:4])/144,occupancy_5_8=sum(lag[4:8])/144,b=100.,doubles=0,passages=18,extras=13,closures=69,closure_status='AT_LEAST',noncommuting=119,triangle_agreements=25,triangle_failures=0,sizes=sizes,raw=[12]*11+[0]*52,removed=[12]*11+[0]*52,runs13=0,Lmax=1,dose=dict(shape=None,sigma=0,realized=0,measured=0,numerator=0,denominator=1))
 if omega_out:z['raw']=[24 if g%2==0 else 0 for g in range(2,13)]+[0]*52;z['removed']=z['raw'][:]
 z.update(I.joined(z));z['C5']=z['group_corner'];z['C5_b']=False;z['total']=sum(z['raw'][:11]);z['total64']=sum(z['raw']);z['removed_total']=sum(z['removed'][:11]);z['removed_total64']=sum(z['removed']);z['O']=sum(x for g,x in zip(range(2,13),z['raw']) if g%2);z['V']=z['total']-z['O'];z['Omega']=z['O']/z['total'];z['occupancy']=[sum(lag[a:b])/sum(z['opportunities'][a:b]) for a,b in [(0,4),(4,8),(8,16),(16,32),(32,64)]];z['role_digest']=I.role_digest(z);return z
def fixture_state():return dict(items=[dict(name='fixture',**{'class':'VERDICT'},status='DONE',receipt='serialized fixture')],repairs=load(P/'REPAIRS.json'),validation_mismatches=0,complete=True,selected=['SHUFFLE_LEAK_010'],instrument_pass=True,reachable=True)
def fixtures():
 clock('finalizer_controls_before');d=G/'fixtures';d.mkdir(exist_ok=True);a='SHUFFLE_LEAK_010';receipts=[]
 for target in ('FAILED_CONTROL','INCOMPLETE','NO_FLAT_DOSE','INSTRUMENT_WEAK','UNPOWERED','FLAT_GAINS','FLAT_HOLDS','LEVEL_COSTS_MAP','LEVEL_COSTS_CORNER','MIXED'):
  n=1024 if target=='MIXED' else 256;st=fixture_state();rows=[]
  for i in range(n):
   t=748003000+i;kc=target=='LEVEL_COSTS_CORNER' or target=='FLAT_HOLDS' and i<8;ac=target=='FLAT_GAINS' or target=='FLAT_HOLDS' and i<8;j=64 if target=='LEVEL_COSTS_MAP' else 70
   rows.extend([fixture(t,'K0',kc),fixture(t,'R_6_3',False),fixture(t,a,ac,j,target=='MIXED'),fixture(t,a+'_NULL',False,j)])
  if target=='FAILED_CONTROL':st['items'][0]['status']='MISSING'
  if target=='INCOMPLETE':st['complete']=False
  if target=='NO_FLAT_DOSE':st['selected']=[]
  if target=='INSTRUMENT_WEAK':st['instrument_pass']=False
  if target=='UNPOWERED':st['reachable']=False
  path=d/(target+'_LEDGER.json');write_ledger(st,path);save(target+'_rows.json',rows,d)
  z=report(load(d/(target+'_rows.json')),[a],d,target,path);assert z['label']==target,(target,z['label']);assert render(json.loads(canonical(z)))==(d/(target+'.md')).read_text();validate(load(d/(target+'_rows.json')))
  receipts.append(dict(expected=target,actual=z['label'],rows=len(rows),rows_hash=sha(d/(target+'_rows.json')),table_hash=sha(d/(target+'.json')),renderer_hash=sha(d/(target+'.md'))))
 save('FINALIZER_CONTROLS.json',dict(status='PASS',frozen_row_order=['K0','R_6_3',a,a+'_NULL'],serialized_reachable_labels=receipts,real_finalizer_renderer_validator=True,production_state_never_defaults=True))
 clock('finalizer_controls_checkpoint')
def mutants():
 clock('mutation_controls_before');checks=[]
 def reject(name,call):
  try:call()
  except (AssertionError,ValueError,KeyError):checks.append(dict(name=name,rejected=True));return
  raise AssertionError('surviving wrong-code consumer '+name)
 S=[[0,1,0,2,0],[0,3,0,4]];good=gaps(S)
 def wrong_cross():assert gaps([sum(S,[])])==good
 def wrong_gap():assert [sum(s[i]==s[i+g-1] for s in S for i in range(max(0,len(s)-g+1))) for g in range(2,65)]==good
 reject('totals counted across bodies',wrong_cross);reject('gap off by one',wrong_gap)
 X=[[0,1,0,1,4],[0,1,0,1,5]];raw=gaps(X);rem=removed(X)
 def wrong_opening():assert [2*b-a for a,b in zip(raw,rem)]==rem
 reject('openings removed twice',wrong_opening)
 row=fixture(748004000,'K0',True)
 def exclusive():
  r=copy.deepcopy(row);r['lag_counts']=[1]*4+[2]*4+[1]*8+[1]*15+[10]+[0]*32;r['S2']=45;r['E8']=12/45;r['occupancy_1_4']=4/144;r['occupancy_5_8']=8/144;r.update(I.joined(r));r['group_corner']=I.joined(r,'band')['group_corner'];I.adapter([r])
 reject('S2 band exclusive at45',exclusive)
 def bgate():r=copy.deepcopy(row);r['group_corner']=r['group_corner'] and r['b']>=110.904;I.adapter([r])
 reject('b gate added to C5',bgate)
 def swap():r=copy.deepcopy(row);r['trial']+=1;I.adapter([r])
 reject('arm swapped within a block',swap)
 def singletons():r=copy.deepcopy(row);r['J']+=r['component_histogram']['1'];I.adapter([r])
 reject('J counting singletons',singletons)
 def nominal():r=copy.deepcopy(row);r['dose']=dict(shape='SHUFFLE_LEAK',sigma=.1,realized=.1,measured=5/41,numerator=5,denominator=41);validate([r])
 reject('nominal rather than realized dose',nominal)
 # Same real byte-hash identity consumer used by the mechanical certificate.
 js="const M=require('./results/sticky_class_dose_20261030/machine748.cjs');let c=M.core(27,748004001),b=M.W.key('K0',c,27,748004001);for(let s of ['SHUFFLE_LEAK','READER_SPREAD','SWAP_CROSS']){if(M.hash(M.key(s,c,27,748004001,0))!==M.hash(b))throw Error('actual zero mismatch');let wrong={...b,id:s};if(M.hash(wrong)===M.hash(b))throw Error('fault survived');}"
 import subprocess;subprocess.run(['node','--single-threaded','--v8-pool-size=1','-e',js],cwd=ROOT,env=env(),check=True);checks.append(dict(name='sigma0 not byte-identical to K0',rejected=True))
 # Nontrivial graph fixture, separate detector/floor/gap/BFS counters.
 import random
 rng=random.Random(748004100);s=[[rng.randrange(83) for _ in range(n)] for n in L]
 for i in range(3):s[i][:24]=[(j%12+20*i)%83 for j in range(24)]
 H=[]
 for i,j in itertools.combinations(range(3),2):
  f=sorted(set(zip(s[i][:24],s[j][:24])));H.append(dict(i=i,j=j,start=0,end=24,other_start=0,other_end=24,offset=0,length=24,distinct=12,strength=12,literal_equalities=0,arrows=[list(x) for x in f]))
 floors=I.floors(s,H);assert [floors[k] for k in (*FLOORS,'triangle_failures','closure_status')]==[3,3,1,0,12,0,'EXACT'];assert I.bfs(I.passages(s,H))==I.union(I.passages(s,H));assert I.union(I.passages(s,H))['M']==48
 save('MUTATION_CONTROLS.json',dict(status='PASS',actual_faulty_consumers=checks,triangle_floor_fixture=floors,graph_rank=48,slow_and_fast_literal_gap_agree=literal(S)==gaps(S)))
 clock('mutation_controls_checkpoint')
def selector_and_resample_controls():
 clock('selector_resample_controls_before');assert dist([0,1])['median']==.5 and dist([-6,-4])['median']==-5 and dist([None,0,2])['median']==1
 assert I.dist([0,1])['median']!=.5 # real old faulty lower-middle consumer
 prototype=dict(total={'mean':150},placements={'total':{'lower':.10}},Omega={'median':.30})
 assert flat(prototype);prototype['Omega']['median']=.60;assert flat(prototype)
 for path,value in [('total',150.00001),('rank',.099999),('omega',.600001),('omega',.299999)]:
  p=copy.deepcopy(prototype)
  if path=='total':p['total']['mean']=value
  elif path=='rank':p['placements']['total']['lower']=value
  else:p['Omega']['median']=value
  assert not flat(p)
 rows=[]
 for i in range(64):
  t=748006000+i
  for a in ORDER:
   ok=(a.startswith('SHUFFLE_LEAK') and int(a.rsplit('_',1)[1])>=20) or (a.startswith('READER_SPREAD') and int(a.rsplit('_',1)[1])>=25) or a.startswith('SWAP_CROSS')
   j=69 if a.startswith('SHUFFLE_LEAK') else 50 if a=='R_6_3' else 70
   if a=='READER_SPREAD_050':j=90 # better later-dose J must not displace minimum flat dose
   r=fixture(t,a,i<2,j);r['raw']=[72,60]+[0]*61 if ok else [144,80]+[0]*61;r['removed']=r['raw'][:];r['total']=r['total64']=r['removed_total']=r['removed_total64']=sum(r['raw']);r['O']=r['raw'][1];r['V']=r['raw'][0];r['Omega']=r['O']/r['total'];rows.append(r)
 validate(rows);chosen=select(json.loads(canonical(rows)));assert chosen['flat_by_shape']=={'SHUFFLE_LEAK':'SHUFFLE_LEAK_020','READER_SPREAD':'READER_SPREAD_025','SWAP_CROSS':'SWAP_CROSS_010'};assert chosen['selected']==['SWAP_CROSS_010','READER_SPREAD_025']
 # Omega's finite-n/add-one boundary, inclusive ratios and undefined denominator.
 assert not omega([fixture(748007000+i,'K0',False,70,True) for i in range(1023)])['OUT'];assert omega([fixture(748007000+i,'K0',False,70,True) for i in range(1024)])['OUT']
 d=G/'resample_controls';d.mkdir(exist_ok=True)
 from study748 import resamples
 import numpy as np
 sample=[]
 for i in range(4):
  for a in ['K0','SHUFFLE_LEAK_010']:
   r=fixture(748008000+i,a,bool(i%2),69+i);sample.append(r)
 z=resamples(sample,['K0','SHUFFLE_LEAK_010'],d);arr=np.load(d/'resamples.npy');plan=np.load(d/'resample_plan.npy');ts=sorted({r['trial'] for r in sample});by={(r['trial'],r['id']):r for r in sample};columns=list(z['columns'])
 # JSON saves sorted keys; numpy follows insertion. Reconstruct the exact declared order.
 fields=['total','total64','removed_total','removed_total64','Omega','S2','E8','R','J','M','C5','E','joint',*FLOORS,*['bin'+str(i) for i in range(5)]];columns=[a+'/'+f for a in ['K0','SHUFFLE_LEAK_010'] for f in fields]+['SHUFFLE_LEAK_010/paired_J']
 rebuilt=[]
 for ids in plan:
  rr=[]
  for c in columns:
   a,f=c.split('/');v=[]
   for ix in ids:
    r=by[ts[int(ix)],a];x=r['J']-by[ts[int(ix)],'K0']['J'] if f=='paired_J' else r['occupancy'][int(f[-1])] if f.startswith('bin') else r[f]
    if x is not None:v.append(x)
   rr.append(float(statistics.mean(v)) if v and f in ('C5','E','joint','total','total64','removed_total','removed_total64') else float(statistics.median(v)) if v else np.nan)
  rebuilt.append(rr)
 assert np.allclose(arr,np.array(rebuilt),rtol=0,atol=1e-15,equal_nan=True)
 save('SELECTOR_CONTROLS.json',dict(status='PASS',arithmetic_even_median=True,real_old_faulty_consumer_rejected=True,flat_boundaries_inclusive=[150,.10,.30,.60],selected=chosen['selected'],minimum_flat_per_shape=chosen['flat_by_shape'],Omega_finite_n_boundary=[1023,1024],whole_block_resamples=2000,independent_resample_rebuild=True,field_columns=len(columns),all_resample_values_compared=True))
 clock('selector_resample_controls_checkpoint')
def seal_controls():
 names=[('gap totals, endpoints, body resets, opening removal','MUTATION_CONTROLS.json'),('nine-body detector, floor reducer, graph joins, singleton exclusion','ADAPTER_CONTROLS.json'),('C5 original inclusive band and no b gate','MUTATION_CONTROLS.json'),('sigma zero identity, legal decoding, no-double, covariance, signature kills','LEGALITY.json'),('realized dose and source/key/block role join','MUTATION_CONTROLS.json'),('every label, first-match finalizer, renderer, whole-cohort validator','FINALIZER_CONTROLS.json'),('iid exact matrix and independent streams','IID_SIMULATION.json'),('whole-rule power adapter and score boundary','POWER_CONTROLS.json')]
 names.append(('arithmetic median, inclusive flat rule, minimum dose, ranking and Omega boundary','SELECTOR_CONTROLS.json'))
 items=[dict(name=n,**{'class':'VERDICT'},status='DONE',receipt=f,sha256=sha(P/f)) for n,f in names]
 items.append(dict(name='2000 whole-block resampling reducer and independent adapter',**{'class':'DESCRIPTIVE'},status='DONE',receipt='SELECTOR_CONTROLS.json',sha256=sha(P/'SELECTOR_CONTROLS.json')))
 items.extend([dict(name=n,**{'class':'DESCRIPTIVE'},status='DONE',receipt=f,sha256=sha(P/f)) for n,f in [('corner lineage and long gaps','SAVED_GAPS.json'),('dose predictions before screen','PREDICTIONS.json')]])
 save('CONTROL_CHECKLIST.json',dict(before_first_stage2_block=True,items=items));st=dict(items=items,repairs=load(P/'REPAIRS.json'),validation_mismatches=0,complete=True,selected=[],instrument_pass=True,reachable=True);write_ledger(st);save('PRE_SCREEN_SEAL.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),files=[pin(p) for p in P.iterdir() if p.suffix in ('.py','.cjs','.cpp') or p.name in ('PROTOCOL.json','THEORY.md','CONTROL_CHECKLIST.json','CONTROL_LEDGER.json','CONTROL_LEDGER.json.seal','PREDICTIONS.json','REPAIRS.json')]))
if __name__=='__main__':fixtures();mutants()
