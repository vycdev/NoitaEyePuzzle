"""Pinned puzzle definitions with an owned-storage common module adapter."""
from nh1266_common import *
import types,importlib.util,functools,unicodedata
# Only bookkeeping is adapted. Model/SAT/fold files keep their pinned bytes.
fc=types.ModuleType('tc1245_common');fc.__dict__.update({k:v for k,v in globals().copy().items() if not k.startswith('__')});sys.modules['tc1245_common']=fc
for row in read(R/'PINS1266.json')['pins']:
 if Path(row['path']).name in ('tc1245_common.py','tc1245_model.py','tc1245_sat.py','tc1245_fold.py'):
  dest=G/'frozen'/Path(row['path']).name
  if not dest.exists():
   blob=subprocess.check_output(['git','show',row['commit']+':'+row['path']]);assert sha(blob)==row['sha256'];dest.write_bytes(blob)
  assert sha(dest.read_bytes())==row['sha256']
sys.path.insert(0,str(G/'frozen'))
import tc1245_model as model
@functools.lru_cache(None)
def corpus(lang,role):
 out=[]
 for b in read(R/'SOURCES1266.json')['books']:
  if b['language']!=lang or b['role']!=role:continue
  bp=ROOT/b['body']['path'];assert pin(bp)==b['body'];ps=[]
  for para in read(bp):
   s=unicodedata.normalize('NFKD',para.lower()).encode('ascii','ignore').decode();s=re.sub('[^a-z]+',' ',s).strip()
   if len(s)>=140:ps.append(s)
  assert ps;out.append((b['id'],ps))
 assert len(out)==2;return out
model.corpus=corpus
ORDER=read(ROOT/'results/tcwall_1249_20261110/PROTOCOL1249.json')['unknown_order']
def plant(lang,seed,k,cap=600,rung='T',role='pilot'):
 p,a=model.plant(lang,seed,role=role,kind='S3');p.update(crib=model.crib(a['plaintext'],rung),fixed_actions={str(j):rr for j,rr in enumerate(a['T']) if j not in set(ORDER[:k])},cap=cap,engine='matrix',fold_words=True)
 if rung=='K':p['fixed_q']=a['q']
 return p,a
