"""Only frozen producer fixture definitions and action choice ordering."""
import ast,itertools,random,types
from pathlib import Path
P=Path('/Users/vycdev/code/NoitaEyePuzzle/results/equality_crib_sat_rung_v2_20261029')
def extract(path,names,scope):
 tree=ast.parse(path.read_text()); nodes=[x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name in names]
 assert {x.name for x in nodes}==set(names)
 exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),scope)
dep={'itertools':itertools};extract(P/'encoding308.py',{'actions'},dep)
scope={'random':random,'enc':types.SimpleNamespace(actions=dep['actions'])};extract(P/'experiment.py',{'cribmap','make'},scope)
def make(n,A,l,seed):return scope['make'](n,A,l,seed)
