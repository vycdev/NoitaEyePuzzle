"""Frozen A27v3 report only; no original long-job paths are opened."""
from m84_1073_common import *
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
 clock('stage2_A27v3_before');old=read(ROOT/'results/marathon74_gates_1014_20261104/SCORER1014.json');assert old['rules']==V3_SHA;rows=[]
 for row in old['sources']:
  bid=row['book'];dest=G/f'books/TRAIN{bid}.txt';src=ROOT/f'results/small_key_gate_20261102/generated/text{bid}.txt';url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt'
  if src.exists():shutil.copyfile(src,dest)
  else:
   raw=urllib.request.urlopen(url,timeout=35).read().decode('utf-8-sig');a=re.search(r'\*\*\* START OF .*?\*\*\*',raw);b=re.search(r'\*\*\* END OF .*?\*\*\*',raw);assert a and b
   dest.write_text(' '.join(re.sub('[^a-z]+',' ',raw[a.end():b.start()].lower()).split()))
  assert sha(dest)==row['sha256'];rows.append(dict(book=bid,pin=pin(dest),source='existing public normalized training text'if src.exists()else url))
 model();assert sha(G/'lm27.npy')==old['lm_sha256']
 text=(G/'books/TRAIN11.txt').read_text();off=[sum(L[:i])for i in range(9)];pt=[[ABC.index(c)for c in text[1000+o:1000+o+n]]for o,n in zip(off,L)];a=features(pt);b=independent_features(pt)
 for key in a:
  if isinstance(a[key],bool):assert a[key]==b[key]==old['control'][key]
  else:assert abs(a[key]-b[key])<1e-7 and abs(a[key]-old['control'][key])<1e-7,(key,a[key],b[key],old['control'][key])
 write(R/'SCORER1073.json',dict(status='PASS',rule_sha256=V3_SHA,rules_authenticated_via=pin(ROOT/'results/marathon74_gates_1014_20261104/SCORER1014.json'),equations=pin(ROOT/'scripts/m74g_1014_v3.py'),owned_model=pin(Path(__file__)),training=rows,table=pin(G/'lm27.npy'),control=a,independent=b,excluded_original_rule_path_read=False,selection='Report only; never a solver constraint or key rank.'))
 clock('stage2_A27v3_complete');checkpoint('authenticate byte-identical A27v3 report-only scorer')
if __name__=='__main__':prepare()
