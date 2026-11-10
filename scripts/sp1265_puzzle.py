"""Pinned TC puzzle encoder adapted only for independent W(s) moves and owned storage."""
from sp1265_common import *
import types,functools,unicodedata
fc=types.ModuleType('tc1245_common');fc.__dict__.update({k:v for k,v in globals().copy().items() if not k.startswith('__')});sys.modules['tc1245_common']=fc
import sp1265_model as model
sys.modules['tc1245_model']=model
import sp1265_fold
sys.modules['tc1245_fold']=sp1265_fold
@functools.lru_cache(None)
def corpus(lang,role):
 out=[]
 for b in read(R/'SOURCES1265.json')['books']:
  if b['language']!=lang or b['role']!=role:continue
  bp=ROOT/b['body']['path'];assert pin(bp)==b['body'];ps=[]
  for para in read(bp):
   s=unicodedata.normalize('NFKD',para.lower()).encode('ascii','ignore').decode();s=re.sub('[^a-z]+',' ',s).strip()
   if len(s)>=140:ps.append(s)
  assert ps;out.append((b['id'],ps))
 assert len(out)==2;return out
model.corpus=corpus
ORDER=list(range(1,27))
def plant(lang,seed,s,cap=600,role='pilot',supplied=False):
 p,a=model.plant(lang,seed,role=role,kind='S3',support=s);p.update(crib=a['plaintext'],fixed_actions={str(j):rr for j,rr in enumerate(a['T']) if supplied or j==0},cap=cap,engine='matrix',fold_words=True,fixed_q=a['q'],support=s,method='width_project')
 return p,a
