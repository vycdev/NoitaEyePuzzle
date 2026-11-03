"""Exactly two changes: fixed cycle-walk naming plus one unit/gear change."""
from m64_pin_common import *
import m64_pin_basemodels as old
CFG={'GXV':('G1','V1'),'GXW':('G1','V2'),'GXD':('G1','DG'),'GXR':('G2','R1'),'GXH':('G1','GEAR')}
IDS=list(CFG)
def alphabet(m):return ABC
def gs(m):return range(625 if m=='GXH'else 125 if CFG[m][0]=='G1'else 25)
def domain(m):return 82*83*len(gs(m))
def permutation(m,g):return old.permutation(CFG[m][0],g//5 if m=='GXH'else g)
def tokens(m,s):return old.tokens('G1'if m=='GXH'else CFG[m][1],s)
def untokens(m,zs,complete=True):return old.untokens('G1'if m=='GXH'else CFG[m][1],zs,complete)
def rate(m,g,b,t):return pow(1+g%5,b*(b+1)//2,83)if m=='GXH'and t>=24 else 1
def encode(m,key,pt):
 mult,q,g=key;P=permutation(m,g);out=[]
 for b,s in enumerate(pt):
  x=0;row=[]
  for t,z in enumerate(tokens(m,s)):
   x=(x+rate(m,g,b,t)*z)%83;row.append(P[(mult*x+q)%83])
  out.append(row)
 return out
def decode(m,key,ct):
 mult,q,g=key;P=permutation(m,g);I=[P.index(y)for y in range(83)];mi=pow(mult,-1,83);out=[]
 for b,row in enumerate(ct):
  previous=0;zs=[]
  for t,y in enumerate(row):
   x=(I[y]-q)*mi%83;zs.append((x-previous)*pow(rate(m,g,b,t),-1,83)%83);previous=x
  text=untokens(m,zs)
  if text is None:return None
  out.append(text)
 return out
def drawkey(m,seed):
 rng=random.Random(seed);return[rng.randrange(1,83),rng.randrange(83),rng.choice(list(gs(m)))]
