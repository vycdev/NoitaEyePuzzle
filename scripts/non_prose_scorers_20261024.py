"""Generic plaintext structure features. No input access; stdlib only."""
from __future__ import annotations
import collections, functools, math, re, zlib, lzma, random
ALPHABETS={
 'D11':'0123456789 ',
 'D17':'0123456789 ,;:=+-',
 'HEX16':'0123456789ABCDEF',
 'EYE5':'UDLRC',
 'BIN2':'01',
 'CMD8':'MTUW01; ',
 'CMD12':'MTUWSR0123; ',
 'CMD16':'MTUWSR01234567; ',
 'EN27':'ABCDEFGHIJKLMNOPQRSTUVWXYZ ',
}
LENGTHS=[98,102,117,101,136,123,118,119,113]
MINLEN=48
FEATURES=['zlib_saving','lzma_saving','entropy1_deficit','entropy2_deficit','entropy3_deficit','repeat3','repeat6','longest_repeat','period','digit_records','coordinates','key_value','verb_object']
def entropy(items):
 c=collections.Counter(items);n=sum(c.values())
 return -sum(v/n*math.log2(v/n) for v in c.values()) if n else 0.
def coverage(text,pattern):
 matches=list(re.finditer(pattern,text))
 if len(matches)<3:return 0.
 return sum(len(m.group().strip(' ;')) for m in matches)/len(text)
@functools.lru_cache(200000)
def features(text,A):
 n=len(text)
 if n<MINLEN:return None
 raw=bytes(A.index(ch) for ch in text)
 h1=entropy(text);h2=entropy(text[i:i+2] for i in range(n-1));h3=entropy(text[i:i+3] for i in range(n-2))
 # Compression overhead and finite-sample bias are calibrated at each exact length.
 z=1-len(zlib.compress(raw,6))/n
 l=1-len(lzma.compress(raw,format=lzma.FORMAT_XZ,preset=0))/n
 def repeats(k):
  c=collections.Counter(text[i:i+k] for i in range(n-k+1))
  return sum(v-1 for v in c.values())/max(1,n-k+1)
 longest=0
 for k in range(3,min(32,n//2)+1):
  loc={}
  for i in range(n-k+1):
   w=text[i:i+k]
   if w in loc and i-loc[w]>=k:longest=k;break
   loc.setdefault(w,i)
  else:break
 chance=sum((v/n)**2 for v in collections.Counter(text).values())
 period=max((sum(a==b for a,b in zip(text[:-lag],text[lag:]))/(n-lag)-chance for lag in range(1,min(32,n//3)+1)),default=0.)
 groups=re.fullmatch(r'[0-9]{1,8}(?:[ ,;:+-][0-9]{1,8}){2,}[ ,;]?',text)
 digit=0.
 if groups:
  lengths=[len(x) for x in re.findall(r'[0-9]+',text)]
  digit=sum(lengths)/n*collections.Counter(lengths).most_common(1)[0][1]/len(lengths)
 coord=coverage(text,r'(?:^|[; ])[-+]?[0-9]{1,4},[-+]?[0-9]{1,4}(?=$|[; ])')
 kv=coverage(text,r'(?:^|[; ])(?:[A-Z]{1,6}|[0-9]{1,3})=(?:[-+]?[0-9]{1,5}|[A-Z]{1,6})(?=$|[; ])')
 cmd=max(coverage(text,r'(?:^|[; ])[MTUWSR][0-7]{1,4}(?=$|[; ])'),coverage(text,r'(?:^|[; ])[A-Z]{2,8} [A-Z0-9]{1,8}(?=$|[; ])'))
 return [z,l,math.log2(len(A))-h1,math.log2(len(A))-(h2-h1),math.log2(len(A))-(h3-h2),repeats(3),repeats(6),longest/n,period,digit,coord,kv,cmd]
def source(A,n,rng,kind):
 m=len(A)
 if kind=='iid':return ''.join(rng.choice(A) for _ in range(n))
 if kind=='skew':
  weights=[rng.expovariate(1) for _ in A]
  return ''.join(rng.choices(A,weights=weights,k=n))
 if kind=='periodic':
  block=''.join(rng.choice(A) for _ in range(rng.randrange(3,10)))
  return (block*((n+len(block)-1)//len(block)))[:n]
 if kind=='codewords':
  words=[''.join(rng.choice(A) for _ in range(rng.randrange(2,6))) for _ in range(5)]
  s=''
  while len(s)<n:s+=rng.choice(words)
  return s[:n]
 if kind=='counter':
  # Fixed-width counters use ordinal digits; no hidden separators.
  base=m;v=rng.randrange(base**3);s=''
  while len(s)<n:
   digits=[];x=v
   for _ in range(3):digits.append(A[x%base]);x//=base
   s+=''.join(reversed(digits));v=(v+1)%(base**3)
  return s[:n]
 if kind=='records':
  s=''
  while len(s)<n:
   if all(c in A for c in '0123456789 '):s+=f'{rng.randrange(1000):03d} '
   elif all(c in A for c in 'MT01;'):s+=rng.choice('MT')+str(rng.randrange(2))+str(rng.randrange(2))+';'
   elif A==ALPHABETS['EN27']:s+=rng.choice(['MOVE EAST ','TURN LEFT ','USE WAND ','WAIT HERE ','READ BOOK '])
   else:
    b=''.join(rng.choice(A) for _ in range(3));s+=b+A[0]+b+A[1]
  return s[:n]
 if kind=='coordinates':
  assert ',' in A
  s=''
  while len(s)<n:s+=f'{rng.randrange(-999,1000)},{rng.randrange(-999,1000)};'
  return s[:n]
 if kind=='key_value':
  assert '=' in A
  s=''
  while len(s)<n:s+=f'{rng.randrange(8)}={rng.randrange(1000):03d};'
  return s[:n]
 raise ValueError(kind)
def packet(A,rng,kind):
 texts=[source(A,n,rng,kind) for n in LENGTHS]
 # Group dependence is present equally in matched nulls and plants.
 for group,k in [([0,1,2],24),([6,7,8],20)]:
  prefix=texts[group[0]][:k]
  for j in group[1:]:texts[j]=prefix+texts[j][k:]
 return texts
def bag_shuffle(texts,rng):
 out=[]
 for text in texts:
  chars=list(text);rng.shuffle(chars);out.append(''.join(chars))
 return out
def standardized(text,A,baseline):
 f=features(text,A)
 if f is None:return None
 b=baseline[str(len(text))]
 z=[(x-mu)/sd for x,mu,sd in zip(f,b['mean'],b['sd'])]
 return {'score':max(z),'feature':FEATURES[max(range(len(z)),key=z.__getitem__)],'features':f,'z':z,'length':len(text)}
def packet_score(texts,A,baseline):
 scores=[standardized(t,A,baseline) for t in texts]
 eligible=[s['score'] for s in scores if s is not None]
 return (sorted(eligible,reverse=True)[2] if len(eligible)>=3 else -1e9),scores
