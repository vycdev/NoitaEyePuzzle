import itertools,json
import study
# Apply a label permutation to full paired state, including previous label.
n,r,w=4,2,2;t=(((0,2),),((1,3),));p=(2,0,3,1)
s=study.init_op(n,r,w,t,(0,1)); d,h,last=s
z=(tuple(p[x] for x in d),h,p[last]);f={};g={}
for a in [0,1]*17:
 s,A=study.op_step(s,a,t,n,r,w);z,B=study.op_step(z,a,t,n,r,w)
 assert B==tuple(p[x] for x in A)
 x,y=A[a],B[a];assert f.get(x,y)==y and g.get(y,x)==x;f[x]=y;g[y]=x
# Repeated arrows conflict at the third emission, killing horizon >=3.
xs=[0,1,0,2];ys=[2,3,1,0];live=[];f={};g={};ok=True
for x,y in zip(xs,ys):
 if ok:
  if f.get(x,y)!=y or g.get(y,x)!=x:ok=False
  else:f[x]=y;g[y]=x
 live.append(ok)
assert live==[True,True,False,False]
# Two appearances of one fixed letter in a history, with k=1: its repeated
# transposition cancels, whereas independently redrawn tapes only cancel if equal.
from fractions import Fraction
S=study.swaps(4,1,4);fixed=Fraction(sum(x==x for x in S),len(S)); redraw=Fraction(sum(x==y for x in S for y in S),len(S)**2)
assert fixed==1 and redraw==Fraction(1,3)
print(json.dumps({'relabeled_trajectory_ticks':34,'conflict_live':live,'chart_identity_fixed':str(fixed),'chart_identity_redrawn':str(redraw)}))
