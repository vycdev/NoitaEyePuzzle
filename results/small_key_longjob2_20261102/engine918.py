"""Frozen input-only worker, with every complete candidate checked under A27 v3."""
from native918 import *
CALLBACK=C.CFUNCTYPE(None,P,C.c_int,C.c_int,P,C.c_double)
NATIVE=None
def initialize():
 global NATIVE
 NATIVE=Native();NATIVE.lib.receiver_set918.argtypes=[CALLBACK];NATIVE.init(27)

def chunk(task):
 global NATIVE
 if NATIVE is None:initialize()
 # No generator, manifest, seal, source seed, book identity or grader is read here.
 inp=read(task['input']);assert set(inp)=={'case','A','ciphertext','labels','supplied'} and inp['A']==27
 assert sha(task['input'])==task['input_sha256']
 fixed=task['fixed'];accepted=[];errors=[]
 def receive(w,mul,off,plain,score):
  try:
   word=np.ctypeslib.as_array(C.cast(w,C.POINTER(C.c_int)),shape=(6,)).tolist()
   flat=np.ctypeslib.as_array(C.cast(plain,C.POINTER(C.c_int)),shape=(1027,)).tolist();pt=split(flat)
   f=features_v3(pt,27);assert abs(f['score']-score)<1e-7
   if accepts_v3(f,RULE,27):accepted.append(dict(key=dict(A=27,w=word,mul=mul,off=off),plaintext=pt,score=score,features=f))
  except BaseException as e:errors.append(repr(e))
 cb=CALLBACK(receive);NATIVE.lib.receiver_set918(cb)
 try:s=NATIVE.search(inp['ciphertext'],27,fixed,cap=1200,labelset=inp['labels'])
 finally:NATIVE.lib.receiver_set918(CALLBACK())
 if errors:raise RuntimeError(errors)
 assert not s['capped'],'CHUNK_CAP: no completion/rejection credit; reduce partition only in a newly frozen job'
 assert s['tested_words']==countwords(27,inp['labels'],fixed),'INCOMPLETE_ENUMERATION'
 accepted.sort(key=lambda r:(-r['score'],r['key']['w'],r['key']['mul'],r['key']['off']))
 return dict(chunk=task['chunk'],fixed=fixed,tested_words=s['tested_words'],seconds=s['seconds'],base_survivors=s['found'],accepted_count=len(accepted),best=accepted[0] if accepted else None,accepted_hash=digest(accepted),word_prunes=s['word_prunes'])
