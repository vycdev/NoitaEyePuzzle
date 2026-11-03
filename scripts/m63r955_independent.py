"""Separate inverse-chart construction and vectorized literal domain recount."""
from m63r955_common import *
import numpy as np
def chart_inverse(model,g):
 if model not in('G1','G2'):return list(range(83))
 inv=[]
 for label in range(83):
  value=label
  while True:
   a,b,c=value//25,(value//5)%5,value%5
   if model=='G1':a,b,c=(a-g//25)%5,(b-(g//5)%5)%5,(c-g%5)%5
   else:
    for k in [g%5,g//5]:a,b,c=(c-a*b-k)%5,a,b
   value=25*a+5*b+c
   if value<83:break
  inv.append(value)
 return inv
def literal_text(model,key,cipher):
 mult,q,g=key;inverse=chart_inverse(model,g);inv_mult=next(i for i in range(1,83)if i*mult%83==1);text=[];last_body=0
 for b,body in enumerate(cipher):
  previous=last_body if model=='CB'else 0;codes=[]
  for t,y in enumerate(body):
   position=(inverse[y]-q)*inv_mult%83
   exponent=(b*(b+1)//2 if model=='D1'else(b+1)**2)if model in('D1','D2')and t>=24 else 0
   factor=pow(g,exponent,83)if exponent else 1
   code=(position-previous)*next(i for i in range(1,83)if i*factor%83==1)%83;codes.append(code);previous=position
  last_body=previous;out=[];wanted=None;word=0
  for z in codes:
   if wanted is not None:
    if z!=wanted:return None
    wanted=None;continue
   if model=='R1'and 28<=z<=53:out.extend([chr(97+z-28)]*2);continue
   if model=='DG'and 28<=z<=35:out.extend(['th','he','in','er','an','re','on','at'][z-28]);continue
   if not 1<=z<=(30 if model=='PN'else 27):return None
   c=('abcdefghijklmnopqrstuvwxyz .,?'if model=='PN'else'abcdefghijklmnopqrstuvwxyz ')[z-1];out.append(c)
   if model=='V1'and c in'aeiou':wanted=28+'aeiou'.index(c)
   if model=='V2'and c==' ':wanted=28+word%3
   word=0 if c==' 'else word+1
  if wanted is not None:return None
  text.append(''.join(out))
 return text
def literal_encrypt(model,key,text):
 """Independent regex tokenizer and inverse-chart forward physical replay."""
 mult,q,g=key;I=chart_inverse(model,g);P=[I.index(x)for x in range(83)];result=[];carry=0
 for b,s in enumerate(text):
  codes=[]
  if model=='R1':
   parts=re.findall(r'([a-z])\1|([a-z ])',s)
   for doubled,single in parts:codes.append(28+ord(doubled)-97 if doubled else 27 if single==' 'else ord(single)-96)
  elif model=='DG':
   for token in re.findall(r'th|he|in|er|an|re|on|at|[a-z ]',s):codes.append(28+['th','he','in','er','an','re','on','at'].index(token)if len(token)==2 else 27 if token==' 'else ord(token)-96)
  else:
   count=0
   for c in s:
    z=ord(c)-96 if'a'<=c<='z'else{' ':27,'.':28,',':29,'?':30}[c];codes.append(z)
    if model=='V1'and c in'aeiou':codes.append(dict(a=28,e=29,i=30,o=31,u=32)[c])
    if model=='V2'and c==' ':codes.append(28+count%3)
    count=0 if c==' 'else count+1
  x=carry if model=='CB'else 0;body=[]
  for t,z in enumerate(codes):
   exponent=(b*(b+1)//2 if model=='D1'else(b+1)**2)if model in('D1','D2')and t>=24 else 0;factor=pow(g,exponent,83)if exponent else 1
   x=(x+factor*z)%83;body.append(P[(mult*x+q)%83])
  carry=x;result.append(body)
 return result
def recount(packet,limit=120):
 model=packet['model'];cipher=packet['ciphertext'];gvalues=range(1,83)if model in('D1','D2')else range(125)if model=='G1'else range(25)if model=='G2'else range(1)
 mult=np.repeat(np.arange(1,83,dtype=np.int64),83);q=np.tile(np.arange(83,dtype=np.int64),82);im=np.array([pow(int(m),-1,83)for m in mult],dtype=np.int64)
 accepted=[];depths=[0]*9;start=time.monotonic();visited=0
 for g in gvalues:
  if time.monotonic()-start>limit:return dict(status='INCOMPLETE',keys=accepted,depths=depths,visited=visited)
  I=chart_inverse(model,g);joint=np.ones(len(mult),bool)
  for b,body in enumerate(cipher):
   live=np.arange(len(mult));expected=np.full(len(mult),-1,np.int64);word=np.zeros(len(mult),np.int64);prevtoken=np.zeros(len(mult),np.int64)
   exponent=b*(b+1)//2 if model=='D1'else(b+1)**2
   factor=pow(g,exponent,83)if model in('D1','D2')else 1;ri=pow(factor,-1,83)
   previous=I[cipher[b-1][-1]]if model=='CB'and b else 0
   for t,y in enumerate(body):
    if not len(live):break
    delta=I[y]-previous
    if t==0 and(model!='CB'or b==0):delta=delta-q[live]
    z=(delta*im[live]*(ri if t>=24 else 1))%83;previous=I[y]
    pend=expected[live]>=0;ok=np.where(pend,z==expected[live],(z>=1)&(z<=(30 if model=='PN'else 53 if model=='R1'else 35 if model=='DG'else 27)))
    # Greedy ligatures are checked at the moment a second token contradicts
    # an already emitted literal, using a different finite condition than C++.
    if model in('R1','DG'):
     first=np.where(z>=28,z-27,z)if model=='R1'else z.copy()
     if model=='DG':
      for j,s in enumerate(['th','he','in','er','an','re','on','at']):first=np.where(z==28+j,ord(s[0])-96,first)
     old=prevtoken[live];canonical=np.ones(len(live),bool)
     if model=='R1':canonical=~((old>=1)&(old<=26)&(old==first))
     else:
      for s in ['th','he','in','er','an','re','on','at']:canonical&=~((old==ord(s[0])-96)&(first==ord(s[1])-96))
     ok&=canonical
    survivors=live[ok];zz=z[ok];was_pending=pend[ok];expected[survivors]=-1
    primary=survivors[~was_pending];primary_z=zz[~was_pending]
    if model=='V1':
     for k,a in enumerate([1,5,9,15,21]):expected[primary[primary_z==a]]=28+k
    if model=='V2':expected[primary[primary_z==27]]=28+word[primary[primary_z==27]]%3
    word[primary]=np.where(primary_z==27,0,word[primary]+1);prevtoken[primary]=primary_z
    live=survivors
    if len(live):depths[b]=max(depths[b],t+1)
   complete=np.zeros(len(mult),bool);complete[live[expected[live]<0]]=True;joint&=complete
  for index in np.flatnonzero(joint):accepted.append([int(mult[index]),int(q[index]),int(g)])
  visited+=len(mult)
 return dict(status='EXHAUSTIVE',keys=sorted(accepted),depths=depths,visited=visited,domain=len(mult)*len(gvalues),seconds=time.monotonic()-start)
