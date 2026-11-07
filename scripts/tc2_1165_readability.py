"""Unchanged A27 v3, report only after complete legal puzzle witnesses."""
from tc2_1165_common import *
import numpy as np
import shutil
_MODEL=None
defs('scripts/fs1076_readability.py',['model'],globals())
defs('scripts/m74g_1014_v3.py',['features','independent_features'],globals())

def prepare():
    old=read(ROOT/'results/marathon84_1073_20261105/SCORER1073.json')
    for row in old['training']:
        src=ROOT/row['pin']['path']
        if not src.exists():src=Path('/Users/vycdev/code/NoitaEyePuzzle')/row['pin']['path']
        assert src.stat().st_size==row['pin']['bytes'] and hashlib.sha256(src.read_bytes()).hexdigest()==row['pin']['sha256']
        shutil.copyfile(src,G/f'books/TRAIN{row["book"]}.txt')
    model();assert pin(G/'lm27.npy')['sha256']==old['table']['sha256']
    text=(G/'books/TRAIN11.txt').read_text();pt=[[ABC.index(c) for c in text[1000+sum(L[:b]):1000+sum(L[:b+1])]] for b in range(9)]
    x=features(pt);y=independent_features(pt)
    assert all(abs(x[k]-y[k])<1e-7 and abs(x[k]-old['control'][k])<1e-7 for k in x)
    write(R/'READABILITY1165.json',dict(status='PASS',report_only=True,never_guides_search=True,training=old['training'],table=pin(G/'lm27.npy'),equations=pin(ROOT/'scripts/m74g_1014_v3.py'),implementation=pin(Path(__file__)),control=x,independent=y))

def score(pt):
    x=features(pt);y=independent_features(pt)
    assert all(abs(x[k]-y[k])<1e-7 for k in x)
    return x

if __name__=='__main__':prepare()
