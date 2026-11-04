"""Seeded public book reservation, before any gate plant is made."""
from rf1017_common import *
from rf1017_metadata import metadata
import urllib.request

def main():
 clock('stage0_sources_before');used,hashes,rows=metadata();books=[];catalogs=[]
 for A,url in[(27,'https://www.gutenberg.org/ebooks/subject/2514?sort_order=release_date'),(30,'https://www.gutenberg.org/browse/languages/fi')]:
  raw=urllib.request.urlopen(url,timeout=40).read();candidates=list(dict.fromkeys(map(int,re.findall(r'href="/ebooks/(\d+)"',raw.decode()))));random.Random(1017000000+A).shuffle(candidates)
  write(G/f'CATALOG_A{A}.json',dict(url=url,seed=1017000000+A,raw_sha256=hashlib.sha256(raw).hexdigest(),ids=candidates));catalogs.append(dict(A=A,path=str((G/f'CATALOG_A{A}.json').relative_to(ROOT)),sha256=sha(G/f'CATALOG_A{A}.json')))
  for bid in candidates:
   if bid in used or bid in[10,100,29622]:continue
   try:
    p=G/'books'/f'pg{bid}.txt';p.write_bytes(urllib.request.urlopen(f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt',timeout=40).read());raw=p.read_text(encoding='utf-8-sig');lang=re.search(r'(?m)^Language:\s*(.*)',raw)
    if not lang or('English'if A==27 else'Finnish')not in lang[1]:continue
    a=re.search(r'\*\*\* START OF .*?\*\*\*',raw);b=re.search(r'\*\*\* END OF .*?\*\*\*',raw);assert a and b
    text=unicodedata.normalize('NFC',raw[a.end():b.start()].lower());text=''.join(c for c in re.sub(r'\s+',' ',text)if c in ABC[A]).strip();assert len(text)>20000
   except(OSError,UnicodeError,AssertionError):continue
   hs=[sha(p),hashlib.sha256(text.encode()).hexdigest(),hashlib.sha256(text.replace(' ','').encode()).hexdigest()]
   if any(h in hashes for h in hs):continue
   q=G/'books'/f'A{A}_{bid}.txt';q.write_text(text);title=re.search(r'(?m)^Title:\s*(.*)',raw)
   books.append(dict(A=A,book=bid,title=title[1]if title else'',raw_sha256=hs[0],normalized_sha256=hs[1],collapsed_sha256=hs[2],characters=len(text),path=str(q.relative_to(ROOT)),role='relation_form_owner_gate',status='reserved'));used.add(bid);hashes.update(hs)
   write(R/'RESERVATIONS1017.json',dict(seed=1017000000,books=books,frozen_before_plants=True,metadata_files=len(rows),metadata_manifest_sha256=sha(G/'RESERVATION_METADATA1017.json'),catalogs=catalogs,rule='seed-shuffled public catalogue, first4 language-verified >20000 normalized characters; exclude committed used/reserved identities and all raw/normalized/collapsed hashes,1012power books explicit; concurrent later reservation collision qualification only'))
   print('reserved',A,bid,books[-1]['title'],flush=True)
   if sum(b['A']==A for b in books)==4:break
 clock('stage0_sources_done',books=[b['book']for b in books])
if __name__=='__main__':main()
