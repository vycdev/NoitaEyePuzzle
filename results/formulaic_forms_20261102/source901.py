from common901 import *
import random,re,unicodedata
from observe901 import windows,source
BOOK_CACHE=None
ALPH={'en':'ABCDEFGHIJKLMNOPQRSTUVWXYZ ','fi':'ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ '}
def normalize(text,lang):
 text=unicodedata.normalize('NFC',text).upper();valid=set(ALPH[lang]);return re.sub(' +',' ',''.join(c if c in valid else ' 'for c in text)).strip()
def book_words():
 global BOOK_CACHE
 if BOOK_CACHE is None:
  p=Path('/Users/vycdev/code/NoitaEyePuzzle/results/eye_map_source_20261030/generated/books.json')
  raw=json.loads(p.read_text())
  for b in raw:b['words']=normalize(b['text'],b['language']).split()
  BOOK_CACHE=raw
 return BOOK_CACHE

def getbook(label,index=0):
 if label=='study':
  bs=book_words();lang='en'if index%2==0 else 'fi';bb=[b for b in bs if b['language']==lang];b=bb[(index//2)%len(bb)]
  if 'words' in b:words=b['words']
  elif 'text'in b:words=normalize(b['text'],lang).split()
  else:raise ValueError(('book schema',b.keys()))
  # Some inherited public book objects store numerical strings; checked preflight.
  if isinstance(words[0],str):pass
  else:raise ValueError('public words must be literal strings')
  return dict(label=b.get('book',b.get('id')),lang=lang,words=words,A=len(ALPH[lang]))
 pins=json.loads((P/'BOOKS.json').read_text())['books'];q=pins[label];path=ROOT/q['path']if label=='U1'else G/Path(q['path']).name;assert sha(path)==q['sha256']
 return dict(label=label,lang=q['language'],words=normalize(path.read_text(),q['language']).split(),A=len(ALPH[q['language']]))
def draw(book,r,n):
 w=book['words'];s=r.randrange(max(1,len(w)-n+1));return ' '.join(w[(s+j)%len(w)]for j in range(n))+' '
def stream(book,r,n):
 out=''
 while len(out)<n:out+=draw(book,r,12)
 return out[:n]
def framed(book,r):
 alph=ALPH[book['lang']];pt=[list(stream(book,r,n))for n in L]
 for t in range(max(OPEN)+1):
  active=[b for b in range(9)if t<=OPEN[b]];u={b:b for b in active}
  def root(b):
   while u[b]!=b:b=u[b]
   return b
  for a,b,f in TREE:
   if f>t and a in u and b in u:u[root(b)]=root(a)
  groups=collections.defaultdict(list)
  for b in active:groups[root(b)].append(b)
  chosen={}
  for rr,members in sorted(groups.items()):
   forbidden={chosen[root(b)]for a,b,f in TREE if f==t and a in members and b in u and root(b)in chosen}|{chosen[root(a)]for a,b,f in TREE if f==t and b in members and a in u and root(a)in chosen}
   choices=[c for c in alph if c not in forbidden];chosen[rr]=r.choice(choices)
   for b in members:pt[b][t]=chosen[rr]
 return pt

def valid(pt):
 for a,b,f in TREE:
  got=next((k for k,(x,y)in enumerate(zip(pt[a],pt[b]))if x!=y),min(L[a],L[b]))
  if got!=f:return False
  run=0
  for k in range(f+1,min(L[a],L[b])):
   run=run+1 if pt[a][k]==pt[b][k]else 0
   if run>=24:return False
 return True

def build(book,cell,tag):
 r=random.Random(seed(tag));W=9 if cell=='HDR_I'else 12;H=32 if cell=='HDR_I'else 24
 reject=collections.Counter()
 for attempt in range(1,10001):
  pt=framed(book,r);private=[x[:]for x in pt];masks=[[False]*n for n in L];appendix=[[False]*n for n in L];objects=[];failed=False
  for group in FRONTIERS:
   objs=[list(draw(book,r,5))for _ in range(2)];objects.append([''.join(v)for v in objs]);common=list(stream(book,r,max(L)))
   for b in group:
    order=r.sample(range(2),2);end=L[b]-r.randint(1,7)
    for oi in reversed(order):
     start=end-len(objs[oi])
     if start<=OPEN[b]:failed=True;break
     pt[b][start:end]=objs[oi];appendix[b][start:end]=[True]*len(objs[oi]);end=start-r.randint(0,3)
    if failed:break
   if failed:break
   decisions={}
   if cell=='DRF_I':
    for start in range(0,max(L),W):decisions[start]=r.random()<.85**max(0,(start-min(OPEN[b]for b in group)-1)//W)
   for b in group:
    for p in range(OPEN[b]+1,L[b]):
     if appendix[b][p]or p%W==W-1:continue
     use=decisions[p//W*W]if cell=='DRF_I'else p<=OPEN[b]+H
     if use:pt[b][p]=common[p];masks[b][p]=True
  if failed:reject['appendix_not_fit']+=1;continue
  if not valid(pt):reject['run24_or_fork']+=1;continue
  encode=lambda rows:[[ALPH[book['lang']].index(c)for c in row]for row in rows]
  p=encode(pt);priv=encode(private)
  return dict(pt=p,private=priv,common_masks=masks,appendix=appendix,objects=objects,attempts=attempt,rejections=dict(reject),book=book['label'],language=book['lang'],A=book['A'],cell=cell,tag=tag)
 raise RuntimeError(('source cap',cell,tag,dict(reject)))

def null(s,book,tag):
 r=random.Random(seed(tag));pt=s['pt'];wins=windows(pt);protected=[[p<=OPEN[b]or s['appendix'][b][p]for p in range(n)]for b,n in enumerate(L)]
 for a,b,i,j,n in wins:
  for bb,start in [(a,i),(b,j)]:
   for p in range(max(0,start-1),min(L[bb],start+n+1)):protected[bb][p]=True
 mutable=[(b,p)for b in range(9)for p in range(L[b])if s['common_masks'][b][p]and not protected[b][p]]
 if not mutable:raise RuntimeError('null no mutable common positions')
 alph=ALPH[book['lang']]
 for attempt in range(1,10001):
  fills=[[alph.index(c)for c in stream(book,r,n)]for n in L];out=[p[:]for p in pt]
  for b,p in mutable:out[b][p]=fills[b][p]
  changed=sum(out[b][p]!=pt[b][p]for b,p in mutable)
  if not changed or not valid(out)or windows(out)!=wins:continue
  assert source(pt)['MAPW']==source(out)['MAPW']
  return out,dict(attempts=attempt,mutable=len(mutable),changed=changed,geometry_preserved=True,private_markers_preserved=True,independent_per_body=True)
 raise RuntimeError(('null cap',tag))
