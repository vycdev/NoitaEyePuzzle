"""Task-local1019 adapter names; no imports write to historical outputs."""
from ss1062_common import *
import functools, resource, select
import datetime
OPEN=[24,24,24,5,9,5,20,20,20]
ALPH={27:'abcdefghijklmnopqrstuvwxyz ',30:'abcdefghijklmnopqrstuvwxyzäöå '}
PG=G
canon=lambda x:json.dumps(x,sort_keys=True,separators=(',',':'))
def load_module(path,name):
    import types
    mod=types.ModuleType(name);mod.__file__=str(path);exec(Path(path).read_text(),mod.__dict__);return mod

def encode995(p):
    d=[p['n'],p['a'],len(p['ct']),p['cap'],p['limit'],p['en'],p['variant'],p['seed'],0]
    for v in p['domains']:d += [len(v),*v]
    d+=p['q']
    for c,r in zip(p['ct'],p['cr']):d += [len(c),len(r),*c,*r]
    return ' '.join(map(str,d))+'\n'
