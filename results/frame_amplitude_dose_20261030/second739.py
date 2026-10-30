"""Independent physical location codec; no production gather/action calls."""
from common739 import *
sys.path.insert(0,str(D/'reused611'))
from second599 import verify as reference_verify

def inverse(p):
 q=[0]*len(p)
 for i,x in enumerate(p):q[x]=i
 assert sorted(p)==list(range(len(p)));return q

def codec(k,w,decode=False):
 n=k['n'];A=k['A'];pos=inverse(k['deck']);lm=k['letter_map'];im=inverse(lm);u=0;hist=[0,0,0];h=0;Q=list(range(n));out=[]
 for x in w:
  a=pos[x] if decode else lm[x];assert 0<=a<A
  out.append(im[a] if decode else pos.index(a));V=list(range(n))
  if k['law']=='FRAME_SUM':
   u=(u+a)%3
   if a==0:V=k['T'][u];u=0
  elif k['law']=='FRAME_PRODUCT':
   if a==0:V=Q;Q=list(range(n))
   else:Q=[Q[k['P'][a][j]] for j in range(n)]
  elif k['law']=='SUFFIX_SHUTTER':
   if a==0:V=k['T'][(hist[0]+2*hist[1]+hist[2])%3]
   hist=hist[1:]+[a]
  elif k['law']=='DESCENT_SHUTTER':V=k['pair'][h][a] if h>a else V
  else:
   H=k['P'][h];P=k['P'][a];ih=inverse(H);ip=inverse(P);V=[ih[ip[H[P[j]]]] for j in range(n)]
  back=inverse(V);pos=[back[(p-k['c'])%n] for p in pos];h=a
 return out

def verify(p):
 if p['key'].get('kind')!='CAGE':return reference_verify(p)
 for w,s in zip(p['pt'],p['S']):assert codec(p['key'],w)==s and codec(p['key'],s,True)==w,(p['id'],p['trial'])
 return sum(map(len,p['pt']))
