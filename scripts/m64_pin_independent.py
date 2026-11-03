"""Separate inverse moves, NumPy live-state enumeration and physical replay."""
from m64_pin_common import *
import numpy as np

def chart_inverse(m,g):
 if m in('LI','BW'):
  from m64_pin_baseindependent import chart_inverse as inv
  return inv('G1',g//5 if m=='BW'else g)
 if m[0]=='P':
  sizes={'P27':(27,27,29),'P30':(30,30,23),'P41':(41,42),'PS':(5,)*16+(3,)}[m];result=[];start=0
  for j,n in enumerate(sizes):
   if m in('P27','P30'):shift=(g//25,g//5%5,g%5)[j]
   elif m=='P41':shift=g//5 if j==0 else g%5
   else:shift=(g//25+(g//5%5)*j+(g%5)*j**2)%n
   for y in range(start,start+n):result.append(start+(y-start-shift)%n)
   start+=n
  return result
 out=[]
 for label in range(83):
  x=label
  while True:
   a,b,c=x//25,x//5%5,x%5;u,v,w=g//25,g//5%5,g%5
   if m=='GA':c=(c-a-w)%5;b=(b-c-v)%5;a=(a-b-u)%5
   else:a,b,c=c,a,b;a=(a-b-u)%5;b=(b-c-v)%5;c=(c-a-w)%5
   x=25*a+5*b+c
   if x<83:break
  out.append(x)
 return out

def literal_text(m,key,cipher):
 mult,q,g=key;iv=chart_inverse(m,g);im=pow(mult,-1,83);out=[]
 for b,body in enumerate(cipher):
  row=[];last=q
  for t,y in enumerate(body):
   rate=1+(g%5+b)%5 if m=='BW'and t>=24 else 1
   d=(iv[y]-last)*im*pow(rate,-1,83)%83;last=iv[y]
   possible=[z for z in range(1,28)if (z*z%83 if m=='LI'else z)==d]
   if len(possible)!=1:return None
   row.append('abcdefghijklmnopqrstuvwxyz '[possible[0]-1])
  out.append(''.join(row))
 return out

def literal_encrypt(m,key,text):
 mult,q,g=key;iv=chart_inverse(m,g);out=[]
 for b,s in enumerate(text):
  pos=q;row=[]
  for t,c in enumerate(s):
   z=27 if c==' 'else ord(c)-96;d=z*z%83 if m=='LI'else z
   if m=='BW'and t>=24:d*=1+(g%5+b)%5
   pos=(pos+mult*d)%83;row.append(iv.index(pos))
  out.append(row)
 return out

def recount(packet,limit=120):
 m=packet['model'];ct=packet['ciphertext'];ng=625 if m=='BW'else 125
 multipliers=np.repeat(np.arange(1,83,dtype=np.int64),83);q=np.tile(np.arange(83,dtype=np.int64),82);im=np.array([pow(int(a),-1,83)for a in multipliers]);allowed=np.zeros(83,bool)
 for z in range(1,28):allowed[z*z%83 if m=='LI'else z]=True
 keys=[];depth=[0]*9;visited=0;start=time.monotonic()
 for g in range(ng):
  if time.monotonic()-start>limit:return dict(status='INCOMPLETE',keys=keys,depths=depth,visited=visited)
  iv=chart_inverse(m,g);joint=np.ones(6806,bool)
  for b,body in enumerate(ct):
   live=np.arange(6806);last=0;ri=pow(1+(g%5+b)%5,-1,83)if m=='BW'else 1
   for t,y in enumerate(body):
    delta=iv[y]-last;last=iv[y]
    if t==0:delta=delta-q[live]
    d=delta*im[live]*(ri if t>=24 else 1)%83;live=live[allowed[d]]
    if not len(live):break
    depth[b]=max(depth[b],t+1)
   mask=np.zeros(6806,bool)
   if len(live)and t==len(body)-1:mask[live]=True
   joint&=mask
  for idx in np.flatnonzero(joint):keys.append([int(multipliers[idx]),int(q[idx]),g])
  visited+=6806
 return dict(status='EXHAUSTIVE',keys=sorted(keys),depths=depth,domain=6806*ng,visited=visited,seconds=time.monotonic()-start)
