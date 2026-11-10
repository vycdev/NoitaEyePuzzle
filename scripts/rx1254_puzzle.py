"""Load immutable1245 semantics, adapting only owned source/storage callbacks."""
from rx1254_common import *
os.environ['TC1245_ROOT']=str(ROOT)
sys.path.insert(0,str(G/'frozen'))
import tc1245_common as fc
fc.G=G
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),PYTHONPYCACHEPREFIX=str(G/'cache'),XDG_CACHE_HOME=str(G/'cache'))
import tc1245_model as model
import functools,unicodedata
@functools.lru_cache(None)
def corpus(lang,role):
 out=[]
 for b in read(R/'SOURCES1254.json')['books']:
  if b['language']!=lang:continue
  bp=ROOT/b['body']['path'];assert pin(bp)==b['body'];ps=[]
  for para in read(bp):
   s=unicodedata.normalize('NFKD',para.lower()).encode('ascii','ignore').decode();s=re.sub('[^a-z]+',' ',s).strip()
   if len(s)>=140:ps.append(s)
  assert ps;out.append((b['id'],ps))
 assert len(out)==2;return out
model.corpus=corpus
ORDER=read(ROOT/'results/tcwall_1249_20261110/PROTOCOL1249.json')['unknown_order']
def plant(lang,seed,k,cap=300):
 p,a=model.plant(lang,seed,kind='S3');hidden=set(ORDER[:k]);p.update(crib=a['plaintext'],fixed_q=a['q'],fixed_actions={str(j):rr for j,rr in enumerate(a['T']) if j not in hidden},cap=cap,engine='matrix',fold_words=True)
 return p,a

def grade_key(p,key):return model.verify(p,key)
