from b2_repair941_common import *
t=time.monotonic();stage('1_START')
freeze=dict(repair_sha256=sha(R/'REPAIR.md'),error_bound_sha256=sha(R/'ERROR_BOUND.md'),source918_sha256=sha(ROOT/D918/'search918.cpp'))
write(R/'REPAIR_FREEZE.json',freeze)
source=(ROOT/D918/'search918.cpp').read_text()
for mode in ('R_OFF','R_MARGIN'):
 s=source.replace('// B2 ciphertext-only',f'// Step941 {mode}; frozen final callback unchanged.\n// B2 ciphertext-only')
 a='if(wordcost>ceiling904+1e-9){wordprunes904++;return false;}'
 b='if(score<bound)return false;'
 assert s.count(a)==s.count(b)==1
 s=s.replace(a,'/* R_OFF: complete-text oracle alone checks word cost. */' if mode=='R_OFF' else 'if(wordcost>nextafter(ceiling904+0.001,INFINITY)){wordprunes904++;return false;}')
 s=s.replace(b,'/* R_OFF: complete-text oracle alone checks floor. */' if mode=='R_OFF' else 'if(score<nextafter(bound-1e-5,-INFINITY))return false;')
 p=R/f'search941_{mode}.cpp';p.write_text(s)
 subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(p),'-o',str(G/f'{mode}.dylib')],check=True)
subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/'scripts/b2_redteam937_independent.cpp'),'-o',str(G/'independent941.dylib')],check=True)
write(R/'BUILD.json',dict(freeze=freeze,files={str(p.relative_to(ROOT)):sha(p) for p in [R/'search941_R_OFF.cpp',R/'search941_R_MARGIN.cpp',G/'R_OFF.dylib',G/'R_MARGIN.dylib',G/'independent941.dylib']}))
charge('1_build_two_repairs_independent',time.monotonic()-t);stage('1_CHECKPOINT')
