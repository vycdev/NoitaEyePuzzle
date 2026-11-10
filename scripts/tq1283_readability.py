"""Unchanged English A27v3 check, plus its explicitly limited FI diagnostic."""
from tq1283_common import *
import numpy as np, urllib.request
_MODEL=None
defs(ROOT/'scripts/fs1076_readability.py',{'model'},globals())
defs(ROOT/'scripts/m74g_1014_v3.py',{'features','independent_features'},globals())
def prepare():
    old=read(ROOT/'results/marathon84_1073_20261105/SCORER1073.json');sources=[]
    for row in old['training']:
        bid=row['book'];dest=G/f'books/TRAIN{bid}.txt';src=ROOT/row['pin']['path']
        if src.exists() and pin(src)['sha256']==row['pin']['sha256']:dest.write_bytes(src.read_bytes())
        elif not dest.exists():
            raw=urllib.request.urlopen(f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt',timeout=40).read().decode('utf-8-sig')
            lo=re.search(r'\*\*\* START OF .*?\*\*\*',raw);hi=re.search(r'\*\*\* END OF .*?\*\*\*',raw);assert lo and hi
            dest.write_text(' '.join(re.sub('[^a-z]+',' ',raw[lo.end():hi.start()].lower()).split()))
        assert pin(dest)['sha256']==row['pin']['sha256'],'FROZEN_READABILITY_SOURCE_CHANGED'
        sources.append(pin(dest))
    model();assert pin(G/'lm27.npy')['sha256']==old['table']['sha256']
    dump('READABILITY',dict(status='PINNED_EN_A27_V3',rule_source=pin(ROOT/'scripts/m74g_1014_v3.py'),table=pin(G/'lm27.npy'),training=sources,FI_limit='Requested v4 selected zero usable rules and is ready:false. A27v3 on accent-folded FI is diagnostic only, not a validated FI readable-null criterion.',requested_v4_note=pin(ROOT/'notes/FINNISH_READABILITY_V4_20261102.md')))
def score(pt):
    if _MODEL is None:prepare()
    x=features(pt);y=independent_features(pt)
    assert all(abs(x[k]-y[k])<1e-7 for k in x)
    return x
if __name__=='__main__':prepare()
