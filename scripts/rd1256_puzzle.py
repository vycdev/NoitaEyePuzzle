"""Pinned puzzle definitions with an owned-storage common module adapter."""
from rd1256_common import *
import types,importlib.util,functools,unicodedata
# Only bookkeeping is adapted. Model/SAT/fold files keep their pinned bytes.
fc=types.ModuleType('tc1245_common');fc.__dict__.update({k:v for k,v in globals().copy().items() if not k.startswith('__')});sys.modules['tc1245_common']=fc
sys.path.insert(0,str(G/'frozen'))
import tc1245_model as model
@functools.lru_cache(None)
def corpus(lang,role):
 out=[]
 for b in read(R/'SOURCES1256.json')['books']:
  if b['language']!=lang:continue
  bp=ROOT/b['body']['path'];assert pin(bp)==b['body'];ps=[]
  for para in read(bp):
   s=unicodedata.normalize('NFKD',para.lower()).encode('ascii','ignore').decode();s=re.sub('[^a-z]+',' ',s).strip()
   if len(s)>=140:ps.append(s)
  assert ps;out.append((b['id'],ps))
 assert len(out)==2;return out
model.corpus=corpus
ORDER=read(ROOT/'results/tcwall_1249_20261110/PROTOCOL1249.json')['unknown_order']
def plant(lang,seed,k,cap=600,rung='K'):
 p,a=model.plant(lang,seed,kind='S3');p.update(crib=model.crib(a['plaintext'],rung),fixed_actions={str(j):rr for j,rr in enumerate(a['T']) if j not in set(ORDER[:k])},cap=cap,engine='matrix',fold_words=rung=='K')
 if rung=='K':p['fixed_q']=a['q']
 return p,a
