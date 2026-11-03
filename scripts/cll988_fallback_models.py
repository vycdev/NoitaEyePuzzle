"""Memoryless gated puzzle action priors, conjugated to the981 reader chart.

Naming parameters are absorbed only by fully free initial card names. No
historical Eye runner or historical answer is imported. Tables are keyword laws.
"""
from cll988_common import *
CATALOG=[dict(id='M63_G1',name='Cycle-walk arrow odometer (G1/G2 free-name action class)',keys=1,domains=[[0],[0],[0],[0]],prior='notes/MARATHON63_20261103.md'),dict(id='M61_A1',name='Affine safe-reader map',keys=405,domains=[list(range(15)),list(range(27)),[0],[0]],prior='notes/M61_GATE_EYE_20261102.md'),dict(id='M61_A4',name='Reader/complement rank rotation',keys=729,domains=[list(range(27)),list(range(27)),[0],[0]],prior='notes/M61_GATE_EYE_20261102.md'),dict(id='M62_K1',name='Keyword cumulative rank increment',keys=729,domains=[list(range(27)),list(range(27)),[0],[0]],prior='notes/MARATHON62_20261102.md')]
def order(u,v):return list(dict.fromkeys([u,v]+list(range(27))))
def chart(readers):
 H=[None]*83
 for a,r in enumerate(readers):H[3*a]=r
 rest=iter(p for p in range(83)if p not in readers)
 for p in range(83):
  if H[p]is None:H[p]=next(rest)
 assert sorted(H)==list(range(83));return H
@functools.lru_cache(None)
def pull(model,w,a):
 x,k=w[:2]
 if model in ['M63_G1','M62_K1']:
  inc=[order(x,k).index(b)+1 for b in range(27)]if model=='M62_K1'else list(range(1,28));H=chart(inc);old=[(p+inc[a])%83 for p in range(83)]
 else:
  H=chart([2*((b+k)%27)for b in range(27)]);b=(a+k)%27
  if b==0:old=[(p+1)%83 for p in range(83)]
  elif model=='M61_A1':
   slope=1 if b%2==0 else -1;v=2*((b+x)%15)+1 if slope==1 else 53+2*((b+x)%15);old=[(slope*p+v)%83 for p in range(83)]
  else:
   bank=list(range(0,54,2));P=list(range(83))
   for group in [bank,[p for p in range(83)if p not in bank]]:
    z=(b+x)%len(group)if group==bank else(3*b+x)%len(group)
    for i,p in enumerate(group):P[p]=group[(i+z)%len(group)]
   old=[P[(p+1)%83]for p in range(83)]
 inv=[H.index(p)for p in range(83)];ans=tuple(inv[old[H[p]]]for p in range(83));assert sorted(ans)==list(range(83));return ans

def encode(model,w,q,pt):
 out=[]
 for b in pt:
  d=[q.index(p)for p in range(83)];row=[]
  for a in b:row.append(d[3*a]);d=[d[p]for p in pull(model,tuple(w),a)]
  out.append(row)
 return out

def replay(model,w,q,pt,ct):
 assert sorted(q)==list(range(83));count=0
 for text,observed in zip(pt,ct):
  positions=q[:];assert len(text)==len(observed)
  for a,y in zip(text,observed):
   assert positions[y]==3*a
   P=pull(model,tuple(w),a);inv=[0]*83
   for destination,source in enumerate(P):inv[source]=destination
   positions=[inv[p]for p in positions];count+=1
 return count

def write_table(model,path):
 row=next(x for x in CATALOG if x['id']==model);buf=bytearray()
 for w in itertools.product(*row['domains']):
  for a in range(27):buf.extend(pull(model,w,a))
 Path(path).write_bytes(buf);return dict(model=model,bytes=len(buf),sha256=sha(path),keywords=row['keys'],cells=len(buf))

# Fully free naming conjugates a physical coordinate chart; it does not guess
# plaintext or add a hidden action table. All chart values follow the paid word.
def embedding_control(model,seed):
 rng=random.Random(seed);row=next(x for x in CATALOG if x['id']==model);w=[rng.choice(d)for d in row['domains']];pt=[[rng.randrange(27)for _ in range(n)]for n in L]
 if model in ['M61_A1','M61_A4']:
  src=(ROOT/'scripts/m61_models.py').read_text();src=src[src.index('def action('):src.index('def draw_key(')];ns=dict(RANKS=list(range(0,54,2)),COMP=[p for p in range(83)if p not in range(0,54,2)],initial=lambda m,r:None);exec(src,ns)
  H=chart([2*((a+w[1])%27)for a in range(27)]);mult=rng.randrange(1,83);offset=rng.randrange(83);initial=[(mult*p+offset)%83 for p in range(83)];newdeck=[initial[H[p]]for p in range(83)];expected=[]
  for text in pt:
   D=initial[:];ys=[]
   for a in text:
    b=(a+w[1])%27;ys.append(D[2*b]);P,_=ns['action'](model[4:],w[0],None,b);D=[D[p]for p in P]
   expected.append(ys)
 elif model=='M63_G1':
  # The arrow permutation is simply part of the initial output naming. Use a
  # nontrivial arbitrary permutation to test this absorption, plus affine key.
  arrow=list(range(83));rng.shuffle(arrow);mult=rng.randrange(1,83);offset=rng.randrange(83);H=chart(list(range(1,28)));newdeck=[arrow[(mult*H[p]+offset)%83]for p in range(83)];expected=[]
  for text in pt:
   x=0;ys=[]
   for a in text:x=(x+a+1)%83;ys.append(arrow[(mult*x+offset)%83])
   expected.append(ys)
 else:
  alpha=order(w[0],w[1]);ranks={a:i for i,a in enumerate(alpha)};olddeck=sorted(range(83),key=lambda y:(ranks[y%27],y//27));offset=rng.randrange(83);inc=[ranks[a]+1 for a in range(27)];H=chart(inc);newdeck=[olddeck[(offset+H[p])%83]for p in range(83)];expected=[]
  for text in pt:
   x=offset;ys=[]
   for a in text:x=(x+inc[a])%83;ys.append(olddeck[x])
   expected.append(ys)
 q=[newdeck.index(y)for y in range(83)];actual=encode(model,w,q,pt);assert actual==expected
 return dict(model=model,seed=seed,characters=sum(map(len,pt)),original_restricted_model_embeds_exactly=True)
