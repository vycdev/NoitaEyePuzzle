from kb1185_common import *
import numpy as np
def main():
 books=[b for b in read(R/'SOURCES1185.json')['books'] if b['role']=='LM'];counts=[np.zeros(27**k,dtype=np.float64) for k in range(1,6)]
 for b in books:
  text=(ROOT/b['normalized']['path']).read_text();seq=np.fromiter((ABC.index(c) for c in text),dtype=np.int64);ix=np.zeros(len(seq),dtype=np.int64)
  for k in range(1,6):
   ix=ix[:len(seq)-k+1]*27+seq[k-1:];counts[k-1]+=np.bincount(ix,minlength=27**k)
 probs=[]
 for k,c in enumerate(counts):
  mat=c.reshape(-1,27);prior=np.full_like(mat,1/27) if k==0 else np.tile(probs[-1].reshape(-1,27),(27,1))
  probs.append(((mat+5*prior)/(mat.sum(axis=1,keepdims=True)+5)).ravel())
 with (G/'lm.bin').open('wb') as f:
  for p in probs:np.log(p).astype('<f4').tofile(f)
 assert all(np.isfinite(np.log(p)).all() for p in probs)
 write(R/'LM_FREEZE1185.json',dict(before_plants=True,alphabet=ABC,order=5,smoothing='Hierarchical Dirichlet backoff with concentration5; unigram uniform base. Every conditional probability positive; all partial-prefix scores finite. No BOS; first four cells use the appropriate shorter context.',training=books,table=pin(G/'lm.bin'),rank='Sum one conditional log probability per merged trie node, not multiplied by number of bodies. Descending score, ascending serial tie; no length penalty within one frontier.',widths=[1000,10000,100000],model_source=pin(Path(__file__))))
if __name__=='__main__':main()
