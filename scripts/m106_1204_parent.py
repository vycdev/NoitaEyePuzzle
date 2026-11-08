"""1199 structural parent nulls, strengthened to lock all nine first49 blocks."""
from m106_1204_common import *
import copy,ctypes,numpy as np

def defs(path,names,ns):
 nodes=[n for n in ast.parse(Path(path).read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))and n.name in names];assert{n.name for n in nodes}==set(names);exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),ns)
defs(ROOT/'scripts/rt1065_controls.py',{'opening','lcp'},globals())
defs(ROOT/'scripts/rt1065_screen.py',{'independent_detect'},globals())
defs(ROOT/'scripts/cm1164_inputs.py',{'pattern'},globals())
defs(ROOT/'scripts/rg1199_null.py',{'parent_null'},globals())
_original=parent_null
# The original rule locks first49 in E1/W1 and every opening/isomorph span.
# For the gate and Eye, additionally lock all body first49 cells. Loading its
# function source preserves every other constructive/rejection/certificate rule.
src=ast.get_source_segment((ROOT/'scripts/rg1199_null.py').read_text(),next(n for n in ast.parse((ROOT/'scripts/rg1199_null.py').read_text()).body if isinstance(n,ast.FunctionDef)and n.name=='parent_null'))
exec(src.replace('for i in (0,1):','for i in range(9):'),globals())

def build():
 from m106_1204_supervisor import run
 worker_policy('null_detector_build')
 with (G/'logs/build_null.log').open('w')as f:m=run(['/usr/bin/clang++','-O2','-std=c++17','-dynamiclib',str(ROOT/'scripts/m106_1204_nullnative.cpp'),'-o',str(G/'independent.dylib')],120,R/'RESOURCE_build_null.json',stdout=f)
 assert m['reason']=='EXIT'

def selftest():
 # Use the retained full-size contract plant: it has exact public structure,
 # all83labels/no doubles and eighteen copied isomorphs. No Eye import.
 a=read(G/'answers/contract_PFXCOUNT7.json');ct=a['ciphertext'];rows=[]
 for i in range(4):
  x=parent_null(ct,1204047000+i);y=parent_null(ct,1204047000+i);assert x==y and x['status']=='PASS';assert all(p[:49]==q[:49]for p,q in zip(ct,x['ciphertext']));pp=G/f'outputs/parent_control_{i}.json';write(pp,x);rows.append(dict(seed=1204047000+i,certificate=x['certificate'],seed_replayed=True,artifact=pin(pp)))
 dump('PARENT_PREFLIGHT1204',dict(utc=utc(),status='PASS',rows=rows,inherited='1199structuralbuilder',strengthening='All9first49locked,plusopeningforks,detectedisomorphs/borders,perbodyhistogram;>=30changes; no new doubles if parent has none, otherwise parent+2. No output/language conditioning.'))
if __name__=='__main__':
 if len(sys.argv)>1 and sys.argv[1]=='build':build();selftest()
 else:
  x=read(sys.argv[1]);a=parent_null(x['parent'],x['seed']);b=parent_null(x['parent'],x['seed']);assert a==b;write(sys.argv[2],a|dict(seed_replayed=True))
