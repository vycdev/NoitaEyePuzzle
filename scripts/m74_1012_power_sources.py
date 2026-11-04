"""Separate actual-source audit for power books, excluding unused catalogues.

Gate freshness remains blocked by forbidden concurrent reservation manifests.
"""
from m74_1012_common import *
from m74_1012_sources import fetch,strip,catalog

def main():
 clock('stage2_power_source_refinement')
 meta=read(G/'SOURCE_METADATA_AUDIT1012.json');hashes=set(read(G/'SOURCE_BASELINE_FULL1012.json')['hashes']);used=set();qualified=[]
 # Whole-catalog candidate lists are not actual used books. Recover book-object
 # evidence with a literal source/content hash. Retain every reservation ID.
 for row in meta:
  p=Path(row['path'])
  if p.suffix!='.json':continue
  try:x=json.loads(p.read_text())
  except (ValueError,OSError):continue
  def walk(v,path=()):
   if isinstance(v,dict):
    bid=next((v[k]for k in ['book','book_id','bid','pg_id']if k in v and isinstance(v[k],int)),None)
    actual=any(re.search(r'raw_sha|normalized_sha|text_sha|source_sha|plant_text_sha',k)for k in v)
    reservation=any('reserv'in s.lower()for s in path)
    if bid is not None and(actual or reservation):used.add(bid);qualified.append(dict(file=str(p),json_path=list(path),book=bid,evidence='hashed source object'if actual else'reservation'))
    for k,w in v.items():
     if 'reserv'in k.lower() and isinstance(w,list):
      for n in w:
       if isinstance(n,int)and 0<n<100000:used.add(n)
     walk(w,path+(k,))
   elif isinstance(v,list):
    for i,w in enumerate(v):walk(w,path+(str(i),))
  walk(x)
 write(G/'POWER_SOURCE_OBJECT_AUDIT1012.json',qualified)
 books=[]
 for A,url in [(27,'https://www.gutenberg.org/ebooks/subject/2514?sort_order=release_date'),(30,'https://www.gutenberg.org/browse/languages/fi')]:
  candidates=catalog(url)
  # Deterministic1012 shuffle avoids inheriting any previous top-of-catalog order.
  random.Random(1012020000+A).shuffle(candidates)
  for bid in candidates:
   if bid in used or bid in [10,100,29622]:continue
   p=fetch(bid);raw=p.read_text(encoding='utf-8-sig');language=re.search(r'(?m)^Language:\s*(.*)',raw)
   if not language or ('English'if A==27 else'Finnish')not in language[1]:continue
   try:s=strip(p,A)
   except AssertionError:continue
   hs=[sha(p),hashlib.sha256(s.encode()).hexdigest(),hashlib.sha256(s.replace(' ','').encode()).hexdigest()]
   if any(h in hashes for h in hs):continue
   q=G/'books'/f'A{A}_{bid}.txt';q.write_text(s);title=re.search(r'(?m)^Title:\s*(.*)',raw)
   books.append(dict(A=A,book=bid,title=title[1]if title else'',url=f'https://www.gutenberg.org/ebooks/{bid}',raw_sha256=hs[0],normalized_sha256=hs[1],collapsed_sha256=hs[2],characters=len(s),path=str(q.relative_to(ROOT)),role='power'))
   used.add(bid)
   if sum(b['A']==A for b in books)==2:break
  assert sum(b['A']==A for b in books)==2,('NO_HASH_FRESH_POWER_BOOK',A)
 write(R/'POWER_BOOKS1012.json',dict(books=books,actual_object_used_ids=len(used),object_audit_sha256=sha(G/'POWER_SOURCE_OBJECT_AUDIT1012.json'),metadata_baseline_sha256=sha(R/'SOURCE_BASELINE1012.json'),normalization='NFC lowercase, whitespace collapse then alphabet filtering',all_raw_and_normalized_hashes_disjoint=True,qualification='Unused catalogue proposals excluded from used-book test as in1004. Concurrent1009/1011 reservations remain inaccessible; these power controls earn no owner-gate credit.'))
 clock('stage2_power_books_ready',books=[b['book']for b in books])
if __name__=='__main__':main()
