"""Independent physical scatter codec. No production codec/action calls."""
from common710 import *
sys.path.insert(0,str(D/'reused611'))
from second599 import verify as inherited_verify

def inverse(p):
 assert sorted(p)==list(range(len(p)));q=[0]*len(p)
 for i,x in enumerate(p):q[x]=i
 return q

def actions(k):
 n=k['n'];out=[]
 for h in range(k['A']):
  row=[]
  for a in range(k['A']):
   # Construct inverse T by physical position scattering, reversing swaps.
   invT=list(range(n))
   for x,y in reversed(k['pairs'][h][a] if k['id']=='PAIR_CAGE' else k['pairs'][a]):invT[x],invT[y]=invT[y],invT[x]
   if k['id']=='PAIR_HINGE':
    P=k['charts'][h];ip=inverse(P);invT=[ip[invT[P[x]]] for x in range(n)]
   # U=C*T; inverseU=invT*inverseC.
   row.append([invT[(x-k['shift'])%n] for x in range(n)])
  out.append(row)
 return out

def codec(k,w,decode=False,back=None):
 pos=inverse(k['deck']);h=k['h0'];out=[];back=back or actions(k)
 for x in w:
  a=pos[x] if decode else x;assert 0<=a<k['A']
  out.append(a if decode else pos.index(a));pos=[back[h][a][p] for p in pos];h=a
 return out

def verify(p):
 if p['key'].get('kind')!='PAIR':return inherited_verify(p)
 k=p['key'];back=actions(k)
 for pt,s in zip(p['pt'],p['S']):assert codec(k,pt,back=back)==s and codec(k,s,True,back)==pt,(p['id'],p['trial'])
 return sum(map(len,p['pt']))
