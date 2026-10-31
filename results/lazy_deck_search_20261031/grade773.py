print('773_GRADE_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys;from pathlib import Path;sys.path.insert(0,str(Path(__file__).resolve().parent))
from common773 import *
from independent773 import replay
from source773 import tree,probability
from native773 import legal
import itertools
clock('grade_before')
files=[ROOT/('generated/'+name+'_rows.json') for name in ['pilot','instrument','random_instrument','ladder','proximity'] if (ROOT/('generated/'+name+'_rows.json')).exists()]
save('OUTPUT_SEALS.json',[dict(path=str(p.relative_to(ROOT)),sha256=sha(p),rows=len(json.loads(p.read_text()))) for p in files])
# Answers become reachable only after every phase output is sealed.
from plant773 import truth,model
rows=[]
for path in files:
 for r in json.loads(path.read_text()):
  if r['status']!='FOUND':continue
  pk=packet(r['tag']);p=pk['params'];tx=r['text'];key=r['key'];assert legal(key,p) and replay(key,tx)==pk['ciphertext'] and model.encode(key,tx)==pk['ciphertext'];assert tree(tx)==p['prefix'] and probability(p,tx)>0
  true=truth(r['tag'])['plaintext'];flat=flatten(tx);target=flatten(true);a=p['a'];lens=p['lengths'];roots=set();at=0
  for n in lens:roots.add(at);at+=n
  best=max(itertools.permutations(range(a)),key=lambda pm:sum(pm[x]==y for x,y in zip(flat,target)));mapped=[best[x] for x in flat];cells=[i for i,(x,y) in enumerate(zip(mapped,target)) if x!=y];G=(len(flat)-len(cells))/len(flat)
  bestr=max(itertools.permutations(range(a)),key=lambda pm:sum(pm[x]==y for i,(x,y) in enumerate(zip(flat,target)) if i not in roots));gr=sum(bestr[x]==y for i,(x,y) in enumerate(zip(flat,target)) if i not in roots)/(len(flat)-9)
  rival=None if not cells else 'ROOT' if set(cells)<=roots else 'OTHER'
  cat=OLD/f'generated/references/{r["tag"]}.json';membership=None
  if cat.exists():
   saved=json.loads(cat.read_text());catalogue=saved.get('catalogue',saved);classes=catalogue.get('classes',[]) if isinstance(catalogue,dict) else catalogue;membership=any(canon(flatten(q['plaintext']) if q['plaintext'] and isinstance(q['plaintext'][0],list) else q['plaintext'])==canon(flat) for q in classes)
  rows.append(dict(tag=r['tag'],phase=r['phase'],seed=r['seed'],first_cpu=r['first_cpu'],evaluations=r['evaluations'],plant=not cells,G=G,G_r=gr,changed=len(cells),rival=rival,saved_catalogue_member=membership,physical=True,tree=True,source_positive=True))
save('GRADE_ROWS.json',rows)
clock('grade_checkpoint')
