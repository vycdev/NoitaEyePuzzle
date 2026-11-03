"""Independent physical puzzle-card codec from public PRNGs and949/981 specs.
Imports no native census or production table expansion.
"""
from m69c_989_common import *
class Rand:
 def __init__(self,k,s):
  self.k=k;self.s=s
  if k<2:self.s=s%2147483647 or 1
  if k==4:self.s=(s^0x5deece66d)&((1<<48)-1)
  if k==3:self.r=random.Random(s)
  if k==2:
   state=[s]
   for i in range(1,624):state.append((1812433253*(state[-1]^(state[-1]>>30))+i)&0xffffffff)
   self.r=random.Random();self.r.setstate((3,tuple(state+[624]),None))
 def next(self):
  if self.k<2:self.s=self.s*([16807,48271][self.k])%2147483647;return self.s
  if self.k in(2,3):return self.r.getrandbits(32)
  if self.k==4:self.s=(self.s*25214903917+11)%2**48;return self.s>>16
  self.s=(214013*self.s+2531011)%2**32;return(self.s>>16)&32767
 def below(self,n):
  if self.k==3:return self.r.randrange(n)
  if self.k==4:
   r=self.next()>>1
   if n&(n-1)==0:return n*r>>31
   v=r%n
   while r-v+n-1>=2**31:r=self.next()>>1;v=r%n
   return v
  return self.next()%n
 def shuffle(self,x):
  x=list(x)
  for i in range(len(x)-1,0,-1):
   j=self.below(i+1);x[i],x[j]=x[j],x[i]
  return x

def ordering(rule,n,a,w):
 v=list(range(n));z=a+w[a%6]
 if rule==0:
  v=[];used=set()
  for j in range(n):
   x=(w[(a+1)%6]+j)%n;y=(z-x)%n
   if x!=y and x not in used and y not in used:v.extend([x,y]);used|={x,y}
  v += [x for x in range(n)if x not in used]
 if rule==1:
  for k in range(3):
   for marker,step in [(n-2,1+(a+w[k])%3),(n-1,1+(a+w[k+3])%4)]:
    p=v.index(marker);v.remove(marker);v.insert((p+step)%(n-1),marker)
   i,j=sorted([v.index(n-2),v.index(n-1)]);v=v[j+1:]+v[i:j+1]+v[:i]
 if rule==2:v.sort(key=lambda i:(math.gcd(i+1,z+1),(i+w[(a+1)%6])%n,i))
 if rule==3:
  for _ in range(1+z%12):v=[q for pair in itertools.zip_longest(v[:(n+1)//2],v[(n+1)//2:])for q in pair if q is not None]
 if rule==4:
  m=n+n%2;ring=list(range(1,m));r=z%(m-1);seq=[0]+ring[r:]+ring[:r];v=[q for i in range(m//2)if seq[i]<n and seq[-1-i]<n for q in[seq[i],seq[-1-i]]];v += [q for q in range(n)if q not in v]
 if rule==5:v.sort(key=lambda i:int(f'{i^((z+w[0])%16):04b}'[::-1],2))
 return v

def tables(j,s):
 k=j%6;r=Rand(k,s);deck=r.shuffle(range(83));bank=[83*a//27 for a in range(27)];other=[p for p in range(83)if p not in bank];actions=[]
 if j<6:seeds=[r.next()for _ in range(27)]
 else:w=[r.below(27)for _ in range(6)]
 for a in range(27):
  T=list(range(83))
  if j<6:
   rng=Rand(k,seeds[a])
   for group in [bank,other]:
    shuffled=rng.shuffle(group)
    for x,y in zip(group,shuffled):T[x]=y
   pull=[T[(p+1)%83]for p in range(83)]
  else:
   for group in [bank[:14],other[:13]]:
    v=ordering(k,len(group),a,w)
    for i in range(0,6,2):x,y=group[v[i]],group[v[i+1]];T[x],T[y]=T[y],T[x]
   pull=[(T[p]+1)%83 for p in range(83)]
  actions.append(pull)
 return deck,actions

def codec(j,s,packet,decode=False):
 deck,pulls=tables(j,s);initial=[deck.index(y)for y in range(83)];inverse=[[p.index(q)for q in range(83)]for p in pulls];bank=[83*a//27 for a in range(27)];result=[]
 for body in packet:
  positions=initial[:];out=[];letters=[]
  for t,v in enumerate(body):
   shift=sum(a+1 for a in letters[-3:])if j>=6 else 0
   if decode:
    p=positions[v]
    if p not in bank:return None
    a=(bank.index(p)-shift)%27;out.append(a)
   else:
    a=v;out.append(positions.index(bank[(a+shift)%27]))
   if j>=6 and t<3:positions=[(p-1)%83 for p in positions]
   else:
    action=inverse[a if j<6 else letters[t-3]];positions=[action[p]for p in positions]
   letters.append(a)
  result.append(out)
 return result

def facts(ct,src):
 validate_framing(ct)
 assert all(x!=y for row in ct for x,y in zip(row,row[1:])), 'ADJACENT_DOUBLE'
 def pat(x):
  seen={};return[seen.setdefault(z,len(seen))for z in x]
 copies=sum(pat(ct[b][s:s+n])==pat(ct[c][t:t+n])for b,s,c,t,n in src['pairs'])
 return dict(opening_forks=36,shifted_copies=copies,total_copies=18,no_doubles=True)

def provenance(src):
 text=(G/'books'/f'A27_{src["book"]}.txt').read_text();out=[[None]*n for n in L]
 for w in src['windows']:
  s=text[w['offset']:w['offset']+w['length']]
  for i,c in enumerate(s):
   p=w['start']+i;b=w['body'];assert out[b][p]in(None,c);out[b][p]=c
 assert [''.join(x)for x in out]==src['text'];return 1027
