"""Separately written physical encoder/decoder and finite key counter for923.
No production action table or Marathon53 expansion calls.
"""
from h3_fullkey926_common import *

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
