"""Separate inverse charts, vector live-key census, regex physical replay."""
from alph967_common import *
import numpy as np
DIG=['th','he','in','er','an','re','on','at']
def inverse(m,g):
 if m not in('G1','G2','GA','GB','LI','BW'):return list(range(83))
 result=[]
 for label in range(83):
  x=label
  while True:
   a,b,c=x//25,x//5%5,x%5
   if m in('G1','LI','BW'):
    k=g//5 if m=='BW'else g;a,b,c=(a-k//25)%5,(b-k//5%5)%5,(c-k%5)%5
   elif m=='G2':
    for k in[g%5,g//5]:a,b,c=(c-a*b-k)%5,a,b
   elif m=='GA':c=(c-a-g%5)%5;b=(b-c-g//5%5)%5;a=(a-b-g//25)%5
   elif m=='GB':a,b,c=c,a,b;a=(a-b-g//25)%5;b=(b-c-g//5%5)%5;c=(c-a-g%5)%5
   x=25*a+5*b+c
   if x<83:break
  result.append(x)
 assert sorted(result)==list(range(83));return result
def codes(m,s,alpha):
 abc=ALPH[alpha];A=len(abc)
 if m=='R1':
  pat='(['+''.join(c for c in abc if c.isalpha())+r'])\1|(['+re.escape(abc)+'])'
  return[A+1+abc.index(a)if a else abc.index(b)+1 for a,b in re.findall(pat,s)]
 if m=='DG':return[A+1+DIG.index(x)if len(x)==2 else abc.index(x)+1 for x in re.findall('|'.join(DIG)+'|['+re.escape(abc)+']',s)]
 out=[];word=0
 for c in s:
  out.append(abc.index(c)+1)
  if m=='V1'and c in'aeiou':out.append(A+1+'aeiou'.index(c))
  if m=='V2'and c==' ':out.append(A+1+word%3)
  word=0 if c==' 'else word+1
 return out
def physical(m,key,pt,alpha):
 mul,q,g=key;iv=inverse(m,g);out=[]
 for b,text in enumerate(pt):
  position=q;row=[]
  for t,z in enumerate(codes(m,text,alpha)):
   factor=pow(g,b*(b+1)//2 if m=='D1'else(b+1)**2,83)if m in('D1','D2')and t>=24 else 1+(g%5+b)%5 if m=='BW'and t>=24 else 1
   position=(position+mul*factor*(z*z%83 if m=='LI'else z))%83;row.append(iv.index(position))
  out.append(row)
 return out
def recount(packet):
 m=packet['model'];alpha=packet['alphabet'];A=len(ALPH[alpha]);space=ALPH[alpha].find(' ')+1;letters=26 if space==27 else A
 gv=range(1,83)if m in('D1','D2')else range(625)if m=='BW'else range(125)if m in('G1','GA','GB','LI')else range(25)if m=='G2'else range(1)
 ms=np.repeat(np.arange(1,83,dtype=np.int64),83);qs=np.tile(np.arange(83,dtype=np.int64),82);ims=np.array([pow(int(x),-1,83)for x in ms]);keys=[];depth=[0]*9
 allowed=np.zeros(83,bool)
 for z in range(1,A+1):allowed[z*z%83]=True
 t0=time.monotonic()
 for g in reversed(gv):
  iv=inverse(m,g);joint=np.ones(6806,bool)
  for b in reversed(range(9)):
   live=np.arange(6806);pending=np.full(6806,-1,np.int64);word=np.zeros(6806,np.int64);prevtoken=np.zeros(6806,np.int64);last=0
   factor=pow(g,b*(b+1)//2 if m=='D1'else(b+1)**2,83)if m in('D1','D2')else 1+(g%5+b)%5 if m=='BW'else 1;ri=pow(factor,-1,83)
   for t,y in enumerate(packet['ciphertext'][b]):
    if not len(live):break
    delta=iv[y]-last;last=iv[y]
    if t==0:delta=delta-qs[live]
    z=delta*ims[live]*(ri if t>=24 else 1)%83
    if m=='LI':ok=allowed[z]
    else:
     pend=pending[live]>=0;basic=(z>=1)&(z<=A)
     if m=='R1':basic|=(z>=A+1)&(z<=A+letters)
     if m=='DG':basic|=(z>=A+1)&(z<=A+8)
     ok=np.where(pend,z==pending[live],basic)
     if m in('R1','DG'):
      first=np.where(z>A,z-A,z)if m=='R1'else z.copy()
      if m=='DG':
       for j,s in enumerate(DIG):first=np.where(z==A+1+j,ALPH[alpha].index(s[0])+1,first)
      old=prevtoken[live]
      if m=='R1':ok&=~((old>=1)&(old<=letters)&(old==first))
      else:
       for s in DIG:ok&=~((old==ALPH[alpha].index(s[0])+1)&(first==ALPH[alpha].index(s[1])+1))
    survivors=live[ok]
    if m!='LI':
     zz=z[ok];waspend=pend[ok];pending[survivors]=-1;primary=survivors[~waspend];pz=zz[~waspend]
     if m=='V1':
      for k,a in enumerate([1,5,9,15,21]):pending[primary[pz==a]]=A+1+k
     if m=='V2'and space:pending[primary[pz==space]]=A+1+word[primary[pz==space]]%3
     word[primary]=np.where(pz==space,0,word[primary]+1);prevtoken[primary]=pz
    live=survivors
    if len(live):depth[b]=max(depth[b],t+1)
   mask=np.zeros(6806,bool);mask[live[pending[live]<0]]=True;joint&=mask
  for k in np.flatnonzero(joint):keys.append([int(ms[k]),int(qs[k]),g])
 return dict(status='EXHAUSTIVE',keys=sorted(keys),depths=depth,visited=len(gv)*6806,seconds=time.monotonic()-t0)
def compare(packet,out):
 r=recount(packet);assert out['status']==r['status']=='EXHAUSTIVE'
 assert out['domain']==out['visited']==r['visited'];assert[c['key']for c in out['candidates']]==r['keys'],('KEY_SET',packet['model'])
 assert out['depths']==r['depths'],('DEPTH',packet['model'],out['depths'],r['depths'])
 count=0
 for c in out['candidates']:
  assert physical(packet['model'],c['key'],c['plaintext'],packet['alphabet'])==packet['ciphertext'];count+=sum(map(len,c['plaintext']))
 return dict(label='PASS',visited=r['visited'],legal=len(r['keys']),depths=r['depths'],reencrypted_characters=count,seconds=r['seconds'],independence='Vector live-key modular inverse census, separately inverted cycle charts, regex forward tokenizer/replay; no production model/search imports.')
