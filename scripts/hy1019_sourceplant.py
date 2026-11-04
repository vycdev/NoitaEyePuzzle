import sys;sys.dont_write_bytecode=True
"""Conditioned delayed-three source; all used letters are verbatim public prose."""
from hy1019_common import *

TREE=[(i,j,24 if i<3 and j<3 else 2 if i<3 else 20 if i>=6 else 9 if i in(4,6,7,8)and j in(4,6,7,8)else 5)for i in range(9)for j in range(i+1,9)]
TOPO=([0,1,2,3,4,5,6,7,8],2,[([0,1,2],24,[0,1,2]),([3,4,5,6,7,8],5,[3,5,([4,6,7,8],9,[4,([6,7,8],20,[6,7,8])])])])
GROUPS=[([0,1,2],[28,31,34]),([0,1,2],[64,67,70]),([3,4,5,6,7],[28,31,34,37,40]),([3,8],[65,73]),([5,8],[78,39])]
def validate_framing(x):
 assert list(map(len,x))==L
 for i,j,n in TREE:assert x[i][:n]==x[j][:n]and x[i][n]!=x[j][n],(i,j,n)

SOURCE_ALPH={"A27":ALPH[27],"A30":ALPH[30]}
import urllib.request
CACHE={}
def packet(alpha,bid,seed,conditioned=False):
 if(alpha,bid)not in CACHE:CACHE[alpha,bid]=(G/'books'/f'{alpha}_{bid}.txt').read_text()
 text=CACHE[alpha,bid];rng=random.Random(seed);pt=[[None]*n for n in L];windows=[]
 def window(n,prefix='',exclude=()):
  if prefix:
   sites=[m.start()for m in re.finditer('(?='+re.escape(prefix)+')',text)if m.start()+n<len(text)]
   assert sites,('CONDITIONED_PREFIX_ABSENT',prefix)
   sites=[s for s in sites if n<=len(prefix)or text[s+len(prefix)]not in exclude];assert sites
   off=rng.choice(sites)
  else:
   for _ in range(10000):
    off=rng.randrange(len(text)-n)
    if text[off]not in exclude:break
   else:raise RuntimeError('FORK_WINDOW_EXHAUSTED')
  return text[off:off+n],dict(book=bid,alphabet=alpha,offset=off,length=n)
 def put(b,s,part,w):
  for j,c in enumerate(part):
   assert pt[b][s+j]is None or pt[b][s+j]==c,('OVERLAP',b,s,j)
   pt[b][s+j]=c
  windows.append(dict(body=b,start=s,**w))
 def grow(node,start,exclude=()):
  if isinstance(node,int):ids,end,children=[node],L[node],[]
  else:ids,end,children=node
  # Only opening trie is assigned here; body suffix remains for conditioned blocks.
  if not children:end=min(end,OPEN[ids[0]]+1)
  part,w=window(end-start,exclude=exclude)
  for b in ids:put(b,start,part,w)
  used=[]
  for child in children:used.append(grow(child,end,used))
  return part[0]
 grow(TOPO,0);pairs=[];contexts=[]
 for gi in [0,1,2,4,3]:
  bodies,starts=GROUPS[gi];n=37 if conditioned else 34;pre=3 if conditioned else 0;required={}
  for b,s in zip(bodies,starts):
   for j,c in enumerate(pt[b][s-pre:s+34]):
    if c is not None:assert j not in required or required[j]==c;required[j]=c
  assert sorted(required)==list(range(len(required))),('NONPREFIX_OVERLAP',gi,required)
  prefix=''.join(required.values());part,w=window(n,prefix)
  for b,s in zip(bodies,starts):put(b,s-pre,part,w)
  for i,b in enumerate(bodies):
   for j in range(i+1,len(bodies)):
    pairs.append([b,starts[i],bodies[j],starts[j],34]);contexts.append([b,starts[i]-pre,bodies[j],starts[j]-pre,n])
 for b,row in enumerate(pt):
  j=0
  while j<L[b]:
   if row[j]is not None:j+=1;continue
   s=j
   while j<L[b]and row[j]is None:j+=1
   part,w=window(j-s);put(b,s,part,w)
 out=[''.join(r)for r in pt];code=[[SOURCE_ALPH[alpha].index(c)for c in row]for row in out];validate_framing(code)
 for b,s,c,t,n in contexts:assert code[b][s:s+n]==code[c][t:t+n]
 assert len(pairs)==18
 return dict(plaintext=code,text=out,pairs=pairs,contexts=contexts,windows=windows,seed=seed,book=bid,alphabet=alpha,conditioned=conditioned)
def provenance(src):
 text=CACHE.setdefault((src['alphabet'],src['book']),(G/'books'/f'{src["alphabet"]}_{src["book"]}.txt').read_text());replay=[[None]*n for n in L]
 for w in src['windows']:
  part=text[w['offset']:w['offset']+w['length']];b=w['body'];s=w['start']
  for i,c in enumerate(part):assert replay[b][s+i]in(None,c);replay[b][s+i]=c
 assert [''.join(r)for r in replay]==src['text'];return 1027
