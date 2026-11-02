"""Exact prefix legality counter. Never decodes or searches an action key."""
import ctypes as C
import functools
import itertools
import json
import math
from pathlib import Path
from collections import Counter

D=Path(__file__).resolve().parent
L=[98,102,117,101,136,123,118,119,113]
TREE=[(i,j,24 if i<3 and j<3 else 2 if i<3 else 20 if i>=6 else 9 if i in (4,6,7,8) and j in (4,6,7,8) else 5) for i,j in itertools.combinations(range(9),2)]
MACHINES=['I_ARC','K_N1','W_N1']
LIB=None
def library():
 global LIB
 if LIB is None:
  LIB=C.CDLL(str(D/'generated/count905.dylib'))
  LIB.count905.argtypes=[C.c_int,C.c_void_p,C.c_void_p,C.c_int,C.c_int,C.c_void_p,C.c_void_p]
  LIB.brute905.argtypes=[C.c_int,C.c_int,C.c_int,C.c_void_p,C.c_int];LIB.brute905.restype=C.c_uint64
 return LIB
def fall(n,k):
 if k<0 or n<k:return 0
 return math.factorial(n)//math.factorial(n-k)
def composition(total,parts):
 if parts==0:return int(total==0)
 return math.comb(total+parts-1,parts-1) if total>=0 else 0
@functools.lru_cache(None)
def banks(N,A,k):
 """Return (exact site type counts, number of banks), no bank enumeration."""
 assert N%2 and 1<A<N//2+1 and k in (4,5)
 hist=Counter()
 for x in range(A+1):
  B=A-x
  if B==0:continue # all gaps2 cannot sum to odd N
  for y in range(B+1):
   for z in range(B-y+1):
    r=B-y-z;excess=N-2*x-3*y-4*z-5*r
    comp=composition(excess,r)
    if not comp:continue
    fill=math.factorial(B)//(math.factorial(y)*math.factorial(z)*math.factorial(r))*comp
    runs=range(1,min(x,B)+1) if x else [0]
    for h in runs:
     if x:
      num=N*math.comb(x-1,h-1)*math.comb(B-1,h-1)*fill
      assert num%h==0
      count=num//h;w=x-h
     else:
      num=N*fill;assert num%A==0
      count=num//A;w=0
     n=[0]*32
     for mask,value in [(21,w),(5,x-w),(20,x-w),(10,x),(9,y),(18,y),(17,z),(1,A-x-y-z),(16,A-x-y-z),(2,A-x-y),(8,A-x-y),(4,A-2*x+w),(0,N-5*A+3*x+2*y+z)]:n[mask]=value
     assert min(n)>=0 and sum(n)==N
     if k==4:
      v=[0]*32
      for mask,value in enumerate(n):v[mask&15]+=value
      n=v
     hist[tuple(n)]+=count
 out=tuple(sorted(hist.items()))
 expected=N*math.comb(N-A,A)//(N-A)
 assert sum(v for n,v in out)==expected
 return out
def requirements(S,k):
 masks={}
 for body in S:
  for t,c in enumerate(body[:k]):masks[c]=masks.get(c,0)|(1<<t)
 return tuple(sorted(masks.values()))
def structural(S,N,framing,lengths=None,tree=None):
 if not isinstance(S,list) or not S or any(not isinstance(b,list) or len(b)<5 for b in S):return 'body_shape'
 if lengths is not None and list(map(len,S))!=lengths:return 'body_lengths'
 if any(type(c)is not int or not 0<=c<N for b in S for c in b):return 'label_range'
 if any(x==y for b in S for x,y in zip(b,b[1:])):return 'adjacent_double'
 if framing=='EYE':
  for i,j,f in (TREE if tree is None else tree):
   if S[i][:f]!=S[j][:f]:return 'opening_equality'
   if S[i][f]==S[j][f]:return 'opening_fork'
 return None
@functools.lru_cache(maxsize=None)
def count_requirements(N,A,k,req):
 stats=banks(N,A,k);m=len(req);exact=m<=10
 ns=len(stats);mat=(C.c_int*(ns*32))(*(v for n,_ in stats for v in n))
 rq=(C.c_int*m)(*req);buf=C.create_string_buffer(ns*40);exists=(C.c_ubyte*ns)()
 rc=library().count905(ns,mat,rq,m,int(exact),buf,exists);assert rc==0,rc
 low=high=nonempty=0;groups=Counter(req);fallback=math.prod(math.factorial(v) for v in groups.values())
 for i,(n,weight) in enumerate(stats):
  if not exists[i]:continue
  nonempty+=weight
  if exact:a=b=int(buf.raw[i*40:(i+1)*40].split(b'\0')[0])
  else:
   a=max(fallback,math.prod(fall(n[mask],v) for mask,v in groups.items()))
   b=math.prod(fall(sum(z for mask,z in enumerate(n) if (mask&need)==need),v) for need,v in groups.items())
   assert 0<a<=b
  low+=weight*a;high+=weight*b
 partiallow=low*A;partialhigh=high*A
 scale=math.factorial(N-m);low=partiallow*scale;high=partialhigh*scale
 totalbanks=sum(v for _,v in stats);baseline=math.factorial(N)*totalbanks*A
 if high:
  bits=[math.log2(baseline)-math.log2(high),math.log2(baseline)-math.log2(low)]
  bankbits=math.log2(totalbanks)-math.log2(nonempty)
  labelbits=[b-bankbits for b in bits]
 else:bits=labelbits=None;bankbits=None
 return dict(exact=exact or low==high,m=m,bank_types=len(stats),baseline=str(baseline),baseline_log2=math.log2(baseline),bank_total=str(totalbanks),bank_surviving=str(nonempty),origins_per_bank=A,origin_bits_removed=0.0,bank_bits_removed=bankbits,label_bits_removed=labelbits,bits_removed=bits,partial_tuples_lower=str(partiallow),partial_tuples_upper=str(partialhigh),survivors_lower=str(low),survivors_upper=str(high),survivor_log2=[math.log2(low),math.log2(high)] if high else None,zero=not high)
def count(S,machine,A,framing='EYE',N=83,lengths=L,tree=None):
 assert machine in MACHINES
 k=5 if machine=='I_ARC' else 4
 fail=structural(S,N,framing,lengths,tree)
 if fail:
  return dict(machine=machine,A=A,framing=framing,zero=True,structural_failure=fail,survivors_lower='0',survivors_upper='0',survivor_log2=None,bits_removed=None)
 out=dict(count_requirements(N,A,k,requirements(S,k)))
 out.update(machine=machine,A=A,framing=framing,k=k,structural_failure=None)
 return out
def final_label(controls_ok,rows):
 if not controls_ok:return 'FAILED_CONTROL'
 if not rows:return 'INCOMPLETE'
 if any(r['zero'] for r in rows):return 'FAILED_CONTROL'
 lo=sorted(r['bits_removed'][0] for r in rows);hi=sorted(r['bits_removed'][1] for r in rows)
 medlo=(lo[(len(lo)-1)//2]+lo[len(lo)//2])/2
 medhi=(hi[(len(hi)-1)//2]+hi[len(hi)//2])/2
 if medlo>=20:return 'BITS_REMOVED'
 if medlo>0 and medhi<20:return 'FILTER_WEAK'
 if medlo==medhi==0:return 'FILTER_VACUOUS'
 return 'INCOMPLETE'
