"""Re-audit committed lane reservations immediately before fresh puzzle gates."""
from sf1028_common import *
import sf1028_stage0 as source
import urllib.request

def replace_reservations(used,hashes,old,receipt):
 """Only if a concurrent reservation collides: reserve eight disjoint books."""
 write(R/'RESERVATIONS1028_INITIAL_RETAINED.json',read(R/'RESERVATIONS1028.json'));used=set(used)|{b['book']for b in old};hashes=set(hashes)|{b[k]for b in old for k in ['raw_sha256','normalized_sha256','collapsed_sha256']};new=[];start=time.monotonic();PG=ROOT/'results/skeleton_fields_1026_20261104/generated'
 def budget():assert time.monotonic()-start<600 and elapsed()+620<10200,'fresh reservation ten-minute or research budget'
 for A in [27,30]:
  budget();catalog=read(PG/f'CATALOG_A{A}.json');ids=list(catalog['ids']);urls=([f'https://www.gutenberg.org/ebooks/subject/2514?sort_order=release_date&start_index={s}'for s in range(176,777,25)]if A==27 else['https://www.gutenberg.org/browse/languages/fi']);rng=random.Random(1028000000+A);rng.shuffle(ids);seen=set();page=0
  while sum(b['A']==A for b in new)<4:
   budget()
   if not ids:
    assert page<len(urls),'public corpus catalogue exhausted';url=urls[page];page+=1
    try:raw=urllib.request.urlopen(url,timeout=20).read().decode()
    except OSError:continue
    ids=list(dict.fromkeys(map(int,re.findall(r'/ebooks/(\d+)',raw))));rng.shuffle(ids);continue
   bid=ids.pop()
   if bid in seen or bid in used or bid in [10,100,29622]:continue
   seen.add(bid)
   try:
    raw=urllib.request.urlopen(f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt',timeout=15).read();txt=raw.decode('utf-8-sig');lang=re.search(r'(?m)^Language:\s*(.*)',txt);assert lang and('English'if A==27 else'Finnish')in lang[1];a=re.search(r'\*\*\* START OF .*?\*\*\*',txt);z=re.search(r'\*\*\* END OF .*?\*\*\*',txt);assert a and z;normalized=unicodedata.normalize('NFC',txt[a.end():z.start()].lower());normalized=''.join(c for c in re.sub(r'\s+',' ',normalized)if c in ABC[A]).strip();assert len(normalized)>20000
   except(OSError,UnicodeError,AssertionError):continue
   hs=[hashlib.sha256(raw).hexdigest(),hashlib.sha256(normalized.encode()).hexdigest(),hashlib.sha256(normalized.replace(' ','').encode()).hexdigest()]
   if any(h in hashes for h in hs):continue
   path=G/'books'/f'A{A}_{bid}.txt';path.write_text(normalized);(G/'books'/f'pg{bid}.txt').write_bytes(raw);title=re.search(r'(?m)^Title:\s*(.*)',txt);new.append(dict(A=A,book=bid,title=title[1]if title else'',characters=len(normalized),path=str(path.relative_to(ROOT)),raw_sha256=hs[0],normalized_sha256=hs[1],collapsed_sha256=hs[2],status='reserved_not_planted',role='fresh_replacement_gate_book'));used.add(bid);hashes.update(hs);print('replacement reserved',A,bid,flush=True)
 write(R/'RESERVATIONS1028.json',dict(fresh_books=new,all15clones=True,initial_reservations_retained='RESERVATIONS1028_INITIAL_RETAINED.json',replaced_due_to_concurrent_metadata_conflict=True,frozen_before_plants=True,disjoint_from_all_committed_used_ids_and_reservations=True,includes1004and1006through1027=True,audit_metadata_sha256=receipt['metadata_sha256'],seed='1028000000+A',later_concurrent_collisions_qualify_freshness=True));return new

def main():
 clock('stage3_freshness_start');check(900);books=read(R/'RESERVATIONS1028.json')['fresh_books'];auditdir=G/'pre_gate_freshness';auditdir.mkdir(exist_ok=True);source.G=auditdir;source.R=auditdir;used,hashes,conflicts=source.audit({b['book']for b in books});used|=set(read(R/'RESERVATION_AUDIT1028.json')['used_ids']);receipt=read(auditdir/'RESERVATION_AUDIT1028.json');receipt.update(protected_job_metadata_excluded=True,initial_cached_used_ids_conservatively_excluded=True,passed=not conflicts,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),initial_reservations_sha256=sha(R/'RESERVATIONS1028.json'),metadata_sha256=sha(auditdir/'RESERVATION_METADATA1028.json'))
 if conflicts:
  replacements=replace_reservations(used,hashes,books,receipt);receipt.update(passed=True,replacement_ids=[b['book']for b in replacements],replacement_disjoint_from_snapshot=True,original_conflicts_retained=True)
 write(R/'FRESHNESS_BEFORE_GATE1028.json',receipt);clock('stage3_freshness_done',passed=receipt['passed'],original_conflicts=len(conflicts));assert receipt['passed']
if __name__=='__main__':main()
