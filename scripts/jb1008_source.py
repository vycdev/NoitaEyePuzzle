"""Fresh public books and menu-conditioned puzzle plants; no language scoring."""
import sys;sys.dont_write_bytecode=True
from jb1008_common import *
from jb1008_models import catalog,encode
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

def inventory():
 subprocess.run(['git','fetch','origin','main'],check=True,capture_output=True)
 paths=subprocess.check_output(['git','ls-tree','-r','--name-only','origin/main','results'],text=True).splitlines()
 reg=read(ROOT/'results/fn_beam_977_20261103/SOURCE_FREEZE.json');selected={r['path']for r in reg['registries']if r['path'].startswith('results/')and'/generated/'not in r['path']}
 for p in paths:
  if '/generated/'in p or 'jl964'in p or 'joint_long_964'in p or p.startswith(str(R.relative_to(ROOT))+'/'):continue
  if re.search(r'/[^/]*(?:SOURCE|BOOK|FRESHNESS|FREEZE|RESERV)[^/]*\.json$',p):selected.add(p)
 ids=set();hashes=set();rows=[]
 selected=sorted(p for p in selected if p in paths and 'jl964'not in p and 'joint_long_964'not in p)
 batch=subprocess.check_output(['git','cat-file','--batch'],input=''.join('origin/main:'+p+'\n'for p in selected).encode());offset=0
 for p in selected:
  end=batch.index(b'\n',offset);n=int(batch[offset:end].split()[-1]);raw=batch[end+1:end+1+n];offset=end+n+2
  try:a,b=metadata(json.loads(raw))
  except json.JSONDecodeError:continue
  ids|=a;hashes|=b;rows.append(dict(path=p,sha256=hashlib.sha256(raw).hexdigest()))
 return ids,hashes,rows

def sources(close=False):
 clock('freshness_close_before'if close else'freshness_before');ids,hashes,rows=inventory()
 write(G/('source_inventory_close.json'if close else'source_inventory.json'),rows)
 if close:
  bad=[b['book']for b in read(R/'SOURCES1008.json')['books']if b['book']in ids or b['normalized_sha256']in hashes or b['collapsed_sha256']in hashes]
  write(R/'FRESHNESS_CLOSE1008.json',dict(collisions=bad,source_manifests=len(rows)));clock('freshness_close_checkpoint',collisions=bad);return
 listing=urllib.request.urlopen('https://www.gutenberg.org/browse/languages/fi',timeout=30).read();(G/'books/fi_catalog.html').write_bytes(listing)
 candidates={27:list(range(49001,49200)),30:sorted(set(map(int,re.findall(rb'/ebooks/(\d+)',listing))),reverse=True)};books=[];rejected=[]
 for A in [27,30]:
  for bid in candidates[A]:
   if bid in ids:continue
   check(30)
   try:
    p=G/'books'/f'pg{bid}.txt';url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt'
    if not p.exists():p.write_bytes(urllib.request.urlopen(url,timeout=25).read())
    raw=p.read_text(encoding='utf-8-sig');start=re.search(r'\*\*\* START OF .*?\*\*\*',raw);end=re.search(r'\*\*\* END OF .*?\*\*\*',raw);lang=re.search(r'^Language:\s*(.*)',raw,re.M)
    assert start and end and lang and lang[1].strip()==('English'if A==27 else'Finnish'),'language/header'
    body=unicodedata.normalize('NFC',raw[start.end():end.start()].lower());text=''.join(c for c in body if c in ABC[A]);assert len(text)>30000
    norm=hashlib.sha256(text.encode()).hexdigest();collapsed=hashlib.sha256(' '.join(re.sub('[^'+ABC[A][:-1]+']+',' ',body).split()).encode()).hexdigest();assert norm not in hashes and collapsed not in hashes
    (G/'books'/f'A{A}_{bid}.txt').write_text(text);books.append(dict(A=A,book=bid,url=url,title=re.search(r'^Title:\s*(.*)',raw,re.M)[1].strip(),raw_sha256=sha(p),normalized_sha256=norm,collapsed_sha256=collapsed,characters=len(text)))
    ids.add(bid);hashes.update([norm,collapsed]);print('source',A,bid,len(text),flush=True)
   except Exception as ex:rejected.append(dict(A=A,book=bid,reason=str(ex)))
   if sum(x['A']==A for x in books)==8:break
  write(R/'SOURCE_PROGRESS1008.json',dict(books=books,rejected=rejected,manifests=len(rows),id_count=len(ids)))
  assert sum(x['A']==A for x in books)==8,('PUBLIC_SOURCE_SHORTAGE',A)
 write(R/'SOURCES1008.json',dict(books=books,role='first2 pilot; next2 ladder; final4 gate; books disjoint between stages; menu-conditioned copied seams disclosed',source_manifests=rows,rejected=rejected,all_ids_and_normalized_collapsed_hashes_fresh=True,identity_rule='All recorded source identity book/bid/book_id/gutenberg_id/pg_id/ebook_id fields, explicit used/reserved lists, source URLs/filenames, and all hash strings. Candidate-order/catalogue/excluded-number arrays are not consumption or reservation records. Initial broad integer collector incorrectly classified all3695Finnish catalog entries as used; corrected before any plant.'));clock('freshness_checkpoint',books=len(books),source_manifests=len(rows))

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
 from jb1008_search import cost,CLASSES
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
if __name__=='__main__':sources('--close'in sys.argv)
