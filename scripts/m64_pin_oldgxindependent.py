"""Independent GX inverse chart, regex physical replay and vector domain recensus."""
from m64_pin_common import *
from m64_pin_baseindependent import chart_inverse as base_inverse
import numpy as np

def config(model):
 return {'GXV':('G1','V1',125),'GXW':('G1','V2',125),'GXD':('G1','DG',125),'GXR':('G2','R1',25),'GXH':('G1','A27',625)}[model]
def chart_inverse(model,g):return base_inverse(config(model)[0],g//5 if model=='GXH'else g)
def regex_units(tag,s):
 codes=[]
 if tag=='R1':
  for doubled,single in re.findall(r'([a-z])\1|([a-z ])',s):codes.append(28+ord(doubled)-97 if doubled else 27 if single==' 'else ord(single)-96)
 elif tag=='DG':
  for token in re.findall(r'th|he|in|er|an|re|on|at|[a-z ]',s):codes.append(28+['th','he','in','er','an','re','on','at'].index(token)if len(token)==2 else 27 if token==' 'else ord(token)-96)
 else:
  count=0
  for c in s:
   codes.append(27 if c==' 'else ord(c)-96)
   if tag=='V1'and c in'aeiou':codes.append(dict(a=28,e=29,i=30,o=31,u=32)[c])
   if tag=='V2'and c==' ':codes.append(28+count%3)
   count=0 if c==' 'else count+1
 return codes

def literal_encrypt(model,key,text):
 mult,q,g=key;inv=chart_inverse(model,g);out=[]
 for b,s in enumerate(text):
  position=0;body=[]
  for t,z in enumerate(regex_units(config(model)[1],s)):
   factor=pow(1+g%5,b*(b+1)//2,83)if model=='GXH'and t>=24 else 1
   position=(position+factor*z)%83;y=(mult*position+q)%83;body.append(next(i for i in range(83)if inv[i]==y))
  out.append(body)
 return out

def literal_text(model,key,cipher):
 mult,q,g=key;inv=chart_inverse(model,g);mi=next(i for i in range(1,83)if i*mult%83==1);tag=config(model)[1];texts=[]
 for b,body in enumerate(cipher):
  previous=0;codes=[]
  for t,y in enumerate(body):
   position=(inv[y]-q)*mi%83;factor=pow(1+g%5,b*(b+1)//2,83)if model=='GXH'and t>=24 else 1
   codes.append((position-previous)*pow(factor,-1,83)%83);previous=position
  out=[];wanted=None;count=0
  for z in codes:
   if wanted is not None:
    if z!=wanted:return None
    wanted=None;continue
   if tag=='R1'and 28<=z<=53:out.append(chr(97+z-28)*2);continue
   if tag=='DG'and 28<=z<=35:out.append(['th','he','in','er','an','re','on','at'][z-28]);continue
   if not 1<=z<=27:return None
   c=' 'if z==27 else chr(96+z);out.append(c)
   if tag=='V1'and c in'aeiou':wanted=dict(a=28,e=29,i=30,o=31,u=32)[c]
   if tag=='V2'and c==' ':wanted=28+count%3
   count=0 if c==' 'else count+1
  if wanted is not None:return None
  text=''.join(out)
  if regex_units(tag,text)!=codes:return None
  texts.append(text)
 return texts

def recount(packet,limit=120):
 model=packet['model'];cipher=packet['ciphertext'];_,tag,ng=config(model)
 mult=np.repeat(np.arange(1,83,dtype=np.int64),83);q=np.tile(np.arange(83,dtype=np.int64),82);im=np.array([pow(int(m),-1,83)for m in mult],dtype=np.int64)
 accepted=[];depths=[0]*9;start=time.monotonic();visited=0
 for g in range(ng):
  if time.monotonic()-start>limit:return dict(status='INCOMPLETE',keys=accepted,depths=depths,visited=visited)
  inv=chart_inverse(model,g);joint=np.ones(len(mult),bool)
  for b,body in enumerate(cipher):
   live=np.arange(len(mult));expected=np.full(len(mult),-1,np.int64);word=np.zeros(len(mult),np.int64);prevtoken=np.zeros(len(mult),np.int64);previous=0
   factor=pow(1+g%5,b*(b+1)//2,83)if model=='GXH'else 1;ri=pow(factor,-1,83)
   for t,y in enumerate(body):
    if not len(live):break
    delta=inv[y]-previous
    if t==0:delta=delta-q[live]
    z=(delta*im[live]*(ri if t>=24 else 1))%83;previous=inv[y];pend=expected[live]>=0
    ok=np.where(pend,z==expected[live],(z>=1)&(z<=(53 if tag=='R1'else 35 if tag=='DG'else 27)))
    if tag in('R1','DG'):
     first=np.where(z>=28,z-27,z)if tag=='R1'else z.copy()
     if tag=='DG':
      for j,s in enumerate(['th','he','in','er','an','re','on','at']):first=np.where(z==28+j,ord(s[0])-96,first)
     old=prevtoken[live];canonical=np.ones(len(live),bool)
     if tag=='R1':canonical=~((old>=1)&(old<=26)&(old==first))
     else:
      for s in ['th','he','in','er','an','re','on','at']:canonical&=~((old==ord(s[0])-96)&(first==ord(s[1])-96))
     ok&=canonical
    survivors=live[ok];zz=z[ok];was_pending=pend[ok];expected[survivors]=-1;primary=survivors[~was_pending];pz=zz[~was_pending]
    if tag=='V1':
     for k,a in enumerate([1,5,9,15,21]):expected[primary[pz==a]]=28+k
    if tag=='V2':expected[primary[pz==27]]=28+word[primary[pz==27]]%3
    word[primary]=np.where(pz==27,0,word[primary]+1);prevtoken[primary]=pz;live=survivors
    if len(live):depths[b]=max(depths[b],t+1)
   complete=np.zeros(len(mult),bool);complete[live[expected[live]<0]]=True;joint&=complete
  for index in np.flatnonzero(joint):accepted.append([int(mult[index]),int(q[index]),g])
  visited+=len(mult)
 return dict(status='EXHAUSTIVE',keys=sorted(accepted),depths=depths,visited=visited,domain=len(mult)*ng,seconds=time.monotonic()-start)
