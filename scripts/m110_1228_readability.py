"""Pinned A27v3 full-output scorer; no fitted thresholds."""
from m110_1228_common import *
import numpy as np
_MODEL=None
defs(ROOT/'scripts/fs1076_readability.py',{'model'},globals())
defs(ROOT/'scripts/m74g_1014_v3.py',{'features','independent_features'},globals())
def prepare():
    old=read(ROOT/'results/marathon109_1222_20261109/READABILITY1222.json')
    for p in old['training']:
        src=ROOT/p['path'];assert all(pin(src)[k]==p[k] for k in ('bytes','sha256'))
        shutil.copyfile(src,G/'books'/src.name)
    model();assert pin(G/'lm27.npy')['sha256']==old['table']['sha256']
    text=(G/'books/TRAIN11.txt').read_text();off=list(itertools.accumulate([0]+L))[:-1]
    pt=[[ABC.index(c) for c in text[1000+o:1000+o+n]] for o,n in zip(off,L)]
    a=features(pt);b=independent_features(pt);assert all(abs(a[k]-b[k])<1e-7 for k in a)
    dump('A27V3_PRECHECK1228',dict(utc=utc(),status='PASS',rule_sha256=old['rule'],training=[pin(G/'books'/Path(p['path']).name) for p in old['training']],table=pin(G/'lm27.npy'),features=a,independent=b,unchanged_thresholds=True))
if __name__=='__main__':setup();prepare()
