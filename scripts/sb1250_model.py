"""Independent common-move sparse-residual card puzzle and reserved prose."""
from sb1250_common import *
import functools, unicodedata
def inv(p):
 q=[0]*len(p)
 for i,j in enumerate(p):q[j]=i
 return q
def readers(n=83,a=27):return list(range(0,81,3))if(n,a)==(83,27)else[n*i//a for i in range(a)]
def moves(B,T):return [[B[x]for x in p]for p in T]
def keygen(seed,s,n=83,a=27):
 rng=random.Random(seed);B=list(range(n));rng.shuffle(B);T=[]
 for _ in range(a):
  p=list(range(n));sites=rng.sample(range(n),s);ys=sites[:]
  # Rejection from uniform S_s gives a uniform derangement of the selected set.
  # The support is exactly s (the solver's legal domain remains support<=s).
  assert s!=1
  while s:
   rng.shuffle(ys)
   if all(x!=y for x,y in zip(sites,ys)):break
  for x,y in zip(sites,ys):p[x]=y
  T.append(p)
 q=list(range(n));rng.shuffle(q);return dict(B=B,T=T,q=q)
def encode(pt,k,n=83,a=27):
 U=moves(k['B'],k['T']);rs=readers(n,a);initial=inv(k['q']);ct=[]
 for row in pt:
  deck=initial[:];out=[]
  for x in row:out.append(deck[rs[x]]);deck=[deck[v]for v in U[x]]
  ct.append(out)
 return ct
def physical(pt,k,n=83,a=27):
 # Push named cards through inverse moves, independently of pulled deck arrays.
 U=moves(k['B'],k['T']);back=[inv(p)for p in U];rs=readers(n,a);ct=[]
 for row in pt:
  positions=k['q'][:];out=[]
  for x in row:
   out.append(positions.index(rs[x]));positions=[back[x][v]for v in positions]
  ct.append(out)
 return ct
def decode(ct,k,n=83,a=27):
 U=moves(k['B'],k['T']);rs=readers(n,a);lookup={x:i for i,x in enumerate(rs)};pt=[]
 for row in ct:
  deck=inv(k['q']);out=[]
  for c in row:
   site=deck.index(c)
   if site not in lookup:return None
   x=lookup[site];out.append(x);deck=[deck[v]for v in U[x]]
  pt.append(out)
 return pt
@functools.lru_cache(None)
def schema():
 d=read(G/'pins/S3_CONTRACT_REPLAY1242.json');old=read(G/'pins/SKELETON1225.json')['windows'];ws=[w for i,w in enumerate(old)if i not in(10,11)];release={(7,97),(8,95)};es=[(tuple(a),tuple(b))for a,b in d['opening']+d['mask']];assert len(es)==126
 es += [((w['i'],w['start']+t),(w['j'],w['other_start']+t))for w in ws for t in range(w['length'])if(w['j'],w['other_start']+t)not in release]
 return es,ws,release
def source(lang,seed):
 rng=random.Random(seed);bs=[b for b in read(R/'SOURCES1250.json')['books']if b['language']==lang];b=bs[seed%2];assert pin(ROOT/b['body']['path'])==b['body'];ps=[re.sub('[^a-z]+',' ',unicodedata.normalize('NFKD',s.lower()).encode('ascii','ignore').decode()).strip()for s in read(ROOT/b['body']['path'])];pt=[];recipe=[]
 for n in L:
  i,s=rng.choice([(i,s)for i,s in enumerate(ps)if len(s)>n+2]);off=rng.randrange(1,len(s)-n);pt.append([ABC.index(c)for c in s[off:off+n]]);recipe.append(dict(book=b['id'],paragraph=i,offset=off,length=n))
 parent={(b,t):(b,t)for b,n in enumerate(L)for t in range(n)}
 def find(x):
  while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
  return x
 for x,y in schema()[0]:
  x,y=find(x),find(y)
  if x!=y:parent[max(x,y)]=min(x,y)
 for b,n in enumerate(L):
  for t in range(n):i,j=find((b,t));pt[b][t]=pt[i][j]
 return pt,recipe
def plant(lang,seed,s):
 pt,recipe=source(lang,seed);k=keygen(seed+10000,s);ct=encode(pt,k);assert physical(pt,k)==ct
 p=dict(n=83,a=27,s=s,ciphertext=ct,crib=pt,q=k['q'],copies=[[x[0],x[1],y[0],y[1],1]for x,y in schema()[0]])
 answer=dict(seed=seed,language=lang,plaintext=pt,key=k,source=recipe,source_law='Fresh reserved prose paragraphs, A27 accent fold, projected onto the pinned S3 text equalities; patched prose.',no_double_condition=False)
 answer['generator']='uniform random B; independent uniform s-subset plus uniform derangement on it, exact support s'
 return p,answer
def verify(p,k):
 n=p['n'];a=p['a'];assert sorted(k['B'])==list(range(n));assert len(k['T'])==a;assert sorted(k['q'])==list(range(n))
 for row in k['T']:assert sorted(row)==list(range(n))and sum(i!=v for i,v in enumerate(row))<=p['s']
 pt=k.get('plaintext',p['crib']);assert all(v is None or v==pt[b][t]for b,row in enumerate(p['crib'])for t,v in enumerate(row));assert p.get('q')is None or k['q']==p['q'];assert physical(pt,k,n,a)==p['ciphertext'];assert encode(pt,k,n,a)==p['ciphertext'];assert decode(p['ciphertext'],k,n,a)==pt
 for b,t,c,u,l in p.get('copies',[]):assert pt[b][t:t+l]==pt[c][u:u+l]
 return True
def equations(p):
 # Cancellation is sound only within a single reset body. Evaluate letters reversed.
 rs=readers(p['n'],p['a']);out=[]
 for b,(pt,ct)in enumerate(zip(p['crib'],p['ciphertext'])):
  seen={}
  for t,(a,c)in enumerate(zip(pt,ct)):
   if a is None:continue
   if c in seen:
    u=seen[c]
    if all(x is not None for x in pt[u:t]):out.append((tuple(reversed(pt[u:t])),rs[a],rs[pt[u]],b,t,'repeat'))
   elif p.get('q')is not None and all(x is not None for x in pt[:t]):out.append((tuple(reversed(pt[:t])),rs[a],p['q'][c],b,t,'prefix'))
   seen[c]=t
 return sorted(out,key=lambda e:(len(e[0]),e[1],e[2],e[0]))
def probes(pt,k,n=83,a=27):
 hit=[set()for _ in range(a)];bhit=set()
 for row in pt:
  for t,x in enumerate(row):
   v=readers(n,a)[x]
   for z in reversed(row[:t]):hit[z].add(v);v=k['T'][z][v];bhit.add(v);v=k['B'][v]
 return hit,bhit
def matched_null(p,seed):
 rng=random.Random(seed);ct=p['ciphertext'];bad=[r[:]for r in ct];es,ws,_=schema();protected={x for e in es for x in e}|{(b,t)for b,row in enumerate(ct)for t in range(min(49,len(row)))}
 for w in ws:
  for b,s in [(w['i'],w['start']),(w['j'],w['other_start'])]:protected.update((b,t)for t in range(max(0,s-1),min(len(ct[b]),s+w['length']+1)))
 swaps=[]
 for _ in range(10000):
  b=rng.randrange(len(ct));free=[t for t in range(len(ct[b]))if(b,t)not in protected]
  if len(free)<2:continue
  x,y=rng.sample(free,2)
  if bad[b][x]==bad[b][y]:continue
  bad[b][x],bad[b][y]=bad[b][y],bad[b][x];swaps.append([b,x,y])
  if len(swaps)==24:break
 assert len(swaps)==24 and bad!=ct and all(collections.Counter(x)==collections.Counter(y)for x,y in zip(ct,bad))and all(bad[b][t]==ct[b][t]for b,t in protected)
 return dict(p,ciphertext=bad),dict(seed=seed,swaps=swaps,protected=len(protected),isomorph_windows_unchanged=True,body_histograms_unchanged=True,no_double_condition=False)
