"""Ciphertext-only exact census, unchanged A27v3/T-only ranking, owned build/cost."""
from m60_common import *
from m60_models import *
from m60_readability import model as lm_model,features
from m60_screen import screen_packet
import ctypes as C,subprocess
import numpy as np
LIB=None
def array(x,d=np.int32):return np.ascontiguousarray(x,dtype=d)
def native():
 global LIB
 if LIB is None:
  LIB=C.CDLL(str(G/'census60.dylib'));p=C.c_void_p
  LIB.census60.argtypes=[p,p,C.c_int,C.c_int,C.c_int,p,p,p,C.c_int,p,C.c_double,C.c_int,C.c_int,C.c_int,C.c_int,p,p,p,C.c_int,C.c_double,p]
 return LIB

def solve(packet,seconds=120,naming=(0,6806),initial=None,floor=None,report_pairs=(),with_features=True):
 assert not any(k in packet for k in ['crib','key','plaintext','book','seed','source_seed'])
 m=packet['model'];ct=packet['ciphertext'];n=sum(map(len,ct));ns=len(STATES[m]);initial=initial or (0,ns)
 em,nx,iv=tables(m);xs=array(flatten(ct));ll=array(list(map(len,ct)));sp=array(flatten(list(map(list,report_pairs))))
 cap=10000;keys=np.empty((cap,4),np.int32);pts=np.empty((cap,n),np.int32);scores=np.empty(cap);stats=np.zeros(12,np.uint64)
 lm=lm_model();start=time.monotonic();floor=lm['base']['ngram_floor'] if floor is None else floor
 count=native().census60(xs.ctypes.data,ll.ctypes.data,len(ct),ns,shift_count(m),iv.ctypes.data,nx.ctypes.data,sp.ctypes.data,len(report_pairs),lm['lp'].ctypes.data,floor,*naming,*initial,keys.ctypes.data,pts.ctypes.data,scores.ctypes.data,cap,seconds,stats.ctypes.data)
 assert count>=0,count
 candidates=[]
 for j in range(count):
  pp=[];off=0
  for length in ll:pp.append(pts[j,off:off+length].tolist());off+=int(length)
  f=features(pp) if with_features else dict(score=float(scores[j]),accepted_v3=None)
  assert abs(f['score']-float(scores[j]))<1e-7
  candidates.append(dict(key=keys[j].tolist(),plaintext=pp,features=f,native_score=float(scores[j])))
 accepted=[j for j,c in enumerate(candidates) if c['features']['accepted_v3']]
 selected=min(accepted,key=lambda j:(-candidates[j]['features']['score'],candidates[j]['key'])) if accepted else None
 return dict(model=m,status='CAPPED_UNKNOWN' if stats[5] or stats[6] else 'EXHAUSTIVE',stats=dict(zip(['named_domain_covered','inverse_trials','full_legal','ngram_rejected','ngram_passed','time_cap','capacity_cap','legal_xor64','legal_sum64','internal_streams','repeated_plaintext_agreement_keys','reserved'],map(int,stats))),candidates=candidates,accepted_indices=accepted,selected=selected,seconds=time.monotonic()-start,cap_seconds=seconds,naming_range=list(naming),initial_range=list(initial),supplied_plaintext_characters=0,report_map_used_for_search_or_ranking=False,ranking='Unchanged917 A27v3, then904 T-only4gram descending and full numeric key ascending')

def build_controls():
 checkpoint('stage3_before_native_build_and_controls');start=time.monotonic()
 cmd=['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/'scripts/m60_native.cpp'),'-o',str(G/'census60.dylib')];subprocess.run(cmd,check=True,timeout=60)
 lm_model();rows=[]
 for m in read(R/'SCREEN.json')['pilot_selected']:
  rng=random.Random(934030000+list(MODELS).index(m));pt=[[rng.randrange(27) for _ in range(9)] for _ in range(2)]
  checks=[]
  for k in [[0,0,1,0],[1,1,1,1],[3,2,1,3]]:
   ct=encode(m,k,pt);out=solve(dict(model=m,ciphertext=ct),naming=(0,4),initial=(0,4),floor=-1e100,with_features=False)
   want=[]
   for s in range(4):
    for shift in range(27):
     for h in range(4):
      key=[s,shift,1,h];pp=inverse(m,key,ct)
      if pp is not None:want.append((tuple(key),digest(pp)))
   got=[(tuple(c['key']),digest(c['plaintext'])) for c in out['candidates']]
   assert out['status']=='EXHAUSTIVE' and sorted(want)==sorted(got),(m,k)
   checks.append(dict(truth=k,reduced_domain=432,expected=len(want),found=len(got),exact_key_text_agreement=True))
  rows.append(dict(model=m,checks=checks))
 write(R/'NATIVE_CONTROLS.json',dict(pass_controls=True,rows=rows,command=cmd,binary_sha256=sha(G/'census60.dylib'),lm_sha256=sha(G/'lm27.npy'),seconds=time.monotonic()-start))
 charge('stage3_native_build_reduced_controls',time.monotonic()-start);checkpoint('stage3_native_controls_complete')

def cost():
 assert read(R/'NATIVE_CONTROLS.json')['pass_controls'];checkpoint('stage3_before_16_shard_cost');start=time.monotonic();rows=[]
 for mi,m in enumerate(read(R/'SCREEN.json')['pilot_selected']):
  pt,_,_=screen_packet(1000+mi);k=draw_key(m,random.Random(934031000+mi));ct=encode(m,k,pt);calls=[]
  for j in range(16):
   lo=6806*j//16;hi=6806*(j+1)//16;out=solve(dict(model=m,ciphertext=ct),naming=(lo,hi));write(G/'controls'/f'{m}_cost{j}.json',out)
   calls.append(dict(shard=j,seconds=out['seconds'],status=out['status'],stats=out['stats']))
  secs=sum(r['seconds'] for r in calls);label='INCOMPLETE' if any(r['status']!='EXHAUSTIVE' for r in calls) else 'GATE_TOO_BIG' if secs>120 else 'COST_READY'
  row=dict(model=m,label=label,whole_domain_seconds=secs,calls=calls,domain=len(STATES[m])*shift_count(m)*6806,cost_method='Sum of16 measured disjoint exhaustive naming shards, full domain once; not a worst-case bound.')
  rows.append(row);print(m,label,secs,flush=True)
 write(R/'COST.json',dict(rows=rows,seconds=time.monotonic()-start));charge('stage3_16_shards_each',time.monotonic()-start);checkpoint('stage3_cost_complete',models=[dict(model=r['model'],seconds=r['whole_domain_seconds'],label=r['label']) for r in rows])
if __name__=='__main__':build_controls();cost()
