"""Load only predecessor generator definitions; shared action-list dependency encoding308.actions."""
import ast,random,itertools,types
from pathlib import Path
P=Path(__file__).resolve().parent.parent/'equality_crib_sat_rung_20261029'
def extract(path,names,scope):
 tree=ast.parse(path.read_text()); nodes=[x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name in names];assert {x.name for x in nodes}==set(names)
 exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),scope)
dep={'itertools':itertools};extract(P/'encoding308.py',{'actions'},dep)
scope={'random':random,'enc':types.SimpleNamespace(actions=dep['actions'])};extract(P/'experiment.py',{'cribmap','make'},scope)
def export(n,l,seed):
 base,key,_,_=scope['make'](n,2,l,seed)
 return {'deck':key['deck'],'actions':key['actions'],'words':base['words'],'reads':base['reads'],'shuffle':base['shuffle'],'cribs':scope['cribmap'](l)}
