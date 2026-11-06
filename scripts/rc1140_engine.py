from rc1140_common import *
from functools import lru_cache
import ctypes as C

def module(path,imports=()):
 ns=dict(globals());tree=ast.parse(Path(path).read_text());nodes=[n for n in tree.body if not isinstance(n,(ast.Import,ast.ImportFrom))]
 # Strip only top-level import-driven monkeypatches from the copied model namespace.
 nodes=[n for n in nodes if not (isinstance(n,ast.For) and any(isinstance(x,ast.Call) and isinstance(x.func,ast.Name) and x.func.id=='setattr' for x in ast.walk(n)))]
 exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),ns);return ns
OLD=module(ROOT/'scripts/cy1135_models.py');ext=ast.parse((ROOT/'scripts/cy1135_round2_models.py').read_text());exec(compile(ast.Module(body=[n for n in ext.body if not isinstance(n,(ast.Import,ast.ImportFrom,ast.For))],type_ignores=[]),'extension','exec'),OLD)
NEW=module(M95/'scripts/m95_1137_models.py');RJMOD=module(RJ/'scripts/rj1130_models.py');GRAM=module(ROOT/'scripts/cy1135_grammar.py')
MODELS=OLD['MODELS']+OLD['ROUND2'];NEW_MODELS=NEW['MODELS']+NEW['ROUND2']
def arr(x):return (C.c_int*len(x))(*x)
def build():
 global LIB
 source=ROOT/'scripts/rc1140_native.cpp';binary=G/'literal_cached.dylib';marker=G/'cache/literal_source.sha256';digest=hashlib.sha256(source.read_bytes()).hexdigest()
 if not binary.exists() or not marker.exists() or marker.read_text().strip()!=digest:
  subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(source),'-o',str(binary)],check=True);marker.write_text(digest+'\n')
 LIB=C.CDLL(str(binary))
 LIB.rc_hist.argtypes=[C.c_int]*5+[C.c_void_p]*4+[C.c_int]+[C.c_void_p]*2
 LIB.rc_dfs.argtypes=[C.c_int]*3+[C.c_void_p]*2+[C.c_int,C.c_void_p]
@lru_cache(None)
def spec(cls,model,n=83,A=27):
 kind={'FINITE':0,'DECK':1,'1131/1133':2,'1137':3,'1130':4}[cls];K=1 if kind<2 else 4;sz=[0]*A;ctx=[]
 if kind<2:acts=sum(map(list,GRAM['actions'](int(model),n)),[]);mid=0
 elif kind==2:
  mid=MODELS.index(model);sz=list(OLD['sizes'](model,n,A));acts=sum([sum(map(list,OLD['tc_table'](k,n,A)),[]) if mid in [4,5,14] else [0]*(A*n) for k in range(4)],[])
 elif kind==3:
  mid=NEW_MODELS.index(model);acts=[0]*(K*A*n)
  if mid in [16,17,18]:ctx=[NEW['context_order'](model,k,b,c,n)[(NEW['multiplier'](k,n-1)*a)%(n-1)] for k in range(4) for b in range(-1,A) for c in range(-1,A) for a in range(A)]
 else:mid=0;acts=sum([sum(map(list,RJMOD['actions'](model,k,n,A)),[]) for k in range(4)],[])
 return kind,mid,K,arr(acts),arr(sz),arr(ctx or [0])
def hist(cls,model,ct,n=83,A=27):
 kind,mid,K,acts,sz,ctx=spec(cls,model,n,A);H=len(ct);out=arr([0]*(H+1));reach=arr([0,0]);LIB.rc_hist(kind,mid,n,A,K,acts,sz,ctx,arr(ct),H,out,reach);h=list(out);death=None if h[-1] else 1+max(i for i,c in enumerate(h[:-1]) if c);return dict(first_death=death,failed_after_valid_cells=h,reach=list(reach),domain=K*n*sum(math.gcd(u,n)==1 for u in range(1,n)))
def dfs(family,mask,ct,n=83,A=27):
 acts=arr(sum(map(list,GRAM['actions'](mask,n)),[]));out=arr([0]*(2*n*n));rc=LIB.rc_dfs(int(family=='DECK'),n,A,acts,arr(ct),len(ct),out);return [list(out[2*i:2*i+2]) for i in range(rc)]
