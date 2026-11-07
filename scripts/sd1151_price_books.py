"""Separate fresh public source pool for conditioning prices, never gate books."""
from sd1151_common import *
import urllib.request,unicodedata
def main():
 clock('price_books_before');res=read(R/'RESERVATIONS1151.json');used=set(res['used_ids']);prior=set(read(G/'reservation_inventory.json')['prior_hashes']);rows=[];attempts=[]
 for bid in res['reserved_ids']:
  if bid in used:continue
  if len(rows)>=4:break
  try:
   url=f'https://www.gutenberg.org/ebooks/{bid}.txt.utf-8';raw=urllib.request.urlopen(url,timeout=12).read();s=raw.decode('utf-8-sig');meta=s.split('*** START')[0]
   title=re.search(r'^Title:\s*(.+)$',meta,re.M);title=title.group(1).strip() if title else ''
   if not re.search(r'Language:\s*English',meta) or any(w in title.lower() for w in ('poem','verse','dictionary','catalog','index','cook','drama','hawaiian')):continue
   start=re.search(r'\*\*\* START OF .*?\*\*\*',s,re.I);end=re.search(r'\*\*\* END OF .*?\*\*\*',s,re.I);assert start and end
   body=s[start.end():end.start()].lower();norm=re.sub('[^a-z]+',' ',unicodedata.normalize('NFKD',body).encode('ascii','ignore').decode()).strip()
   if len(norm)<30000:continue
   rh=hashlib.sha256(raw).hexdigest();nh=hashlib.sha256(norm.encode()).hexdigest();assert rh not in prior and nh not in prior
   rp=G/f'books/PG{bid}.raw.txt';np=G/f'books/PG{bid}.txt';rp.write_bytes(raw);np.write_text(norm);rows.append(dict(book=bid,title=title,url=url,raw=pin(rp),normalized=pin(np)));print('PRICE_BOOK',bid,title,flush=True)
  except Exception as e:attempts.append(dict(book=bid,error=str(e)))
 assert len(rows)==4
 res['used_ids']=sorted(used|{r['book'] for r in rows});write(R/'RESERVATIONS1151.json',res);write(R/'PRICE_SOURCES1151.json',dict(books=rows,attempts=attempts,disjoint_from_admission_pilot_gate_books=True));clock('price_books_complete')
if __name__=='__main__':main()
