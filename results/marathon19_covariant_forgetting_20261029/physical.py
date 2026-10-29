"""Independent inverse-location replay for all read-only register arms."""
from common import *
OLD=load('oldphysical295',SP/'physical.py')
def inv(p):
 q=[0]*len(p)
 for i,x in enumerate(p):q[x]=i
 return q
def codec(k,seq,decode=False):
 n=len(k['deck']);A=len(k['read']);R=k['read'];loc=inv(k['deck']);U=[inv(u) for u in k['actions']];last=-1;spare=min(set(range(n))-set(R));out=[];guards=0
 h=[];h0=[];h1=[];active=0;q=15 if k['id']=='ME4' else 0;prev=-1;held=A
 for value in seq:
  Q=list(range(n));tapes=[];id=k['id']
  if id=='LF4':
   g=sum(h)%A
   for a in range(A):Q[R[a]]=R[(g-a)%A]
  elif id=='GC4':
   parity=sum(k['code'][a] for a in h)%2
   for c in range(2):
    if (parity+c)%2 and k['class_pairs'][c]:
     x,y=k['class_pairs'][c];Q[x],Q[y]=Q[y],Q[x]
  else:
   if id=='AG8':tapes=[] if held==A else [held]
   elif id=='SH8':
    dwell=0
    for x in reversed(h):
     if x!=prev:break
     dwell+=1
    tapes=h[:len(h)-dwell]
   elif id=='RS8':tapes=h
   elif id=='DS8':tapes=h1 if active else h0
   elif id in ['CT5','CY4','BP4']:tapes=[q]
   elif id=='ME4':tapes=[b for b in range(4) if q&(1<<b)]
   elif id=='MJ8':
    vote=sum(1 if k['code'][a] else -1 for a in h);tapes=[0 if vote>0 else 1] if vote else []
   elif id=='MA8':tapes=[min(h,key=lambda a:k['rank'][a])] if h else []
   else:raise ValueError(id)
   for index in tapes:
    x,y=k['reader_pairs'][index];Q[x],Q[y]=Q[y],Q[x]
  IQ=inv(Q);P=[IQ[p] for p in loc]
  if last>=0 and P[last] in R:
   other=P.index(spare);P[last],P[other]=P[other],P[last];guards+=1
  a=R.index(P[value]) if decode else value;c=value if decode else P.index(R[a]);assert c!=last
  out.append(a if decode else c);last=c;loc=[U[a][p] for p in loc]
  if id=='AG8' and a==prev:held=a
  if id=='CT5':q=min(31,q//2+k['charge'][a])
  if id=='ME4':q=15 if a==k['mark'] else q&k['mask'][a]
  if id=='CY4':q=(q+1)%4 if k['code'][a]==0 else 0 if q==3 else q
  if id=='BP4':q=((q<<1)^k['rank'][a])&15
  if id=='DS8':
   h0=(h0+[a])[-4:];h1=(h1+[a])[-4:]
   if a==k['mark']:active=0;h1=[]
   if a==k['mark2']:active=1;h0=[]
  h=(h+[a])[-k['H']:]
  if id=='RS8' and a==k['mark']:h=[]
  prev=a
 return out,guards
def verify(packet):
 if packet['id'] in ['K0','K1W8','K2W8','TB3']:return OLD.verify(packet)
 k=packet['key'];N=len(k['deck']);assert sorted(k['deck'])==list(range(N));assert all(sorted(u)==list(range(N)) for u in k['actions']);chars=0
 for p,c,t in zip(packet['pt'],packet['S'],packet['trace']):
  d,g=codec(k,c,True);e,g2=codec(k,p,False);assert d==p and e==c and g==g2==t['guards'];chars+=len(p)
 return chars
