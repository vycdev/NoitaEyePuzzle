"""Frozen1065source framing and1164matched-null constructor in owned storage."""
from zs1167_solver import *
import copy,ctypes,numpy as np
COPIES=[(i,54+3*i,j,54+3*j,34) for i,j in itertools.combinations(range(3),2)]+[(i,50+2*(i-3),j,50+2*(j-3),34) for i,j in itertools.combinations(range(3,9),2)]
defs(ROOT/'scripts/rt1065_controls.py',{'opening','lcp','plaintext'},globals());TREE=[(i,j,opening(i,j)) for i,j in itertools.combinations(range(9),2)];MASK=[True]*24+[False]*4+[True]*4+[False]*4+[True]*13
# Execute only named scientific functions, avoiding upstream module side effects.
defs(ROOT/'scripts/rt1065_screen.py',{'independent_detect'},globals());defs(ROOT/'scripts/sd1151_common.py',{'union_geometry'},globals());defs(ROOT/'scripts/cm1164_inputs.py',{'pattern','random_packet','parent_null'},globals())
def generate(stage,models):
 base=1167100000 if stage=='ladder' else 1167400000;nb=1167150000 if stage=='ladder' else 1167450000;count=2 if stage=='ladder' else 4
 books=read(R/'SOURCES1167.json')['books'];rows=[]
 for model in models:
  for case in range(count):
   seed=base+case;book=books[case+(0 if stage=='ladder' else 2)];corpus=(ROOT/book['normalized']['path']).read_text();pt,windows=plaintext(seed,corpus);key=draw(seed,model);ct=emit(key,pt);verify(key,pt,ct)
   ap=G/f'answers/{stage}_{model}{case}.json';ip=G/f'inputs/{stage}_{model}{case}.json';write(ap,dict(seed=seed,book=book['book'],key=key,plaintext=pt,windows=windows));write(ip,dict(ciphertext=ct));null=parent_null(ct,nb+case);np=G/f'inputs/{stage}_{model}{case}_null.json';write(np,null)
   assert null['status']=='PASS',null
   # Exact independent seed replay of source/key and matched parent constructor.
   assert plaintext(seed,corpus)==(pt,windows) and draw(seed,model)==key and parent_null(ct,nb+case)==null
   rows.append(dict(model=model,case=case,seed=seed,null_seed=nb+case,book=book['book'],input=pin(ip),answer=pin(ap),null=pin(np),null_status=null['status'],seed_replay=True))
 sealpath=R/f'{stage.upper()}_INPUT_SEAL1167.json'
 if sealpath.exists():rows=[r for r in read(sealpath)['rows'] if r['model'] not in models]+rows
 write(sealpath,dict(rows=rows,before_solving=True,procedural_separation='Separate input/answer files, same executor; no claim of independent evaluator or technical blindness. Solver process receives only exported ciphertext, selected crib or naming.'))
if __name__=='__main__':
 if sys.argv[1]=='build':subprocess.run(['clang++','-std=c++17','-O2','-dynamiclib','scripts/rt1065_native.cpp','-o',str(G/'independent.dylib')],check=True)
 elif sys.argv[1]=='generate':generate(sys.argv[2],sys.argv[3:])
