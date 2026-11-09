"""Exactly pinned A27v3 report-only scorer, using read-only lane1 training."""
from m109_1222_common import *
import numpy as np
_MODEL=None
defs(ROOT/'scripts/fs1076_readability.py',{'model'},globals())
defs(ROOT/'scripts/m74g_1014_v3.py',{'features','independent_features'},globals())
def prepare():
 old=read(ROOT/'results/skelr_1205_20261108/READABILITY1205.json')
 for b,expected in zip((11,84),old['training']):
  src=Path('/Users/vycdev/code/NoitaEyePuzzle')/expected['path'];dst=G/f'books/TRAIN{b}.txt';assert pin(src)['sha256']==expected['sha256'];shutil.copyfile(src,dst)
 model();assert pin(G/'lm27.npy')['sha256']==old['table']['sha256'];dump('READABILITY1222',dict(utc=utc(),status='PASS',rule=old['rule_sha256'],table=pin(G/'lm27.npy'),training=[pin(G/f'books/TRAIN{b}.txt')for b in(11,84)],no_new_thresholds=True))
def score(pt):
 if _MODEL is None:prepare()
 a=features(pt);b=independent_features(pt)
 for k in a:
  if isinstance(a[k],bool):assert a[k]==b[k]
  else:assert abs(a[k]-b[k])<1e-7
 return a
