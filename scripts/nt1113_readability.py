"""Unchanged A27 v3 card, rebuilt from its pinned calibration books only."""
from nt1113_common import *
import numpy as np
_MODEL=None
defs(ROOT/'scripts/fs1076_readability.py',{'model'},globals())
defs(ROOT/'scripts/m74g_1014_v3.py',{'features','independent_features'},globals())
def prepare():
 old=read(ROOT/'results/marathon84_1073_20261105/SCORER1073.json')
 for r in old['training']:
  src=locate(r['pin']['path']);assert sha(src)==r['pin']['sha256'];shutil.copyfile(src,G/f"books/TRAIN{r['book']}.txt")
 model();assert sha(G/'lm27.npy')==old['table']['sha256']
 text=(G/'books/TRAIN11.txt').read_text();pt=[[ABC.index(c)for c in text[1000+sum(L[:b]):1000+sum(L[:b+1])]]for b in range(9)]
 a=features(pt);b=independent_features(pt);assert all(abs(a[k]-b[k])<1e-7 and abs(a[k]-old['control'][k])<1e-7 for k in a)
 write(R/'READABILITY1113.json',dict(status='PASS',rule_sha256=V3_SHA,reference=pin(ROOT/'results/free_select_1076_20261105/SCORER1076.json'),table=pin(G/'lm27.npy'),control=a,independent=b,training=old['training'],report_only=True))
