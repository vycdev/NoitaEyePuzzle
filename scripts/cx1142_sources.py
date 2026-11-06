"""Fresh natural-prose tails, exact menu openings, inherited strict null law."""
from cx1142_engine import *
import ctypes
import numpy as np
def fetch_sources(count):
 res=read(R/'RESERVATIONS1142.json');prior=read(G/'reservation_inventory.json');old=set(prior['hashes']);books=read(R/'SOURCES1142.json')['books'] if (R/'SOURCES1142.json').exists() else [];attempted={b['book'] for b in books};reject=[]
 for book in res['reserved_ids']:
  if len(books)>=count:break
  if book in attempted:continue
  url=f'https://www.gutenberg.org/cache/epub/{book}/pg{book}.txt';p=G/f'books/PG{book}.raw.txt'
  try:
   if not p.exists():p.write_bytes(urllib.request.urlopen(url,timeout=20).read())
   raw=p.read_text(encoding='utf-8-sig');lang=re.search(r'^Language:\s*(.+)$',raw,re.M);title=re.search(r'^Title:\s*(.+)$',raw,re.M)
   assert lang and lang[1].strip()=='English','NOT_ENGLISH'
   assert title and not re.search(r'poem|poetr|verse|songs|lyrics|ballads|sonnet|comedy|traged|shakespeare|milton|homer|dante|virgil|plays|drama|beowulf',title[1],re.I),'NONPROSE_TITLE'
   lo=re.search(r'\*\*\* START OF .*?\*\*\*',raw);hi=re.search(r'\*\*\* END OF .*?\*\*\*',raw);assert lo and hi
   text=''.join(c for c in unicodedata.normalize('NFKD',raw[lo.end():hi.start()].lower()) if not unicodedata.combining(c));text=' '.join(re.sub('[^a-z]+',' ',text).split());assert len(text)>20000
   npth=G/f'books/A27_{book}.txt';npth.write_text(text);hs=[sha(p),sha(npth),hashlib.sha256(text.replace(' ','').encode()).hexdigest()];assert not set(hs)&old,'HASH_REUSE'
   books.append(dict(book=book,title=title[1].strip(),url=url,normalized=pin(npth),raw=pin(p),source_hashes=hs));old.update(hs);print('FRESH_SOURCE',book,title[1].strip(),flush=True)
  except Exception as e:reject.append(dict(book=book,error=str(e)))
  res['used_ids']=sorted({*res['used_ids'],book});write(R/'RESERVATIONS1142.json',res);write(R/'SOURCES1142.json',dict(books=books,used_ids=res['used_ids'],rejected=reject,selection='First reserved English prose titles, >20000 normalized characters and no prior administrative hash; no puzzle-output selection.'))
 assert len(books)>=count,'FRESH_SOURCE_POOL_EXHAUSTED'
 return books

def make_plant(case,seed,book,ds,menu):
 rng=random.Random(seed);d=next(d for d in ds if d['model']=='STABLE_EXTRACT') if case%2==0 else next(d for d in ds if d['group']=='DECK1135');k=case%4 if d['group']=='M93' else 0;m=Machine(d,k)
 ei=rng.randrange(len(menu['real']));crib=menu['real'][ei]['crib'];corpus=(ROOT/book['normalized']['path']).read_text();pt=[];windows=[]
 for b,ln in enumerate(L):
  h=len(crib[b]);chosen=None
  for trial in range(10000):
   off=rng.randrange(len(corpus)-(ln-h));row=crib[b]+[ABC.index(c) for c in corpus[off:off+ln-h]]
   if any(lcp(pt[j],row)!=fork(j,b) for j in range(b)):continue
   raw=m.origins(pt+[row])[-1]
   if any(x==y for x,y in zip(raw,raw[1:])):continue
   chosen=row;windows.append(dict(body=b,offset=off,length=ln-h,header_length=h,rejected=trial));break
  assert chosen is not None,'FROZEN_SOURCE_JOIN_DOMAIN_EXHAUSTED';pt.append(chosen)
 N=list(range(83));rng.shuffle(N);ct=m.encode(pt,N);assert all(lcp(ct[i],ct[j])==f for i,j,f in TREE);assert not any(a==b for r in ct for a,b in zip(r,r[1:]));literal_verify(m,pt,N,ct)
 return dict(seed=seed,case=case,design=d,mechanical=k,book=book['book'],entry_index=ei,crib=crib,plaintext=pt,naming=N,ciphertext=ct,windows=windows,qualification='Synthetic joined prose: exact frozen menu headers plus verbatim fresh normalized prose tails, one tail/body. Source-fork and switch no-double rejection only, max10000/body. No historical mask49 conditioning; the strict null preserves this parent actual mask. Uniform83!naming after source construction.')

def prepare_nulls():subprocess.run(['clang++','-O2','-std=c++17','-dynamiclib',str(ROOT/'scripts/rt1065_native.cpp'),'-o',str(G/'independent.dylib')],check=True)
def pattern(x):
 seen={};return [seen.setdefault(a,len(seen)) for a in x]
def strict_null(ct,seed):
 ns=dict(globals(),MASK=[a==b for a,b in zip(ct[0][:49],ct[1][:49])]);defs(ROOT/'scripts/rt1065_screen.py',{'independent_detect'},ns);defs(ROOT/'scripts/m86_1084_nulls.py',{'make_null'},ns)
 child,cert=ns['make_null'](None,ct,seed,truth=None);cert['mask_qualification']='Frozen1084law with actual parent mask, as1129/1132 source adapter; historical mask is not imposed on synthetic prose plants.'
 return child,cert
