"""Frozen A27v3 report only; no original long-job paths are opened."""
from fs1076_common import *
import numpy as np
_MODEL=None
def model():
 global _MODEL
 if _MODEL is not None:return _MODEL
 texts=[(G/f'books/TRAIN{b}.txt').read_text()for b in [11,84]];counts=collections.Counter(w for s in texts for w in s.split());pairs=collections.Counter((a,b)for s in texts for a,b in zip(s.split(),s.split()[1:]))
 seqs=[np.fromiter((ABC.index(c)for c in s),np.int64)for s in texts];grams=[]
 for n in range(1,5):
  total=np.zeros(27**n,np.int64)
  for seq in seqs:
   ix=np.zeros(len(seq)-n+1,np.int64)
   for j in range(n):ix=ix*27+seq[j:j+len(ix)]
   total+=np.bincount(ix,minlength=27**n)
  grams.append(total.reshape((27,)*n))
 prob=(grams[0]+.1)/(grams[0].sum()+.1*27)
 for n in range(2,5):prob=(grams[n-1]+10*np.expand_dims(prob,0))/(grams[n-1].sum(axis=-1,keepdims=True)+10)
 lp=np.ascontiguousarray(np.log(prob).ravel());np.save(G/'lm27.npy',lp)
 _MODEL=dict(counts=counts,pairs=pairs,total=sum(counts.values()),V=len(counts),lp=lp,base=dict(ngram_floor=-2007.5453470565105,word_ceiling=2076.646370214399),rule=dict(alpha=1,llr_floor=-2.5039815487179156,repeat_ceiling=.07380952380952381,ascending_ceiling=.6561797752808989))
 return _MODEL
defs(ROOT/'scripts/m74g_1014_v3.py',{'features','independent_features'},globals())
def prepare():
 old=read(ROOT/'results/marathon84_1073_20261105/SCORER1073.json')
 for r in old['training']:
  src=ROOT/r['pin']['path'];assert sha(src)==r['pin']['sha256'];shutil.copyfile(src,G/f"books/TRAIN{r['book']}.txt")
 model();assert sha(G/'lm27.npy')==old['table']['sha256']
 text=(G/'books/TRAIN11.txt').read_text();off=[sum(L[:i])for i in range(9)];pt=[[ABC.index(c)for c in text[1000+o:1000+o+n]]for o,n in zip(off,L)];a=features(pt);b=independent_features(pt)
 assert all(abs(a[k]-b[k])<1e-7 and abs(a[k]-old['control'][k])<1e-7 for k in a)
 write(R/'SCORER1076.json',dict(status='PASS',route=pin(ROOT/'results/marathon84_1073_20261105/SCORER1073.json'),rule_sha256=V3_SHA,table=pin(G/'lm27.npy'),implementation=pin(Path(__file__)),control=a,independent=b,report_only=True))
if __name__=='__main__':prepare()
