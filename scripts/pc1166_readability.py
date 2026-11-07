"""Unchanged A27v3 report only, exact public training copied read-only."""
from pc1166_common import *
import numpy as np
_MODEL=None
defs(ROOT/'scripts/fs1076_readability.py',{'model'},globals())
defs(ROOT/'scripts/m74g_1014_v3.py',{'features','independent_features'},globals())
def prepare():
    import shutil
    expected=read(ROOT/'results/phasedrive_1143_20261106/READABILITY1143.json')
    replaced=pin(G/'lm27.npy') if (G/'lm27.npy').exists() else None
    training=[]
    for bid,ep in zip([11,84],expected['training']):
        src=ROOT.with_name('NoitaEyePuzzle-lane2')/f'generated/pb1147/books/TRAIN{bid}.txt'
        assert pin(src)['sha256']==ep['sha256']
        dest=G/f'books/TRAIN{bid}.txt';shutil.copyfile(src,dest);training.append(pin(dest))
    model();assert pin(G/'lm27.npy')['sha256']==expected['table']['sha256']
    text=(G/'books/TRAIN11.txt').read_text();off=[sum(L[:i]) for i in range(9)];pt=[[ABC.index(c) for c in text[1000+o:1000+o+n]] for o,n in zip(off,L)];a=features(pt);b=independent_features(pt);assert all(abs(a[k]-b[k])<1e-7 and abs(a[k]-expected['control'][k])<1e-7 for k in a)
    write(R/'READABILITY1160.json',dict(status='PASS',training=training,table=pin(G/'lm27.npy'),control=a,independent=b,report_only=True,rule_sha256=expected['frozen_A27_v3_rule_sha256'],replaced_pre_freeze_table=replaced,correction='Fresh public fetch normalization gave a different table. Before any pilot/freeze/Eye, replaced it with SHA-verified exact pinned public11/84 normalizations from read-only lane2. No scoring was done on pilot/Eye with replaced table.'))
if __name__=='__main__':prepare()
