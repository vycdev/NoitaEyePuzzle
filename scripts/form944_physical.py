"""Separately written physical encoder/decoder and finite key counter for923.
No production action table or Marathon53 expansion calls.
"""
from form944_common import *

def expand(k,rule):
 A=k['A'];word=k['w'];bank=[(83*j)//A for j in range(A)];regions=[bank[:14],[j for j in range(83)if j not in bank][:13]];actions=[]
 for letter in range(A):
  swaps={i:i for i in range(83)}
  for region in regions:
   n=len(region);s=letter+word[letter%6]
   if rule=='T1':
    scores={j:(math.gcd(j+1,s+1),(j+word[(letter+1)%6])%n,j)for j in range(n)};order=sorted(scores,key=scores.get)
   elif rule=='H2':
    order=list(range(n))
    for turn in range(s%12+1):
     piles=[collections.deque(order[:(n+1)//2]),collections.deque(order[(n+1)//2:])];order=[]
     while piles[0]or piles[1]:
      for pile in piles:
       if pile:order.append(pile.popleft())
   elif rule=='H3':
    order=list(range(n))
    for turn in range(3):
     for card,steps in[(n-2,1+(letter+word[turn])%3),(n-1,1+(letter+word[turn+3])%4)]:
      at=order.index(card);del order[at];at=(at+steps)%(n-1);order[at:at]=[card]
     marks=[j for j,x in enumerate(order)if x>=n-2];a,b=marks;parts=[order[:a],order[a:b+1],order[b+1:]];order=parts[2]+parts[1]+parts[0]
   elif rule=='B3':
    m=n+(n&1);ring=collections.deque(range(1,m));ring.rotate(-(s%(m-1)));line=[0]+list(ring);order=[]
    for j in range(m//2):
     pair=[line[j],line[~j]]
     if m-1 not in pair or m==n:order+=pair
    order += [i for i in range(n)if i not in order]
   elif rule=='L1':
    mask=(s+word[0])&15
    def reverse(x):return ((x&1)<<3)|((x&2)<<1)|((x&4)>>1)|((x&8)>>3)
    order=sorted(range(n),key=lambda j:reverse(j^mask))
   elif rule=='B2':
    remaining=set(range(n));order=[]
    for at in range(word[(letter+1)%6],word[(letter+1)%6]+n):
     x=at%n;y=(s-x)%n
     if x!=y and x in remaining and y in remaining:
      order.extend([x,y]);remaining.remove(x);remaining.remove(y)
    order.extend(sorted(remaining))
   else:raise ValueError(rule)
   for j in range(0,6,2):u,v=region[order[j]],region[order[j+1]];swaps[u],swaps[v]=swaps[v],swaps[u]
  actions.append([(swaps[j]+1)%83 for j in range(83)])
 columns=sorted(range(6),key=lambda j:(word[j],j));deck=[]
 for c in columns:deck.extend((k['mul']*p+k['off'])%83 for p in range(c,83,6))
 return dict(deck=deck,read=bank,actions=actions,S=list(range(1,83))+[0],d=3,kind='IRREG',guard=False)

def physical(pt,k,rule):
 # Follow each individual face's physical position under inverse pull maps.
 key=expand(k,rule);back=[]
 for action in key['actions']+[key['S']]:
  inv=[0]*83
  for j,p in enumerate(action):inv[p]=j
  back.append(inv)
 out=[];A=k['A']
 for text in pt:
  places={face:p for p,face in enumerate(key['deck'])};body=[]
  for t,a in enumerate(text):
   site=key['read'][(a+sum(x+1 for x in text[max(0,t-3):t]))%A];body.append(next(face for face,p in places.items()if p==site));move=back[A if t<3 else text[t-3]];places={face:move[p]for face,p in places.items()}
  out.append(body)
 return out

def decode(cipher,k,rule,kn=None):
 key=expand(k,rule);A=k['A'];reader={s:i for i,s in enumerate(key['read'])};out=[]
 for b,body in enumerate(cipher):
  deck=key['deck'][:];text=[]
  for t,c in enumerate(body):
   pos=deck.index(c)
   if pos not in reader:return None
   a=(reader[pos]-sum(x+1 for x in text[max(0,t-3):t]))%A
   if kn is not None and kn[OFF[b]+t]>=0 and kn[OFF[b]+t]!=a:return None
   text.append(a);pull=key['S']if t<3 else key['actions'][text[t-3]];deck=[deck[p]for p in pull]
  out.append(text)
 return out

def toy(native,rule,A):
 # Exhaust ALL384 explicit tuples in reduced D2 x multipliers1..2 x offsets0..2.
 # Physical83-card/A27 orA30 geometry is kept; only finite key domains reduced.
 rng=random.Random(923002000+A+RULES.index(rule)*100);pt=[[rng.randrange(A)for _ in range(n)]for n in L];k=dict(A=A,w=[0,1,0,1,1,0],mul=2,off=1);cipher=physical(pt,k,rule);kn=known(pt[0][:6]);prod=[];ind=[];n=0
 for word in itertools.product(range(2),repeat=6):
  for m in range(1,3):
   for off in range(3):
    key=dict(A=A,w=list(word),mul=m,off=off);p=native.evaluate(cipher,key,rule,kn);q=decode(cipher,key,rule,kn);assert p==q
    if p is not None:prod.append(key)
    if q is not None:ind.append(key)
    n+=1
 assert prod==ind and k in prod
 # Two independent counts of stable-order keyword catalogue atD2,D3,D4.
 cats=[]
 for size in[2,3,4]:
  direct=collections.Counter(tuple(sorted(range(6),key=lambda j:(word[j],j)))for word in itertools.product(range(size),repeat=6));closed=[routewords(size,r)for r in range(720)];assert [direct[r]for r in ROUTES]==closed and sum(closed)==size**6;cats.append(dict(D=size,tuples=size**6,counts_sha256=digest(closed)))
 return dict(A=A,exhaustive_tuples=n,production_keys=prod,independent_keys=ind,stable_order_catalogues=cats,passed=True)

def warm_independent(cipher,A,crib):
 lib=C.CDLL(str(G/'check923.dylib'));lib.warmcheck919.argtypes=[C.c_void_p,C.c_void_p,C.c_int,C.c_void_p];out=np.empty(720*6806*3,np.int32);ca=arr(sum(cipher,[]));ka=arr(known(crib));n=lib.warmcheck919(ptr(ca),ptr(ka),A,ptr(out));return out[:3*n].reshape(-1,3).tolist()

def zero_recount(native,cipher,A,rule,crib):
 labels=warm_independent(cipher,A,crib);expected=sum(routewords(A,r)for r,_,_ in labels)
 if not labels:return dict(independent_label_count=0,independent_keys=0,expected_words=0,exhaustive=True)
 # Separately structured Cartesian enumeration, checking route and full physical
 # decoding, reserved for nonempty warmup. Never infer zero from warmup alone.
 if expected>100000:return dict(independent_label_count=len(labels),expected_words=expected,exhaustive=False,reason='independent physical recount exceeds100000-word verification reserve')
 n=0
 for r,m,off in labels:
  for values in itertools.combinations_with_replacement(range(A),6):
   word=[0]*6
   for j,x in zip(ROUTES[r],values):word[j]=x
   if tuple(sorted(range(6),key=lambda j:(word[j],j)))!=ROUTES[r]:continue
   key=dict(A=A,w=word,mul=m,off=off)
   if decode(cipher,key,rule,known(crib))is not None:n+=1
 assert n==0
 return dict(independent_label_count=len(labels),independent_keys=n,expected_words=expected,exhaustive=True)
