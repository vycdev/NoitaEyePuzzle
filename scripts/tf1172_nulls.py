"""Owned strict parent-null adapter, unchanged1084law and detector."""
from tf1172_common import *
from tf1172_sources import TREE,fork,lcp
import ast,ctypes,copy,numpy as np,shutil
MASK=[True]*24+[False]*4+[True]*4+[False]*4+[True]*13

def defs(path,names,ns):
 nodes=[n for n in ast.parse(Path(path).read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))and n.name in names];assert {n.name for n in nodes}==set(names);exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),ns)
def pattern(row):
 seen={};return[seen.setdefault(x,len(seen))for x in row]
defs(ROOT/'scripts/rt1065_screen.py',{'independent_detect'},globals())
defs(ROOT/'scripts/m86_1084_nulls.py',{'make_null'},globals())
def strict_null(parent,seed):return make_null(None,parent,seed,truth=None)
def prepare():
 src=ROOT/'generated/m100_1169/independent.dylib';dst=G/'independent.dylib'
 if src.exists():shutil.copyfile(src,dst)
 else:
  cmd=['clang++','-O2','-std=c++17','-dynamiclib',str(ROOT/'scripts/rt1065_native.cpp'),'-o',str(dst)]
  rp=G/'logs/null_detector_build.monitor.json';wrapped=[PY,'-B','scripts/tf1172_limit.py','--native','--cap','120','--memory',str(6*1024**3),'--mode','libproc','--receipt',str(rp),'--',*cmd]
  with (G/'logs/null_detector_build.log').open('w')as f:subprocess.run(wrapped,stdout=f,stderr=subprocess.STDOUT,check=True)
 write(R/'NULL_DETECTOR1172.json',dict(library=pin(dst),source=pin(ROOT/'scripts/rt1065_native.cpp'),regenerate='clang++ -O2 -std=c++17 -dynamiclib scripts/rt1065_native.cpp -o generated/tf1172/independent.dylib',law=pin(ROOT/'scripts/m86_1084_nulls.py'),import_reads_no_eye=True))
if __name__=='__main__':
 if len(sys.argv)==2 and sys.argv[1]=='--prepare':prepare()
 else:
  spec=read(sys.argv[1]);parent=spec['parent'];seed=spec['seed']
  try:
   a,c=strict_null(parent,seed);b,d=strict_null(parent,seed);assert a==b and c==d
   write(sys.argv[2],dict(status='PASS',ciphertext=a,certificate=c,seed_replayed=True))
  except RuntimeError as e:write(sys.argv[2],dict(status='CAPPED',reason=str(e)))
