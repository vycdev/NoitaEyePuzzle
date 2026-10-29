"""Step312 copy of published step271 location counter; adds K0 and LF4 only."""
import hashlib,json
MASK=2**32-1
class RNG:
 def __init__(self,*tags):self.s=int.from_bytes(hashlib.sha256(json.dumps([271000000,*tags],separators=(',',':')).encode()).digest()[:4],'little')
 def below(self,n):
  self.s=(self.s+0x6D2B79F5)&MASK;t=((self.s^(self.s>>15))*(1|self.s))&MASK
  t=((t+(((t^(t>>7))*(61|t))&MASK))&MASK)^t
  return ((t^(t>>14))&MASK)*n//2**32

def shuffle(xs,r):
 a=list(xs)
 for i in range(len(a)-1,0,-1):j=r.below(i+1);a[i],a[j]=a[j],a[i]
 return a

def inverse(p):
 q=[0]*len(p)
 for i,x in enumerate(p):q[x]=i
 return q
class Machine:
 def __init__(self,k):
  self.k=k;self.cache={};self.base=inverse(k['deck']);self.invactions=[inverse(u) for u in k['actions']]
  assert sorted(k['deck'])==list(range(83)) and len(set(k['read']))==len(k['read'])
  if k['id']=='RA12':
   for a,ps in enumerate(k['core_pairs']):
    t=list(range(83))
    for x,y in ps:t[x],t[y]=t[y],t[x]
    assert [k['S'][i] for i in t]==k['actions'][a]
 def invchart(self,h):
  k=self.k;tag=h if k['id']=='RA12' else sum(pow(2,i,83)*a for i,a in enumerate(h))%83
  s=json.dumps(tag,separators=(',',':'))
  if s not in self.cache:
   r=RNG('chart',k['id'],k['trial'],tag);b=list(range(83))
   for pool in [k['regionF'],k['regionN']]:
    for x,y in zip(pool,shuffle(pool,r)):b[x]=y
   self.cache[s]=inverse(b)
  return self.cache[s]
 def codec(self,seq,decode=True):
  k=self.k;ident=k['id'];A=len(k['read']);hist=[] if ident in ['TB3','FA16','RP16','K0','LF4','LF3'] else [A]*k['H'];current=self.base.copy();last=None;out=[];guards=0
  spare=min(set(range(83))-set(k['read']))
  for val in seq:
   if ident in ['TB3','K0']:loc=current.copy()
   elif ident in ['LF4','LF3']:
    chart=list(range(83));total=sum(hist)%A
    for a,reader in enumerate(k['read']):chart[reader]=k['read'][(total-a)%A]
    ichart=inverse(chart);loc=[ichart[p] for p in current]
   elif ident=='RA12':inv=self.invchart(hist);loc=[inv[p] for p in current]
   elif ident=='RP16':
    loc=self.base.copy()
    for a in hist:loc=[self.invactions[a][p] for p in loc]
   elif ident=='FA16':
    # compose2x2 upper triangular matrices independently, then invert location
    aa,bb=1,0
    for a in hist:aa,bb=aa*k['alpha'][a]%83,(bb+aa*k['beta'][a])%83
    ia=pow(aa,-1,83);loc=[ia*(x-bb)%83 for x in self.base]
   elif ident=='SR12':inv=self.invchart(hist);loc=[inv[p] for p in self.base]
   else:raise ValueError(ident)
   if last is not None and loc[last] in k['read']:
    other=loc.index(spare);loc[last],loc[other]=loc[other],loc[last];guards+=1
   if decode:a=k['read'].index(loc[val]);c=val
   else:a=val;c=loc.index(k['read'][a])
   assert c!=last;out.append(a if decode else c);last=c
   if ident in ['TB3','RA12','K0','LF4','LF3']:current=[self.invactions[a][p] for p in current]
   if k['H']:hist=(hist+[a])[-k['H']:]
  return out,guards

def verify(q):
 m=Machine(q['key']);chars=0;guards=[]
 for p,c in zip(q['pt'],q['S']):
  dec,g=m.codec(c,True);enc,g2=m.codec(p,False)
  assert dec==p and enc==c and g==g2;chars+=len(p);guards.append(g)
 assert guards==[s['guards'] for s in q['trace']]
 return chars
