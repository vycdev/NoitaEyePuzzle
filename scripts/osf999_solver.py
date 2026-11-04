"""Input-only puzzle solver and an independent full-table re-encryption check."""
from osf999_common import *
from osf999_laws import states,capacity
import array
def ints(v):return(C.c_int*len(v))(*v)
MODELS={}
def model(A):
 if A not in MODELS:
  z=array.array('f');z.frombytes((G/f'models/A{A}.bin').read_bytes());MODELS[A]=(C.c_float*len(z))(*z)
 return MODELS[A]
def score(pt,A):
 lm=model(A);offset=[0,0,A,A+A*A,A+A*A+A*A*A];total=0
 for row in pt:
  for t in range(len(row)):
   n=min(t+1,4);code=0
   for c in row[t-n+1:t+1]:code=code*A+c
   total+=lm[offset[n]+code]
 return total/sum(map(len,pt))
def check(ct,m,A,D,pt,h=1):
 try:
  assert list(map(len,ct))==list(map(len,pt));assert len(D)==m['r']*83
  # Complete unused codebook entries with unused slots, preserving hard quotas.
  E=[]
  for s in range(m['r']):
   used={};row=[[]for _ in range(A)]
   for c in range(83):
    q=D[s*83+c]
    if q>=0:assert q<A*h and q not in used;used[q]=c;row[q//h].append(c)
   free=iter(c for c in range(83)if D[s*83+c]<0)
   for q in range(A*h):
    if q not in used:row[q//h].append(next(free))
   assert all(len(ls)==h for ls in row);assert len(set(flatten(row)))==A*h;E.append(row)
  # Fresh chronological forward pass, no production state-vector cache.
  hist=[0]*m['k'];replayed=[];choices=[]
  from osf999_laws import state
  for crow,prow in zip(ct,pt):
   if m['reset']:hist=[0]*m['k']
   out=[];ch=[]
   for t,(c,a)in enumerate(zip(crow,prow)):
    assert type(a)is int and 0<=a<A;s=state(m,hist,t);assert c in E[s][a]
    # Homophonic re-encryption records the legal selector trace explicitly.
    q=E[s][a].index(c);y=E[s][a][q];out.append(y);ch.append(q);hist=(hist+[y])[-m['k']:]
   replayed.append(out);choices.append(ch)
  assert replayed==ct
  return dict(valid=True,exact_reencryption=True,all_rows_legal=True,characters=sum(map(len,ct)),encoding=E,selector_trace=choices if h>1 else None)
 except (AssertionError,IndexError,StopIteration,ValueError)as e:return dict(valid=False,reason=repr(e))
def run(ct,m,A,seed,h=1,restarts=16,steps=200000,cap=30):
 cp=capacity(ct,m,A,h)
 if cp['label']!='CAPACITY_HOLDS':return dict(status='CAPACITY_FAILS',capacity=cp,seed=seed,seconds=0)
 ss=states(ct,m);n=sum(map(len,ct));D=(C.c_int*(m['r']*83))();pt=(C.c_int*n)();st=(C.c_double*6)();lib=C.CDLL(str(G/'solver.dylib'));lib.solve999.argtypes=[C.c_int]*4+[C.c_void_p]*4+[C.c_int]*2+[C.c_uint64,C.c_double]+[C.c_void_p]*3
 t=time.monotonic();call_id=f'{seed}_{A}_{h}_{m["r"]}_{digest(ct)[:12]}'
 with(R/'SOLVER_CALLS999.jsonl').open('a')as f:f.write(canon(dict(event='begin',call_id=call_id,seed=seed,A=A,h=h,r=m['r'],input_sha256=digest(ct),map_sha256=digest(m),restarts=restarts,steps=steps,cap=cap))+'\n')
 rc=lib.solve999(A,m['r'],h,len(ct),ints(list(map(len,ct))),ints(flatten(ct)),ints(flatten(ss)),model(A),restarts,steps,seed,cap,D,pt,st);assert rc==1,rc
 lengths=list(map(len,ct));out=[];off=0
 for length in lengths:out.append(list(pt[off:off+length]));off+=length
 checks=check(ct,m,A,list(D),out,h);assert checks['valid'];ind=score(out,A);assert abs(ind-st[0])<1e-7 and abs(st[0]-st[1])<1e-5
 result=dict(status='LEGAL',seed=seed,map=m['id'],A=A,h=h,D=list(D),plaintext=out,score=ind,seconds=time.monotonic()-t,proposals=int(st[2]),accepted=int(st[3]),completed_restarts=int(st[4]),native_seconds=st[5],checks={k:v for k,v in checks.items()if k not in['encoding','selector_trace']})
 with(R/'SOLVER_CALLS999.jsonl').open('a')as f:f.write(canon(dict(event='end',call_id=call_id,score=ind,proposals=int(st[2]),seconds=result['seconds'],result_sha256=digest(result)))+'\n')
 return result
def compile():
 subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/'scripts/osf999_solver.cpp'),'-o',str(G/'solver.dylib')],check=True)
 write(R/'SOLVER_BUILD999.json',dict(source_sha256=sha(ROOT/'scripts/osf999_solver.cpp'),binary_sha256=sha(G/'solver.dylib'),wrapper_sha256=sha(Path(__file__)),threads=1))
if __name__=='__main__':stage('stage2_compile',compile)
