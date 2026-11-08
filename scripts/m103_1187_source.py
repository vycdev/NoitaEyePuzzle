"""Frozen segmented prose prior; first49 matches 1183 source semantics."""
from m103_1187_models import *
@lru_cache(None)
class Corpus:
 def __init__(self,lang):
  self.rows=[];self.abc='abcdefghijklmnopqrstuvwxyz ' if lang=='EN' else 'abcdefghijklmnopqrstuvwxyzåäö '
  for x in read(R/'SOURCES1187.json')['books']:
   if x['language']!=('English' if lang=='EN' else 'Finnish'):continue
   txt=(ROOT/x['normalized']['path']).read_text();self.rows.append((x['book'],txt,[m.start() for m in re.finditer(r'(?<![a-zåäö])[a-zåäö]',txt) if m.start()+140<len(txt)]))
 def draw(self,rng,n):
  bid,txt,starts=rng.choice(self.rows);off=rng.choice(starts);return txt[off:off+n],dict(book=bid,offset=off,n=n)
def source_packet(lang,seed):
 rng=random.Random(seed);c=Corpus(lang);rows=[];prov=[]
 for n in L:s,p=c.draw(rng,n);rows.append(s);prov.append([p])
 for b in range(1,9):
  f=max(k for i,j,k in TREE if j==b);i=next(i for i,j,k in TREE if j==b and k==f)
  for attempt in range(10000):
   suffix,p=c.draw(rng,L[b]-f);s=rows[i][:f]+suffix
   if all(s[k]!=rows[j][k] for j,q,k in TREE if q==b):break
  else:raise RuntimeError('fork rejection cap')
  rows[b]=s;prov[b]=[dict(inherit=i,end=f),p]
 for start,end,eq in [(24,28,False),(28,32,True),(32,36,False),(36,49,True)]:
  if eq:s=rows[0][start:end];p=dict(inherit=0)
  else:
   for attempt in range(10000):
    s,p=c.draw(rng,end-start)
    if all(x!=y for x,y in zip(s,rows[0][start:end])) and (start!=24 or s[0]!=rows[2][24]):break
   else:raise RuntimeError('mask rejection cap')
  rows[1]=rows[1][:start]+s+rows[1][end:];prov[1].append(dict(start=start,end=end,**p))
 for group,starts in [([0,1,2],[54,57,60]),([3,4,5,6,7,8],[50,52,54,56,58,60])]:
  core=rows[group[0]][starts[0]:starts[0]+34]
  for b,st in zip(group[1:],starts[1:]):rows[b]=rows[b][:st]+core+rows[b][st+34:]
 return [[c.abc.index(x) for x in s] for s in rows],prov
