"""Unchanged SELECTOR1076 and A27v3; only complete sets can be selected."""
from cb1129_common import *
import numpy as np
_MODEL=None
def locate_exact(rel):
    # Explicit allowlisted selector/readability resources only, never queue copies.
    roots=[ROOT,ROOT.with_name('NoitaEyePuzzle-lane2'),ROOT.with_name('NoitaEyePuzzle-lane3')]
    for root in roots:
        p=root/rel
        if p.is_file():return p
    raise FileNotFoundError(rel)
def model():
    global _MODEL
    if _MODEL is not None:return _MODEL
    sr=read(ROOT/'results/free_select_1076_20261105/SCORER1076.json');tab=locate_exact(sr['table']['path']);assert sha(tab)==sr['table']['sha256']
    texts=[];pins=[]
    # The already copied1076T-only resources are isolated from the long-job copy.
    for b in [11,84]:
        p=locate_exact(f'generated/fs1076/books/TRAIN{b}.txt');texts.append(p.read_text());pins.append(dict(path=str(p),sha256=sha(p),bytes=p.stat().st_size))
    counts=collections.Counter(w for s in texts for w in s.split());pairs=collections.Counter((a,b)for s in texts for a,b in zip(s.split(),s.split()[1:]))
    _MODEL=dict(counts=counts,pairs=pairs,total=sum(counts.values()),V=len(counts),lp=np.load(tab),base=dict(ngram_floor=-2007.5453470565105,word_ceiling=2076.646370214399),rule=dict(alpha=1,llr_floor=-2.5039815487179156,repeat_ceiling=.07380952380952381,ascending_ceiling=.6561797752808989))
    write(G/'language_resource_pins.json',dict(readability_table=dict(path=str(tab),sha256=sha(tab)),training=pins));return _MODEL
defs(ROOT/'scripts/m74g_1014_v3.py',{'features','independent_features'},globals())
_SELECTOR=None
def score(pt):
    global _SELECTOR
    if _SELECTOR is None:
        meta=read(ROOT/'results/free_select_1076_20261105/SELECTOR1076.json');p=locate_exact(meta['table']['path']);assert sha(p)==meta['table']['sha256'];_SELECTOR=np.memmap(p,dtype='<f8',mode='r')
    offsets={};at=0
    for order in range(1,6):offsets[order]=at;at+=27**order
    z=0.
    for row in pt:
        ctx=0
        for t,a in enumerate(row):z+=float(_SELECTOR[offsets[min(t+1,5)]+ctx*27+a]);ctx=(ctx*27+a)%531441
    return z
def select_complete(m,ct,result):
    assert result['status']in ['COMPLETE','EMPTY']
    if not result['keys']:return dict(status='EMPTY',selected=None,readable_candidates=0)
    assert len(result['keys'])==result['canonical_leaves'],'Complete selection must include every canonical leaf'
    winner=None;readable=0
    for key in result['keys']:
        naming=[key['inverse_naming'].index(s)for s in range(m['n'])];pt=decode(m,ct,naming,key['h']);assert pt is not None and encrypt(m,pt,naming,key['h'])==ct
        val=score(pt);f=features(pt);readable+=f['accepted_v3'];tie=(-val,sum(pt,[]),key['inverse_naming'],key['h'])
        if winner is None or tie<winner[0]:winner=(tie,dict(key=key,plaintext=pt,score=val,features=f))
    return dict(status='SELECTED',selected=winner[1],readable_candidates=readable)
