"""Unchanged1076 null law; separate exact parent-text containment check."""
from bf1080_common import *
import numpy as np
ctypes=C;COPIES=[]
defs(ROOT/'scripts/m81_1054_nulls.py',{'Hit','arr','null'},globals())
_null=null
defs(ROOT/'scripts/rt1065_screen.py',{'independent_detect'},globals())
def make_null(parent,seed):
 child,cert=_null(parent,seed)
 if not(G/'independent.dylib').exists():subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/'scripts/rt1065_native.cpp'),'-o',str(G/'independent.dylib')],check=True)
 a=independent_detect(parent);b=independent_detect(child);geom=lambda z:[{k:r[k]for k in ['i','j','s','t','u','v','n']}for r in z]
 cert['independent_detected_geometry_unchanged']=geom(a)==geom(b)
 cert['all_original_isomorphs_preserved']=all(pattern(child[h['i']][h['s']:h['t']])==pattern(child[h['j']][h['u']:h['v']])for h in a)
 cert['original_windows']=len(a);cert['child_windows']=len(b);assert cert['all_original_isomorphs_preserved']
 return child,cert
