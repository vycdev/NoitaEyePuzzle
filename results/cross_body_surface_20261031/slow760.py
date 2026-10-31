"""Separately written body-pair enumeration, deduplicated by explicit tree ancestry."""
import itertools,collections,math
L=[98,102,117,101,136,123,118,119,113];OPEN=[24,24,24,5,9,5,20,20,20];OFF=[sum(L[:i])for i in range(9)];N=sum(L)
CLADES=[(set(range(9)),2),({0,1,2},24),({3,4,5,6,7,8},5),({4,6,7,8},9),({6,7,8},20)]
def branch(i,t):
 peers={i}
 for g,n in CLADES:
  if i in g and t<n:peers|=g
 return min(q for q in peers if t<L[q])
def recount(S,H):
 # One entry per unordered pair of position nodes, independently of vector geometry.
 cells={};mask=set()
 for h in H:
  for k in range(h['length']):
   i,j=h['i'],h['j'];t,u=h['start']+k,h['other_start']+k
   mask.add(tuple(sorted(((branch(i,t),t),(branch(j,u),u)))))
 for i in range(9):
  for j in range(9):
   if i==j:continue
   f=max(n for g,n in CLADES if i in g and j in g)
   for t in range(f+1,L[i]):
    for u in range(max(t,f+1),min(L[j],t+65)):
     d=u-t
     if not d:continue
     a,b=(branch(i,t),t),(branch(j,u),u)
     key=tuple(sorted((a,b)));lag=t-f
     di=0 if d==1 else 1 if d==2 else 2 if d<=4 else 3 if d<=8 else 4 if d<=12 else 5 if d<=32 else 6
     li=0 if lag<=8 else 1 if lag<=16 else 2 if lag<=32 else 3 if lag<=64 else 4
     val=(di*5+li,int(S[i][t]==S[j][u]),key in mask)
     if key in cells:assert cells[key]==val
     cells[key]=val
 out={}
 for tag in ('raw','M'):
  c=[0]*35;op=[0]*35
  for k,hit,masked in cells.values():
   if tag=='M'and masked:continue
   op[k]+=1;c[k]+=hit
  out[tag]=dict(C=c,Op=op)
 return out
