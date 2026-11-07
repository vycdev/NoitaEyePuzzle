"""Continuous prose windows and public-boundary opening-tree menus."""
from tf1172_common import *
import unicodedata

def norm(s):return re.sub('[^a-z]+',' ',unicodedata.normalize('NFKD',s.lower()).encode('ascii','ignore').decode()).strip()
def fork(i,j):return 24 if j<3 else 2 if i<3 else 20 if i>=6 else 9 if i in (4,6,7,8)and j in (4,6,7,8)else 5
TREE=[(i,j,fork(i,j))for i,j in itertools.combinations(range(9),2)]
def lcp(a,b):return next((i for i,(x,y)in enumerate(zip(a,b))if x!=y),min(len(a),len(b)))
def tree_check(rows,h=12):return all(lcp(rows[i][:h],rows[j][:h])==min(k,h)for i,j,k in TREE)

def continuous_candidates(books):
 """Word-boundary starts; each representative retains an unedited long window."""
 rows=[]
 for book in books:
  text=(ROOT/book['normalized']['path']).read_text()
  for m in re.finditer(r'(?<![a-z])[a-z]',text):
   p=m.start()
   if p+136>len(text):continue
   rows.append(dict(text=text[p:p+136],book=book['book'],offset=p))
 return rows

def natural_tree(rows,seed):
 """Find the ENTIRE public opening tree among continuous natural windows.
 Prefixes may be reused only when the tree calls for the same prefix.
 No characters are inserted, substituted, copied into, or joined within a body.
 """
 rng=random.Random(seed);groups={d:collections.defaultdict(dict)for d in (5,9,20,24)}
 for r in rows:
  for d,g in groups.items():g[r['text'][:d]].setdefault(r['text'][d],r)
 a24=[(p,c)for p,c in groups[24].items()if len(c)>=3];d20=[(p,c)for p,c in groups[20].items()if len(c)>=3];rng.shuffle(a24);rng.shuffle(d20)
 for p,ds in d20:
  cs=groups[9][p[:9]];otherc=[r for ch,r in cs.items()if ch!=p[9]]
  bs=groups[5][p[:5]];otherb=[r for ch,r in bs.items()if ch!=p[5]]
  if not otherc or len(otherb)<2:continue
  aa=[(q,ar)for q,ar in a24 if q[:2]==p[:2]and q[2]!=p[2]]
  if not aa:continue
  q,ar=rng.choice(aa);A=rng.sample(list(ar.values()),3);D=rng.sample(list(ds.values()),3);B=rng.sample(otherb,2);C=rng.choice(otherc)
  chosen=[*A,B[0],C,B[1],*D];bodies=[r['text'][:n]for r,n in zip(chosen,L)];assert tree_check(bodies,25)
  return bodies,[dict(body=i,book=r['book'],normalized_offset=r['offset'],length=L[i],prefix25=r['text'][:25],continuous=True)for i,r in enumerate(chosen)],dict(candidates=len(rows),triples24=len(a24),triples20=len(d20))
 raise RuntimeError('NO_CONTINUOUS_TREE_IN_RESERVED_PUBLIC_CORPUS')

FORMULAS=[
 ('invocation','thou art the light of the world'),('invocation','thou hast made heaven and earth'),('invocation','the spirit of truth be with us'),('invocation','the servant of the lord speaks'),('invocation','the sun rises upon the just'),('invocation','the same word was in the beginning'),('invocation','the same testimony is true'),
 ('address','this letter is addressed to you'),('address','the sender of this letter asks'),('address','the same writer sends greetings'),('address','the same token of respect'),('address','the successor to the office'),
 ('record header','this record is entered today'),('record header','the statement of the witness'),('record header','the signed declaration follows'),('record header','the same witness is recalled'),('record header','the same testimony is recorded'),
 ('verse opening','through the valley of the shadow'),('verse opening','the stars are bright above us'),('verse opening','the silver moon is rising'),('verse opening','the same wind blows across the sea'),('verse opening','the same tune is heard again')]

def boundary_candidates(books):
 out=[];counts=collections.Counter()
 for book in books:
  body=(ROOT/book['body']['path']).read_text();starts={}
  patterns=[('sentence',r'(?:^|[.!?][\s\"\u201d\u2019]+)([\"\u201c\u2018(]*[A-Za-z])'),('paragraph',r'(?:^|\n[ \t]*\n)[\s\"\u201c\u2018(]*([A-Za-z])'),('chapter',r'(?im)^\s*((?:chapter|book|part)\s+[a-z0-9ivxlc]+)'),('letter',r'(?im)^\s*((?:my dear|dear|sir|madam)\b)')]
  for kind,pat in patterns:
   for m in re.finditer(pat,body):starts.setdefault(m.start(1),set()).add(kind)
  for off,kinds in sorted(starts.items()):
   s=norm(body[off:off+400])
   if len(s)<12:continue
   out.append(dict(text=s[:12],provenance=dict(kind=sorted(kinds),book=book['book'],body_offset=off,source=book['raw']['sha256'])));counts.update(kinds)
 for i,(kind,s)in enumerate(FORMULAS):out.append(dict(text=norm(s)[:12],provenance=dict(kind=['formula'],formula_kind=kind,formula_id=i,literal=s)));counts['formula']+=1
 return out,dict(counts)

def menu_entries(rows,limit,seed):
 # Lists retain several authentic provenance alternatives but each literal
 # entry is deduplicated by its complete ordered nine-body crib.
 unique={}
 for r in rows:unique.setdefault(r['text'],r)
 pool=list(unique.values());groups={d:collections.defaultdict(dict)for d in (2,5,9)}
 for r in pool:
  for d,g in groups.items():g[r['text'][:d]].setdefault(r['text'][d],[]).append(r)
 templates=[]
 for D in pool:
  p=D['text'];cs=[r for ch,rs in groups[9][p[:9]].items()if ch!=p[9]for r in rs]
  bs=[rs for ch,rs in groups[5][p[:5]].items()if ch!=p[5]]
  aas=[r for ch,rs in groups[2][p[:2]].items()if ch!=p[2]for r in rs]
  if cs and len(bs)>=2 and aas:templates.append((D,cs,bs,aas))
 rng=random.Random(seed);rng.shuffle(templates);out=[];seen=set();tries=0
 while len(out)<limit and tries<max(10000,limit*100):
  tries+=1
  if not templates:break
  D,cs,bs,aas=templates[(tries-1)%len(templates)];C=rng.choice(cs);bi,bj=rng.sample(bs,2);B1=rng.choice(bi);B2=rng.choice(bj);A=rng.choice(aas)
  chosen=[A,A,A,B1,C,B2,D,D,D];prefixes=[r['text']for r in chosen]
  key=tuple(prefixes)
  if key in seen:continue
  seen.add(key);assert tree_check(prefixes)
  out.append(dict(prefixes=prefixes,provenance=[r['provenance']for r in chosen],natural_literal_boundaries=True))
 rng.shuffle(out)
 for i,r in enumerate(out):r['id']=f'M{i:04d}'
 return out,dict(unique_openings=len(pool),valid_D_templates=len(templates),attempts=tries)

UNIGRAM=[.065,.012,.022,.034,.102,.018,.016,.049,.056,.001,.006,.033,.020,.057,.061,.015,.001,.049,.053,.075,.023,.008,.017,.001,.014,.001,.181]
def decoy_entry(rng):
 parent=list(range(108))
 def root(x):
  while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
  return x
 def union(a,b):parent[root(b)]=root(a)
 for i,j,k in TREE:
  for t in range(min(k,12)):union(i*12+t,j*12+t)
 neq=[]
 for i,j,k in TREE:
  if k<12:neq.append((root(i*12+k),root(j*12+k)))
 neighbors=collections.defaultdict(set)
 for a,b in neq:neighbors[a].add(b);neighbors[b].add(a)
 values={}
 for b in range(9):
  for t in range(12):
   q=root(b*12+t)
   if q in values:continue
   forbidden={values[n]for n in neighbors[q]if n in values}
   while True:
    v=rng.choices(ABC,weights=UNIGRAM,k=1)[0]
    if v not in forbidden:break
   values[q]=v
 rows=[''.join(values[root(b*12+t)]for t in range(12))for b in range(9)];assert tree_check(rows)
 return rows
if __name__=='__main__':
 clock('source_tree_development_before')
 books=read(R/'SOURCES1172.json')['books'];rows=continuous_candidates(books)
 for i in range(2):
  bodies,provenance,stats=natural_tree(rows,1172100000+i);write(G/'answers'/f'natural_source{i}.json',dict(bodies=bodies,provenance=provenance,stats=stats))
 candidates,counts=boundary_candidates(books);menu,stats=menu_entries(candidates,4096,1172500001);write(G/'menu_development.json',dict(entries=menu,stats=stats,boundary_counts=counts));print('SOURCE_TREES_AND_MENU',len(menu),counts,flush=True)
