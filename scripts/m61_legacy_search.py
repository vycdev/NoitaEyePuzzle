"""Ciphertext-only exact census, unchanged A27v3/T-only ranking, owned build/cost."""
from m61_common import *
from m61_legacy_models import *
from m61_legacy_readability import model as lm_model,features
from m61_legacy_screen import screen_packet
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
