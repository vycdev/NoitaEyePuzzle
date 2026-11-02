"""Concrete miss replay using the unchanged production search callback path."""
from b2_redteam937_common import *
from b2_redteam937_compare import production,collector,array,ptr
import ctypes as C
t=time.monotonic();stage('3_BOUNDARY_REPLAY_START');e=provision();x=read(G/'boundary_witness.json');k=x['key'];cipher=x['ciphertext'];fixed=k['w']
off,ot,os,_=production(e,cipher,fixed,False);on,nt,ns,_=production(e,cipher,fixed,True)
expected={}
for key,h in off.items():
 raw=ot[h];flat=C.cast(C.c_char_p(raw),C.POINTER(C.c_int))[:1027];pt=e.split(flat)
 if e.accepts_v3(e.features_v3(pt,27),e.RULE,27):expected[key]=h
lib=C.CDLL(str(G/'independent937.dylib'));lib.enumerate937.argtypes=[C.c_void_p]*5
ik,it,errors,add=collector(e);cb=C.CFUNCTYPE(None,C.c_void_p,C.c_int,C.c_int,C.c_void_p)(add)
c=array(e,sum(cipher,[]));f=array(e,fixed);stats=e.np.zeros(6,e.np.uint64);labels=e.np.empty(720*6806*3,e.np.int32)
assert lib.enumerate937(ptr(c),ptr(f),cb,ptr(stats),ptr(labels))==0 and not errors
assert ik==off and it==ot
miss=sorted(expected.keys()-on.keys());assert miss,'BOUNDARY_WITNESS_NOT_REPRODUCED'
write(R/'BOUNDARY_REPLAY.json',dict(label='PRUNE_UNSOUND',independent_legal_keys=len(ik),production_prunes_off_legal=len(off),oracle_accepted=len(expected),production_prunes_on_accepted=len(on),missing_accepted_keys=[list(key) for key in miss],independent_physical_reencryptions=int(stats[5]),production_off=os,production_on=ns,complete_final_oracle_accepts=True,floor=e.read(e.D917/'generated/pins/904/CALIBRATION.json')['rules']['27']['ngram_floor'],oracle_score=x['features']['score'],native_score=x['production']['score'],score_difference=x['features']['score']-x['production']['score'],witness_sha256=sha(G/'boundary_witness.json'),seconds=time.monotonic()-t))
charge('3_boundary_full_search_replay',time.monotonic()-t);stage('3_BOUNDARY_REPLAY_CHECKPOINT',label='PRUNE_UNSOUND',missing=len(miss))
