"""Unchanged1084strict block nulls, with chained known-source certificates."""
from ck1144_solver import *
import ctypes,numpy as np,shutil
defs(ROOT/'scripts/rt1065_screen.py',{'independent_detect'},globals())
def prepare():shutil.copyfile(G/'metrics.dylib',G/'independent.dylib')
def parent_exclusion(d,v,pt,ct):
 seen={};B=M96['bank'](0)
 for p,allowed,atom in dial_constraints(d,v,ct):
  a=pt[atom['body']][atom['clock']];k=(atom['raw']-B[a])%83;item=atom|dict(source_rank=a,required_dial=k)
  if p in seen and seen[p]['required_dial']!=k:return dict(phase=p,conflict=[seen[p],item],all83Pkeys_excluded=True,proof='A shared paid dial would need two different residues after undoing the child own deterministic ciphertext carry. No key or source guess is scored.')
  seen[p]=item
 return None

def strict_null(d,v,ct,seed,truth=None):
 ns=dict(globals(),exclusion=lambda _m,pt,child:parent_exclusion(d,v,pt,child))
 defs(ROOT/'scripts/m86_1084_nulls.py',{'make_null'},ns)
 return ns['make_null'](None,ct,seed,truth=truth)
