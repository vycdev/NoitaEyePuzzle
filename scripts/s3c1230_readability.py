"""Frozen A27v3 report-only judge, task-local public training assets."""
from s3c1230_common import *
import ast
import numpy as np
_MODEL=None
for _row in read(ROOT/'results/contgate_1226_20261109/READABILITY1226.json')['code']:
 assert pin(ROOT/_row['path'])==_row

def defs(path,names,ns):
 nodes=[n for n in ast.parse(Path(path).read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))and n.name in names];assert{n.name for n in nodes}==set(names);exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),ns)
defs(ROOT/'scripts/fs1076_readability.py',{'model'},globals())
defs(ROOT/'scripts/m74g_1014_v3.py',{'features','independent_features'},globals())

def prepare():
 old=read(ROOT/'results/contgate_1226_20261109/READABILITY1226.json');sources=[]
 for row in old['training']:
  p=ROOT/row['path'];assert p.exists(),('Frozen public training asset missing',str(p));assert pin(p)==row
  dest=G/'books'/p.name;dest.write_bytes(p.read_bytes());sources.append(pin(dest))
 oldtab=old['table'];p=ROOT/oldtab['path'];assert p.exists()and pin(p)==oldtab;(G/'lm27.npy').write_bytes(p.read_bytes())
 model();assert pin(G/'lm27.npy')['sha256']==oldtab['sha256'];dump('READABILITY1230',dict(utc=utc(),rule_sha256=old['rule_sha256'],table=pin(G/'lm27.npy'),training=sources,report_only=True,gate_null_rule='AnyfulllegalSATfails; cappedwithoutoutput notUNSAT but containsnooutput.',code=[pin(ROOT/'scripts/fs1076_readability.py'),pin(ROOT/'scripts/m74g_1014_v3.py')]))

def score(pt):
 if _MODEL is None:prepare()
 a=features(pt);b=independent_features(pt);assert all(abs(a[k]-b[k])<1e-7 for k in a);return a
if __name__=='__main__':prepare()
