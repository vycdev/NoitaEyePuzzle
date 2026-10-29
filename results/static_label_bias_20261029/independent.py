"""Independent physical decoder and direct statistic audit; synthetic inputs only."""
import collections,hashlib,json,math
MASK=(1<<32)-1
class RNG:
 def __init__(self,seed):self.state=seed&MASK
 def below(self,n):
  self.state=(self.state+0x6d2b79f5)&MASK;z=self.state
  z=((z^(z>>15))*(z|1))&MASK
  z=(z^((z+(((z^(z>>7))*(z|61))&MASK))&MASK))&MASK
  return math.floor(((z^(z>>14))&MASK)/4294967296*n)
def rng(trial,phase,t):
 s=json.dumps([105000000,'transition',trial,phase,t],separators=(',',':'))
 return RNG(int.from_bytes(hashlib.sha256(s.encode()).digest()[:4],'little'))
def lcp(a,b):
 for i,(x,y) in enumerate(zip(a,b)):
  if x!=y:return i
 return min(len(a),len(b))
def pull_scatter(deck,U):
 inv=[0]*83
 for destination,origin in enumerate(U):inv[origin]=destination
 out=[None]*83
 for origin,label in enumerate(deck):out[inv[origin]]=label
 return out

def decode(q):
 k=q['key'];R=k['read'];rs=set(R);fav=set(k['favorites']);result=[]
 for ciphertext in q['S']:
  deck=k['deck'][:];last=None;phase=1;plain=[]
  for t,c in enumerate(ciphertext):
   if last is not None:
    pos=deck.index(last)
    if pos in rs:
     other=next(i for i in range(83) if i not in rs);deck[pos],deck[other]=deck[other],deck[pos]
   a=next(i for i,site in enumerate(R) if deck[site]==c);plain.append(a);before=deck[:];r=rng(k['trial'],phase,t)
   if q['hybrid']=='Hb' and q['strength']>0:
    deck=pull_scatter(before,k['S'])
    for x,base in k['pairs'][a]:
     raw=base-int(base>x);u=(raw+(r.below(1000000000)+.5)/1000000000)/82
     ys=[j for j in range(83) if j!=x];w=[]
     for y in ys:
      delta=(int(x in rs)-int(y in rs))*(int(deck[y] in fav)-int(deck[x] in fav));w.append(math.exp(q['strength']*delta))
     target=u*sum(w);y=ys[-1]
     for j,weight in zip(ys,w):
      target-=weight
      if target<=0:y=j;break
     deck[x],deck[y]=deck[y],deck[x]
   else:deck=pull_scatter(before,k['actions'][a])
   if q['hybrid']=='Ha' and q['strength']>0:
    selected=[]
    for site in R:
     if before[site] in fav and deck.index(before[site]) not in rs:
      if (r.below(1000000000)+.5)/1000000000<q['strength']:selected.append(site)
    for site in selected:
     other=deck.index(before[site]);deck[site],deck[other]=deck[other],deck[site]
   phase=(1664525*phase+a+1013904223)&MASK;last=c
  result.append(plain)
 return result

def measure(S,opening,clusters,lam):
 U=[s[o:] for s,o in zip(S,opening)];n=list(map(len,U));N=sum(n);C=[collections.Counter(s) for s in U];pooled=collections.Counter(x for s in U for x in s)
 b=(83*sum(v*v for v in pooled.values())-N*N)/N
 ci=cx=0.;g={i:j for j,a in enumerate(clusters) for i in a}
 for i in range(9):
  for j in range(i+1,9):
   term=83/N*2*math.fsum((C[i][a]-n[i]/83)*(C[j][a]-n[j]/83) for a in range(83))
   if g[i]==g[j]:ci+=term
   else:cx+=term
 S2=0
 for i in range(9):
  for j in range(i+1,9):
   d=lcp(S[i],S[j]);end=min(len(S[i]),len(S[j]))
   if 0<d<end:S2+=sum(S[i][t]==S[j][t] for t in range(d+1,min(d+33,end)))
 return dict(b=b,C6=ci+cx,C6_in=ci,C6_x=cx,X=cx-lam*ci,S2=S2)
