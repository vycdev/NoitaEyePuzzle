"""Post-seal extraction of unchanged795 classes; no runner main is executed.

The two-body comparison passes source=False and applies the independently
specified source observer to projections. It does NOT audit nine-body source CNF.
k1 is unsupported and never relabelled as an empty historical fibre.
"""
import ast,itertools,math
from pathlib import Path
from functools import lru_cache
H=Path(__file__).resolve().parents[1]/'delayed_rung_reissue_20261101'
def segment(path,name,kind=ast.ClassDef):
 s=Path(path).read_text();r=ast.parse(s);q=next(x for x in r.body if isinstance(x,kind) and x.name==name);return ast.get_source_segment(s,q)
ns={};exec((H/'direct795.py').read_text(),ns)
direct=type('Direct',(),dict(Model=ns['Model']))
def extract(path,classname,function=None):
 s=segment(path,classname)
 if function:
  q=next(v for v in ast.parse(s).body[0].body if isinstance(v,ast.FunctionDef) and v.name==function)
  return ast.get_source_segment(s,q)
 return s
bn={'itertools':itertools,'lru_cache':lru_cache};exec(segment(H/'laws795.py','banks',ast.FunctionDef),bn)
ss={};exec(extract(H/'encoder_template795.py','Encoding','source'),ss)
space=dict(direct=direct,flatten=lambda rows:[x for row in rows for x in row],itertools=itertools,banks=bn['banks'],source_support=ss['source'])
exec(segment(H/'cnf_model795.py','Encoding'),space);Encoding=space['Encoding']
co=dict(extract=extract,D=H,itertools=itertools);exec(segment(H/'cnf_model795.py','compiler',ast.FunctionDef),co)
CNF=co['compiler']('g3')
def project(p,cipher):
 if p['k']!=2:raise ValueError('UNCHANGED795_UNSUPPORTED_K1')
 E=Encoding(dict(params=p,ciphertext=[list(row) for row in cipher]),source=False);C=CNF(E.model);C.sync();found=set();raw=0
 try:
  from observer799 import probability
  while C.solver.solve():
   model=set(C.solver.get_model());pt=tuple(tuple(C.value(model,x) for x in row) for row in E.P);raw+=1
   if probability(p,pt)>0:found.add(pt)
   C.solver.add_clause([-C.lit(x.index,v) for row,t in zip(E.P,pt) for x,v in zip(row,t)])
  return found,raw
 finally:C.solver.delete()
