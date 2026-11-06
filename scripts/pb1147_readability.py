"""Unchanged A27v3 report only, exact public training copied read-only."""
from pb1147_common import *
import numpy as np
_MODEL=None
defs(ROOT/'scripts/fs1076_readability.py',{'model'},globals())
defs(ROOT/'scripts/m74g_1014_v3.py',{'features','independent_features'},globals())
def prepare():
    import shutil
    for bid in [11,84]:
        src=ROOT/f'generated/pd1143/books/TRAIN{bid}.txt';shutil.copyfile(src,G/f'books/TRAIN{bid}.txt')
    model();expected=read(ROOT/'results/phasedrive_1143_20261106/READABILITY1143.json');assert pin(G/'lm27.npy')['sha256']==expected['table']['sha256']
    text=(G/'books/TRAIN11.txt').read_text();off=[sum(L[:i]) for i in range(9)];pt=[[ABC.index(c) for c in text[1000+o:1000+o+n]] for o,n in zip(off,L)];a=features(pt);b=independent_features(pt);assert all(abs(a[k]-b[k])<1e-7 and abs(a[k]-expected['control'][k])<1e-7 for k in a)
    write(R/'READABILITY1147.json',dict(status='PASS',rule_sha256=expected['frozen_A27_v3_rule_sha256'],table=pin(G/'lm27.npy'),control=a,independent=b,report_only=True))
if __name__=='__main__':prepare()
