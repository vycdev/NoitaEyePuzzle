"""Frozen A27v3 report; exact1205 training reused, no new thresholds."""
from ac1217_common import *
import numpy as np
_MODEL=None
def prepare():
 old=read(ROOT/'results/skelr_1205_20261108/READABILITY1205.json')
 for b in (11,84):
  src=ROOT/f'generated/sk1205/books/TRAIN{b}.txt';dst=G/f'books/TRAIN{b}.txt'
  if not dst.exists():shutil.copyfile(src,dst)
  assert pin(src)['sha256']==pin(dst)['sha256']
 defs(ROOT/'scripts/fs1076_readability.py',{'model'},globals());defs(ROOT/'scripts/m74g_1014_v3.py',{'features','independent_features'},globals());model();assert pin(G/'lm27.npy')['sha256']==old['table']['sha256']
 dump('READABILITY1217',dict(status='PASS',rule=old['rule_sha256'],table=pin(G/'lm27.npy'),training=[pin(G/f'books/TRAIN{b}.txt')for b in(11,84)],code=[pin(ROOT/'scripts/fs1076_readability.py'),pin(ROOT/'scripts/m74g_1014_v3.py')],no_new_training=True))
def score(pt):
 if _MODEL is None:prepare()
 a=features(pt);b=independent_features(pt)
 for k in a:
  if type(a[k])is bool:assert a[k]==b[k]
  else:assert abs(a[k]-b[k])<1e-7,(k,a[k],b[k])
 return a
