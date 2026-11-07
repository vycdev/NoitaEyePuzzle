"""Unchanged1170source/encrypter/null law in owned synthetic storage."""
from em1173_common import *
import copy,ctypes,numpy as np
COPIES=[(i,54+3*i,j,54+3*j,34) for i,j in itertools.combinations(range(3),2)]+[(i,50+2*(i-3),j,50+2*(j-3),34) for i,j in itertools.combinations(range(3,9),2)]
defs(ROOT/'scripts/rt1065_controls.py',{'opening','lcp','plaintext'},globals());TREE=[(i,j,opening(i,j)) for i,j in itertools.combinations(range(9),2)];MASK=[True]*24+[False]*4+[True]*4+[False]*4+[True]*13
defs(ROOT/'scripts/rt1065_screen.py',{'independent_detect'},globals());defs(ROOT/'scripts/sd1151_common.py',{'union_geometry'},globals());defs(ROOT/'scripts/cm1164_inputs.py',{'pattern','random_packet','parent_null'},globals())
def generate(stage):
 base=1173100000 if stage=='ladder' else 1173400000;nb=1173150000 if stage=='ladder' else 1173450000;count=2 if stage=='ladder' else 4;books=read(R/'SOURCES1173.json')['books'];rows=[]
 (G/'independent.dylib').write_bytes((ROOT/'generated/em1170/independent.dylib').read_bytes())
 for case in range(count):
  seed=base+case;book=books[case+(0 if stage=='ladder' else 2)];corpus=(ROOT/book['normalized']['path']).read_text();pt,windows=plaintext(seed,corpus);key=draw(seed);ct=emit(key,pt);verify(key,pt,ct)
  ap=G/f'answers/{stage}{case}.json';ip=G/f'inputs/{stage}{case}.json';write(ap,dict(seed=seed,book=book['book'],key=key,plaintext=pt,windows=windows));write(ip,dict(ciphertext=ct));null=parent_null(ct,nb+case);np=G/f'inputs/{stage}{case}_null.json';write(np,null);assert plaintext(seed,corpus)==(pt,windows) and draw(seed)==key and parent_null(ct,nb+case)==null
  rows.append(dict(case=case,seed=seed,null_seed=nb+case,book=book['book'],input=pin(ip),answer=pin(ap),null=pin(np),null_status=null['status'],seed_replay=True))
 write(R/f'{stage.upper()}_INPUT_SEAL1173.json',dict(rows=rows,before_solving=True,procedural_separation='Input-only proposals; separately stored answers used to export authorized cribs and grade sealed outputs. Same executor; no technical or independent-evaluator blindness claim.'))
if __name__=='__main__':generate(sys.argv[1])
