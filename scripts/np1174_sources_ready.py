"""Replace unsuitable reserved texts before freezing any fresh decoder cohort."""
from np1174_source import *
import urllib.request,unicodedata
old=read(R/'SOURCES1174.json');write(R/'SOURCES_INITIAL1174.json',old);oldres=read(R/'RESERVATIONS1174.json');prior=set(read(G/'reservation_inventory.json')['ids']);books=[];attempts=[]
for b in old['books']:
 try:continuous(b['book'],1174200100);books.append(b)
 except ValueError:attempts.append(dict(book=b['book'],status='NO_NATURAL_TREE'))
for bid in range(30013,31000):
 if len(books)==8:break
 if bid in prior:continue
 try:
  url=f'https://www.gutenberg.org/ebooks/{bid}.txt.utf-8';raw=urllib.request.urlopen(url,timeout=12).read();s=raw.decode('utf-8-sig');lang=re.search(r'^Language:\s*(.+)$',s,re.M);title=re.search(r'^Title:\s*(.+)$',s,re.M)
  if not lang or lang.group(1).strip()!='English':continue
  a=re.search(r'\*\*\* START OF .*?\*\*\*',s,re.I);z=re.search(r'\*\*\* END OF .*?\*\*\*',s,re.I)
  if not(a and z):continue
  s=unicodedata.normalize('NFKD',s[a.end():z.start()].lower()).encode('ascii','ignore').decode();s=re.sub('[^a-z]+',' ',s).strip()
  if len(s)<200000:continue
  rp=G/f'books/PG{bid}.raw.txt';np=G/f'books/PG{bid}.txt';rp.write_bytes(raw);np.write_text(s)
  try:continuous(bid,1174200100)
  except ValueError:attempts.append(dict(book=bid,status='NO_NATURAL_TREE'));continue
  books.append(dict(book=bid,title=title.group(1).strip() if title else '?',url=url,raw=pin(rp),normalized=pin(np)));print('ACCEPT',bid,books[-1]['title'],flush=True)
 except Exception as e:attempts.append(dict(book=bid,error=str(e)))
assert len(books)==8
write(R/'SOURCES1174.json',dict(books=books,attempts=attempts,selection='Before fresh plants: public continuous-prose natural opening-tree feasibility only; no key/ciphertext/solver conditioning; initial unsuitable books retained'))
write(R/'RESERVATIONS1174.json',oldres|dict(books=[b['book'] for b in books],source_replacement_before_decoder_freeze=True));clock('continuous_sources_ready',books=[b['book'] for b in books])
