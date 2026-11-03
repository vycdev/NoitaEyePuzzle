"""Public-book-only A27 character ordering models, never plant training."""
from lmto978_common import *
import re, unicodedata, urllib.request, struct
TRAIN=[11,84,1661,1342]
RESERVED_GATE=[214,768,140,345]

def disjoint(rows,excluded):
 assert not {r['book'] for r in rows}&{r['book'] for r in excluded},'training book ID collision'
 assert not {r['normalized']['sha256'] for r in rows}&{r['normalized']['sha256'] for r in excluded},'training normalized hash collision'

def main():
 boundary('stage2_model_start');tic=time.monotonic()
 from lmto978_baseline import book
 excluded=read(ROOT/'results/struct_actions_970_20261103/BOOKS.json')['rows']+read(D/'BASELINE_BOOKS.json')['rows']
 # Reserve gate books now so later gate/null sources cannot overlap training.
 reserved=[book(i) for i in RESERVED_GATE];excluded+=reserved
 seen=[]
 def audit(event,args):
  if event=='open' and isinstance(args[0],(str,bytes)):
   p=Path(os.fsdecode(args[0]))
   if p.suffix=='.txt' and ('books' in p.parts or 'answers' in p.parts or 'inputs' in p.parts):
    assert p in {G/'books'/f'text{i}.txt' for i in TRAIN}|{G/'books'/f'pg{i}.txt' for i in TRAIN},'nontraining text read'
    seen.append(str(p.relative_to(ROOT)))
 sys.addaudithook(audit)
 rows=[book(i) for i in TRAIN];disjoint(rows,excluded)
 import numpy as np
 counts=[None]+[np.zeros(27**k,dtype=np.uint32) for k in range(1,6)]
 for row in rows:
  text=(ROOT/row['normalized']['path']).read_text();a=np.fromiter((ABC.index(c) for c in text),dtype=np.int64)
  for k in range(1,6):
   ix=np.zeros(len(a)-k+1,dtype=np.int64)
   for j in range(k):ix=27*ix+a[j:j+len(ix)]
   counts[k]+=np.bincount(ix,minlength=27**k).astype(np.uint32)
 output=G/'ordering.bin'
 with output.open('wb') as f:
  f.write(struct.pack('<I',5))
  for k in range(1,6):
   c=counts[k].reshape(-1,27).astype(np.float64)
   # Positive smoothing retains finite scores for every possible A27 letter.
   probs=(c+.25)/(c.sum(axis=1,keepdims=True)+6.75)
   f.write(np.log(probs).astype('<f4').tobytes())
 write(D/'MODEL_FREEZE.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),training=rows,excluded=excluded,reserved_gate_books=RESERVED_GATE,orders=[4,5],score='mean log probability of order4/order5 with available contiguous bound context; add0.25 smoothing; include bound following letters affected by assignment',format='little endian uint32 maxorder followed by float32 logprobs for k=1..5, lexicographic base27',model=pin(output),training_code=pin(__file__),leak_check=dict(status='PASS',audited_text_reads=sorted(set(seen)),no_plant_text_reads=True),frozen_before_language_solve=True))
 charge('model_download_training',time.monotonic()-tic);write(D/'STAGE2_MODEL.json',boundary('stage2_model_complete'))
 print('MODEL_FROZEN',pin(output),flush=True)
if __name__=='__main__':main()
