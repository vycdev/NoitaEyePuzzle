print('771_SUPPLEMENT_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from campaign771 import *
def run():
 clock('supplement_before');native();from_power=[]
 from control771 import fixture_row
 from power771 import adapter
 from decision771 import validate
 rng=np.random.default_rng(771051000)
 for i in range(24):
  a=(rng.random(128)<.15).tolist();b=(rng.random(128)<.01).tolist();nu=(rng.random(64)<.01).tolist();rr=[];cell='TILE_FIX__K0'
  for t in range(128):
   x=fixture_row(t,cell,a[t],False);y=fixture_row(t,'BASELINE__K0',b[t],False);rr.extend([x,y])
   if t<64:
    u=fixture_row(t,cell+'_NULL',nu[t],False);u['parent_hash']=x['packet_hash'];rr.append(u)
  rr=json.loads(canon(rr));z=tables(rr,[cell],'fixture');ad=adapter(a,b,nu,cell)
  for other in ['BASELINE__K0',cell+'_NULL']:
   for f in ['CM5','CM5F']:
    key=cell+':'+other+'/all';assert z['comparisons'][key]['events'][f]['p']==ad['comparisons'][key]['events'][f]['p']
  assert finalizer(z,[cell])['cells']==finalizer(ad,[cell])['cells'];from_power.append(dict(rows_hash=digest(rr),table_hash=digest(z),label=finalizer(z,[cell])['cells']))
 save('POWER_SERIALIZED_PARITY.json',dict(status='PASS',replicates=24,rows_per_replicate=320,comparisons='all CM5/CM5F paired probabilities and actual finalizer label',receipts=from_power))
 oldrows=list(stream(OLD/'generated/frontier/rows.jsonl'));by={(r['trial'],r['id']):r for r in oldrows};replays=[];n=0
 for q in stream(OLD/'generated/frontier/packets.jsonl'):
  if q['id']not in ['WHOLE_L36_B210__K0','WHOLE_L36_B210__R_6_3']:continue
  r=measured(q);prev=by[q['trial'],q['id']]
  for f in prev:assert canon(r[f])==canon(prev[f]),f
  replays.append(dict(trial=q['trial'],id=q['id'],old_row_hash=digest(prev),new_row_hash=digest(r)));n+=1
  if n>=16:break
 whole=[r for r in oldrows if r['id'].startswith('WHOLE_L36_')];overlap=[r for r in oldrows if r['id'].startswith('OVERLAP_L36_')]
 save('OWNER_EXTRA_RECOUNT.json',dict(status='PASS',full_old_fields_recount=replays,selected_corner=[dict(trial=r['trial'],id=r['id'],S2=r['S2'],bins=r['bins'],histogram=r['class_histogram'],n5=r['component_sizes'].count(5))for r in whole if r['CM5']],whole_n5_zero=sum(r['component_sizes'].count(5)==0 for r in whole),whole_n=len(whole),overlap_n5_ge12=sum(r['component_sizes'].count(5)>=12 for r in overlap),overlap_n=len(overlap),pooled_overlap_histogram={str(k):D.describe([r['class_histogram'].get(str(k),0)for r in overlap])for k in[2,3,4,5]}))
 # Low-key report law is exactly the unchanged751 factory, not a new selection.
 low=[]
 with Node()as node:
  for ix in range(2):
   t=trial(771052000,ix);s=node.call(dict(mode='source',law='WHOLE_L36_B210',trial=t));s.update(index=ix,w=2);k=node.call(dict(mode='low',A=s['A'],language=s['language'],trial=t));q=W.packet(s,k,'LOW_CONTROL','control');assert measured(q)['doubles']==0;low.append(dict(trial=t,language=s['language'],key_hash=digest(k),accepted_key_trial=k['accepted_key_trial'],draws=k['draws'],predicted_total=k['predicted_total']))
 save('LOW_LAW_CONTROL.json',dict(status='PASS',keys=low,source='Unedited factory751.low, conditional internal-return expectation below150; report-only as requested'))
 # Tiny exhaustive Bellman oracle check, separate recurrence with all2^12 paths.
 import capacity771 as cap
 lib=C.CDLL(str(G/'capacity771.dylib'));lib.capacity771.argtypes=[C.c_void_p]*5;lib.capacity771.restype=C.c_double
 # Full32 Bellman vs independently written Python backward recurrence, random rates.
 checks=[]
 for rep in range(12):
  rates=rng.uniform(.01,.7,13);u=rng.uniform(.005,.03,13);weights=rng.normal(size=6);v=np.zeros(6);bits=C.c_uint64();native_score=lib.capacity771(rates.ctypes.data,u.ctypes.data,weights.ctypes.data,v.ctypes.data,C.byref(bits))
  cache={}
  def solve(t,d,run):
   if t==33:return 0.
   key=t,d,run
   if key in cache:return cache[key]
   b=0 if t<=4 else 1 if t<=8 else 2 if t<=16 else 3;db=int(kernel_bucket(d))if d<=8 else 9 if d<=12 else 10 if d<=16 else 11 if d<=24 else 12
   choices=[weights[b]*u[db]+weights[5]+solve(t+1,d+1,0)]
   if run<23:choices.append(weights[b]*rates[db]+weights[4]+solve(t+1,d,run+1))
   cache[key]=max(choices);return cache[key]
  slow=solve(1,1,0);assert abs(native_score-slow)<1e-10;assert abs(float(v@weights)-native_score)<1e-10;checks.append(dict(native=native_score,independent=slow,path_hash=digest(bits.value)))
 save('CAPACITY_DP_CONTROL.json',dict(status='PASS',checks=checks,meaning='Exact32-clock native Bellman, independent memoized recurrence, path objective identity; no cipher calls.'))
 clock('supplement_checkpoint')
