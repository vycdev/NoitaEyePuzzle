"""Owned serial native adapter; exact key and source sets, no Eye import."""
from cy1135_grammar import *
import ctypes as C
import numpy as np
LIB=None
def arr(x):return (C.c_int*len(x))(*x)
def build():
 global LIB
 subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/'scripts/cy1135_native.cpp'),'-o',str(G/'native.dylib')],check=True)
 LIB=C.CDLL(str(G/'native.dylib'))
 LIB.cy_encode.argtypes=[C.c_int]*3+[C.c_void_p]*3+[C.c_int,C.c_void_p,C.c_int,C.c_int,C.c_int,C.c_void_p,C.c_void_p]
 LIB.cy_decode.argtypes=LIB.cy_encode.argtypes
 LIB.cy_prefix_keys.argtypes=[C.c_int]*3+[C.c_void_p]*3+[C.c_int]+[C.c_void_p]*3
 LIB.cy_F.argtypes=[C.c_int]*3+[C.c_void_p]*3
 LIB.cy_F_finite.argtypes=[C.c_int,C.c_int,C.c_void_p,C.c_void_p,C.c_int,C.c_void_p]

def native_encode(family,mask,key,pt,n=83,A=27,switch=49):
 lens=list(map(len,pt));out=arr([0]*sum(lens));LIB.cy_encode(int(family=='DECK'),n,A,arr(sum(map(list,actions(mask,n)),[])),arr([3*a for a in range(A)]),arr(lens),len(pt),arr(sum(map(list,charts(n)[:len(pt)]),[])),switch,*key,arr(sum(map(list,pt),[])),out);res=[];at=0
 for l in lens:res.append(list(out[at:at+l]));at+=l
 return res

def inverse(family,mask,key,ct,n=83,A=27,switch=49):
 lens=list(map(len,ct));out=arr([0]*sum(lens));rc=LIB.cy_decode(int(family=='DECK'),n,A,arr(sum(map(list,actions(mask,n)),[])),arr([3*a for a in range(A)]),arr(lens),len(ct),arr(sum(map(list,charts(n)[:len(ct)]),[])),switch,*key,arr(sum(map(list,ct),[])),out)
 if rc>=0:return None
 ans=[];at=0
 for l in lens:ans.append(list(out[at:at+l]));at+=l
 return ans

def prefix_keys(family,mask,ct,n=83,A=27,allowed=None):
 count=sum(math.gcd(u,n)==1 for u in range(1,n))*n;out=arr([0]*(2*count));depth=arr([-1]*count)
 rc=LIB.cy_prefix_keys(int(family=='DECK'),n,A,arr(sum(map(list,actions(mask,n)),[])),arr([3*a for a in range(A)]),arr(ct),len(ct),None if allowed is None else arr(allowed),out,depth)
 return [list(out[2*i:2*i+2]) for i in range(rc)],list(depth)

def F_witness(family,mask,n=83,A=27,horizon=49):
 if family=='FINITE':
  ans=arr([0]*(2*horizon+8));rc=LIB.cy_F_finite(n,A,arr(sum(map(list,actions(mask,n)),[])),arr([3*a for a in range(A)]),horizon,ans)
  if not rc:return None
  t,x,h,j=list(ans[:4]);w=[list(ans[4:4+h]),list(ans[4+h:4+h+j])];cy=literal(family,mask,[1,0],w,n,A);assert cy[0][-1]==cy[1][-1]==x
  return dict(clock=t,site=x,source_words=w)
 ans=arr([0]*6);rc=LIB.cy_F(int(family=='DECK'),n,A,arr(sum(map(list,actions(mask,n)),[])),arr([3*a for a in range(A)]),ans)
 if not rc:return None
 t,x,h,a,hh,aa=list(ans)
 def word(history,last):
  bits=[]
  while history:bits.append((history-1)%2);history=(history-1)//2
  return bits[::-1]+[last]
 w=[word(h,a),word(hh,aa)];cy=literal(family,mask,[1,0],w,n,A);assert len(w[0])==t+1 and cy[0][-1]==cy[1][-1]==x
 return dict(clock=t,site=x,source_words=w)

def census(family,mask,ct,label,n=83,A=27,switch=49,cap=30):
 tick=time.monotonic();solutions=[];tested=0;complete=True
 for u in range(1,n):
  if math.gcd(u,n)>1:continue
  for v in range(n):
   if tested%128==0 and time.monotonic()-tick>cap:complete=False;break
   tested+=1;pt=inverse(family,mask,[u,v],ct,n,A,switch)
   if pt is not None:solutions.append(dict(key=[u,v],plaintext=pt))
  if not complete:break
 p=G/f'outputs/{label}.json';write(p,dict(status='COMPLETE' if complete else 'CAPPED',tested=tested,solutions=solutions,seconds=time.monotonic()-tick))
 return dict(family=family,mask=mask,status='COMPLETE' if complete else 'CAPPED',tested=tested,keys=len(solutions),seconds=time.monotonic()-tick,output=pin(p)),solutions
