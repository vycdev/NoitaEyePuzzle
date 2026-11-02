"""Input-only repaired918 callback, same zero-tolerance final A27 v3 decision."""
from b2_repair941_jobcommon import *
NATIVE=None
CALLBACK=C.CFUNCTYPE(None,C.c_void_p,C.c_int,C.c_int,C.c_void_p,C.c_double)
def initialize():
 global NATIVE
 assert (G/f'{selected()}.dylib').exists();NATIVE=Native();NATIVE.lib.receiver_set918.argtypes=[C.c_void_p];NATIVE.init(27)
def chunk(task):
 global NATIVE
 if NATIVE is None:initialize()
 inp=read(task['input']);assert set(inp)=={'case','A','ciphertext','labels','supplied'} and inp['A']==27
 assert sha(task['input'])==task['input_sha256'];fixed=task['fixed'];accepted=[];errors=[]
 def receive(w,mul,off,plain,score):
  try:
   word=np.ctypeslib.as_array(C.cast(w,C.POINTER(C.c_int)),shape=(6,)).tolist()
   flat=np.ctypeslib.as_array(C.cast(plain,C.POINTER(C.c_int)),shape=(1027,)).tolist();pt=split(flat)
   f=features_v3(pt,27);assert abs(f['score']-score)<1e-7
   if accepts_v3(f,RULE,27):accepted.append(dict(key=dict(A=27,w=word,mul=mul,off=off),plaintext=pt,score=score,features=f))
  except BaseException as err:errors.append(repr(err))
 cb=CALLBACK(receive);NATIVE.lib.receiver_set918(cb)
 try:s=NATIVE.search(inp['ciphertext'],27,fixed,cap=1200,labelset=inp['labels'],bound=-1e300 if selected()=='R_OFF' else None)
 finally:NATIVE.lib.receiver_set918(None)
 assert not errors,errors;assert not s['capped'],'CHUNK_CAP_INCOMPLETE'
 assert s['tested_words']==countwords(27,inp['labels'],fixed),'INCOMPLETE_ENUMERATION'
 accepted.sort(key=lambda r:(-r['score'],r['key']['w'],r['key']['mul'],r['key']['off']))
 return dict(chunk=task['chunk'],fixed=fixed,tested_words=s['tested_words'],seconds=s['seconds'],base_survivors=s['found'],accepted_count=len(accepted),best=accepted[0] if accepted else None,accepted_hash=digest(accepted),word_prunes=s['word_prunes'])
