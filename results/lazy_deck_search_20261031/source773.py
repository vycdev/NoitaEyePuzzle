"""Finished-decode checks only. The shim exposes tree, no plant or key factory."""
from common773 import *
def tree(text):return [next((t for t,(a,b) in enumerate(zip(text[i],text[j])) if a!=b),min(len(text[i]),len(text[j]))) for i in range(len(text)) for j in range(i+1,len(text))]
_probability=None
def probability(p,text):
 global _probability
 if _probability is None:
  shim=types.ModuleType('common');shim.load=lambda path,name:types.SimpleNamespace(tree=tree);sys.modules['common']=shim
  load('source_bounds',OLD/'generated/code/source_bounds.py')
  _probability=load('source_probability773',OLD/'generated/code/source_probability.py').probability
 return _probability(p,text)
