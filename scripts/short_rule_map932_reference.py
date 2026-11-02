"""Finite explicit human-rule keys. No PRNG is called by expand()."""
from short_rule_map932_common import *
IDS=['H1','H2','H3','B1','B2','B3','L1','L2','L3','M1','M2','M3']
NEW={'H2','H3','B3','L1','L2','M1','M2'}
NAMES={'H1':'keyword cut matching','H2':'keyword out-riffle matching','H3':'two-marker triple-cut matching','B1':'four reusable rule tiles','B2':'hinged reflection pairs','B3':'round-robin domino matching','L1':'bit-reversal threading','L2':'Josephus elimination deal','L3':'coprime arithmetic stride','M1':'quadratic residue ranking','M2':'factoradic rule counter','M3':'eight-entry reused swap table'}
def bits(law,A):
 # Key domain includes all keywords, even aliases; model ID is public/frozen.
 return 6*math.log2(A)+math.log2(82*83)+(16 if law=='M2'else 0)+(16 if law=='M3'else 0)
def sample(law,trial,A):
 r=random.Random(seed('explicit-parameter-sampling',law,trial,A))
 return dict(law=law,A=A,word=[r.randrange(A)for _ in range(6)],label_multiplier=r.randrange(1,83),label_offset=r.randrange(83),counter=r.randrange(65536)if law=='M2'else 0,table=[r.randrange(4)for _ in range(8)]if law=='M3'else [])
def rotate(v,n):n%=len(v);return v[n:]+v[:n]
def permutation(law,n,a,w,counter,table):
 v=list(range(n));z=a+w[a%6]
 if law=='H1':v=rotate(v,z)
 elif law=='H2':
  for _ in range(1+z%12):v=[x for p in itertools.zip_longest(v[:(n+1)//2],v[(n+1)//2:])for x in p if x is not None]
 elif law=='H3':
  for k in range(3):
   for marker,d in [(n-2,1+(a+w[k])%3),(n-1,1+(a+w[k+3])%4)]:
    at=v.index(marker);v.pop(at);v.insert((at+d)%(n-1),marker)
   x,y=sorted([v.index(n-2),v.index(n-1)]);v=v[y+1:]+v[x:y+1]+v[:x]
 elif law=='B1':
  code=(a+w[a%6])%4
  v=[v, v[::2]+v[1::2],v[::-1],v[1::2][::-1]+v[::2]][code]
 elif law=='B3':
  m=n+(n%2);circle=rotate(list(range(1,m)),z%(m-1));seq=[0]+circle
  pairs=[(seq[i],seq[m-1-i])for i in range(m//2)];v=[x for pair in pairs if all(x<n for x in pair)for x in pair]
  v += [x for x in range(n)if x not in v]
 elif law=='L1':
  width=(n-1).bit_length();v.sort(key=lambda i:(int(format(i^((z+w[0])%16),'04b')[::-1],2),i))
 elif law=='L2':
  pool=v;v=[];at=0;step=2+z%11
  while pool:at=(at+step-1)%len(pool);v.append(pool.pop(at))
 elif law=='L3':
  units=[i for i in range(1,n)if math.gcd(i,n)==1];u=units[z%len(units)];v=[(u*i+w[(a+1)%6])%n for i in range(n)]
 elif law=='M1':v.sort(key=lambda i:((i*i+(a+w[a%6]+1)*i+w[(a+1)%6])%83,i))
 elif law=='M2':
  rank=((a+1)*(counter+1)+w[a%6])%math.factorial(n);pool=v;v=[]
  for k in range(n,0,-1):q,rank=divmod(rank,math.factorial(k-1));v.append(pool.pop(q))
 elif law=='M3':
  code=table[(a+w[a%6])%8];v=rotate(v,(code*(n//4)+a//8)%n)
 elif law=='B2':
  axis=z%n;pairs=[];used=set()
  for x in rotate(list(range(n)),w[(a+1)%6]):
   y=(axis-x)%n
   if x!=y and x not in used and y not in used:pairs.append((x,y));used|={x,y}
  v=[x for pair in pairs for x in pair]+[x for x in range(n)if x not in used]
 else:raise ValueError(law)
 assert sorted(v)==list(range(n)),(law,n,v)
 return v

def expand(p):
 A=p['A'];w=p['word'];law=p['law'];read=[83*a//A for a in range(A)]
 # Each reader is separated by at least two sites, including cyclic wrap.
 R=set(read);assert not R&{(x+1)%83 for x in R}
 supports=[read[:14],[x for x in range(83)if x not in R][:13]];actions=[]
 for a in range(A):
  T=list(range(83))
  for ri,support in enumerate(supports):
   order=permutation(law,len(support),a,w,p['counter'],p['table'])
   for j in range(3):x,y=(support[order[2*j]],support[order[2*j+1]]);T[x],T[y]=T[y],T[x]
  actions.append([(x+1)%83 for x in T])
 deck=[(p['label_multiplier']*x+p['label_offset'])%83 for x in range(83)]
 # Keyword columnar route explicitly keys all 83 labels without hidden entropy.
 columns=sorted(range(6),key=lambda j:(w[j],j));route=[x for j in columns for x in range(j,83,6)];deck=[deck[x]for x in route]
 k=dict(deck=deck,read=read,S=[(x+1)%83 for x in range(83)],actions=actions,d=3,kind='IRREG',guard=False,params=p)
 assert sorted(deck)==list(range(83))
 assert all(sorted(u)==list(range(83))and not any(u[x]in R for x in R)for u in actions)
 return k

# Catalogue addendum after the detailed prior excerpts: L1/L2 are conservatively
# downgraded to extensions. Two distinct arithmetic matching laws are added.
_original_permutation=permutation
def permutation(law,n,a,w,counter,table):
 if law=='T1':return sorted(range(n),key=lambda i:(math.gcd(i+1,a+w[a%6]+1),(i+w[(a+1)%6])%n,i))
 if law=='T2':return sorted(range(n),key=lambda i:(math.comb(i+1+(a+w[a%6])%7,1+(a+w[(a+1)%6])%4)%83,i))
 return _original_permutation(law,n,a,w,counter,table)
IDS+=['T1','T2'];NEW=(NEW-{'L1','L2'})|{'T1','T2'}
NAMES.update(T1='gcd divisibility ranking',T2='Pascal triangle matching')
