from b2_repair941_common import *
import urllib.request,re
BOOKS=[580,968,967,700]
def provision_books(e):
 import filler917
 audit=read(OLD/'SOURCES.json')['disjoint_audit_paths']+['results/b2_engine_redteam_20261102/SOURCES.json','results/a30_legal_gate_20261102/GATE_BOOKS.json','results/a30_legal_gate_20261102/BOOKS.json']
 matches=[]
 for name in audit:
  txt=(ROOT/name).read_text()
  for bid in BOOKS:
   # Explicit source-ID syntax plus JSON numeric book lists; source metadata
   # token hits are retained for manual audit, never inspect arbitrary results.
   for line in txt.splitlines():
    token=re.search(r'(?<![0-9A-Za-z.])'+str(bid)+r'(?![0-9A-Za-z.])',line)
    prefix=re.search(r'(?i)(?:\bPG|\bGutenberg|\bbook)[\s:=\[{\"]*'+str(bid)+r'(?!\d)',line)
    if prefix or (token and (name.startswith('results/') or re.search(r'book|gutenberg|PG|source',line,re.I))):matches.append(dict(path=name,book=bid,line=line))
 assert not matches,matches
 rows=[]
 for bid in BOOKS:
  url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt';p=G/f'pg{bid}.txt'
  if not p.exists():p.write_bytes(urllib.request.urlopen(url,timeout=45).read())
  raw=p.read_text(encoding='utf-8-sig');title=re.search(r'^Title:\s*(.*)',raw,re.M).group(1)
  text=re.split(r'\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG EBOOK .*?\*\*\*',raw,flags=re.S)[-1]
  text=re.split(r'\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG EBOOK',text)[0]
  text=re.sub(r'\s+',' ',re.sub('[^a-z ]',' ',text.lower())).strip();assert len(text)>100000
  (G/f'text{bid}.txt').write_text(text);e.np.save(G/f'seq{bid}.npy',e.sequence(text,27))
  rows.append(dict(book=bid,title=title,url=url,raw_sha256=sha(p),normalized_sha256=sha(G/f'text{bid}.txt'),sequence_sha256=sha(G/f'seq{bid}.npy'),characters=len(text)))
 write(R/'BOOKS_R2.json',dict(books=rows,disjoint_audit_paths=audit,matching_source_lines=matches,prior_source_receipts_sha256={n:sha(ROOT/n) for n in audit},selection_before_generation=True,same_author=True))
 return rows
