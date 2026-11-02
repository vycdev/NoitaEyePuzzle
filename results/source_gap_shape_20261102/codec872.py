"""868 I_ARC law, extended only by explicit bank/support/depth/steps."""
from common872 import *
def uniform_bank(rng,A):
 extra=83-2*A;total=extra+A-1;cuts=sorted(rng.sample(range(total),A-1));marks=[-1,*cuts,total]
 gaps=[2+marks[i]-marks[i-1]-1 for i in range(1,len(marks))];at=rng.randrange(83);bank=[]
 for d in gaps:bank.append(at);at=(at+d)%83
 return bank

def make_key(trial,A,arm='I_ARC',spec=None):
 rng=random.Random(seed('key',trial,A));deck=list(range(83));rng.shuffle(deck)
 if spec is None:spec=dict(kind='uniform',sx=14,sy=13,d=3,r=1,step=1)
 rot=0
 if spec['kind']=='uniform':bank=uniform_bank(rng,A)
 elif spec['kind']=='fixed':
  base=spec['banks'][str(A)];rot=rng.randrange(83);bank=[(p+rot)%83 for p in base];offset=rng.randrange(A);bank=bank[offset:]+bank[:offset]
 else:raise ValueError('unknown bank sampler')
 step=spec.get('step',1);bank=[(p*step)%83 for p in bank];X=set(bank);assert len(X)==A and not X&{(p+step)%83 for p in X}
 inv=pow(step,-1,83);order=lambda p:((p*inv-rot)%83 if spec.get('anchored',False)else (p*inv)%83)
 if spec.get('support','first')=='spread':
  xx=sorted(X,key=order);yy=sorted(set(range(83))-X,key=order)
  sx=[xx[i*len(xx)//spec['sx']]for i in range(spec['sx'])];sy=[yy[i*len(yy)//spec['sy']]for i in range(spec['sy'])]
 else:sx=sorted(X,key=order)[:spec['sx']];sy=sorted(set(range(83))-X,key=order)[:spec['sy']]
 actions=[]
 for a in range(A):
  P=list(range(83))
  for support in [sx,sy]:
   v=support[:];rng.shuffle(v)
   for j in range(min(3,len(v)//2)):x,y=v[2*j:2*j+2];P[x],P[y]=P[y],P[x]
  actions.append([(x+step)%83 for x in P])
 return dict(deck=deck,read=bank,S=[(x+step)%83 for x in range(83)],actions=actions,d=spec['d'],r=spec.get('r',1),sx=sx,sy=sy,sampler=arm,spec=spec)

def encode(pt,key):
 deck=key['deck'][:];d=key['d'];q=[-1]*d;out=[];A=len(key['read']);r=key.get('r',1)
 for a in pt:
  shift=r*sum(a+1 for a in q if a>=0);out.append(deck[key['read'][(a+shift)%A]])
  old=q.pop(0)if d else a;U=key['S']if old<0 else key['actions'][old];deck=[deck[p]for p in U]
  if d:q.append(a)
 return out
