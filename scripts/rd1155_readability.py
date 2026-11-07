"""Pinned A27 v3 report-only scorer, with owned training/table files."""
from rd1155_common import *
import numpy as np
_MODEL=None
defs(ROOT/'scripts/fs1076_readability.py',{'model'},globals())
defs(ROOT/'scripts/m74g_1014_v3.py',{'features','independent_features'},globals())
def prepare():
 old=read(ROOT/'results/famdiv3b_1153_20261106/READABILITY1153.json')
 for bid in [11,84]:
  src=ROOT/f'generated/fd3b_1153/books/TRAIN{bid}.txt';dst=G/f'books/TRAIN{bid}.txt';dst.write_bytes(src.read_bytes())
  assert sha(dst)==next(p['sha256'] for p in old['training'] if f'TRAIN{bid}.txt' in p['path'])
 model();assert sha(G/'lm27.npy')==old['table']['sha256']
 txt=(G/'books/TRAIN11.txt').read_text();pt=[[ABC.index(c) for c in txt[1000+sum(L[:b]):1000+sum(L[:b])+n]] for b,n in enumerate(L)];a=features(pt);b=independent_features(pt)
 assert all(abs(a[k]-b[k])<1e-7 and abs(a[k]-old['control'][k])<1e-7 for k in a)
 write(R/'READABILITY1155.json',dict(status='PASS',rule_sha256=old['rule_sha256'],table=pin(G/'lm27.npy'),training=[pin(G/f'books/TRAIN{bid}.txt') for bid in [11,84]],control=a,independent=b,report_only=True,implementation=pin(Path(__file__))))
def assess(pt):
 a=features(pt);b=independent_features(pt);assert all(abs(a[k]-b[k])<1e-7 for k in a);return a
if __name__=='__main__':prepare()
