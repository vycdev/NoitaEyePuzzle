"""Pinned A27 v3 scorer in COPYFREE storage; no changed rule or training."""
from cf1232_common import *
import numpy as np, urllib.request
_MODEL=None
defs(ROOT/'scripts/fs1076_readability.py',{'model'},globals())
defs(ROOT/'scripts/m74g_1014_v3.py',{'features','independent_features'},globals())
def prepare():
    old=read(ROOT/'results/free_select_1076_20261105/SCORER1076.json')
    training=read(ROOT/'results/marathon84_1073_20261105/SCORER1073.json')['training']
    for bid in (11,84):
        expected=next(x['pin']['sha256'] for x in training if x['book']==bid);dst=G/f'books/TRAIN{bid}.txt'
        for stem in ('cj1220','m110_1228','cb1183'):
            src=ROOT/f'generated/{stem}/books/TRAIN{bid}.txt'
            if src.exists() and sha(src.read_bytes())==expected:dst.write_bytes(src.read_bytes());break
        if not dst.exists():
            raw=urllib.request.urlopen(f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt',timeout=30).read().decode('utf-8-sig')
            a=re.search(r'\*\*\* START OF .*?\*\*\*',raw);z=re.search(r'\*\*\* END OF .*?\*\*\*',raw);assert a and z
            dst.write_text(' '.join(re.sub('[^a-z]+',' ',raw[a.end():z.start()].lower()).split()))
        assert sha(dst.read_bytes())==expected
    model();assert pin(G/'lm27.npy')['sha256']==old['table']['sha256']
    dump('READABILITY1232',dict(utc=utc(),rule=pin(ROOT/'results/small_key_longjob_20261102/READABILITY_V3.md'),table=pin(G/'lm27.npy'),training=[pin(G/f'books/TRAIN{b}.txt')for b in(11,84)],unchanged=True))
def score(pt):
    if _MODEL is None:prepare()
    a=features(pt);b=independent_features(pt);assert all(abs(a[k]-b[k])<1e-7 for k in a)
    return a
if __name__=='__main__':prepare()
