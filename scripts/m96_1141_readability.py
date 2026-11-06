"""Rebuild unchangedA27v3 report from its exact public training books."""
from m96_1141_common import *
import numpy as np
_MODEL=None
defs(ROOT/'scripts/fs1076_readability.py',{'model'},globals())
defs(ROOT/'scripts/m74g_1014_v3.py',{'features','independent_features'},globals())
def prepare():
    global _MODEL
    _MODEL=None;model();old=read(ROOT/'results/free_select_1076_20261105/SCORER1076.json');assert pin(G/'lm27.npy')['sha256']==old['table']['sha256']
    text=(G/'books/TRAIN11.txt').read_text();off=[sum(L[:i]) for i in range(9)];pt=[[ABC.index(c) for c in text[1000+o:1000+o+n]] for o,n in zip(off,L)];a=features(pt);b=independent_features(pt)
    assert all(abs(a[k]-b[k])<1e-7 and abs(a[k]-old['control'][k])<1e-7 for k in a)
    write(R/'READABILITY1141.json',dict(status='PASS',frozen_A27_v3_rule_sha256=old['rule_sha256'],table=pin(G/'lm27.npy'),training=[pin(G/f'books/TRAIN{b}.txt') for b in [11,84]],control=a,independent=b,report_only=True,selector1076='Pinned but unused: mechanical-key lexicographic selection was fixed before plants. No LMfit or score pruning.'))
if __name__=='__main__':prepare()
