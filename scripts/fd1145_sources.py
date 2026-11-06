"""Public prose and fully synthetic ciphertext existence witnesses."""
from fd1145_models import *
import ctypes,numpy as np

def fetch():
 clock('stage2_fresh_books_before');r=read(R/'RESERVATIONS1145.json');prior=set(read(G/'reservation_inventory.json')['hashes']);books=[];attempts=[]
 for bid in r['reserved_ids']:
  if len(books)==4:break
  url=f'https://www.gutenberg.org/ebooks/{bid}.txt.utf-8'
  try:
   raw=urllib.request.urlopen(url,timeout=20).read();txt=raw.decode('utf-8-sig');meta=txt.split('*** START')[0]
   title=next((s[6:].strip() for s in meta.splitlines() if s.startswith('Title:')),'')
   if not re.search(r'Language:\s*English',meta,re.I):attempts.append(dict(book=bid,status='NON_ENGLISH'));continue
   if re.search(r'poem|poetry|sonnet|verse|dictionary|catalogue|index|dramatic|comedy|tragedy|play in',title,re.I):attempts.append(dict(book=bid,status='NON_PROSE_TITLE'));continue
   body=re.split(r'\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG EBOOK.*?\*\*\*',txt,flags=re.S|re.I)[-1];body=re.split(r'\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG EBOOK',body,flags=re.I)[0]
   lines=[s for s in body.splitlines() if s.strip()];frac=sum(len(s)>55 for s in lines)/max(1,len(lines));normal=re.sub('[^a-z]+',' ',unicodedata.normalize('NFKD',body).encode('ascii','ignore').decode().lower()).strip()
   if len(normal)<30000 or frac<.45:attempts.append(dict(book=bid,status='SHORT_OR_NON_PROSE',characters=len(normal),longline_fraction=frac));continue
   rp=G/f'books/PG{bid}.txt';np_=G/f'books/A27_{bid}.txt';rp.write_bytes(raw);np_.write_text(normal);assert sha(rp) not in prior and sha(np_) not in prior
   books.append(dict(book=bid,title=title,url=url,characters=len(normal),longline_fraction=frac,raw=pin(rp),normalized=pin(np_)));print('BOOK',bid,title,flush=True)
  except Exception as e:attempts.append(dict(book=bid,status='FETCH_FAILED',error=str(e)))
 assert len(books)==4,attempts;r['used_ids']=[b['book'] for b in books];write(R/'RESERVATIONS1145.json',r)
 write(R/'SOURCES1145.json',dict(books=books,attempts=attempts,prior_metadata_hashes=len(prior),raw_normalized_disjoint=True,allocation='Four pilot books paired across the3classes. No gate book is used unless a separately frozen fresh owner gate becomes authorized.',qualification='Accessible committed used-ID/reservation/hash metadata only; protected/missing namespaces remain unassured.'))
 clock('stage2_fresh_books_complete',books=len(books))

def geometry():
 offsets=[sum(L[:b]) for b in range(9)];parent=list(range(sum(L)))
 def root(x):
  while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
  return x
 def join(x,y):parent[root(y)]=root(x)
 for i,j,f in TREE:
  for t in range(f):join(offsets[i]+t,offsets[j]+t)
 for i,s,j,t,n in COPIES:
  for k in range(n):join(offsets[i]+s+k,offsets[j]+t+k)
 for t,eq in enumerate(MASK):
  if eq:join(t,offsets[1]+t)
 groups=collections.defaultdict(list)
 for b,n in enumerate(L):
  for t in range(n):groups[root(offsets[b]+t)].append((b,t))
 roots=sorted(groups);idx={r:i for i,r in enumerate(roots)};loc=[groups[r] for r in roots];pos={(b,t):idx[root(offsets[b]+t)] for b,n in enumerate(L) for t in range(n)}
 return loc,pos

def prepare_metrics():
 global MET
 src=(ROOT/'scripts/m96_1141_metrics.cpp').read_text();(ROOT/'scripts/fd1145_metrics.cpp').write_text(src)
 subprocess.run(['clang++','-O2','-std=c++17','-dynamiclib',str(ROOT/'scripts/fd1145_metrics.cpp'),'-o',str(G/'metrics.dylib')],check=True)
 MET=ctypes.CDLL(str(G/'metrics.dylib'));MET.cy_metrics.argtypes=[ctypes.c_void_p]*3+[ctypes.c_int,ctypes.c_void_p]

def metrics(ct):
 def arr(x):return (ctypes.c_int*len(x))(*x)
 out=(ctypes.c_int*(8+len(COPIES)))();assert MET.cy_metrics(arr(flatten(ct)),arr(L),arr(sum(map(list,COPIES),[])),len(COPIES),out)==0
 C=collections.Counter(flatten(ct));N=sum(L)
 m=dict(zip(['detected','non_identity','merged','closures','raw_closures','noncommuting','defined_comparisons','copies_found'],map(int,out[:8])))
 m.update(labels=len(C),pearson=sum((C[g]-N/83)**2/(N/83) for g in range(83)),max_count=max(C.values()),zero_digits=sum(d==0 for g in flatten(ct) for d in digits(g)),doubles=sum(x==y for row in ct for x,y in zip(row,row[1:])),forks=sum(lcp(ct[i],ct[j])==f for i,j,f in TREE),mask49=[x==y for x,y in zip(ct[0][:49],ct[1][:49])]==MASK,F=any(ct[b][t]==ct[c][t+1] for b in range(9) for c in range(9) if b!=c for t in range(48)))
 return m

def checks(m):
 return dict(forks=m['forks']==36,mask=m['mask49'],copies=m['copies_found']>=12,non_identity=m['non_identity']>=18,detected=m['detected']>=18,merged=m['merged']>=12,closures=m['closures']>=7,noncommuting=m['noncommuting']>=119,all83=m['labels']==83,no_doubles=m['doubles']==0,flat=m['pearson']<=180 and m['max_count']<=35,F=m['F'])

def target(seed,require_transposition=False):
 """An existence search, not a source prior or a recovery plant.

 Nonlinear body maps preserve the number of zero digits. Independent roots
 give a common opening/copy geometry. Local annealing minimizes counts and
 the required zero count; no Eye glyphs, solver recovery or language scores.
 """
 rng=random.Random(seed);loc,pos=geometry();N=sum(L);zeros=[digits(g).count(0) for g in range(83)];classes=collections.defaultdict(list)
 for g,z in enumerate(zeros):classes[z].append(g)
 charts=[list(range(83))]
 for b in range(1,9):
  C=list(range(83))
  for vs in classes.values():
   ys=vs.copy();rng.shuffle(ys)
   for x,y in zip(vs,ys):C[x]=y
  charts.append(C)
 # Pre49 all bodies use the identity; post49 maps are purely witness tools,
 # never part of any of the3cipher models.
 images=[[[g if t<49 else charts[b][g] for b,t in places] for g in range(83)] for places in loc]
 edges=[set() for _ in loc]
 for b,n in enumerate(L):
  for t in range(n-1):
   i,j=pos[b,t],pos[b,t+1];assert i!=j
   edges[i].add((j,b,t,t+1));edges[j].add((i,b,t+1,t))
 for i,j,f in TREE:
  a,b=pos[i,f],pos[j,f];assert a!=b
  edges[a].add((b,-1,0,0));edges[b].add((a,-1,0,0))
 for t,e in enumerate(MASK):
  if not e:
   a,b=pos[0,t],pos[1,t];edges[a].add((b,-1,0,0));edges[b].add((a,-1,0,0))
 def color(root,g,b,t):return g if b<0 or t<49 else charts[b][g]
 V=[rng.randrange(83) for _ in loc]
 def conflicts(i,g):return sum(color(i,g,b,t)==color(j,V[j],b,u) for j,b,t,u in edges[i])
 # Repair inequality edges by exact finite legal-site choices.
 for rep in range(10):
  bad=0
  for i in range(len(V)):
   if conflicts(i,V[i]):
    valid=[g for g in range(83) if not conflicts(i,g)];assert valid;V[i]=rng.choice(valid);bad+=1
  if not bad:break
 counts=[0]*83
 for i,g in enumerate(V):
  for y in images[i][g]:counts[y]+=1
 Z=sum(counts[g]*zeros[g] for g in range(83));targetz=N+2 if require_transposition else 0
 def energy(C,z):return sum(c*c for c in C)/(N/83)-N+max(0,targetz-z)**2*.3+sum(max(0,c-35)**2*4 for c in C)
 E=energy(counts,Z);best=E;steps=0
 for steps in range(400000):
  if E<=176 and Z>=targetz and min(counts)>0 and max(counts)<=35:break
  i=rng.randrange(len(V));old=V[i];new=rng.randrange(83)
  if new==old or conflicts(i,new):continue
  delta=collections.Counter(images[i][new]);delta.subtract(images[i][old]);nz=Z+len(loc[i])*(zeros[new]-zeros[old]);C=counts.copy()
  for y,d in delta.items():C[y]+=d
  ne=energy(C,nz);temp=max(.02,2*(1-steps/400000))
  if ne<E or rng.random()<math.exp(min(0,(E-ne)/temp)):
   V[i]=new;counts=C;Z=nz;E=ne;best=min(best,E)
 ct=[[color(pos[b,t],V[pos[b,t]],b,t) for t in range(n)] for b,n in enumerate(L)]
 return ct,dict(seed=seed,require_transposition=require_transposition,steps=steps,energy=E,zero_digits=Z,geometry='36forks,49mask,18shared34celllatentwords; random noncommuting body maps preserve zero counts. Ciphertext existence witness only, not a cipher mechanism or prose prior.')

# Pinned existing verbatim-window constructor, adapted to identity character
# emissions. It constructs the declared source geometry and no-double text.
def prose(seed,book):
 ns=dict(globals(),bank=lambda _:tuple(range(27)),glyph=lambda d,key,b,t,a:a,encode=lambda d,key,pt:copy.deepcopy(pt))
 defs(ROOT/'scripts/m96_1141_source.py',{'source'},ns)
 corpus=(ROOT/book['normalized']['path']).read_text()[:50000]
 return ns['source']({'bank_recipe':0},[],corpus,seed)

def transposition_plant(pt,seed):
 """Uniform shuffle of unprotected digits, repair illegal trigrams exactly.

 All opening/fork cells and the first49E1/W1 stay fixed; this is a stated
 conditioning on layout, not a uniform draw over all digit permutations.
 """
 rng=random.Random(seed);flat=flatten(pt);N=len(flat);ds=sum(map(digits,flat),[]);fixed=set();offs=[sum(L[:b]) for b in range(9)]
 for b in range(9):
  h=49 if b<2 else max(f for i,j,f in TREE if i==b or j==b)+1
  fixed.update(range(offs[b],offs[b]+h))
 movable=[j for p in range(N) if p not in fixed for j in range(3*p,3*p+3)];vals=[ds[j] for j in movable];rng.shuffle(vals);out=ds.copy()
 for j,v in zip(movable,vals):out[j]=v
 # Give every movable trigram a zero leading digit. There are enough source
 # zeros in the movable area because every original source trigram has one.
 free=[p for p in range(N) if p not in fixed];zero=collections.deque(j for p in free for j in [3*p+1,3*p+2] if out[j]==0)
 for p in free:
  j=3*p
  if out[j]!=0:
   z=zero.popleft();out[j],out[z]=out[z],out[j]
 # Swap whole movable trigrams to remove doubles; fixed/fixed doubles are
 # impossible under the frozen prose constructor. All digits are preserved.
 for attempt in range(10000):
  ys=[value(out[3*p:3*p+3]) for p in range(N)];ct=reshape(ys,L);bad=[offs[b]+t for b,row in enumerate(ct) for t in range(1,len(row)) if row[t-1]==row[t]]
  if not bad:break
  p=next((x for x in bad if x not in fixed),None)
  if p is None:p=next(x-1 for x in bad if x-1 not in fixed)
  q=rng.choice(free);out[3*p:3*p+3],out[3*q:3*q+3]=out[3*q:3*q+3],out[3*p:3*p+3]
 else:raise RuntimeError('TRANSPOSE_PLANT_NO_DOUBLE_BUDGET')
 assert all(lcp(ct[i],ct[j])==f for i,j,f in TREE) and [a==b for a,b in zip(ct[0][:49],ct[1][:49])]==MASK
 return ct,key_for('DIGIT_TRANS',pt,ct),dict(seed=seed,protected_glyph_cells=len(fixed),repair_attempts=attempt,law='One digit shuffle, no key/source redraw; repair high digits and adjacent doubles by digit/trigram swaps, preserving the declared protected opening cells. All movable leading digits become0, so this is an explicit strong plant prior, not a uniform permutation or full-flatness source law.')
if __name__=='__main__':fetch()
