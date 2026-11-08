"""Unchanged A27v3 diagnostic; gate null acceptance instead requires UNSAT."""
import ast,collections,math
from m1r1210_bp_common import *
import numpy as np
ABC='abcdefghijklmnopqrstuvwxyz '
_MODEL=None
def model():
    global _MODEL
    if _MODEL is None:
        texts=[(BULK/f'assets/TRAIN{b}.txt').read_text() for b in [11,84]]
        counts=collections.Counter(w for s in texts for w in s.split())
        pairs=collections.Counter((a,b) for s in texts for a,b in zip(s.split(),s.split()[1:]))
        _MODEL=dict(counts=counts,pairs=pairs,total=sum(counts.values()),V=len(counts),
           lp=np.load(BULK/'assets/lm27.npy'),base=dict(ngram_floor=-2007.5453470565105,word_ceiling=2076.646370214399),
           rule=dict(alpha=1,llr_floor=-2.5039815487179156,repeat_ceiling=.07380952380952381,ascending_ceiling=.6561797752808989))
    return _MODEL
nodes=[n for n in ast.parse((ROOT/'scripts/m74g_1014_v3.py').read_text()).body if isinstance(n,ast.FunctionDef) and n.name in ['features','independent_features']]
exec(compile(ast.Module(body=nodes,type_ignores=[]),'frozen_A27v3','exec'),globals())
def score(pt):
    a=features(pt);b=independent_features(pt)
    assert all(abs(a[k]-b[k])<1e-7 for k in a)
    return a

def prepare():
 (G/'assets').mkdir(exist_ok=True)
 rows=[]
 for n in ['TRAIN11.txt','TRAIN84.txt','lm27.npy']:
  src=ROOT/'generated/m105_1200/assets'/n;dst=G/'assets'/n;shutil.copyfile(src,dst);assert pin(src)['sha256']==pin(dst)['sha256'];rows.append(dict(source=pin(src),copy=pin(dst)))
 old=read(ROOT/'results/free_select_1076_20261105/SCORER1076.json');assert pin(G/'assets/lm27.npy')['sha256']==old['table']['sha256']
 dump('READABILITY1206',dict(rule_sha256=RULE,table=pin(G/'assets/lm27.npy'),assets=rows,report_only=True,unchanged_implementation=pin(ROOT/'scripts/m74g_1014_v3.py')))
