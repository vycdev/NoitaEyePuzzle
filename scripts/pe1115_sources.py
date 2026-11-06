from pe1115_model import *
import numpy as np

def prepare_detectors():
 for src,out in [('rt1065_native.cpp','independent.dylib'),('m61_core751.cpp','frozen751.dylib')]:subprocess.run(['clang++','-O2','-std=c++17','-dynamiclib',str(ROOT/'scripts'/src),'-o',str(G/out)],check=True)
defs(ROOT/'scripts/rt1065_screen.py',{'independent_detect','frozen_detect','merged','closure'},globals())

def fetch(book):
 assert book in read(R/'RESERVATIONS1115.json')['reserved_ids'],'UNRESERVED_SOURCE'
 p=G/f'books/PG{book}.raw.txt';url=f'https://www.gutenberg.org/cache/epub/{book}/pg{book}.txt'
 if not p.exists():p.write_bytes(urllib.request.urlopen(url,timeout=30).read())
 raw=p.read_text(encoding='utf-8-sig');language=re.search(r'^Language:\s*(.+)$',raw,re.M);title=re.search(r'^Title:\s*(.+)$',raw,re.M);assert language and language[1].strip()=='English'
 lo=re.search(r'\*\*\* START OF .*?\*\*\*',raw);hi=re.search(r'\*\*\* END OF .*?\*\*\*',raw);assert lo and hi
 text=''.join(c for c in unicodedata.normalize('NFKD',raw[lo.end():hi.start()].lower())if not unicodedata.combining(c));text=' '.join(re.sub('[^a-z]+',' ',text).split());assert len(text)>20000
 norm=G/f'books/A27_{book}.txt';norm.write_text(text);old=read(G/'freshness_inventory.json');hashes=[sha(p),sha(norm),hashlib.sha256(text.replace(' ','').encode()).hexdigest()];assert not set(hashes)&set(old['hashes'])
 return dict(book=book,title=title[1].strip(),url=url,raw=pin(p),normalized=pin(norm),hashes=hashes)

def plant(m,seed,book):
 # Every full body is a continuous prose window. Nearby source offsets create
 # authentic repeated source passages, without overlays or random-letter joins.
 rng=random.Random(seed);text=(G/f'books/A27_{book}.txt').read_text();sig=list(range(83));rng.shuffle(sig);rejections=[]
 for attempt in range(200):
  anchor=rng.randrange(500,len(text)-1000);offsets=[anchor+11*b for b in range(9)];pt=[[ABC.index(c)for c in text[p:p+n]]for p,n in zip(offsets,L)];ct=encode(m,pt,sig)
  if any(a==b for row in ct for a,b in zip(row,row[1:])):rejections.append(dict(attempt=attempt,reason='switch_boundary_double'));continue
  hits=independent_detect(ct);assert hits==frozen_detect(ct);good=[h for h in hits if copies_hold(pt,[h])]
  if len(good)<12:rejections.append(dict(attempt=attempt,reason='fewer_than12genuine_detected_sourcecopies',genuine=len(good),detected=len(hits)));continue
  return dict(member=m,seed=seed,book=book,plaintext=pt,naming=sig,ciphertext=ct,source=dict(law='Nine continuous normalized natural-prose windows at11character-separated offsets. No overlays/joins. This favorable repeated-source geometry departs from the Eye opening tree and49mask; diagnostic power only, no gate credit.',offsets=offsets,anchor=anchor,attempt=attempt,rejections=rejections,mask49=[a==b for a,b in zip(ct[0][:49],ct[1][:49])],historical_mask49_matches=[a==b for a,b in zip(ct[0][:49],ct[1][:49])]==MASK,exact_opening_forks=sum(lcp(ct[i],ct[j])==k for i,j,k in TREE)),detector_audit=dict(total=len(hits),genuine_equal_source=len(good),false_equal_source_indices=[i for i,h in enumerate(hits)if not copies_hold(pt,[h])],hits=hits))
 raise RuntimeError('Prospective200constructionattempts exhausted')

def strict_null(parent,seed):
 # Unchanged1084 kernel, instantiated with the parent's actual opening facts.
 # This parent-specific framing departure is reported, never gate-qualified.
 tree=[(i,j,lcp(parent[i],parent[j]))for i in range(9)for j in range(i+1,9)]
 def parent_fork(i,j):return lcp(parent[i],parent[j])
 ns=dict(globals(),TREE=tree,MASK=[a==b for a,b in zip(parent[0][:49],parent[1][:49])],fork=parent_fork)
 defs(ROOT/'scripts/m86_1084_nulls.py',{'make_null'},ns);child,cert=ns['make_null'](None,parent,seed,truth=None)
 cert.update(framing='1084 kernel preserving actual parent forks/mask; parent is diagnostic and differs from historical Eye framing',parent_forks=tree,parent_mask49=ns['MASK'],historical_framing=False)
 return child,cert

def prepare_sources():
 # Title choices made before reading prose or generating any planted packet.
 plan=dict(pilot_books=[154,169,447,574],gate_books='remaining reserved IDs unread; gate needs a new qualifying exact-framing source law',selection='Four fresh reserved English prose titles, ascending declared order; no search outcomes used',plant_law='Continuous nearby windows, fixed11source offset step;200attempt cap for no doubles and>=12genuine detected copies. No rejection on accidental detector hits or solver/language outcomes.',qualifying_framing=False)
 write(R/'SOURCE_PLAN1115.json',plan);books=[]
 for b in plan['pilot_books']:books.append(fetch(b))
 write(R/'SOURCES1115.json',dict(books=books,used_ids=plan['pilot_books'],source_plan=pin(R/'SOURCE_PLAN1115.json')))
 res=read(R/'RESERVATIONS1115.json');res['used_ids']=plan['pilot_books'];write(R/'RESERVATIONS1115.json',res)
 return books
if __name__=='__main__':
 clock('stage2_source_before');prepare_detectors();prepare_sources();clock('stage2_sources_complete');checkpoint('reserve source law and four fresh natural prose books')
