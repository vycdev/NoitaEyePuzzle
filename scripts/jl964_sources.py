"""Fetch fresh public books before protocol freeze; no synthetic generation."""
from pathlib import Path
import urllib.request,re,json,hashlib
D=Path(__file__).resolve().parents[1]/'results/joint_long_964_20261103';G=D/'generated/books'
rows=[]
for bid in [30160,30162,209]:
 p=G/f'pg{bid}.txt';url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt'
 if not p.exists():p.write_bytes(urllib.request.urlopen(url,timeout=40).read())
 text=p.read_text(encoding='utf-8-sig');a=re.search(r'\*\*\* START OF .*?\*\*\*',text);b=re.search(r'\*\*\* END OF .*?\*\*\*',text);assert a and b
 normalized=re.sub('[^a-z]+',' ',text[a.end():b.start()].lower()).strip();q=G/f'text{bid}.txt';q.write_text(normalized)
 pinfile=D/'BOOKS.json'
 if pinfile.exists():
  expected=next(x for x in json.loads(pinfile.read_text())['rows']if x['book']==bid)
  assert hashlib.sha256(p.read_bytes()).hexdigest()==expected['raw_sha256']and hashlib.sha256(q.read_bytes()).hexdigest()==expected['normalized_sha256'],'Pinned public source changed'
 rows.append(dict(book=bid,url=url,raw_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),normalized_sha256=hashlib.sha256(q.read_bytes()).hexdigest(),characters=len(normalized),metadata=text[:1200]))
(D/'BOOKS_CANDIDATES.json').write_text(json.dumps(rows,indent=2)+'\n');print(json.dumps(rows,indent=2))
