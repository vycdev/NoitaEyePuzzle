"""Fresh book fixture; public URLs only, exact prior source receipt audit."""
from naming951_common import *
import urllib.request,shutil
BIDS=[1410,1420,1430,1440]
def sources():
 prior=read(ROOT/'results/framing_variants_20261103/SOURCES.json');paths=[x['path']for x in prior['audit']]+['results/framing_variants_20261103/SOURCES.json','results/engine_redteam_20261102/SOURCES.json','results/form_templates_20261102/SOURCES.json']
 pins=[];matches=[]
 for rel in dict.fromkeys(paths):
  p=ROOT/rel
  if not p.exists():continue
  text=p.read_text();pins.append(dict(path=rel,sha256=sha(p)))
  # Book identifiers are checked only in identifier-bearing JSON values, not arbitrary checksum digits.
  obj=json.loads(text)
  def check(x,context=''):
   if isinstance(x,dict):
    for k,v in x.items():check(v,k)
   elif isinstance(x,list):
    for v in x:check(v,context)
   elif context in ['book','books','book_id','bids','BIDS','sources','gate_books']and x in BIDS:matches.append(dict(path=rel,book=x))
   elif isinstance(x,str)and any(re.search(r'(?:pg|epub/|text)'+str(b)+r'(?:\D|$)',x)for b in BIDS):matches.append(dict(path=rel,value=x))
  check(obj)
 assert not matches,matches
 books=[]
 for bid in BIDS:
  p=G/f'books/pg{bid}.txt';url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt'
  if not p.exists():p.write_bytes(urllib.request.urlopen(url,timeout=45).read())
  raw=p.read_text(encoding='utf-8-sig');language=re.search(r'^Language:\s*(.*)',raw,re.M)[1];assert'English'in language,(bid,language)
  a=re.search(r'\*\*\* START OF .*?\*\*\*',raw);z=re.search(r'\*\*\* END OF .*?\*\*\*',raw);assert a and z
  text=' '.join(re.sub('[^a-z ]',' ',raw[a.end():z.start()].lower()).split());tp=G/f'books/text{bid}.txt';tp.write_text(text)
  books.append(dict(book=bid,url=url,title=re.search(r'^Title:\s*(.*)',raw,re.M)[1],language=language,raw_sha256=sha(p),normalized_sha256=sha(tp),characters=len(text)))
 (G/'v3').mkdir(exist_ok=True)
 copied=[]
 for name in ['text11.txt','text84.txt','lm27.npy']:
  src=ROOT/'results/framing_variants_20261103/generated/v3'/name;dst=G/'v3'/name;shutil.copyfile(src,dst);copied.append(dict(path=str(src.relative_to(ROOT)),sha256=sha(src),owned_sha256=sha(dst)))
 write(R/'SOURCES.json',dict(books=books,audit=pins,matches=matches,v3_assets=copied,scope='Permitted frozen book receipts through950, includes944/form_templates,949 and950; no947/948 paths or live work accessed. Direct948 book audit is forbidden, not claimed.'))
CACHE={}
def natural(bid,seed):
 text=(G/f'books/text{bid}.txt').read_text();rng=random.Random(seed);out=[];prov=[]
 for b,n in enumerate(L):
  if(bid,n)not in CACHE:CACHE[bid,n]=[m.start()for m in re.finditer(r'(?<!\S)\S',text)if m.start()+n<len(text)and text[m.start()+n-1]!=' 'and text[m.start()+n]==' ']
  s=rng.choice(CACHE[bid,n]);out.append([ABC.index(c)for c in text[s:s+n]]);prov.append(dict(book=bid,body=b,start=s,length=n))
 return out,prov
if __name__=='__main__':stage('stage2_public_sources',sources)
