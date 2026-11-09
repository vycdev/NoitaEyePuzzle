"""Fresh source-tied structural plants, with genuinely changed legal target cells.

This isolates public transport geometry. It is not an unknown-key language
recovery benchmark or a full public-chart encoder.
"""
from nc1227_engine import *
import unicodedata
class DSU:
 def __init__(self):self.p={}
 def find(self,a):
  a=tuple(a);self.p.setdefault(a,a)
  if self.p[a]!=a:self.p[a]=self.find(self.p[a])
  return self.p[a]
 def join(self,a,b):
  a,b=self.find(a),self.find(b)
  if a!=b:self.p[max(a,b)]=min(a,b)
def source_edges():
 edges=[]
 # Retain only the opening/mask edges from the pinned S3 provenance.
 old=read(ROOT/'generated/ck1225/outputs/tie_provenance.json')
 for e in old:
  if e['kind']!='copy':edges.append((tuple(e['source']),tuple(e['target']),False))
 for w in W:
  for t in range(w['length']):edges.append(((w['i'],w['start']+t),(w['j'],w['other_start']+t),True))
 return edges
EDGES=source_edges()
@lru_cache(None)
def corpus(lang):
 out=[]
 for b in read(R/'SOURCES1227.json')['books']:
  if b['language']!=lang:continue
  s=unicodedata.normalize('NFKD',(ROOT/b['body']['path']).read_text().lower()).encode('ascii','ignore').decode();s=re.sub('[^a-z]+',' ',s).strip();out.append((b['book'],s))
 assert out;return out
def plant(lang,seed,kind,count,pool='P_ALL'):
 rng=random.Random(seed);attempts=0
 while True:
  attempts+=1;assert attempts<10000,'VALID_VARIANT_SELECTION_CAP'
  V=set(rng.sample(POOLS[pool],count));d=DSU()
  for a,b,copy in EDGES:
   if not(copy and b in V):d.join(a,b)
  # Every claimed changed cell must be free of all incoming source classes;
  # otherwise the nominal fault is still tied via overlapping copies.
  if all(all(d.find(a)!=d.find(b)for a,b,cp in EDGES if cp and b==c)for c in V):break
 pt=[];prov=[]
 for n in L:
  b,s=rng.choice(corpus(lang));off=rng.randrange(len(s)-n);pt.append([ABC.index(c)for c in s[off:off+n]]);prov.append(dict(book=b,offset=off,length=n))
 roots=sorted({d.find((b,t))for b,n in enumerate(L)for t in range(n)});letters={a:pt[a[0]][a[1]]for a in roots}
 inequalities={(d.find(a),d.find(b))for a,b,cp in EDGES if cp and b in V}
 for _ in range(100):
  bad=[(a,b)for a,b in inequalities if letters[a]==letters[b]]
  if not bad:break
  for a,b in bad:letters[b]=rng.randrange(27)
 assert all(letters[a]!=letters[b]for a,b in inequalities)
 raw={a:rng.randrange(83)for a in roots}
 for _ in range(100):
  bad=[(a,b)for a,b in inequalities if raw[a]==raw[b]]
  if not bad:break
  for a,b in bad:raw[b]=rng.randrange(83)
 assert all(raw[a]!=raw[b]for a,b in inequalities)
 lens=GROUPS[kind]if GROUPS[kind]else[rng.randrange(1,42),0]
 if kind=='TWO_CYCLE':lens[1]=83-lens[0]
 order=math.lcm(*lens);powers=[rng.randrange(order)for _ in L];body_sign=[rng.choice([-1,1])for _ in L]if kind=='D83'else[1]*len(L);names=rng.sample(range(83),83);ct=[]
 for b,n in enumerate(L):
  pp=perm(lens,powers[b])if body_sign[b]==1 else[(powers[b]-z)%83 for z in range(83)];ct.append([names[pp[raw[d.find((b,t))]]]for t in range(n)]);pt[b]=[letters[d.find((b,t))]for t in range(n)]
 sign=[body_sign[w['j']]*body_sign[w['i']]for w in W];q=[(powers[w['j']]-sign[i]*powers[w['i']])%order for i,w in enumerate(W)];key=dict(names=names,lens=lens,q=q,sign=sign);obs=observations(ct)
 assert witness(obs,key,V)
 assert all(pt[a[0]][a[1]]==pt[b[0]][b[1]]for a,b,cp in EDGES if not(cp and b in V))
 assert all(pt[a[0]][a[1]]!=pt[b[0]][b[1]]for a,b,cp in EDGES if cp and b in V)
 return obs,dict(key=key,V=[list(c)for c in sorted(V)],plaintext=pt,source=prov,seed=seed,language=lang,count=count,pool=pool,selection_attempts=attempts,ct=ct)
def null(obs,seed):
 rng=random.Random(seed);out=[]
 for row in obs:
  names=rng.sample(range(83),83);out.append([(g,names[h],c)for g,h,c in row])
 return out
if __name__=='__main__':
 for kind in GROUPS:
  for n in (0,1,2,4):
   obs,a=plant('EN',3122700000+n,kind,n);r=solve(obs,kind,POOLS['P_ALL'],cap=1,known=a);print(kind,n,r['status'],r['lower'],r['upper'],round(r['seconds'],3),a['selection_attempts'],flush=True)
