"""Fresh source projection and nulls; no actual-input access on import."""
from s3c1230_transport import *
import unicodedata
@lru_cache(None)
def corpus(lang):
 rows=[]
 for b in read(R/'SOURCES1230.json')['books']:
  if b['language']!=lang:continue
  s=(ROOT/b['body']['path']).read_text().lower();s=re.sub('[^a-z]+',' ',unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode()).strip();assert len(s)>2000;rows.append((b['book'],s))
 assert rows;return rows

def source(lang,seed,tied=True):
 rng=random.Random(seed);pt=[];prov=[]
 for n in L:
  book,s=rng.choice(corpus(lang));off=rng.randrange(len(s)-n);pt.append([ABC.index(x)for x in s[off:off+n]]);prov.append(dict(book=book,offset=off,length=n))
 if tied:
  for cl in skeleton()['classes']:
   b,t=cl[0];a=pt[b][t]
   for b,t in cl:pt[b][t]=a
 return pt,prov

def s959(ct,seed):
 """959-style protected-coordinate block shuffle, no solver-conditioned selection.

 Every cell of S3 classes and its border, and every first49 cell is fixed.
 Four-cell blocks shuffle only within remaining free runs, retaining lengths
 and body histograms. The full protected-cell certificate is independent of
 root decisions. Additional accidental rich spans are also protected by the
 pinned independent native detector in production.
 """
 import ctypes
 import numpy as np
 arr=np.asarray(sum(ct,[]),np.int32);ll=np.asarray(L,np.int32);out=np.zeros((8192,10),np.int32);maps=np.zeros((8192,83),np.int32)
 lib=ctypes.CDLL(str(G/'detect.dylib'));f=lib.detect1065;f.argtypes=[ctypes.c_void_p]*4+[ctypes.c_int];n=f(arr.ctypes.data,ll.ctypes.data,out.ctypes.data,maps.ctypes.data,8192);assert n>=0
 fixed=[set(range(49))for _ in L]
 for cl in skeleton()['classes']:
  for b,t in cl:fixed[b].update(range(max(0,t-1),min(L[b],t+2)))
 for i,j,s,t,u,v,dd,nn,rich,literal in out[:n]:
  for b,a in [(int(i),int(s)),(int(j),int(u))]:fixed[b].update(range(max(0,a-1),min(L[b],a+int(nn)+1)))
 runs=[]
 for b,row in enumerate(ct):
  p=0
  while p<len(row):
   if p in fixed[b]:p+=1;continue
   end=p+1
   while end<len(row)and end not in fixed[b]:end+=1
   if end-p>=5:runs.append((b,p,end))
   p=end
 rng=random.Random(seed);nd=sum(x==y for row in ct for x,y in zip(row,row[1:]))
 for trial in range(10000):
  null=[r.copy()for r in ct]
  for b,a,z in runs:
   blocks=[ct[b][p:min(p+4,z)]for p in range(a,z,4)];rng.shuffle(blocks);null[b][a:z]=sum(blocks,[])
  changes=sum(x!=y for a,b in zip(ct,null)for x,y in zip(a,b));doubles=sum(x==y for row in null for x,y in zip(row,row[1:]))
  if changes>=30 and doubles<=nd+(2 if nd else 0):
   assert all(collections.Counter(a)==collections.Counter(b)for a,b in zip(ct,null));assert all(ct[b][t]==null[b][t]for b in range(9)for t in fixed[b])
   return null,dict(status='PASS',seed=seed,trial=trial,changes=changes,runs=runs,rich_spans=n,protected=sum(map(len,fixed)),histograms=True,all_S3_cells_and_borders=True,parent_doubles=nd,null_doubles=doubles)
 raise RuntimeError('959_NULL_CONSTRUCTION_CAP')
