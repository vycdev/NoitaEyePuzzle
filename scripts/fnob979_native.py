from fnob979_common import *
CB=C.CFUNCTYPE(None,C.c_void_p,C.c_void_p,C.c_void_p,C.c_int)
class Beam:
 def __init__(self):
  self.lib=C.CDLL(str(G/'ordered.dylib'));P=C.c_void_p
  self.lib.ordered979.argtypes=[C.c_int,C.c_int,C.c_int,C.c_int,P,P,P,P,C.c_int,C.c_int,C.c_int,C.c_double,C.c_uint64,P,P,P,P,C.c_int,C.c_int,CB,P];self.models={}
 def run(self,ct,rule,A,crib,width=16384,cap=8,N=83,domain=None,allowed=None,canonical=True,language=True,truth=None,word=None,q=None,forceword=False,maxexp=2000000000,fault=0):
  # Exact tie closure is a logical consequence of equal ciphertext prefixes.
  crib=[p[:]for p in crib]
  for b,row in enumerate(ct):
   for t in range(len(row)):
    vals=[crib[d][t]for d,r in enumerate(ct)if t<len(r)and t<len(crib[d])and row[:t+1]==r[:t+1]]
    if vals:
     assert len(set(vals))==1,'CONTRADICTORY_SHARED_OPENING_CRIB'
     if len(crib[b])==t:crib[b].append(vals[0])
  lengths=list(map(len,ct));known=sum([p+[-1]*(len(r)-len(p))for r,p in zip(ct,crib)],[]);hits=[]
  if language:
   if A not in self.models:
    import array
    data=array.array('f');data.frombytes((B977/f'generated/models/A{A}.bin').read_bytes());self.models[A]=(C.c_float*len(data))(*data)
   model=self.models[A]
  else:model=None
  def emit(w,q,p,n):hits.append(dict(word=list(C.cast(w,C.POINTER(C.c_int))[:6]),q=list(C.cast(q,C.POINTER(C.c_int))[:N]),plaintext=split(list(C.cast(p,C.POINTER(C.c_int))[:n]),lengths)))
  cb=CB(emit);st=(C.c_uint64*26)();t=time.monotonic()
  self.lib.ordered979(N,A,RULES.index(rule),len(ct),ints(lengths),ints(sum(ct,[])),ints(known),ints(sum(allowed,[]))if allowed else None,domain or A,int(canonical),width,cap,maxexp,model,ints(sum(truth,[]))if truth else None,ints(word)if word else None,ints(q)if q else None,int(forceword),fault,cb,st)
  names=['expansions','waves','leaves','deepest_placed_letters','pruned','peak_candidates','timeout','no_beam_truncation','truth_exit_wave','truth_exit_body','truth_exit_position','truth_exit_new_label','truth_candidate_rank','truth_text_exit_wave','truth_text_exit_body','truth_text_exit_position','truth_text_exit_new_label','truth_text_candidate_rank','max_truth_candidate_rank','ending_beam','phaseA_nodes','phaseA_seeds','phaseA_complete','memory_cap','failed_control','state_bytes']
  stats=dict(zip(names,map(int,st)));return dict(status='FAILED_CONTROL'if stats['failed_control']else'LEGAL'if hits else'MEMORY_CAPPED'if stats['memory_cap']else'CAPPED'if stats['timeout']else'BEAM_EMPTY',seconds=time.monotonic()-t,stats=stats,hits=hits,exhaustive=bool(stats['phaseA_complete']and stats['no_beam_truncation']and not stats['timeout']and not stats['memory_cap']),tie_closed_crib_lengths=list(map(len,crib)))
if __name__=='__main__':
 checkpoint('stage1_compile_before');t=time.monotonic();subprocess.run(['clang++','-std=c++17','-O3','-dynamiclib',str(ROOT/'scripts/fnob979_engine.cpp'),'-o',str(G/'ordered.dylib')],check=True);charge('compile',time.monotonic()-t);checkpoint('stage1_compile_checkpoint')
