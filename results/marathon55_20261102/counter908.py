"""Sound projections only. Exact signed prefix count plus integer late bounds."""
import ctypes as C
import functools,itertools,math
from pathlib import Path
import counter905 as BASE
D=Path(__file__).resolve().parent
LIB=None
CONSTRAINTS=['C1','C2','C3','C4']
def lib():
 global LIB
 if LIB is None:
  LIB=C.CDLL(str(D/'generated/count908.dylib'))
  LIB.signed908.argtypes=[C.c_int,C.c_void_p,C.c_void_p,C.c_void_p,C.c_int,C.c_void_p]
  LIB.toy908.argtypes=[C.c_int,C.c_int,C.c_void_p,C.c_void_p,C.c_int,C.c_int,C.c_void_p];LIB.toy908.restype=C.c_uint64
 return LIB
def signed_requirements(S,machine):
 k=5 if machine=='I_ARC'else 4;v={}
 for b in S:
  for t,c in enumerate(b[:k]):
   p,n=v.get(c,(0,0));v[c]=(p|1<<t,n)
 if machine=='I_ARC':
  for b in S:
   p,n=v.get(b[5],(0,0));v[b[5]]=(p,n|16)
 return v
@functools.lru_cache(None)
def signed_count(N,A,req):
 stats=BASE.banks(N,A,5);m=len(req);ns=len(stats)
 mat=(C.c_int*(ns*32))(*(v for n,_ in stats for v in n));p=(C.c_int*m)(*(x for x,y in req));n=(C.c_int*m)(*(y for x,y in req));out=C.create_string_buffer(ns*48)
 rc=lib().signed908(ns,mat,p,n,m,out);assert rc==0,(rc,m)
 partial=sum(w*int(out.raw[i*48:(i+1)*48].split(b'\0')[0])for i,(_,w)in enumerate(stats))
 return partial*A*math.factorial(N-m)
def cross_fork_failure(S,tree=None):
 for i,j,f in BASE.TREE if tree is None else tree:
  for t in range(f,f+4):
   for b,c in [(i,j),(j,i)]:
    if t+1<len(S[c])and S[b][t]==S[c][t+1]:return (b,c,t,t+1)
 return None
def H(machine,A,N=83):return 111-2*A if machine=='I_ARC' else 56
def selection(S,machine,A):
 h=H(machine,A);fixed=set(signed_requirements(S,machine));positions=[(t,b,S[b][t])for t in range(25,32)if h+t<83 for b in range(len(S))if t<len(S[b])]
 # C2 inspects only t25; C3 may use the full surviving tail range.
 one=next((x for x in positions if x[0]==25 and x[2]not in fixed),None)
 ban=fixed|({one[2]}if one else set());two=None
 for x in positions:
  if x[2]in ban:continue
  hits=[(t,b)for t,b,c in positions if c==x[2]]
  if len(hits)>=2:two=dict(face=x[2],hits=hits);break
 return dict(H=h,C2=None if one is None else dict(face=one[2],hits=[one[:2]]),C3=two,inspected=[[b,t]for t,b,c in positions],fixed_faces=sorted(fixed))
def bounds(C0,N,m,hs):
 den=N-m;num=max(0,den-sum(hs));assert den>0
 # Union bound on exactly uniform unused label sites; ceil rational safely.
 return ((C0*num+den-1)//den,C0)
def count(S,machine,A,which=(),N=83,lengths=BASE.L,tree=None):
 which=tuple(which);base=BASE.count(S,machine,A,'EYE',N,lengths,tree);lo=int(base['survivors_lower']);hi=int(base['survivors_upper']);assert lo==hi
 r=dict(constraints=list(which),machine=machine,A=A,base_survivors=str(hi),survivors_lower=str(lo),survivors_upper=str(hi),zero=not hi,exact=True,increment_bits=None if not hi else[0.,0.],structural_failure=base['structural_failure'],sampled_counts=False)
 if not hi:return r
 req=signed_requirements(S,machine)
 if 'C1'in which and machine=='I_ARC':
  lo=hi=signed_count(N,A,tuple(sorted(req.values())))
 if 'C4'in which and machine=='I_ARC':
  bad=cross_fork_failure(S,tree)
  if bad is not None:lo=hi=0;r['structural_failure']='cross_fork';r['cross_fork_witness']=list(bad)
 if any(c in which for c in ['C2','C3']):
  sel=selection(S,machine,A);r['position_receipt']=sel
  fixed=set(req)if'C1'in which and machine=='I_ARC'else{c for b in S for c in b[:5 if machine=='I_ARC'else 4]}
  hs=[]
  for c in ['C2','C3']:
   v=sel[c]
   if c in which and v and v['face']not in fixed:hs.append(max(0,N-sel['H']-min(t for t,b in v['hits'])))
  r['union_bound_high_sites']=hs;r['fixed_face_count']=len(fixed)
  lo,hi=bounds(hi,N,len(fixed),hs)
 r.update(survivors_lower=str(lo),survivors_upper=str(hi),zero=not hi,exact=lo==hi,increment_bits=[math.log2(int(base['survivors_upper']))-math.log2(hi),math.log2(int(base['survivors_lower']))-math.log2(lo)]if lo else None)
 if hi and not lo:r['increment_bits']=[0.,None]
 return r
def true_retained(S,k,which):
 N=len(k['deck']);A=len(k['read']);R=set(k['read']);L={c:p for p,c in enumerate(k['deck'])}
 if 'C1'in which and k['machine']=='I_ARC':
  if any((L[b[5]]-4)%N in R for b in S):return False
 if 'C4'in which and k['machine']=='I_ARC'and cross_fork_failure(S)is not None:return False
 if any(x in which for x in ['C2','C3']):
  sel=selection(S,k['machine'],A)
  if any(k['actions'][a][p]!=(p+1)%N for a in range(A)for p in range(sel['H'],N)):return False
  for c in ['C2','C3']:
   v=sel[c]
   if c not in which or v is None:continue
   for t,b in v['hits']:
    if L[v['face']]>=sel['H']+t and L[v['face']]-t not in R:return False
 return True
def summary(rows):
 from statistics import median
 good=[r for r in rows if not r['zero']]
 bits=[median([r['increment_bits'][j]for r in good])for j in [0,1]]if good else None
 return dict(n=len(rows),zero=sum(r['zero']for r in rows),zero_fraction=sum(r['zero']for r in rows)/len(rows),exact=sum(r['exact']for r in rows),median_increment_bits=bits,all_intervals_finite=all(r['increment_bits']is not None and all(x is not None for x in r['increment_bits'])for r in good))
def final_label(controls_ok,rows,expected=256):
 if not controls_ok or any(r.get('true_retained')is False for r in rows):return 'FAILED_CONTROL'
 if len(rows)!=expected:return 'INCOMPLETE'
 if any(r['zero']for r in rows):return 'FAILED_CONTROL'
 s=summary(rows);lo,hi=s['median_increment_bits']
 if lo>=20:return 'CONSTRAINT_PAYS'
 if lo>1 and hi<20:return 'CONSTRAINT_WEAK'
 if hi<=1:return 'NOTHING_PAYS'
 return 'INCOMPLETE'
