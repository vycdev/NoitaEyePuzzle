"""Public W796 inputs with import-time directories redirected into W808."""
import random
import types
from pathlib import Path
import sys
import json
import hashlib

prior = Path('scripts/work/W796')
def load(name, replacements=()):
    path = prior / (name+'.py')
    code = path.read_text()
    for before, after in replacements:
        code = code.replace(before,after)
    mod = types.ModuleType(name)
    exec(compile(code,str(path),'exec'),vars(mod))
    return mod

original_path = sys.path.copy()
c = load('core',[('work_W796','work_W808'),('work/W796','work/W808'),('"W796"', '"W808"')])
sys.path[:] = original_path
ind = load('independent')
assert c.TMP==Path('generated/work_W808').resolve() and c.OUT==Path('results/work/W808')
TMP, OUT, W, BASE, I = c.TMP, c.OUT, c.W, c.BASE, c.I
dump,table=c.m.dump,c.m.table
def seed(*words):
    return random.Random('/'.join(map(str,(808,)+words))).getrandbits(64)
def rng(*words):
    return random.Random(seed(*words))
def digest(path):
    with open(path,'rb') as f:
        h=hashlib.sha256()
        for block in iter(lambda:f.read(1<<20),b''):
            h.update(block)
    return dict(bytes=path.stat().st_size,sha256=h.hexdigest())

def check():
    info=c.checks()
    assert BASE==[ind.rounded(0,k) for k in (9,82)]
    assert [tuple(B.index(x) for x in (66,5)) for B in BASE]==[(66,5),(54,68)]
    assert len({tuple(c.plus(B.index(g),d) for g in I) for B in BASE for d in range(4)})==8
    for name in ['core','independent']:
        p=prior/(name+'.py')
        info['files'][str(p)]=digest(p)['sha256']
    info['bank_tests']=c.m.exhaust()
    dump('checks.json',info)

if __name__=='__main__':
    check()
