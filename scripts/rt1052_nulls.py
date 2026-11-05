"""Frozen1040 structural-null law; definitions only, all artifacts task-owned."""
from rt1052_common import *
from rt1052_sources import lcp
import ast,ctypes as C,collections
def make_null(parent,seed):
    ns=dict(ROOT=ROOT,G=G,L=L,SHAPE=OPEN,C=C,collections=collections,itertools=itertools,lcp=lcp,subprocess=subprocess,pin=pin)
    def load(path,names):
        tree=ast.parse(Path(path).read_text());nodes=[n for n in tree.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))and n.name in names];exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),ns)
    load(ROOT/'scripts/rt1023_nulls.py',{'Hit','arr','pattern'});ns['ctx']=dict(ns)
    tree=ast.parse((ROOT/'scripts/gr1029_helpers.py').read_text());node=next(n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name=='make_null')
    source=ast.unparse(node).replace('null1029.dylib','null1052.dylib')
    # Matching preserves the parent's observed label set, even if one of83
    # legal cards happened not to appear in a synthetic packet.
    source=source.replace('set(cf) == set(range(83))','set(cf) == set(flat)')
    exec(compile(source,'relocated1040_null','exec'),ns)
    return ns['make_null'](parent,seed)
