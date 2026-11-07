"""Frozen1065 synthetic prose geometry and1164copy-preserving nulls."""
from em1170_common import *
import copy,ctypes,numpy as np
COPIES=[(i,54+3*i,j,54+3*j,34) for i,j in itertools.combinations(range(3),2)]+[(i,50+2*(i-3),j,50+2*(j-3),34) for i,j in itertools.combinations(range(3,9),2)]
defs(ROOT/'scripts/rt1065_controls.py',{'opening','lcp','plaintext'},globals());TREE=[(i,j,opening(i,j)) for i,j in itertools.combinations(range(9),2)];MASK=[True]*24+[False]*4+[True]*4+[False]*4+[True]*13
defs(ROOT/'scripts/rt1065_screen.py',{'independent_detect'},globals());defs(ROOT/'scripts/sd1151_common.py',{'union_geometry'},globals());defs(ROOT/'scripts/cm1164_inputs.py',{'pattern','random_packet','parent_null'},globals())
def generate(stage):
 base=1170100000 if stage=='ladder' else 1170400000;nb=1170150000 if stage=='ladder' else 1170450000;count=2 if stage=='ladder' else 4
 books=[b for b in read(R/'SOURCES1170.json')['books'] if b['role']=='plant'];rows=[]
 for case in range(count):
  seed=base+case;book=books[case+(0 if stage=='ladder' else 2)];corpus=(ROOT/book['normalized']['path']).read_text();pt,windows=plaintext(seed,corpus);key=draw(seed);ct=emit(key,pt);verify(key,pt,ct)
  ap=G/f'answers/{stage}{case}.json';ip=G/f'inputs/{stage}{case}.json';write(ap,dict(seed=seed,book=book['book'],key=key,plaintext=pt,windows=windows));write(ip,dict(ciphertext=ct));null=parent_null(ct,nb+case);np=G/f'inputs/{stage}{case}_null.json';write(np,null)
  assert plaintext(seed,corpus)==(pt,windows) and draw(seed)==key and parent_null(ct,nb+case)==null
  rows.append(dict(case=case,seed=seed,null_seed=nb+case,book=book['book'],input=pin(ip),answer=pin(ap),null=pin(np),null_status=null['status'],seed_replay=True))
 write(R/f'{stage.upper()}_INPUT_SEAL1170.json',dict(rows=rows,before_solving=True,procedural_separation='Solver receives only ciphertext and rung-authorized naming or crib. Separate answer files in same executor workspace; no claim of independent evaluator or technical blindness.'))
if __name__=='__main__':
 if sys.argv[1]=='build':subprocess.run(['clang++','-std=c++17','-O2','-dynamiclib','scripts/rt1065_native.cpp','-o',str(G/'independent.dylib')],check=True)
 else:generate(sys.argv[1])
