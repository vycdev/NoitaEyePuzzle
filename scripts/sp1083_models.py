from sp1083_common import *
def table(m,n=83,A=27):
 if not isinstance(m,str):return m
 def h(s):
  if m=='CYL7':return 1+(s//7)%27
  if m=='MATRIX9':return 1+(3*(s%9)+(s//9)%3)%27
  if m.startswith('P'):return 1+(s//int(m[1:]))%27
  raise ValueError(m)
 return [[(s+(a+1)*pow(h(s),-1,n))%n for a in range(A)]for s in range(n)]
def forward(w,pt,n=83):
 out=[]
 for r in pt:
  s=w['key'];cy=[]
  for a in r:s=(s+(a+1)*w['c'][s])%n;cy.append(w['naming'][s])
  out.append(cy)
 return out
def encode(m,q,pt,sigma=None,n=83,A=27):
 T=table(m,n,A);sigma=list(range(n))if sigma is None else sigma;out=[]
 for r in pt:
  s=q;cy=[]
  for a in r:s=T[s][a];cy.append(sigma[s])
  out.append(cy)
 return out
