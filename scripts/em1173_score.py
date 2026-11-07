from em1173_common import *
import numpy as np
_MODEL=None
defs(ROOT/'scripts/fs1076_readability.py',{'model'},globals());defs(ROOT/'scripts/m74g_1014_v3.py',{'features','independent_features'},globals())
def prepare():
 old=read(ROOT/'results/commute_1164_20261107/READABILITY1164.json');assert old['rule_sha256']=='cc6867808a675554dfbcc516044727363b94fe4041ea63567a3fab7da863dd69'
 for b in (11,84):
  p=ROOT/f'generated/cm1164/books/TRAIN{b}.txt';assert pin(p)['sha256']==next(v['normalized']['sha256'] for v in old['training'] if v['book']==b);(G/f'books/TRAIN{b}.txt').write_bytes(p.read_bytes())
 model();assert pin(G/'lm27.npy')['sha256']==old['table']['sha256'];return old

def score(pt):
 if not (G/'books/TRAIN11.txt').exists():prepare()
 a=features(pt);b=independent_features(pt);assert all(abs(a[k]-b[k])<1e-7 for k in a);return a
