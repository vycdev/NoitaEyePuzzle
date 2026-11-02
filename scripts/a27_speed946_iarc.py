"""Card-pull encoder. The independent decoder is in decoder868.py."""
from a27_speed946_sourcecommon import *
def seed(*tags):return int.from_bytes(hashlib.sha256(canon([918,*tags]).encode()).digest()[:8],'little')
def make_key(trial,A):
 rng=random.Random(seed('key',trial,A));deck=list(range(83));rng.shuffle(deck)
 extra=83-2*A;total=extra+A-1;cuts=sorted(rng.sample(range(total),A-1));marks=[-1,*cuts,total]
 gaps=[2+marks[i]-marks[i-1]-1 for i in range(1,len(marks))];at=rng.randrange(83);bank=[]
 for d in gaps:bank.append(at);at=(at+d)%83
 X=set(bank);assert len(X)==A and not X&{(p+1)%83 for p in X}
 sx=sorted(X)[:14];sy=[p for p in range(83)if p not in X][:13];actions=[]
 for a in range(A):
  P=list(range(83))
  for support in [sx,sy]:
   v=support[:];rng.shuffle(v)
   for j in range(3):x,y=v[2*j:2*j+2];P[x],P[y]=P[y],P[x]
  actions.append([(x+1)%83 for x in P])
 return dict(deck=deck,read=bank,S=[(x+1)%83 for x in range(83)],actions=actions,d=3)
def encode(pt,key,quarantine):
 deck=key['deck'][:];q=[-1]*3;hist=[];out=[];n=0;A=len(key['read']);bank=set(key['read']);space=A-1
 for a in pt:
  # Release the penultimate card after a word boundary, not at a fitted clock.
  banned=hist[-1:]+(hist[-2:-1]if len(hist)>1 and(not q or q[-1]!=space)else[])
  if quarantine:
   for c in banned:
    p=deck.index(c)
    if p in bank:
     spare=next(s for s in range(83)if s not in bank and deck[s]not in banned)
     deck[p],deck[spare]=deck[spare],deck[p];n+=1
  shift=sum(a+1 for a in q if a>=0);c=deck[key['read'][(a+shift)%A]];out.append(c);hist.append(c)
  old=q.pop(0);U=key['S']if old<0 else key['actions'][old];deck=[deck[p]for p in U];q.append(a)
 return out,n
