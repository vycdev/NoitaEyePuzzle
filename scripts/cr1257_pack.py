"""Losslessly commit compact bitsets for the sufficient negative clauses."""
from cr1257_common import *
import base64

def encoded(cuts,n):
 out=[]
 for c in cuts:
  v=sum(1<<a for a in c);s=base64.b64encode(v.to_bytes((n+7)//8,'little')).decode();vv=int.from_bytes(base64.b64decode(s),'little');assert [a for a in range(n)if vv>>a&1]==sorted(c);out.append(s)
 return out

def run():
 clock('compact_proofs_before');ws,_=geometry()
 for tag in ('S3','U'):
  n=sum(w['n']for w in ws[:18 if tag=='S3'else 29])
  for drops in (True,False):
   proof=read(G/f'lower_proof_{tag}_{drops}.json');meta={k:v for k,v in proof.items()if k!='cut_supports'};meta.update(atoms=n,encoding='base64 of fixed-width little-endian primitive-equality bitset',support_bitsets=encoded(proof['cut_supports'],n),bulk=pin(G/f'lower_proof_{tag}_{drops}.json',False));dump(f'LOWER_PROOF_{tag}_{drops}',meta)
  p=G/f'eye_final_{tag}_close_False.json';fit=read(p);dump('CLOSURE_LOWER_SUPPORTS_'+tag,dict(tag=tag,lower=fit['lower'],atoms=n,encoding='base64 of fixed-width little-endian primitive-equality bitset',support_bitsets=encoded(fit['cut_supports'],n),bulk=pin(p,False)))
 clock('compact_proofs_complete')
if __name__=='__main__':run()
