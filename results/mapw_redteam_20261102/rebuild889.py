"""Stage-one independent prose implementation. Frozen before reading originals."""
import collections, hashlib, itertools, json, math, pathlib, random, re
LENGTHS=[98,102,117,101,136,123,118,119,113]
FRONTIER=[{0,1,2},{4,6,7,8}]
TREE=json.loads(pathlib.Path('results/grammar_map_20261102/PROTOCOL.json').read_text())['framing']['tree']
FORK={(a,b):n for a,b,n in TREE}
PREFIX=[max(n for a,b,n in TREE if i in (a,b)) for i in range(9)]
BOOK_PATH=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/eye_map_source_20261030/generated/books.json')
def seed(*args): return int.from_bytes(hashlib.sha256('|'.join(map(str,args)).encode()).digest()[:8],'little')
def norm(s): return ' '.join(re.findall(r'[A-ZÄÖ]+',s.upper().replace('Å','A')))
def canonical(s):
 d={};return tuple(d.setdefault(c,len(d)) for c in s)
class Books:
 def __init__(self):
  self.books=json.loads(BOOK_PATH.read_text());self.words={str(b['book']):norm(b['text']).split() for b in self.books}
  self.newton=norm(pathlib.Path('data/reference_texts/newton_ms28_english_tablet.txt').read_text()).split()
 def get(self,index,untouched=False):
  lang='en' if index%2==0 else 'fi';ls=[b for b in self.books if b['language']==lang];b=ls[(index//2)%len(ls)]
  return lang,('newton_ms28_english_tablet' if untouched and lang=='en' else b['book']),(self.newton if untouched and lang=='en' else self.words[str(b['book'])])
def phrase(words,rng,n):
 i=rng.randrange(len(words)-n) if len(words)>n else 0
 return ' '.join(words[(i+j)%len(words)] for j in range(n))
def fill(words,rng,n):
 return phrase(words,rng,max(2,n+2))[:n]
def lcp(a,b):
 for i,(x,y) in enumerate(zip(a,b)):
  if x!=y:return i
 return min(len(a),len(b))
def opening_frame(suffixes,words,rng):
 # Tree edge text sampled independently; first characters conditioned at forks.
 for attempt in range(10000):
  pre=['']*9;root=fill(words,rng,2)
  x=fill(words,rng,22);y=fill(words,rng,3)
  for i in (0,1,2):pre[i]=root+x
  for i in (3,4,5,6,7,8):pre[i]=root+y
  z=fill(words,rng,4)
  for i in (4,6,7,8):pre[i]+=z
  w=fill(words,rng,11)
  for i in (6,7,8):pre[i]+=w
  texts=[pre[i]+suffixes[i] for i in range(9)]
  if all(lcp(texts[a],texts[b])==n for a,b,n in TREE):return texts,attempt
 raise RuntimeError('opening framing cap')
def forbidden(texts):
 for a,b,k in TREE:
  run=0
  for i in range(k,min(len(texts[a]),len(texts[b]))):
   run=run+1 if texts[a][i]==texts[b][i] else 0
   if run>=24:return True
 return False
def expand(defs,name):
 if isinstance(defs[name],str):return defs[name]
 return ''.join(expand(defs,x) for x in defs[name])
def make_once(law,words,rng):
 pools={};defs={}; shared=[]
 for gi,group in enumerate(FRONTIER):
  if law=='C1':
   names=list(range(4));rng.shuffle(names);names=[f'{gi}:{x}' for x in names]
   for q in range(2):defs[names[2*q]]=phrase(words,rng,5);defs[names[2*q+1]]=[names[2*q]]
   pools[gi]=[expand(defs,names[1]),expand(defs,names[3])]
  elif law=='G3L':
   d={}
   for _ in range(2):
    s=phrase(words,rng,5);d.setdefault(canonical(s),s)
   pools[gi]=list(d.values())
 suffixes=[];atoms=[]
 for b,n in enumerate(LENGTHS):
  cap=n-PREFIX[b];s='';aa=[]
  gi=next((g for g,x in enumerate(FRONTIER) if b in x),None)
  if law!='PROSE' and gi is not None:
   rooms=pools[gi].copy();rng.shuffle(rooms)
   while len(rooms)<2:
    t=phrase(words,rng,5)
    if t not in rooms:rooms.append(t)
   for room in rooms[:2]:
    private=phrase(words,rng,1)
    if len(s)+len(private)+len(room)<=cap:
     aa.append({'text':private,'shared':False});s+=private
     aa.append({'text':room,'shared':True});s+=room
  rest=fill(words,rng,cap-len(s));s+=rest;aa.append({'text':rest,'shared':False});suffixes.append(s);atoms.append(aa)
 texts,framing_retries=opening_frame(suffixes,words,rng)
 return {'texts':texts,'atoms':atoms,'framing_retries':framing_retries,'grammar':sorted(defs.items())}
def generate(law,index,namespace,books=None,forced_seed=None,untouched=False):
 books=books or Books();lang,bid,words=books.get(index,untouched);r=random.Random(forced_seed if forced_seed is not None else seed(889,namespace,law,index))
 framing=0
 for tries in range(1,10001):
  p=make_once(law,words,r);framing+=p['framing_retries']
  if not forbidden(p['texts']):return dict(p,law=law,index=index,language=lang,book=bid,proposals=tries,framing_retries=framing,seed=forced_seed if forced_seed is not None else seed(889,namespace,law,index))
 raise RuntimeError('source proposal cap')
def privatize(s):
 # Attach each original separating space to the preceding token.
 return [x for x in re.findall(r'[^ ]+ ?| +',s) if x]
def null(parent,namespace,forced_seed=None):
 rng=random.Random(forced_seed if forced_seed is not None else seed(889,namespace,parent['law'],'NULL',parent['index']))
 atoms=[]
 for aa in parent['atoms']:
  for a in aa:
   atoms.extend([a['text']] if a['shared'] else privatize(a['text']))
 cap=[n-p for n,p in zip(LENGTHS,PREFIX)]
 for retry in range(1000):
  rest=list(enumerate(atoms));rng.shuffle(rest);order=list(range(9));rng.shuffle(order);packed={};okay=True
  for b in order[:-1]:
   target=cap[b];paths={0:[]}
   for q,(ident,s) in enumerate(rest):
    for total in sorted(list(paths),reverse=True):
     v=total+len(s)
     if v<=target and v not in paths:paths[v]=paths[total]+[q]
    if target in paths:break
   if target not in paths:okay=False;break
   inds=set(paths[target]);packed[b]=[s for q,(_,s) in enumerate(rest) if q in inds];rest=[x for q,x in enumerate(rest) if q not in inds]
  if okay:
   packed[order[-1]]=[s for _,s in rest]
   if sum(map(len,packed[order[-1]]))!=cap[order[-1]]:raise AssertionError('bad packing')
   out=[]
   for b in range(9):rng.shuffle(packed[b]);out.append(parent['texts'][b][:PREFIX[b]]+''.join(packed[b]))
   assert [len(t) for t in out]==LENGTHS
   assert collections.Counter(atoms)==collections.Counter(s for arr in packed.values() for s in arr)
   return {'texts':out,'law':parent['law']+'_NULL','index':parent['index'],'language':parent['language'],'book':parent['book'],'proposals':0,'packing_attempts':retry+1,'atoms_preserved':True,'parent_proposals':parent['proposals']}
 raise RuntimeError('null packing cap')
def windows(texts,minimum=24):
 grams=collections.defaultdict(list)
 for b,s in enumerate(texts):
  for i in range(len(s)-minimum+1):grams[s[i:i+minimum]].append((b,i))
 out=[]
 for occs in grams.values():
  for (a,i),(b,j) in itertools.combinations(occs,2):
   if a==b:continue
   fork=FORK.get((a,b),0)
   if i<fork or j<fork:continue
   if i>fork and j>fork and texts[a][i-1]==texts[b][j-1]:continue
   k=minimum
   while i+k<len(texts[a]) and j+k<len(texts[b]) and texts[a][i+k]==texts[b][j+k]:k+=1
   out.append((a,b,i,j,k))
 return sorted(out)
def summarize(texts,ws):
 parent={}
 def root(x):
  parent.setdefault(x,x)
  while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
  return x
 for a,b,i,j,k in ws:
  for z in range(k):
   x=root((a,i+z));y=root((b,j+z));parent[y]=x
 groups=collections.defaultdict(list)
 for x in list(parent):groups[root(x)].append(x)
 cs=[v for v in groups.values() if len(v)>1]
 hist=collections.Counter(map(len,cs));used={b for c in cs for b,_ in c}
 confined=all(any({b for b,_ in c}<=g for g in FRONTIER) for c in cs)
 return {'M':len(ws),'R':sum(map(len,cs)),'J':len(cs),'largest':max(hist,default=0),'hist':dict(sorted(hist.items())),'confined':confined,'unused':len(texts)-len(used)}
def count(texts,minimum=24):
 w=windows(texts,minimum);return summarize(texts,w),w
def passes(m,conf=True,rj=True,**overrides):
 k={'M':12,'largest':5,'unused':2,'Rlo':327,'Rhi':399,'Jlo':100,'Jhi':122};k.update(overrides)
 return m['M']>=k['M'] and m['largest']<=k['largest'] and m['unused']>=k['unused'] and (not conf or m['confined']) and (not rj or k['Rlo']<=m['R']<=k['Rhi'] and k['Jlo']<=m['J']<=k['Jhi'])
def final_label(tables,controls=True,pilot=False):
 if not controls:return 'FAILED_CONTROL'
 if pilot and all(tables[k]['MAPW']/tables[k]['n']<.04 for k in ['C1','G3L']):return 'REBUILD_DIFFERS_PILOT'
 if pilot:return 'CONTINUE'
 rates={k:v['MAPW']/v['n'] for k,v in tables.items()};bounds={'C1':(.136,.183),'G3L':(.151,.201)}
 if any(rates[k]<=.10 for k in bounds) or any(rates[k]>.02 for k in ['C1_NULL','G3L_NULL']):return 'REBUILD_DIFFERS'
 if all(a<=rates[k]<=b and a<=tables[k]['minus_conf']/tables[k]['n']<=b for k,(a,b) in bounds.items()) and all(tables[k]['MAPW']<=4 for k in ['C1_NULL','G3L_NULL','PROSE','UNTOUCHED']):return 'REBUILD_AGREES'
 return 'REBUILD_MIXED'
