from fnb977_common import *
CB=C.CFUNCTYPE(None,C.c_void_p,C.c_void_p,C.c_void_p,C.c_int)
class Beam:
 def __init__(self):
  self.lib=C.CDLL(str(G/'beam.dylib'));P=C.c_void_p
  self.lib.beam977.argtypes=[C.c_int,C.c_int,C.c_int,C.c_int,P,P,P,P,C.c_int,C.c_int,C.c_int,C.c_double,C.c_uint64,P,P,P,P,C.c_int,CB,P]
  self.models={}
 def run(self,ct,rule,A,crib,width=1024,cap=10,N=83,domain=None,allowed=None,canonical=True,language=True,truth=None,word=None,q=None,forceword=False,maxexp=20000000):
  lengths=list(map(len,ct));known=sum([pr+[-1]*(len(row)-len(pr))for row,pr in zip(ct,crib)],[]);hits=[]
  if language:
   if A not in self.models:
    import array
    data=array.array('f');data.frombytes((G/f'models/A{A}.bin').read_bytes());self.models[A]=(C.c_float*len(data))(*data)
   model=self.models[A]
  else:model=None
  def emit(w,q,p,n):
   hits.append(dict(word=list(C.cast(w,C.POINTER(C.c_int))[:6]),q=list(C.cast(q,C.POINTER(C.c_int))[:N]),plaintext=split(list(C.cast(p,C.POINTER(C.c_int))[:n]),lengths)))
  cb=CB(emit);st=(C.c_uint64*19)();t=time.monotonic()
  self.lib.beam977(N,A,RULES.index(rule),len(ct),ints(lengths),ints(sum(ct,[])),ints(known),ints(sum(allowed,[]))if allowed else None,domain or A,int(canonical),width,cap,maxexp,model,ints(sum(truth,[]))if truth else None,ints(word)if word else None,ints(q)if q else None,int(forceword),cb,st)
  names=['expansions','waves','leaves','deepest_events','pruned','peak_candidates','timeout','no_beam_truncation','truth_exit_event','truth_exit_body','truth_exit_position','truth_exit_first_label','truth_candidate_rank','truth_exit_micro','truth_exit_candidate_count','truth_text_exit_event','truth_text_candidate_rank','max_truth_candidate_rank','ending_beam']
  stats=dict(zip(names,map(int,st)));return dict(status='LEGAL'if hits else'CAPPED'if stats['timeout']else'BEAM_EMPTY',seconds=time.monotonic()-t,stats=stats,hits=hits,exhaustive=bool(stats['no_beam_truncation']and not stats['timeout']))
if __name__=='__main__':
 checkpoint('stage1_compile_before');t=time.monotonic();subprocess.run(['clang++','-std=c++17','-O3','-dynamiclib',str(ROOT/'scripts/fnb977_engine.cpp'),'-o',str(G/'beam.dylib')],check=True);charge('compile',time.monotonic()-t);checkpoint('stage1_compile_checkpoint')
