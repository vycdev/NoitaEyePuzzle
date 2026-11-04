"""Pin prior puzzle receipts, replay an exposed truth, reserve fresh books."""
from sf1026_common import *
from sf1026_sources import metadata
import urllib.request
def main():
 clock('stage0_start');pins=[]
 files=['scripts/fl1024_relation.cpp','scripts/fr1022_relation.cpp','scripts/fr1022_prune.inc','scripts/tq1011_certificate.py','scripts/fl1024_physical.py','scripts/alph971_null959.py','scripts/efrt959_port_native.cpp','scripts/fl1024_null959.py','scripts/fl1024_nulls.py',
 'results/finnish_language_relation_1024_20261104/PRUNE1024.json','results/finnish_language_relation_1024_20261104/GATE1024.json','results/finnish_language_relation_1024_20261104/GATE_RESULT1024.json','results/finnish_relation_1022_20261104/PRUNE1022.json','results/relation_forms_1017_20261104/GATE1017.md','results/relation_forms_1017_20261104/GATE_FREEZE1017.json','results/marathon74_1012_20261104/SKELETON1012.md','results/marathon74_1012_20261104/SKELETON_CHECK1012.json','results/marathon74_1012_20261104/PROPOSALS1012.json','results/marathon74_1012_20261104/MENU_FREEZE1012.json']
 for n in files:
  p=ROOT/n;pins.append(dict(path=n,sha256=sha(p),bytes=p.stat().st_size))
 pr=read(OLD/'PRUNE1024.json');assert sha(OG/'engine_S')==pr['engine_sha256']
 for src,dst in [(OG/'engine_S',G/'pinned_S'),(OG/'null1024.dylib',G/'null1026.dylib')]+[(OG/'tables'/f'{A}_M61_A4.actions',G/'tables'/f'{A}_M61_A4.actions')for A in[27,30]]:
  shutil.copy2(src,dst);pins.append(dict(path=str(src.relative_to(ROOT)),sha256=sha(src),owned=str(dst.relative_to(ROOT))))
 for m in read(ROOT/'results/marathon74_1012_20261104/MENU_FREEZE1012.json')['menus']:
  src=OG/f'menu_{m["family"]}_A{m["A"]}.json'
  if not src.exists():src=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/relation_forms_1017_20261104/generated')/src.name
  assert sha(src)==m['sha256'];shutil.copy2(src,G/src.name);pins.append(dict(path=str(src),sha256=sha(src),owned=str((G/src.name).relative_to(ROOT))))
 write(R/'PINS1026.json',dict(start_utc=START.isoformat(),files=pins,seed_namespace='1026xxxxxx',eye_nulls='1026900000+4*j+i, j=0English/1Finnish',one_numerical_worker=True,forbidden_job_access=False,raw_eye_access=False,gate_rule='3/4 >=1007/1027 plus1011certificate and all9body exact reencryption; negatives exhaustive empty'))
 ip=G/'inputs/REPLAY1024.in';shutil.copy2(OG/'inputs/C_EN0.in',ip);s=records(G/'CALLS1026.jsonl')[0];hs=[h for h in records(G/'outputs/REPLAY1024.jsonl')if'q'in h]
 old=records(OG/'outputs/IO_S_EN0.jsonl');new=records(G/'outputs/REPLAY1024.jsonl')
 def nc(rows):return[{k:v for k,v in z.items()if'seconds'not in k}for z in rows]
 assert nc(old)==nc(new)and hs and s['exhaustive'];write(R/'REPLAY1026.json',dict(passed=True,exact_nonclock=True,keys=len(hs),input_sha256=sha(ip),old_output_sha256=sha(OG/'outputs/IO_S_EN0.jsonl'),output_sha256=sha(G/'outputs/REPLAY1024.jsonl'),gate_credit=False))
 clock('stage0_replay_done');audit=read(R/'RESERVATION_AUDIT1026.json');used=set(audit['used_book_ids']);hashes=set(read(G/'RESERVATION_HASHES1026.json'));rows=read(G/'RESERVATION_METADATA1026.json')
 books=[]
 for A,url in[(27,'https://www.gutenberg.org/ebooks/subject/2514?sort_order=release_date&start_index=26'),(30,'https://www.gutenberg.org/browse/languages/fi')]:
  check(120,900);raw=urllib.request.urlopen(url,timeout=30).read();
  if A==27:
   for start in[51,76,101,126,151]:raw+=urllib.request.urlopen(f'https://www.gutenberg.org/ebooks/subject/2514?sort_order=release_date&start_index={start}',timeout=20).read()
  ids=list(dict.fromkeys(map(int,re.findall(r'/ebooks/(\d+)',raw.decode()))));random.Random(1026000000+A).shuffle(ids);write(G/f'CATALOG_A{A}.json',dict(url=url,seed=1026000000+A,raw_sha256=hashlib.sha256(raw).hexdigest(),ids=ids))
  for bid in ids:
   if bid in used or bid in[10,100,29622]:continue
   check(45,900)
   try:
    p=G/'books'/f'pg{bid}.txt';p.write_bytes(urllib.request.urlopen(f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt',timeout=25).read());raw=p.read_text(encoding='utf-8-sig');lang=re.search(r'(?m)^Language:\s*(.*)',raw)
    if not lang or('English'if A==27 else'Finnish')not in lang[1]:continue
    a=re.search(r'\*\*\* START OF .*?\*\*\*',raw);b=re.search(r'\*\*\* END OF .*?\*\*\*',raw);assert a and b
    text=unicodedata.normalize('NFC',raw[a.end():b.start()].lower());text=''.join(c for c in re.sub(r'\s+',' ',text)if c in ABC[A]).strip();assert len(text)>20000
   except(OSError,UnicodeError,AssertionError):continue
   hs=[sha(p),hashlib.sha256(text.encode()).hexdigest(),hashlib.sha256(text.replace(' ','').encode()).hexdigest()]
   if any(h in hashes for h in hs):continue
   q=G/'books'/f'A{A}_{bid}.txt';q.write_text(text);title=re.search(r'(?m)^Title:\s*(.*)',raw)
   books.append(dict(A=A,book=bid,title=title[1]if title else'',raw_sha256=hs[0],normalized_sha256=hs[1],collapsed_sha256=hs[2],characters=len(text),path=str(q.relative_to(ROOT)),role='reserved_fresh_gate',status='reserved_not_planted'));used.add(bid);hashes.update(hs)
   write(R/'RESERVATIONS1026.json',dict(fresh_books=books,audit_sha256=sha(R/'RESERVATION_AUDIT1026.json'),metadata_files=len(rows),all15clones=True,includes_used_ids=True,seed='1026000000+A',frozen_before_plants=True,later_concurrent_collisions_qualify_freshness=True))
   print('reserved',A,bid,flush=True)
   if sum(z['A']==A for z in books)==4:break
  assert sum(z['A']==A for z in books)==4
 clock('stage0_done',books=[b['book']for b in books])
if __name__=='__main__':main()
