"""A27v3unchanged and report-only; task-local training/table artifacts."""
from m98_1158_common import *
import numpy as np
_MODEL=None
defs(ROOT/'scripts/fs1076_readability.py',{'model'},globals())
defs(ROOT/'scripts/m74g_1014_v3.py',{'features','independent_features'},globals())
def prepare():
    old=read(ROOT/'results/free_select_1076_20261105/SCORER1076.json')
    for bid in (11,84):
        src=ROOT/f'generated/sd1151/books/TRAIN{bid}.txt';dst=G/f'books/TRAIN{bid}.txt';dst.write_bytes(src.read_bytes())
    model();assert pin(G/'lm27.npy')['sha256']==old['table']['sha256']
    text=(G/'books/TRAIN11.txt').read_text();off=list(itertools.accumulate([0]+L));pt=[[ABC.index(c) for c in text[1000+off[b]:1000+off[b]+n]] for b,n in enumerate(L)]
    a=features(pt);b=independent_features(pt);assert all(abs(a[k]-b[k])<1e-7 and abs(a[k]-old['control'][k])<1e-7 for k in a)
    write(R/'READABILITY1158.json',dict(status='PASS',rule_sha256=old['rule_sha256'],table=pin(G/'lm27.npy'),control=a,report_only=True))
def score(pt):
    a=features(pt);b=independent_features(pt);assert all(abs(a[k]-b[k])<1e-7 for k in a);return a
if __name__=='__main__':prepare()
