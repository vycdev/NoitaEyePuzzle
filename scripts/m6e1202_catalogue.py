"""Public Gutenberg header checks; no plants are made by this preflight."""
from m6e1202_common import *
import urllib.request
rows=[]
for bid in (52021,53272,58087):
 url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt'
 try:
  p=G/f'books/PG{bid}.raw.txt'
  if not p.exists():p.write_bytes(urllib.request.urlopen(url,timeout=10).read())
  raw=p.read_text(encoding='utf-8-sig');header=raw[:raw.index('*** START')];lang=re.search(r'^Language:\s*(.+)',header,re.M)
  rows.append(dict(book=bid,language=lang[1]if lang else None,title=re.search(r'^Title:\s*(.+)',header,re.M)[1],raw=pin(p),url=url))
 except Exception as e:rows.append(dict(book=bid,error=str(e)))
 write(R/'CATALOGUE_VERIFIED1202.json',rows);print(rows[-1],flush=True)
 if sum(x.get('language')=='Finnish'for x in rows)>=3:break
