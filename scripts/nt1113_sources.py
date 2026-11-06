"""Fresh prose openings: continuous source windows, with construction audits."""
from nt1113_model import *
import numpy as np
PILOT_BOOKS=[157,172,351,367]
GATE_BOOKS=[432,468,926,1156]
def source_plan():
 plan=dict(pilot_books=PILOT_BOOKS,gate_books=GATE_BOOKS,books=[dict(book=b,role='pilot'if b in PILOT_BOOKS else'gate')for b in PILOT_BOOKS+GATE_BOOKS],used_ids=[],selection='Prospective prose title review: Daddy-Long-Legs, The Haunted Bookshop, Of Human Bondage, The Country of the Pointed Firs. Gate The Ambassadors, Manon Lescaut, Maria, Babbitt. No solver results used.',law='Each body starts with a continuous normalized prose window, and identical opening phrases are shared literally. No artificial joins in first49. Exact historical49mask compatibility is tested separately before drawing plants; if absent, preserve continuous natural windows and report the synthetic framing departure explicitly. No language-based source redraw.')
 assert set(PILOT_BOOKS+GATE_BOOKS)<=set(read(R/'RESERVATIONS1113.json')['reserved_ids']);write(R/'SOURCE_PLAN1113.json',plan)
def fetch(book):
 assert book in read(R/'RESERVATIONS1113.json')['reserved_ids'];rawp=G/f'books/PG{book}.raw.txt';url=f'https://www.gutenberg.org/cache/epub/{book}/pg{book}.txt'
 if not rawp.exists():rawp.write_bytes(urllib.request.urlopen(url,timeout=30).read())
 raw=rawp.read_text(encoding='utf-8-sig');language=re.search(r'^Language:\s*(.+)$',raw,re.M);title=re.search(r'^Title:\s*(.+)$',raw,re.M);assert language and language[1].strip()=='English'
 lo=re.search(r'\*\*\* START OF .*?\*\*\*',raw);hi=re.search(r'\*\*\* END OF .*?\*\*\*',raw);assert lo and hi
 text=''.join(c for c in unicodedata.normalize('NFKD',raw[lo.end():hi.start()].lower())if not unicodedata.combining(c));text=' '.join(re.sub('[^a-z]+',' ',text).split());assert len(text)>=20000
 p=G/f'books/A27_{book}.txt';p.write_text(text);prior=read(G/'freshness_inventory.json');hashes=[sha(rawp),sha(p),hashlib.sha256(text.replace(' ','').encode()).hexdigest()];assert not set(hashes)&set(prior['hashes'])
 return dict(book=book,title=title[1].strip(),url=url,characters=len(text),raw=pin(rawp),normalized=pin(p),source_hashes=hashes)
def repeated(text,k):
 d=collections.defaultdict(list)
 for pos in range(len(text)-max(L)):
  d[text[pos:pos+k]].append(pos)
 return {s:ps for s,ps in d.items()if len({text[p+k]for p in ps})>=2}
def inspect():
 source_plan();books=[];rows=[]
 for b in PILOT_BOOKS:
  books.append(fetch(b));s=(G/f'books/A27_{b}.txt').read_text();groups=repeated(s,24);triples=[(p,ps)for p,ps in groups.items()if len({s[q+24]for q in ps})>=3]
  direct=0;sample=[]
  for prefix,ps in groups.items():
   for i,j in itertools.combinations(ps,2):
    if [a==b for a,b in zip(s[i:i+49],s[j:j+49])]==MASK:
     direct+=1
     if len(sample)<5:sample.append([i,j])
  rows.append(dict(book=b,repeated24_groups=len(groups),three_way24=len(triples),literal_mask49_pairs=direct,sample_offsets=sample))
  print('NATURAL SOURCE',rows[-1],flush=True)
 write(R/'SOURCES1113.json',dict(books=books,used_ids=PILOT_BOOKS,gate_ids_reserved_unread=GATE_BOOKS))
 write(G/'natural_inspection.json',rows)
if __name__=='__main__':inspect()

def natural_windows(m,seed,book,exact_pairs=None):
 """All nine full bodies are continuous source windows, with the exact fork tree."""
 rng=random.Random(seed);naming=list(range(83));rng.shuffle(naming);s=(G/f'books/A27_{book}.txt').read_text();positions=[p for p in range(len(s)-max(L))if p==0 or s[p-1]==' ']
 by={k:collections.defaultdict(list)for k in [2,5,9,20,24]}
 for p in positions:
  for k in by:by[k][s[p:p+k]].append(p)
 def choices(ps,k):
  d=collections.defaultdict(list)
  for p in ps:d[s[p+k]].append(p)
  return d
 roots24={v:ps for v,ps in by[24].items()if len(choices(ps,24))>=3}
 if exact_pairs is not None:
  pairmap=collections.defaultdict(list)
  for a,b in exact_pairs:pairmap[s[a:a+24]].append((a,b))
  roots24={v:ps for v,ps in roots24.items()if v in pairmap}
 roots20=[(v,ps)for v,ps in by[20].items()if len(choices(ps,20))>=3];rng.shuffle(roots20)
 for v,ps in roots20:
  c5=choices(by[5][v[:5]],5)
  if len(c5)<3:continue
  others5=[a for a in c5 if a!=v[5]]
  c9=[p for p in by[9][v[:9]]if s[p+9]!=v[9]]
  if not c9:continue
  c24=[(u,qs)for u,qs in roots24.items()if u[:2]==v[:2]and u[2]!=v[2]]
  if not c24:continue
  u,qs=rng.choice(c24);ch24=choices(qs,24)
  if exact_pairs is None:
   keys=rng.sample(list(ch24),3);p0,p1,p2=[rng.choice(ch24[k])for k in keys]
  else:
   p0,p1=rng.choice(pairmap[u]);p2=rng.choice([p for p in qs if s[p+24]not in[s[p0+24],s[p1+24]]])
  ch20=choices(ps,20);keys=rng.sample(list(ch20),3);p6,p7,p8=[rng.choice(ch20[k])for k in keys];k3,k5=rng.sample(others5,2)
  offsets=[p0,p1,p2,rng.choice(c5[k3]),rng.choice(c9),rng.choice(c5[k5]),p6,p7,p8]
  pt=[[ABC.index(c)for c in s[p:p+ln]]for p,ln in zip(offsets,L)];ct=encrypt(m,pt,naming)
  assert all(lcp(ct[i],ct[j])==f for i,j,f in TREE)
  mask=[a==b for a,b in zip(ct[0][:49],ct[1][:49])]
  if exact_pairs is not None:assert mask==MASK
  assert literal_decrypt(m,ct,inverse(naming))==pt
  return dict(model=m,seed=seed,book=book,naming=naming,plaintext=pt,ciphertext=ct,source=dict(law='Nine continuous normalized prose windows; identical natural opening phrases shared by exact prefix lookup. Zero joins or copy overlays in any body.',offsets=offsets,windows=[dict(body=b,offset=p,length=ln,book=book)for b,(p,ln)in enumerate(zip(offsets,L))],forks=36,mask49=mask,mask49_matches_frozen=mask==MASK,conditioning='Natural repeat-prefix trie chosen only for the declared forks; exact49mask if compatible source pairs exist. Arbitrary source-window start is restricted to a word boundary. Final body may end mid-word; normalization removes punctuation/case.'))
 raise RuntimeError(('NO_NATURAL_FULL_FORK_TREE',book,m['name']))

def prepare_nulls():
 subprocess.run(['clang++','-O2','-std=c++17',str(ROOT/'scripts/rt1065_native.cpp'),'-dynamiclib','-o',str(G/'independent.dylib')],check=True)
def strict_null(parent,seed):
 ns=dict(globals(),MASK=[a==b for a,b in zip(parent[0][:49],parent[1][:49])])
 defs(ROOT/'scripts/rt1065_screen.py',{'independent_detect'},ns);defs(ROOT/'scripts/m86_1084_nulls.py',{'make_null'},ns)
 child,cert=ns['make_null'](None,parent,seed,truth=None)
 cert['parent_mask49']=ns['MASK'];cert['historical_mask49']=MASK;cert['matches_historical_mask49']=ns['MASK']==MASK
 return child,cert
