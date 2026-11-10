"""Pinned LATE_S3_KLEIN law, fresh edited prose plants and exact puzzle replay."""
from ot1240_common import *
from functools import lru_cache
import numpy as np
ABC='abcdefghijklmnopqrstuvwxyz ';L=[98,102,117,101,136,123,118,119,113];ROLES=[0,1,2,3,4,5,6,5,8];MASK=[True]*24+[False]*4+[True]*4+[False]*4+[True]*13;ENTRY=[86,89,92,50,52,54,56,58,60]
class DSU:
 def __init__(self):self.p={}
 def find(self,x):
  x=tuple(x);self.p.setdefault(x,x)
  if self.p[x]!=x:self.p[x]=self.find(self.p[x])
  return self.p[x]
 def join(self,a,b):
  a,b=self.find(a),self.find(b)
  if a!=b:self.p[max(a,b)]=min(a,b)
@lru_cache(None)
def windows():return read(G/'pins/SKELETON1225.json')['windows']
@lru_cache(None)
def geometry():
 x=read(ROOT/'results/famdiv2_1148_20261106/OPENINGTREE1148.json');return {(x['names'].index(q['a']),x['names'].index(q['b'])):q['length']for q in x['pairwise_common_prefix']}
@lru_cache(None)
def classes():return read(G/'pins/SKELETON1225.json')['classes']
@lru_cache(None)
def schema():
 ds=DSU()
 for cl in classes():
  for c in cl[1:]:ds.join(cl[0],c)
 ds.join((5,54),(7,58));owner={(b,t):ds.find((b,t))for b,n in enumerate(L)for t in range(n)};roots=sorted(set(owner.values()));ids={x:i for i,x in enumerate(roots)};return [[ids[owner[b,t]]for t in range(n)]for b,n in enumerate(L)],len(ids)
@lru_cache(None)
def actions(law=0):
 pairs=[[(1,28),(2,31),(3,35)]]*3+[[(1,17),(3,34),(8,45),(12,50)],[(1,16),(4,25),(9,35),(12,43),(20,51)],[(1,29),(5,39),(10,44),(14,47),(19,52),(22,55)]];extras=[0,5,24,0,0,0];out=[]
 for z in range(27):
  p=list(range(83))
  if z in (23,24,25):cy=[(82,z),tuple(x for x in(23,24,25)if x!=z)]
  else:
   cy=[(z,27+z)];used={27+z}
   for a,b in pairs[law]:
    x,y=27+(z+a)%56,27+(z+b)%56;assert x not in used and y not in used;used|={x,y};cy.append((x,y))
   rem=[27+(z+j+3)%56 for j in range(56)if 27+(z+j+3)%56 not in used]
   for j in range(min(extras[law],len(rem)//2)):cy.append((rem[j],rem[-j-1]))
  for a,b in cy:p[a]=b;p[b]=a
  out.append((z,p,cy))
 return out

def render(z,kind='ENDING1',inverse=False):
 out=[]
 for b,row in enumerate(z):
  rr=row.copy();role=ROLES[b]
  if kind=='DIGRAPH':
   q=row[49:];u=[]
   for j in range(0,len(q),2):
    block=q[j:j+2]
    if len(block)<2:u+=block;continue
    x,y=block
    u+=([((2*x-y)%27),((y-x)%27)]if inverse else[(x+y)%27,(x+2*y)%27])if role%2 else block
   rr[49:]=u
  elif kind=='BACKREAD':
   if role%2:
    t=49
    while t<len(row):
     if row[t]==26:t+=1;continue
     end=t
     while end<len(row)and row[end]!=26:end+=1
     rr[t:end]=row[t:end][::-1];t=end
  else:
   n=int(kind[-1]);shift=(-1 if inverse else 1)*role%26;t=49
   while t<len(row):
    if row[t]==26:t+=1;continue
    end=t
    while end<len(row)and row[end]!=26:end+=1
    for j in range(max(t,end-n),end):rr[j]=(row[j]+shift)%26
    t=end
  out.append(rr)
 return out

def encode(sig,z,law=0):
 out=[];aa=actions(law)
 for row in z:
  h=list(sig);rr=[]
  for v in row:
   site,p,cy=aa[v];rr.append(h[site])
   for a,b in cy:h[a],h[b]=h[b],h[a]
  out.append(rr)
 return out

def replay(sig,p,law=0,kind='ENDING1'):
 # Independent full-permutation implementation, no in-place encode helper.
 aa=actions(law);out=[]
 for row in render(p,kind,True):
  h=list(sig);rr=[]
  for v in row:rr.append(h[aa[v][0]]);h=[h[aa[v][1][x]]for x in range(83)]
  out.append(rr)
 return out

def legal(z,law=0,bridge='full'):
 for cl in classes():
  if len({z[b][t]for b,t in cl})!=1:return False
 if z[5][54]!=z[7][58]:return False
 aa=actions(law);ps=[]
 for b,end in((5,54),(7,58)):
  h=list(range(83))
  for v in z[b][:end]:h=[h[aa[v][1][x]]for x in range(83)]
  ps.append(h)
 if bridge=='full':return ps[0]==ps[1]
 v=z[5][54];return ps[0][v]==ps[1][v]

@lru_cache(None)
def corpus(lang,role='development'):
 out=[]
 for b in read(R/'SOURCES1240.json')['books']:
  if b['language']==lang and b['role']==role:
   s=(ROOT/b['body']['path']).read_text();s=' '.join(re.sub('[^a-z]+',' ',unicodedata.normalize('NFKD',s.lower()).encode('ascii','ignore').decode()).split());out.append((b['book'],s))
 return out

def plant(seed,lang,role='development',iid=False,single_card=False,book_index=0):
 rng=random.Random(str(seed)+':source');raw=[];prov=[];books=[corpus(lang,role)[book_index]]
 from ot1240_stage0 import paragraph_pool,trees
 book=next(b for b in read(R/'SOURCES1240.json')['books']if b['book']==books[0][0]);rawbody=(ROOT/book['body']['path']).read_text();pool=paragraph_pool(rawbody);opening=rng.choice(trees(pool))
 for n in L:
  bid,s=rng.choice(books);off=rng.randrange(len(s)-n);raw.append([ABC.index(c)for c in s[off:off+n]]);prov.append(dict(book=bid,offset=off))
 ds=DSU()
 for cl in classes():
  for c in cl[1:]:ds.join(cl[0],c)
 ds.join((5,54),(7,58))
 for b in(0,1):
  for t in(24,32):ds.join((b,t),(b,t+3));ds.join((b,t+1),(b,t+2))
 forced=[]
 if not single_card:
  f=geometry()[5,7]
  for b,end,word in((5,54,[23,24,25]),(7,58,[24,23,25])):
   stop=end-3
   for t in range(f,f+(stop-f)//2):ds.join((b,t),(b,stop-1-(t-f)))
   for j,v in enumerate(word):forced.append(((b,stop+j),v))
 owner={(b,t):ds.find((b,t))for b,n in enumerate(L)for t in range(n)};fixed={owner[c]:v for c,v in forced};rr=random.Random(str(seed)+':classes');vals={x:rr.randrange(27)if iid else raw[x[0]][x[1]]for x in sorted(set(owner.values()))};vals.update(fixed)
 for b in range(9):
  for t,ch in enumerate(opening[b]):
   key=owner[b,t];v=ABC.index(ch);assert key not in fixed or fixed[key]==v;fixed[key]=v
 vals.update(fixed)
 neq=[(owner[a,f],owner[b,f])for(a,b),f in geometry().items()]+[(owner[0,t],owner[1,t])for t,e in enumerate(MASK)if not e];adj=collections.defaultdict(set)
 for a,b in neq:adj[a].add(b);adj[b].add(a)
 for x in sorted(adj):
  if x not in fixed and any(vals[x]==vals[y]for y in adj[x]):vals[x]=rr.choice([v for v in range(27)if all(v!=vals[y]for y in adj[x])])
 z=[[vals[owner[b,t]]for t in range(n)]for b,n in enumerate(L)];sig=random.Random(str(seed)+':naming').sample(range(83),83)
 if single_card:
  aa=actions();anchor=owner[5,54];opts=[]
  for v in range(27):
   if any(vals[y]==v for y in adj[anchor]):continue
   vz=dict(vals);vz[anchor]=v;zz=[[vz[owner[b,t]]for t in range(n)]for b,n in enumerate(L)];ps=[]
   for b,end in((5,54),(7,58)):
    h=list(range(83))
    for q in zz[b][:end]:h=[h[aa[q][1][x]]for x in range(83)]
    ps.append(h)
   if ps[0]!=ps[1]and ps[0][v]==ps[1][v]:opts.append((v,zz,ps))
  if not opts:return None
  v,z,ps=rr.choice(opts)

 p=render(z);assert legal(z,bridge='single'if single_card else'full');assert replay(sig,p)==encode(sig,z)
 assert all(''.join(ABC[x]for x in row[:12])==o for row,o in zip(z,opening))
 return dict(opening=opening,opening_provenance=[dict(book=book['book'],**pool[o])for o in opening],seed=seed,language=lang,source=prov,latent=z,plaintext=p,sigma=sig,bridge='single_card'if single_card else'full',iid=iid)

def shuffle(ct,seed):
 rr=random.Random(str(seed)+':shuffle');fixed=[set(range(49))for _ in L]
 for w in windows():
  for b,s in((w['i'],w['start']),(w['j'],w['other_start'])):fixed[b].update(range(max(0,s-1),min(L[b],s+w['length']+1)))
 for b,t in enumerate(ENTRY):fixed[b].update(range(t-1,t+2))
 runs=[]
 for b,n in enumerate(L):
  t=0
  while t<n:
   if t in fixed[b]:t+=1;continue
   end=t+1
   while end<n and end not in fixed[b]:end+=1
   if end-t>=2:runs.append((b,t,end))
   t=end
 out=[r.copy()for r in ct];accepted=0
 for trial in range(512):
  b,a,z=rr.choice(runs);x=rr.randrange(a,z-1);y=rr.randrange(x+2,z+1);piece=out[b][x:y][::-1]
  if(x and out[b][x-1]==piece[0])or(y<L[b]and piece[-1]==out[b][y]):continue
  out[b][x:y]=piece;accepted+=1;changes=sum(x!=y for a,b in zip(ct,out)for x,y in zip(a,b))
  if accepted>=32 and changes>=30:
   assert all(a!=b for row in out for a,b in zip(row,row[1:]));assert all(collections.Counter(a)==collections.Counter(b)for a,b in zip(ct,out));return out,dict(changes=changes,accepted_reversals=accepted,histograms=True,no_doubles=True,protected=sum(map(len,fixed)))
 raise RuntimeError('PROTECTED_SHUFFLE_CAP')

def prepare_lm():
 pins=[]
 for lang in('EN','FI'):
  ss=corpus(lang);c1=np.ones(27)*.25;c2=np.zeros((27,27));c3=np.zeros((27,27,27));c4=np.zeros((27,27,27,27))
  for _,s in ss:
   a=np.fromiter((ABC.index(c)for c in s),dtype=np.int64)
   np.add.at(c1,a,1)
   for n,cc in((2,c2),(3,c3),(4,c4)):np.add.at(cc,tuple(a[j:len(a)-n+1+j]for j in range(n)),1)
  p1=c1/c1.sum();p2=(c2+15*p1)/(c2.sum(axis=-1,keepdims=True)+15);p3=(c3+15*p2)/(c3.sum(axis=-1,keepdims=True)+15);p4=(c4+15*p3)/(c4.sum(axis=-1,keepdims=True)+15)
  p=G/('lm_'+lang+'.bin');np.concatenate([np.log(x).ravel()for x in(p1,p2,p3,p4)]).astype('<f8').tofile(p);pins.append(dict(language=lang,training=[bid for bid,_ in ss],table=pin(p)))
 dump('LANGUAGE1240',dict(utc=utc(),tables=pins,rule='Development-only interpolated conditional1..4grams;15pseudocount backoff, unigram .25. No held-back source bytes in tables.'))
