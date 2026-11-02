"""Copy named reusable code into owned files, recording every adaptation."""
from common871 import *
import subprocess
clock('laws_before')
orig=ROOT/'results/marathon50_20261102';pins=[]
for src,dst in [('metrics868.py','metrics871.py'),('recount868.py','recount871.py'),('codec868.py','codec871.py'),('null868.py','null871.py'),('source868.py','sb871.py')]:
 text=(orig/src).read_text().replace('common868','common871').replace('metrics868','metrics871').replace('observe868.dylib','observe871.dylib').replace('source868.dylib','source871.dylib')
 if src in ('metrics868.py','recount868.py'):
  text=text.replace('cap=100000','cap=None').replace('limit=100000','limit=None').replace('if len(found)>=cap:return cap,False','if cap is not None and len(found)>=cap:return cap,False').replace('if count==limit:stopped=True','if limit is not None and count==limit:stopped=True')
 if src=='metrics868.py':
  text=text.replace("hs=(Hit*10000)();xs=(C.c_int*1027)(*sum(S,[]));n=getattr(LIB,'recount868'if independent else'discover784')(xs,hs,10000);assert n>=0,'detector capacity'", "xs=(C.c_int*1027)(*sum(S,[]));capacity=256\n while True:\n  hs=(Hit*capacity)();n=getattr(LIB,'recount868'if independent else'discover784')(xs,hs,capacity)\n  if n>=0:break\n  capacity*=2")
 (D/dst).write_text(text);pins.append(dict(source=str((orig/src).relative_to(ROOT)),sha256=sha(orig/src),copy=dst))
for src,dst in [('detector868.cpp','detector871.cpp'),('independent868.cpp','independent871.cpp'),('source_native868.cpp','source_native871.cpp')]:
 (D/dst).write_bytes((orig/src).read_bytes());pins.append(dict(source=str((orig/src).relative_to(ROOT)),sha256=sha(orig/src),copy=dst))
p=ROOT/'results/marathon42_20261031/census781.cpp';(D/'census_native871.cpp').write_bytes(p.read_bytes());pins.append(dict(source=str(p.relative_to(ROOT)),sha256=sha(p),copy='census_native871.cpp'))
p=ROOT/'results/k0_lawful_support_parity_20261102/decoder866.py';(D/'decoder871.py').write_bytes(p.read_bytes());pins.append(dict(source=str(p.relative_to(ROOT)),sha256=sha(p),copy='decoder871.py'))
p=ROOT/'results/k0_lawful_support_parity_20261102/keys866.cjs';text=p.read_text().replace("ROOT+'/results/eye_map_source_20261030'","'/Users/vycdev/code/NoitaEyePuzzle/results/eye_map_source_20261030'")
# Expose the exact 866 constructor to a source-free, task-owned batch runner.
text=text.replace('module.exports={order,supports,build}','module.exports={order,supports,build,TC}')
(D/'keys_law871.cjs').write_text(text);pins.append(dict(source=str(p.relative_to(ROOT)),sha256=sha(p),copy='keys_law871.cjs'))
p=ROOT/'results/marathon42_20261031/source781.cjs';text=p.read_text().replace("require('../marathon37_20261030/source743.cjs')","require('./sourcebase871.cjs')")
(D/'anchors871.cjs').write_text(text);pins.append(dict(source=str(p.relative_to(ROOT)),sha256=sha(p),copy='anchors871.cjs'))
subprocess.run(['clang++','-O3','-std=c++17','-shared','-fPIC',str(D/'detector871.cpp'),str(D/'independent871.cpp'),'-o',str(G/'observe871.dylib')],check=True,env=os.environ)
for src,out in [('source_native871.cpp','source871.dylib'),('census_native871.cpp','census871.dylib')]:subprocess.run(['clang++','-O3','-std=c++17','-shared','-fPIC',str(D/src),'-o',str(G/out)],check=True,env=os.environ)
write(D/'REUSE.json',dict(pins=pins,adaptations=['Owned common paths and seed namespace','Uncapped closure counts; adaptive detector/census buffer growth','Exact866 key constructor read-only vendor imports from lane1','781 recipe unchanged except supplied synthetic opening provider','Separate inverse-location decoder866 unchanged']))
