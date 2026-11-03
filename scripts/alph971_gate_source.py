"""Six conditioned preceding letters certify ciphertext copies including context3."""
from alph971_common import *
from alph971_source import CACHE,provenance

def packet(alpha,bid,seed):
 if(alpha,bid)not in CACHE:CACHE[alpha,bid]=(G/'books'/f'{alpha}_{bid}.txt').read_text()
 text=CACHE[alpha,bid];rng=random.Random(seed);pt=[[None]*n for n in L];windows=[]
 def window(n,required=None,exclude=()):
  required=required or{}
  if required:
   # Pick an anchor contiguous constraint, then test all remaining constraints.
   groups=[];start=None;part=''
   for j in sorted(required):
    if start is None or j!=start+len(part):
     if start is not None:groups.append((start,part))
     start=j;part=required[j]
    else:part+=required[j]
   groups.append((start,part));at,anchor=max(groups,key=lambda x:len(x[1]));sites=[]
   for match in re.finditer('(?='+re.escape(anchor)+')',text):
    off=match.start()-at
    if 0<=off<len(text)-n and all(text[off+j]==c for j,c in required.items())and text[off]not in exclude:sites.append(off)
   assert sites,('CONDITIONED_SOURCE_EMPTY',bid,alpha,n,required)
   off=rng.choice(sites)
  else:
   for _ in range(10000):
    off=rng.randrange(len(text)-n)
    if text[off]not in exclude:break
   else:raise RuntimeError('FORK_WINDOW_EXHAUSTED')
  return text[off:off+n],dict(book=bid,alphabet=alpha,offset=off,length=n)
 def put(b,s,part,w):
  for j,c in enumerate(part):assert pt[b][s+j]in(None,c),('OVERLAP',b,s,j);pt[b][s+j]=c
  windows.append(dict(body=b,start=s,**w))
 def grow(node,start,exclude=()):
  if isinstance(node,int):ids,end,children=[node],min(L[node],OPEN[node]+1),[]
  else:ids,end,children=node
  if not children and ids==[0]:
   # The six-letter history starts at22, crossing the24-character opening fork.
   # Condition the fork letter on the previous two source letters, preserving a
   # real public three-gram instead of demanding a possibly absent seam trigram.
   prefix=''.join(pt[0][start-2:start]);sites=[m.start()for m in re.finditer('(?='+re.escape(prefix)+')',text)if m.start()+3<len(text)and text[m.start()+2]not in exclude]
   assert sites;at=rng.choice(sites)+2;part=text[at:at+1];w=dict(book=bid,alphabet=alpha,offset=at,length=1)
  else:part,w=window(end-start,exclude=exclude)
  for b in ids:put(b,start,part,w)
  used=[]
  for child in children:used.append(grow(child,end,used))
  return part[0]
 grow(TOPO,0);pairs=[];contexts=[];history=[]
 for gi in [0,1,2,4,3]:
  bodies,starts=GROUPS[gi];required={}
  for b,s in zip(bodies,starts):
   for j,c in enumerate(pt[b][s-6:s+34]):
    if c is not None:assert j not in required or required[j]==c;required[j]=c
  if gi==4:
   # The later (3,8) copied context overlaps the end of both group2 and4.
   # Its first3 must equal body3's already assigned59..61.
   for j,c in enumerate(pt[3][59:62]):assert c is not None;required[34+j]=c
  part,w=window(40,required)
  for b,s in zip(bodies,starts):put(b,s-6,part,w)
  for i,b in enumerate(bodies):
   for j in range(i+1,len(bodies)):
    pairs.append([b,starts[i],bodies[j],starts[j],34]);contexts.append([b,starts[i]-3,bodies[j],starts[j]-3,37]);history.append([b,starts[i]-6,bodies[j],starts[j]-6,40])
 for b,row in enumerate(pt):
  j=0
  while j<L[b]:
   if row[j]is not None:j+=1;continue
   start=j
   while j<L[b]and row[j]is None:j+=1
   part,w=window(j-start);put(b,start,part,w)
 out=[''.join(r)for r in pt];code=[[ALPH[alpha].index(c)for c in row]for row in out];validate_framing(code)
 for b,s,c,t,n in history:assert code[b][s:s+n]==code[c][t:t+n]
 assert len(pairs)==18
 return dict(plaintext=code,text=out,pairs=pairs,contexts=contexts,history=history,windows=windows,seed=seed,book=bid,alphabet=alpha,conditioned_preceding=6,reason='Condition six to certify ciphertext including the preceding three; the earlier three initialize delayed history at the context start.')
