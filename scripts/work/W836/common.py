"""Use W821's input and physical checks, redirecting its temporary area before import."""
import json
import random
import sys
import types
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
GEN = ROOT / 'generated/work_W836'
OUT = ROOT / 'results/work/W836'
for path in GEN, OUT:
    path.mkdir(exist_ok=True, parents=True)


def previous(name):
    path = HERE.parent / 'W821' / (name+'.py')
    src = path.read_text().replace('work_W821','work_W836').replace('results/work/W821','results/work/W836')
    src = src.replace('(821,) + parts','(836,) + parts')
    mod = types.ModuleType(name)
    sys.modules[name] = mod
    mod.__file__ = str(path)
    exec(compile(src, str(path), 'exec'), mod.__dict__)
    return mod


core = previous('core')
tiny = previous('tiny')
practice = previous('practice')
run = previous('run')
relax = previous('relax')
assert core.GEN == GEN == core.old.GEN == core.L.GEN and core.OUT == OUT
from core import L, IDS, old, base, keyed, prepare, fmt, invoke, save, digest, clock, rng
assert rng('x').random() == random.Random('836/x').random()
ROUTES = ('records', 'boolean')


def read(file):
    return json.loads((OUT/(file+'.json')).read_text())


def cuts(c,w,rule):
    z = w[c.frame:]
    ks = relax.free(c,z,'Z+' if rule else 'ZV',2)
    assert ks == [0]+[(c.A if z.index(g)<t-1 else (c.tape[t] if rule else 0))
                       for t,g in enumerate(z[:-1],1)]
    return ks


def check(c,w,ys,ks,wit):
    assert relax.feasible(c,ys,ks,wit[0],wit[1:],w)
