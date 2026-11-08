"""Pinned unchanged A27 v3, report only; no Eye or long-job paths."""
from fd1194_common import *
import numpy as np
_MODEL=None
defs(ROOT/'scripts/fs1076_readability.py',{'model'},globals())
defs(ROOT/'scripts/m74g_1014_v3.py',{'features','independent_features'},globals())

def prepare():
 old=read(ROOT/'results/jointfit_1190_20261108/READABILITY1190.json')
 for bid in (11,84):
  src=ROOT/f'generated/jf1190/books/TRAIN{bid}.txt';dst=G/f'books/TRAIN{bid}.txt';data=src.read_bytes();expected=next(p['sha256']for p in old['training']if p['path'].endswith(f'TRAIN{bid}.txt'));assert hashlib.sha256(data).hexdigest()==expected;dst.write_bytes(data)
 model();assert pin(G/'lm27.npy')['sha256']==old['table']['sha256']
 write(R/'READABILITY1194.json',dict(status='PASS',rule_sha256=RULE,old=pin('results/jointfit_1190_20261108/READABILITY1190.json'),table=pin(G/'lm27.npy'),code=[pin('scripts/fs1076_readability.py'),pin('scripts/m74g_1014_v3.py')],training=[pin(G/f'books/TRAIN{bid}.txt')for bid in(11,84)],report_only=True))

def score(pt):
 if _MODEL is None:model()
 a=features(pt);b=independent_features(pt);assert all(abs(a[k]-b[k])<1e-7 for k in a);return a
if __name__=='__main__':prepare()
