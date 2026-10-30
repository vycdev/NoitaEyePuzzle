"""Check only the allowed historical coefficient equation against new code."""
import ast,math,sys,json
from fractions import Fraction as Q
from pathlib import Path
import audit_route as independent
p=Path(__file__).resolve().parent.parent/'language_prior_rung_c_n7_exhaustive_20261030/run518.py'
tree=ast.parse(p.read_text());fn=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='coefficient')
ns={'math':math,'Q':Q};exec(compile(ast.Module(body=[fn],type_ignores=[]),str(p),'exec'),ns)
checked=0
for k in range(4):
 for nf in range(4):
  for ng in range(4-nf):
   a=independent.tc_mass((k,nf,ng));b=ns['coefficient'](7,100*k+10*nf+ng)
   if a!=b:raise AssertionError((k,nf,ng))
   checked+=1
print(json.dumps({'status':'PASS','coefficient_states':checked,'scope':'exact comparison to shared historical coefficient equations; not independent prior validation'}))
