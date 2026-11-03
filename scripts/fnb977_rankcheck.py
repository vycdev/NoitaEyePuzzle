"""Finite language-rank/diagnostic invariance checks; no recovery campaign."""
from fnb977_common import *
from fnb977_native import Beam
import array

def main():
 checkpoint('stage5_rankcheck_before');t=time.monotonic();beam=Beam();rows=[]
 for A in [27,30]:
  x=read(G/f'controls/T1_A{A}.json');data=array.array('f');data.frombytes((G/f'models/A{A}.bin').read_bytes())
  def score(pt):
   out=0.
   for row in pt:
    for j,a in enumerate(row):
     n=min(j+1,4);off=sum(A**k for k in range(1,n));ix=0
     for z in row[j-n+1:j+1]:ix=ix*A+z
     out+=data[off+ix]
   return out
  kwargs=dict(N=x['N'],domain=2,allowed=x['allowed'],canonical=False,language=True,width=100000,cap=30)
  z=beam.run(x['ciphertext'],'T1',A,x['crib'],**kwargs);oracle=x['exact972'][0]
  zz=beam.run(x['ciphertext'],'T1',A,x['crib'],truth=oracle['plaintext'],word=oracle['word'],q=oracle['q'],**kwargs)
  signature=lambda h:(tuple(h['word']),tuple(h['q']),tuple(map(tuple,h['plaintext'])))
  assert z['exhaustive']and zz['exhaustive']
  assert set(map(signature,z['hits']))==set(map(signature,x['exact972']))
  assert list(map(signature,z['hits']))==list(map(signature,zz['hits'])),'DIAGNOSTIC_LEAK'
  scores=[score(h['plaintext'])for h in z['hits']];assert all(a>=b-1e-7 for a,b in zip(scores,scores[1:])),'LM_RANK_REVERSED'
  write(G/f'controls_rank_A{A}.json',dict(rule='T1',A=A,N=x['N'],ciphertext=x['ciphertext'],without_diagnostics=z,with_diagnostics=zz))
  rows.append(dict(A=A,N=x['N'],leaves=len(z['hits']),distinct_texts=len({signature(h)[2]for h in z['hits']}),same_complete_leaf_set=True,independent_logprob_order=True,identical_order_with_observational_answers=True,max_score=max(scores),min_score=min(scores)))
 write(R/'RANK_CHECK.json',dict(label='PASS',rows=rows,scope='Two reduced finite cases, each replayed with and without observational truth flags; exhaustive with language ranking. No full-size recovery or width extension.'))
 charge('finite_rankcheck',time.monotonic()-t);checkpoint('stage5_rankcheck_checkpoint')
if __name__=='__main__':main()
