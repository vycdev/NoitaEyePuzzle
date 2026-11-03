"""Fresh public-domain books, exact source receipt allowlist, no Eye data."""
from dnam961_common import *
import re,random,urllib.request
BOOKS={30:[55030,71606,48713,58637],27:[1510,1520,1530,1550]}
ABC={30:'abcdefghijklmnopqrstuvwxyzåäö ',27:'abcdefghijklmnopqrstuvwxyz '}
CACHE={}
def sources():
 clock('stage2_sources_before');start=time.monotonic();prior=read(ROOT/'results/naming_nonaffine_20261103/SOURCES.json');paths=[a['path']for a in prior['audit']]+['results/naming_nonaffine_20261103/SOURCES.json','results/initial_deck_960_20261103/PINS.json','results/a30_speed_20261102/GATE_BOOKS.json','results/a27_speed_20261102/SOURCE_FREEZE.json']
 audit=[];usedb={10927,13850,13919,11296}
 def visit(x,context=''):
  if isinstance(x,dict):
   for k,v in x.items():
    if k.isdigit()and context in ('books','book_hashes','gate_books'):usedb.add(int(k))
    visit(v,k)
  elif isinstance(x,list):
   for v in x:visit(v,context)
  elif isinstance(x,int)and context.lower()in ('book','books','book_id','bids','pilot','gate','gate_books','excluded','frozen_gate_books','pilot_books'):usedb.add(x)
  elif isinstance(x,str):
   for n in re.findall(r'(?:pg|epub/|text)(\d+)',x):usedb.add(int(n))
 for rel in dict.fromkeys(paths):
  p=ROOT/rel
  if p.exists():visit(read(p));audit.append(dict(path=rel,sha256=sha(p)))
 usedb.update(read(R/'SOURCE_FRESHNESS_ADDITIONAL_AUDIT.json')['additional_earlier_book_ids'])
 assert not set(sum(BOOKS.values(),[]))&usedb,('BOOK_USED',set(sum(BOOKS.values(),[]))&usedb)
 rec=[]
 for A,bids in BOOKS.items():
  for bid in bids:
   rawp=G/f'books/pg{bid}.txt';rawp.parent.mkdir(parents=True,exist_ok=True);url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt'
   if not rawp.exists():rawp.write_bytes(urllib.request.urlopen(url,timeout=45).read())
   raw=rawp.read_text(encoding='utf-8-sig');lang=re.search(r'^Language:\s*(.*)',raw,re.M)[1];assert('Finnish'if A==30 else'English')in lang,(bid,lang)
   a=re.search(r'\*\*\* START OF .*?\*\*\*',raw);z=re.search(r'\*\*\* END OF .*?\*\*\*',raw);assert a and z
   text=' '.join(re.sub('[^'+ABC[A]+']',' ',raw[a.end():z.start()].lower()).split());p=G/f'books/text{bid}.txt';p.write_text(text)
   rec.append(dict(A=A,book=bid,title=re.search(r'^Title:\s*(.*)',raw,re.M)[1],language=lang,url=url,raw_sha256=sha(rawp),text_sha256=sha(p),characters=len(text)))
 write(R/'SOURCES_R2.json',dict(books=rec,excluded_gate_book_ids=sorted(usedb),audit=audit,scope='R2replacement for reused1540:1550verified against original precheck plus23additional finished source receipts and public957/959source disclosures,121additional earlier IDs. All8books disjoint. Original SOURCES.json remains unchanged. Fresh R2case seeds; no affected Eye rerun is permitted.',normalization='lowercase; every nonalphabet character replaced with SPACE; collapse whitespace; each body a verbatim normalized word-aligned window, no score filtering'))
 charge('stage2_sources',time.monotonic()-start);clock('stage2_sources_checkpoint')
def natural(A,bid,seed):
 rng=random.Random(seed);out=[];prov=[]
 if bid not in CACHE:CACHE[bid]=(G/f'books/text{bid}.txt').read_text()
 text=CACHE[bid]
 for b,n in enumerate(L):
  if(bid,n)not in CACHE:CACHE[bid,n]=[m.start()for m in re.finditer(r'(?<!\S)\S',text)if m.start()+n<len(text)and text[m.start()+n-1]!=' 'and text[m.start()+n]==' ']
  choices=CACHE[bid,n];assert choices,(bid,n);s=rng.choice(choices);out.append([ABC[A].index(x)for x in text[s:s+n]]);prov.append(dict(book=bid,body=b,start=s,length=n))
 return out,prov
if __name__=='__main__':sources()
