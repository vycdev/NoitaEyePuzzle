"""Unchanged frozen A27v3 readability, report only, task-local storage."""
from m6e1202_common import *
import numpy as np,urllib.request
_MODEL=None
defs(ROOT/'scripts/fs1076_readability.py',{'model'},globals())
defs(ROOT/'scripts/m74g_1014_v3.py',{'features','independent_features'},globals())
def prepare():
 old=read(ROOT/'results/free_select_1076_20261105/SCORER1076.json');sources=[]
 for bid in (11,84):
  expected=next(x for x in read(ROOT/'results/marathon84_1073_20261105/SCORER1073.json')['training']if x['book']==bid)['pin']['sha256'];src=ROOT/f'generated/rg1199/books/TRAIN{bid}.txt';dst=G/f'books/TRAIN{bid}.txt'
  candidates=[src]+[ROOT.parent/clone/f'generated/{task}/books/TRAIN{bid}.txt'for clone,task in [('NoitaEyePuzzle-lane3','mg1189'),('NoitaEyePuzzle-lane3','cd1186'),('NoitaEyePuzzle','nf1192'),('NoitaEyePuzzle','pp1191')]]
  cached=next((q for q in candidates if q.exists()and hashlib.sha256(q.read_bytes()).hexdigest()==expected),None)
  if cached is not None:dst.write_bytes(cached.read_bytes())
  elif not dst.exists():
   raw=urllib.request.urlopen(f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt',timeout=40).read().decode('utf-8-sig');a=re.search(r'\*\*\* START OF .*?\*\*\*',raw);z=re.search(r'\*\*\* END OF .*?\*\*\*',raw);assert a and z;dst.write_text(' '.join(re.sub('[^a-z]+',' ',raw[a.end():z.start()].lower()).split()))
  assert pin(dst)['sha256']==expected;sources.append(pin(dst))
 model();assert pin(G/'lm27.npy')['sha256']==old['table']['sha256'];write(R/'READABILITY1202.json',dict(rule_sha256=RULE,table=pin(G/'lm27.npy'),training=sources,report_only=True,code=[pin(ROOT/'scripts/fs1076_readability.py'),pin(ROOT/'scripts/m74g_1014_v3.py')]))
def score(pt):
 if _MODEL is None:prepare()
 a=features(pt);b=independent_features(pt);assert all(abs(a[k]-b[k])<1e-7 for k in a);return a
if __name__=='__main__':prepare()
