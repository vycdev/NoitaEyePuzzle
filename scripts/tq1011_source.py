"""Fresh public books and menu-conditioned puzzle plants; no language scoring."""
import sys;sys.dont_write_bytecode=True
from tq1011_common import *
from tq1011_models import catalog,encode
from tol1001_physical import replay
import urllib.request,unicodedata
TREE=[(i,j,24 if i<3 and j<3 else 2 if i<3 else 20 if i>=6 else 9 if i in(4,6,7,8)and j in(4,6,7,8)else 5)for i in range(9)for j in range(i+1,9)]
GROUPS=[([0,1,2],[28,31,34]),([0,1,2],[64,67,70]),([3,4,5,6,7],[28,31,34,37,40]),([3,8],[65,73]),([5,8],[78,39])]
PAIRS=[(b,s,bs[j],ss[j],34)for bs,ss in GROUPS for i,(b,s)in enumerate(zip(bs,ss))for j in range(i+1,len(bs))]
def flatten(x):return sum(x,[])
def split(x):return[list(x[o:o+n])for o,n in zip(OFF,L)]
def validate_framing(x):
 assert list(map(len,x))==L
 for i,j,n in TREE:assert x[i][:n]==x[j][:n]and x[i][n]!=x[j][n],(i,j,n)
def metadata(x):
 # Candidate catalogues and counts are not records of a consumed book. Keep
 # every hash, but collect IDs only from source identities and explicit use or
 # reservation fields; otherwise prior full-catalogue plans mark all FI books used.
 ids=set();hashes=set()
 identity={'book','bid','book_id','gutenberg_id','pg_id','ebook_id'}
 def walk(z,key='',trail=()):
  if isinstance(z,dict):
   for k,v in z.items():walk(v,str(k).lower(),trail+(key,))
  elif isinstance(z,list):
   if all(type(v)is int for v in z)and not any(any(t in k for t in ['candidate','excluded','rejected','catalog'])for k in trail+(key,))and(any('reserv'in k for k in trail+(key,))or any(k in {'books','book_ids','source_books','used_books','used_ids'}for k in trail+(key,))):ids.update(v for v in z if 10<v<100000)
   for v in z:walk(v,key,trail)
  elif type(z)is int and 10<z<100000 and(key in identity or key in {'used_books','reserved_books','used_ids','reserved_ids'}or'reserv'in key):ids.add(z)
  elif isinstance(z,str):
   hashes.update(re.findall(r'(?<![0-9a-f])[0-9a-f]{64}(?![0-9a-f])',z));ids.update(map(int,re.findall(r'(?:/ebooks/|/epub/|(?:text|pg|A27_|A30_))(\d{3,6})',z)))
 walk(x);return ids,hashes

def menus(A):
 idx=read(ROOT/'results/marathon68_980_20261103/MENU_INDEX980.json');out=[]
 for kind in ['real','decoy']:
  spec=idx[f'A{A}_{kind}'];p=ROOT/spec['path'];assert sha(p)==spec['sha256'];out.append([json.loads(s)for s in p.read_text().splitlines()])
 return out

def crib(entry,A,shape):return [[ABC[A].index(c)for c in(s or '')[:n]]for s,n in zip(entry['prefixes'],SHAPES[shape])]
def variants(entry,A,shape):
 alphabet=ABC[A];base=crib(entry,A,shape);out=[];seen=set()
 transformations=[('identity',{}),('swap_vw',dict(v='w',w='v')),('swap_ck',dict(c='k',k='c'))]
 if A==30:transformations.append(('plain_diacritics',{'ä':'a','å':'a','ö':'o'}))
 for tag,mapping in transformations:
  c=[[alphabet.index(mapping.get(alphabet[a],alphabet[a]))for a in b]for b in base];sig=tuple(map(tuple,c))
  if sig not in seen:seen.add(sig);out.append((tag,c))
 return out

def make(model,A,book,known,seed):
 parent=list(range(1027))
 def root(x):
  while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
  return x
 def join(x,y):parent[root(y)]=root(x)
 for b,c,n in TREE:
  for j in range(n):join(OFF[b]+j,OFF[c]+j)
 for b,s,c,t,n in PAIRS:
  for j in range(n):join(OFF[b]+s+j,OFF[c]+t+j)
 ids=[root(x)for x in range(1027)];values={};edges=set();origins={}
 for b,c,n in TREE:edges.add(tuple(sorted((ids[OFF[b]+n],ids[OFF[c]+n]))))
 for b,row in enumerate(known):
  for j,a in enumerate(row):
   x=ids[OFF[b]+j];assert x not in values or values[x]==a,('COPY_CONFLICT',b,j);values[x]=a;origins[x]=['menu',b,j]
 for x,y in edges:
  if x in values and y in values:assert values[x]!=values[y]
 text=(G/'books'/f'A{A}_{book}.txt').read_text();rng=random.Random(seed);windows=[]
 for b in range(9):
  off=rng.randrange(len(text)-L[b]);windows.append(off)
  for j in range(L[b]):
   x=ids[OFF[b]+j]
   if x in values:continue
   forbidden={values[y if x==z else z]for z,y in edges if x in(z,y)and(y if x==z else z)in values};pos=off+j
   while ABC[A].index(text[pos%len(text)])in forbidden:pos+=1
   values[x]=ABC[A].index(text[pos%len(text)]);origins[x]=['book',pos%len(text)]
 pt=[[values[ids[OFF[b]+j]]for j in range(L[b])]for b in range(9)];validate_framing(pt)
 keyrng=random.Random(seed+1000);spec=next(x for x in catalog(A)if x['id']==model);w=[keyrng.choice(d)for d in spec['domains']];q=list(range(83));keyrng.shuffle(q)
 ct=encode(model,w,q,pt,A);validate_framing(ct);assert all(x!=y for row in ct for x,y in zip(row,row[1:]));replay(model,w,q,pt,ct,A)
 return dict(model=model,A=A,book=book,seed=seed,text=pt,w=w,q=q,ids=ids,origins=origins,windows=windows,pairs=PAIRS),ct

def corrupt(known,A,e,seed,edition=False):
 from tq1011_search import cost,CLASSES
 out=[b[:]for b in known];rng=random.Random(seed);groups={}
 for b,row in enumerate(known):
  for t,a in enumerate(row):
   share=tuple(c for c in range(9)if t<len(known[c])and all(t<n for i,j,n in TREE if(i==b and j==c)or(i==c and j==b)))
   # Use exactly the reset-prefix equivalence, rather than arbitrary equal letters.
   key=(t,tuple(c for c in range(9)if c==b or any({i,j}=={b,c}and t<n for i,j,n in TREE)))
   groups.setdefault(key,[]).append((b,t))
 eligible=[coords for coords in groups.values()if not edition or any(ABC[A][known[coords[0][0]][coords[0][1]]]in g and len(g)>1 for g in CLASSES[A])]
 chosen=rng.sample(eligible,e);edits=[]
 for coords in chosen:
  b,t=coords[0];old=known[b][t];alts=[a for a in range(A)if a!=old and cost(old,a,A,True)==(0 if edition else 1)];new=rng.choice(alts)
  for c,u in coords:out[c][u]=new
  edits.append(dict(coordinates=coords,old=old,new=new,paid=not edition))
 return out,edits

