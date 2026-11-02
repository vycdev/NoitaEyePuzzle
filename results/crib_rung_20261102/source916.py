"""Pinned904 natural opening windows plus explicitly hypothetical repeat fields."""
from common916 import *
import re
BOOKFILE=ROOT/'results/eye_map_source_20261030/generated/books.json'
BOOKS=read(BOOKFILE)
BOOKIDS=[1400,11940,1342,13691]
CACHE={}
def book(bid):
 if bid not in CACHE:
  row=next(b for b in BOOKS if b['book']==bid);text=row['text'].lower().translate(str.maketrans({'ä':'a','å':'a','ö':'o'}));assert set(text)<=set(ABC)
  CACHE[bid]=dict(row,text=text)
 return CACHE[bid]
def choose(bid,n,trailing,rng,exclude=()):
 text=book(bid)['text'];key=(bid,n,trailing)
 if key not in CACHE:
  ss=[]
  for m in re.finditer(r'(?<!\S)\S',text):
   s=m.start();e=s+n
   if e>=len(text):continue
   if (text[e-1]==' ') if trailing else (text[e-1]!=' ' and text[e]==' '):ss.append(s)
  CACHE[key]=ss
 ss=CACHE[key]
 if exclude:ss=[s for s in ss if ABC.index(text[s]) not in exclude]
 if not ss:raise RuntimeError(('NO_WORD_WINDOW',bid,n,trailing,exclude))
 s=rng.choice(ss);return text[s:s+n],dict(book=bid,offset=s,length=n,trailing_space=trailing)
TOPO=([0,1,2,3,4,5,6,7,8],2,[([0,1,2],24,[0,1,2]),([3,4,5,6,7,8],5,[3,5,([4,6,7,8],9,[4,([6,7,8],20,[6,7,8])])])])
def draw(index,seed):
 bid=BOOKIDS[index%4];rng=random.Random(seed);F=read(D/'FORM.json')
 for attempt in range(100):
  texts=['']*9;wins=[]
  def grow(node,start,exclude=()):
   if isinstance(node,int):ids=[node];end=L[node];children=[];trailing=False
   else:ids,end,children=node;trailing=True
   s,p=choose(bid,end-start,trailing,rng,exclude)
   for b in ids:texts[b]+=s;wins.append(dict(body=b,target_start=start,**p))
   first=ABC.index(s[0]);used=[]
   for child in children:used.append(grow(child,end,used))
   return first
  grow(TOPO,0);base=[list(map(ABC.index,s)) for s in texts];flat=sum(base,[]);original=flat[:]
  from context_source916 import context_plan
  for g in context_plan(F):
   for q in g:flat[q]=original[g[0]]
  pt=[flat[o:o+n] for o,n in zip(OFF,L)]
  if any(pt[i][f]==pt[j][f] for i,j,f in TREE):continue
  assert all(pt[i][:f]==pt[j][:f] for i,j,f in TREE)
  assert all(len({flat[q] for q in g})==1 for g in context_plan(F))
  # Crib half contains complete words within variable fields only.
  half=[set(ts) for ts in F['header_map']]
  for b,fs in enumerate(F['variable_fields']):
   text=''.join(ABC[x] for x in pt[b])
   for lo,hi in fs:
    words=[m for m in re.finditer(r'(?<!\S)\S+(?: |$)',text) if m.start()>=lo and m.end()<=hi]
    options=[(0,[])];ts=[]
    for m in words:
     ts=ts+list(range(m.start(),m.end()));options.append((len(ts),ts[:]))
    n,ts=min(options,key=lambda z:(abs(2*z[0]-(hi-lo)),z[0]));half[b].update(ts)
  masks=dict(CR_HEADER=F['header'],CR_HEADER_MAP=F['header_map'],CR_HALF=[sorted(s) for s in half],CR_ALL=[list(range(n)) for n in L])
  counts={k:dict(per_body=list(map(len,v)),characters=sum(map(len,v)),distinct_observation_nodes=len({F['observation_nodes'][b][t] for b,ts in enumerate(v) for t in ts})) for k,v in masks.items()}
  return dict(index=index,seed=seed,book=bid,language='en' if index%2==0 else 'fi',A=27,pt=pt,base=base,windows=wins,attempts=attempt+1,masks=masks,counts=counts,copied_characters=sum(x!=y for x,y in zip(flat,original)),public_book_sha256=hashlib.sha256(book(bid)['text'].encode()).hexdigest())
 raise RuntimeError('SOURCE_FORK_REPAIR_CAP')
def packet(ident,index,seed):
 s=draw(index,seed);key=KEY.build_key(seed+916000000000);cipher=[ENC.encode(key,b) for b in s['pt']];assert all(PH.encrypt(key,p)==c for p,c in zip(s['pt'],cipher))
 F=read(D/'FORM.json')
 def pat(x):
  d={};return [d.setdefault(c,len(d)) for c in x]
 iso=[pat(cipher[h['i']][h['start']:h['end']])==pat(cipher[h['j']][h['other_start']:h['other_end']]) for h in F['passages']]
 p=dict(id=ident,N=83,A=27,cipher=cipher,solver_seed=seed+12345,language=s['language'])
 truth=dict(key=key,source=s,input_hash=digest(p),ciphertext_isomorphs=iso)
 write(G/'inputs'/(ident+'.json'),p);write(G/'answers'/(ident+'.json'),truth)
 return p,truth
