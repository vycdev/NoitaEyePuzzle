"""Pinned structural null law, relocated without predecessor module side effects."""
from sa1055_common import *
import ctypes as C

def make_null(parent,seed):
 ns=dict(ROOT=ROOT,G=G,L=L,SHAPE=OPEN,C=C,collections=collections,itertools=itertools,lcp=lcp,subprocess=subprocess,pin=pin)
 tree=ast.parse((ROOT/'scripts/rt1023_nulls.py').read_text());nodes=[n for n in tree.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))and n.name in {'Hit','arr','pattern'}];exec(compile(ast.Module(body=nodes,type_ignores=[]),'pinned_null_definitions','exec'),ns);ns['ctx']=dict(ns)
 tree=ast.parse((ROOT/'scripts/gr1029_helpers.py').read_text());node=next(n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name=='make_null');source=ast.unparse(node).replace('null1029.dylib','null1055.dylib').replace('set(cf) == set(range(83))','set(cf) == set(flat)');exec(compile(source,'relocated1052structuralnull','exec'),ns);return ns['make_null'](parent,seed)
