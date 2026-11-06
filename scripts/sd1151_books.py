"""Fresh reserved public prose; source-only preflight before any plants."""
from sd1151_common import *
import urllib.request,unicodedata
def main():
 clock('fresh_books_before');r=read(R/'RESERVATIONS1151.json');prior=set(read(G/'reservation_inventory.json')['prior_hashes']);rows=[];attempts=[]
 for bid in r['reserved_ids']:
  if len(rows)>=8:break
  try:
   url=f'https://www.gutenberg.org/ebooks/{bid}.txt.utf-8';raw=urllib.request.urlopen(url,timeout=12).read();s=raw.decode('utf-8-sig')
   title=re.search(r'^Title:\s*(.+)$',s,re.M);language=re.search(r'^Language:\s*(.+)$',s,re.M)
   title=title.group(1).strip() if title else 'unknown';lang=language.group(1).strip() if language else 'unknown'
   if lang not in ('English','Finnish') or any(w in title.lower() for w in ('dictionary','cook','poems','verse','drama','catalog','index','magazine')):
    attempts.append(dict(book=bid,status='SOURCE_ONLY_PREFLIGHT_SKIP',title=title,language=lang));continue
   start=re.search(r'\*\*\* START OF .*?\*\*\*',s,re.I);end=re.search(r'\*\*\* END OF .*?\*\*\*',s,re.I)
   assert start and end
   body=s[start.end():end.start()].lower();body=unicodedata.normalize('NFKD',body).encode('ascii','ignore').decode();body=re.sub('[^a-z]+',' ',body).strip()
   if len(body)<20000:attempts.append(dict(book=bid,status='TOO_SHORT',title=title));continue
   norm=body.encode();h=hashlib.sha256(norm).hexdigest();rh=hashlib.sha256(raw).hexdigest();assert h not in prior and rh not in prior
   (G/f'books/PG{bid}.raw.txt').write_bytes(raw);p=G/f'books/PG{bid}.txt';p.write_bytes(norm)
   row=dict(book=bid,title=title,language=lang,url=url,raw=pin(G/f'books/PG{bid}.raw.txt'),normalized=pin(p));rows.append(row);attempts.append(dict(book=bid,status='USED',title=title));print('BOOK',bid,title,flush=True)
  except Exception as e:attempts.append(dict(book=bid,status='FETCH_ERROR',error=str(e)))
 write(R/'SOURCES1151.json',dict(books=rows,attempts=attempts,raw_and_normalized_hashes_disjoint_from_accessible_prior=True,source_only_preflight=True))
 r['used_ids']=[x['book'] for x in rows];write(R/'RESERVATIONS1151.json',r)
 clock('fresh_books_complete',used_ids=r['used_ids'])
if __name__=='__main__':main()
