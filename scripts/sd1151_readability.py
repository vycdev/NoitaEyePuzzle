"""Unchanged A27v3 report-only scorer; no long-job source is opened."""
from sd1151_sourcesat import *
import numpy as np
_MODEL=None
for path in ('scripts/fs1076_readability.py','scripts/m74g_1014_v3.py','results/free_select_1076_20261105/SCORER1076.json'):pinned_extra(path)
defs(P/'scripts/fs1076_readability.py',{'model'},globals())
defs(P/'scripts/m74g_1014_v3.py',{'features','independent_features'},globals())
def prepare():
 training();model();old=read(P/'results/free_select_1076_20261105/SCORER1076.json');assert pin(G/'lm27.npy')['sha256']==old['table']['sha256']
 text=(G/'books/TRAIN11.txt').read_text();off=list(itertools.accumulate([0]+L));pt=[[ABC.index(c) for c in text[1000+off[b]:1000+off[b]+n]] for b,n in enumerate(L)];a=features(pt);z=independent_features(pt);assert all(abs(a[k]-z[k])<1e-7 and abs(a[k]-old['control'][k])<1e-7 for k in a)
 write(R/'READABILITY1151.json',dict(status='PASS',rule_sha256=old['rule_sha256'],table=pin(G/'lm27.npy'),control=a,independent=z,report_only=True))
def score(pt):
 a=features(pt);b=independent_features(pt);assert all(abs(a[k]-b[k])<1e-7 for k in a);return a
