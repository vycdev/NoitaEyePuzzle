"""Native plant-only encoder, validated against independent card pushes."""
from cr1257_solver import arr,P,G,L,OFF
import ctypes
lib=ctypes.CDLL(str(G/'fast_encode.dylib'));enc=lib.cr1257_encode;enc.argtypes=[P,P,P,P];enc.restype=None
class PlantEncoder:
 def __init__(self,deck,moves):self.deck=arr(deck);self.moves=arr(sum(moves,[]));self.out=arr([0]*sum(L))
 def __call__(self,text):
  enc(arr(sum(text,[])),self.deck,self.moves,self.out);flat=list(self.out);return [flat[o:o+n]for o,n in zip(OFF,L)]
def check():
 from cr1257_common import clock,dump,random
 from cr1257_plants import key,encode,physical
 clock('native_encode_control_before');rows=[]
 for case in range(10):
  rng=random.Random(1257005000+case);text=[[rng.randrange(27)for _ in range(n)]for n in L]
  for kind in ('free','abelian','cyclic'):
   deck,moves,h,e=key(kind,1257006000+case+100*['free','abelian','cyclic'].index(kind));ct=PlantEncoder(deck,moves)(text);assert ct==encode(text,deck,moves)[0]==physical(text,deck,moves);rows.append(dict(case=case,kind=kind))
 dump('NATIVE_ENCODE_CONTROLS',dict(cases=rows,characters=1027*len(rows),all_passed=True));clock('native_encode_control_complete',cases=len(rows),characters=1027*len(rows))
if __name__=='__main__':check()
