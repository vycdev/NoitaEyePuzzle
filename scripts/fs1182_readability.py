"""Unchanged public A27v3 readability equations; never a key selector."""
from fs1182_common import *
import numpy as np
_MODEL=None

def model():
 global _MODEL
 if _MODEL is None:
  texts=[(G/f'books/TRAIN{b}.txt').read_text() for b in (11,84)];counts=collections.Counter(w for s in texts for w in s.split());pairs=collections.Counter((a,b) for s in texts for a,b in zip(s.split(),s.split()[1:]));lp=np.load(G/'lm27.npy')
  _MODEL=dict(counts=counts,pairs=pairs,total=sum(counts.values()),V=len(counts),lp=lp,base=dict(ngram_floor=-2007.5453470565105,word_ceiling=2076.646370214399),rule=dict(alpha=1,llr_floor=-2.5039815487179156,repeat_ceiling=.07380952380952381,ascending_ceiling=.6561797752808989))
 return _MODEL

defs(ROOT/'scripts/m74g_1014_v3.py',{'features','independent_features'},globals())
def score(pt):
 a=features(pt);b=independent_features(pt);assert all(abs(a[k]-b[k])<1e-7 for k in a);return a

def prepare():
 prior=read(ROOT/'results/marathon102_1181_20261107/READABILITY1181.json');files=[prior['table']]+[r['normalized'] for r in prior['training']];rows=[]
 for item in files:
  src=ROOT/item['path'];assert pin(src)==item;dst=G/('lm27.npy' if src.suffix=='.npy' else 'books/'+src.name);dst.write_bytes(src.read_bytes());rows.append(pin(dst))
 text=(G/'books/TRAIN11.txt').read_text();off=list(itertools.accumulate([0]+L));pt=[[ABC.index(c) for c in text[1000+off[b]:1000+off[b]+n]] for b,n in enumerate(L)];a=score(pt);assert a['accepted_v3'];assert all(abs(a[k]-prior['control'][k])<1e-7 for k in a)
 write(R/'READABILITY1182.json',dict(status='PASS',prior=pin(ROOT/'results/marathon102_1181_20261107/READABILITY1181.json'),copied_public_inputs=rows,rule_sha256=prior['rule_sha256'],control=a,source_code=pin(ROOT/'scripts/m74g_1014_v3.py'),scope='Unchanged A27v3, report-only. Complete returned texts are separately retained for literal review; a threshold alone never establishes readable plaintext.'))
if __name__=='__main__':prepare()
