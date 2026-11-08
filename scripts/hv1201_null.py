"""Unchanged1196/1199 structural parent law, isolated owned paths."""
from hv1201_common import *
import copy,ctypes,numpy as np
def defs(path,names):
 nodes=[n for n in ast.parse(Path(path).read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))and n.name in names];exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),globals())
for path,names in [('scripts/rt1065_controls.py',{'opening','lcp'}),('scripts/rt1065_screen.py',{'independent_detect'}),('scripts/cm1164_inputs.py',{'pattern'}),('scripts/rg1199_null.py',{'parent_null'})]:defs(ROOT/path,names)
if __name__=='__main__':
 x=read(sys.argv[1]);a=parent_null(x['parent'],x['seed']);b=parent_null(x['parent'],x['seed']);assert a==b;write(sys.argv[2],a|dict(seed_replayed=True))
