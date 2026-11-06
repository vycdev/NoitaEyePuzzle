"""Unchanged A27 v3, pure extracted functions; no protected job access."""
from fd1145_common import *
import numpy as np
_MODEL=None
defs(ROOT/'scripts/fs1076_readability.py',{'model'},globals())
defs(ROOT/'scripts/m74g_1014_v3.py',{'features','independent_features'},globals())
def prepare():
 global _MODEL
 clock('stage5_readability_before')
 for bid in [11,84]:
  src=ROOT.with_name('NoitaEyePuzzle')/f'generated/fs1076/books/TRAIN{bid}.txt';(G/f'books/TRAIN{bid}.txt').write_bytes(src.read_bytes())
 _MODEL=None;model();old=read(ROOT/'results/free_select_1076_20261105/SCORER1076.json');assert sha(G/'lm27.npy')==old['table']['sha256']
 txt=(G/'books/TRAIN11.txt').read_text();pt=[[ABC.index(c) for c in txt[1000+sum(L[:b]):1000+sum(L[:b])+n]] for b,n in enumerate(L)];a=features(pt);b=independent_features(pt);assert all(abs(a[k]-b[k])<1e-7 and abs(a[k]-old['control'][k])<1e-7 for k in a)
 write(R/'READABILITY1145.json',dict(status='PASS',rule_sha256=old['rule_sha256'],table=pin(G/'lm27.npy'),training=[pin(G/f'books/TRAIN{bid}.txt') for bid in [11,84]],control=a,independent=b,report_only=True,implementation='Extract only pure model from1076and feature functions from1014; the latter original model is never imported/executed.'))
 clock('stage5_readability_complete')
def assess(pt):
 a=features(pt);b=independent_features(pt);assert all(abs(a[k]-b[k])<1e-7 for k in a);return a
if __name__=='__main__':prepare()
