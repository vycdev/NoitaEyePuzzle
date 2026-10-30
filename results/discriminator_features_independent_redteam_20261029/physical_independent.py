"""Synthetic validation only: direct site-to-label physical replay of all arms."""
import hashlib,json
M=2**32-1
class Generator:
 def __init__(self,*tag):self.state=int.from_bytes(hashlib.sha256(json.dumps([271000000,*tag],separators=(',',':')).encode()).digest()[:4],'little')
 def next(self,n):
  self.state=(self.state+0x6d2b79f5)&M;t=((self.state^(self.state>>15))*(1|self.state))&M;t=((t+(((t^(t>>7))*(61|t))&M))&M)^t;return ((t^(t>>14))&M)*n//2**32
 def permutation(self,p):
  a=list(p)
  for i in range(len(a)-1,0,-1):
   j=self.next(i+1);a[i],a[j]=a[j],a[i]
  return a

def replay(key,text,decode):
 ident=key['id'];read=key['read'];count=len(read); deck=list(key['deck']);last=None;history=[count]*key['H'] if ident=='SR12' else [];out=[];guards=0
 assert sorted(deck)==list(range(83)) and len(set(read))==count
 spare=min(set(range(83))-set(read))
 for value in text:
  if ident in ('K0','TB3'):effective=deck.copy()
  elif ident in ('LF3','LF4'):
   chart=list(range(83));shift=sum(history)%count
   for i,site in enumerate(read):chart[site]=read[(shift-i)%count]
   effective=[deck[chart[i]] for i in range(83)]
  elif ident=='FA16':
   a,b=1,0
   for h in history:a,b=a*key['alpha'][h]%83,(b+a*key['beta'][h])%83
   effective=[key['deck'][(a*i+b)%83] for i in range(83)]
  elif ident=='SR12':
   tag=sum(pow(2,i,83)*h for i,h in enumerate(history))%83
   gen=Generator('chart',ident,key['trial'],tag);chart=list(range(83))
   for region in (key['regionF'],key['regionN']):
    for x,y in zip(region,gen.permutation(region)):chart[x]=y
   effective=[key['deck'][chart[i]] for i in range(83)]
  else:raise ValueError('unrecognized arm '+ident)
  if last is not None and last in (effective[i] for i in read):
   site=effective.index(last);effective[site],effective[spare]=effective[spare],effective[site];guards+=1
  if decode:
   label=value;symbol=read.index(effective.index(label));out.append(symbol)
  else:
   symbol=value;label=effective[read[symbol]];out.append(label)
  if label==last:raise AssertionError('guard failed')
  last=label
  if ident in ('TB3','K0','LF3','LF4'):
   perm=key['actions'][symbol];assert len(perm)==83 and len(set(perm))==83
   deck=[deck[x] for x in perm]
  if key['H']:history=(history+[symbol])[-key['H']:]
 return out,guards

def verify(record):
 lengths=[]
 for s,p,tr in zip(record['S'],record['pt'],record['trace']):
  a,g=replay(record['key'],s,True);b,h=replay(record['key'],p,False)
  assert a==p and b==s and g==h==tr['guards'];lengths.append(len(p))
 assert tuple(lengths)==(98,102,117,101,136,123,118,119,113)
 return sum(lengths)
