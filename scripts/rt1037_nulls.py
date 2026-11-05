"""Explicitly shared959/947 structural null law on synthetic parents only."""
from rt1037_common import *
from rt1037_sources import LENGTHS
import ast
import collections
import ctypes as C
import itertools

OFF=[sum(LENGTHS[:i]) for i in range(9)]
OPEN=[24,24,24,5,9,5,20,20,20]
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def lcp(a,b):
    return next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))

def api():
    # Whitelisted pure definitions only: no original common module, run(),
    # Eye packet access, or task-controller top-level initialization executes.
    original=ROOT/'scripts/efrt959_nulls.py'
    tree=ast.parse(original.read_text())
    names={'pattern','equivalent','independent_blocks','masks','certificate','Hit','arr','library','native_blocks','generate'}
    definitions=[x for x in tree.body if isinstance(x,(ast.FunctionDef,ast.ClassDef)) and x.name in names]
    ns=dict(C=C,collections=collections,itertools=itertools,LENGTHS=LENGTHS,OFF=OFF,OPEN=OPEN,
            digest=digest,lcp=lcp,G=G)
    exec(compile(ast.Module(body=definitions,type_ignores=[]),str(original),'exec'),ns)
    return ns

def build():
    subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',
                    str(ROOT/'scripts/rt1037_null_kernel.cpp'),str(ROOT/'scripts/rt1037_null_detect.cpp'),
                    '-o',str(G/'null_947.dylib')],check=True)

def generate(parent,seed):
    ns=api();hits=ns['native_blocks'](parent,'947')
    independent=ns['independent_blocks'](parent)
    assert hits==independent,'synthetic structural-null detector disagreement'
    null,cert=ns['generate'](parent,seed,'947',hits)
    assert cert['label']=='NULL_CERTIFIED',cert
    return null,cert
