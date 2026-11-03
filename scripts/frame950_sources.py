"""Fresh public books and exact permitted-source audit; never visits forbidden paths."""
from frame950_common import *
import urllib.request
BIDS=[1270,1280,1290,1300]
def sources():
 audit=read(ROOT/'results/engine_redteam_20261102/SOURCES.json')['audit'];paths=[a['path']for a in audit]+['results/engine_redteam_20261102/SOURCES.json','results/m61_gate_eye_20261102/SOURCES.json','results/form_templates_20261102/SOURCES.json']
 pins=[];matches=[]
 for rel in paths:
  p=ROOT/rel
  if not p.exists():continue
  content=p.read_text();pins.append(dict(path=rel,sha256=sha(p)))
  for bid in BIDS:
   if re.search(r'(?<![A-Za-z0-9.])'+str(bid)+r'(?![A-Za-z0-9.])',content):matches.append(dict(path=rel,book=bid))
 assert not matches,matches
 books=[]
 for bid in BIDS:
  p=G/f'books/pg{bid}.txt';url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt'
  if not p.exists():p.write_bytes(urllib.request.urlopen(url,timeout=45).read())
  raw=p.read_text(encoding='utf-8-sig');language=re.search(r'^Language:\s*(.*)',raw,re.M)[1];assert'English'in language,(bid,language)
  a=re.search(r'\*\*\* START OF .*?\*\*\*',raw);z=re.search(r'\*\*\* END OF .*?\*\*\*',raw);assert a and z
  text=' '.join(re.sub('[^a-z ]',' ',raw[a.end():z.start()].lower()).split());tp=G/f'books/text{bid}.txt';tp.write_text(text)
  books.append(dict(book=bid,url=url,title=re.search(r'^Title:\s*(.*)',raw,re.M)[1],language=language,raw_sha256=sha(p),normalized_sha256=sha(tp),characters=len(text)))
 write(R/'SOURCES.json',dict(books=books,audit=pins,matches=matches,scope='Permitted918-946 source receipts and their transitive audits,943/944 if present,949;947 inherits946.948 direct audit forbidden, not claimed. Books fixed before cases.'))
CACHE={}
def natural(bid,seed,v):
 text=(G/f'books/text{bid}.txt').read_text();rng=random.Random(seed);out=[];provenance=[]
 # Each body is one verbatim word-aligned prose window, not selected by solver.
 for b,n in enumerate(lengths(v)):
  if(bid,n)not in CACHE:CACHE[bid,n]=[m.start()for m in re.finditer(r'(?<!\S)\S',text)if m.start()+n<len(text)and text[m.start()+n-1]!=' 'and text[m.start()+n]==' ']
  ss=CACHE[bid,n];assert ss,(bid,n);s=rng.choice(ss);out.append([ABC.index(c)for c in text[s:s+n]]);provenance.append(dict(book=bid,body=b,source_start=s,length=n))
 return out,provenance
if __name__=='__main__':stage('stage2_public_sources',sources)
