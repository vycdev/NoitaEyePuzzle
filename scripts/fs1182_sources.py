"""Only explicitly reserved public Gutenberg books; no solver outcome selection."""
from fs1182_common import *
import urllib.request,unicodedata
rows=[]
for bid in read(R/'RESERVATIONS1182.json')['books']:
 url=f'https://www.gutenberg.org/ebooks/{bid}.txt.utf-8'
 try:
  raw=urllib.request.urlopen(url,timeout=15).read();s=raw.decode('utf-8-sig');a=re.search(r'\*\*\* START OF .*?\*\*\*',s,re.I);z=re.search(r'\*\*\* END OF .*?\*\*\*',s,re.I);assert a and z
  norm=unicodedata.normalize('NFKD',s[a.end():z.start()].lower()).encode('ascii','ignore').decode();norm=re.sub('[^a-z]+',' ',norm).strip()
  rp=G/f'books/PG{bid}.raw.txt';np=G/f'books/PG{bid}.txt';rp.write_bytes(raw);np.write_text(norm)
  title=re.search(r'^Title:\s*(.+)$',s,re.M);lang=re.search(r'^Language:\s*(.+)$',s,re.M)
  rows.append(dict(book=bid,title=title[1].strip() if title else '?',language=lang[1].strip() if lang else '?',url=url,raw=pin(rp),normalized=pin(np),characters=len(norm),status='FETCHED'))
 except Exception as e:rows.append(dict(book=bid,url=url,status='FETCH_ERROR',error=str(e)))
write(R/'SOURCES1182.json',dict(rows=rows,selection='Four fresh reserved IDs, no solver grade selection. Unused if no flexible design.'))
