from m76_1025_common import *
import urllib.request,unicodedata
clock('stage0_start')
inv=audit('initial');ids=set(inv['ids']);hashes=set(inv['hashes'])
assets=[ROOT/'scripts/rt1023_engine.cpp',ROOT/'scripts/rt1023_common.py',H23/'generated/engine',H23/'FRESH_BUILD_SUPPLEMENT1023.json',H23/'ENGINE_SPEC1023.md',H19/'GATE1019.md',H19/'DEVELOPMENT1019.json',H19/'BUILD1019.json',LANE3/'scripts/hy1019_engine.cpp',H19/'generated/batch_engine',H13/'MODELS1013.json',ROOT/'scripts/efrt959_frame.py',ROOT/'scripts/efrt959_nulls.py',ROOT/'scripts/a27_eye947_null759.cpp',ROOT/'scripts/a27_eye947_detect759.cpp',ROOT/'results/eye_framing_redteam_959_20261103/PINS.json',ROOT/'results/eye_framing_redteam_959_20261103/FRAMING_RESULT.json',ROOT/'notes/IDEAS.md',ROOT/'data/research-map.json']
for a in [27,30]:assets += [H13/f'generated/models/A{a}_order5.bin',H13/f'generated/A{a}_N83.actions']
pins=[pin(p)for p in assets]
write(R/'PINS1025.json',dict(start_utc=START.isoformat(),files=pins,metadata_manifests=len(inv['files']),explicit_id_fields=len(inv['explicit_id_fields']),inventory=pin(G/'reservation_inventory_initial.json'),packet_policy='959 expected SHA from committed framing metadata only; no Eye payload read/hash/fit before a new grown-opening gate passes',seeds='1025xxxxxx; Eye-null1025900000+4*j+i',owned_paths=['scripts/m76_1025_*','results/marathon76_1025_20261104/','notes/MARATHON76_GROWN_OPENINGS_20261104.md','notes/IDEAS.md','README.md','data/research-map.json','notes/pending/*_IDEAS_ROWS.md (fold/delete only)']))
# Catalog is a public source selector, never a source of test answers.
catalog=H13/'generated/books/fi_catalog.html'
listing=catalog.read_bytes() if catalog.exists() else urllib.request.urlopen('https://www.gutenberg.org/browse/languages/fi',timeout=20).read()
(G/'books/fi_catalog.html').write_bytes(listing)
fi=sorted(set(map(int,re.findall(rb'/ebooks/(\d+)',listing))));random.Random(1025000000).shuffle(fi)
candidates={27:list(range(56600,56900)),30:fi};chosen=[];rejected=[]
for a in [27,30]:
 for bid in candidates[a]:
  if bid in ids:continue
  try:
   url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt';raw=urllib.request.urlopen(url,timeout=15).read();(G/f'books/pg{bid}.txt').write_bytes(raw)
   text=raw.decode('utf-8-sig');start=re.search(r'\*\*\* START OF .*?\*\*\*',text);end=re.search(r'\*\*\* END OF .*?\*\*\*',text);lang=re.search(r'^Language:\s*(.*)',text,re.M)
   assert start and end and lang and lang[1].strip()==('English'if a==27 else'Finnish'),'language/header'
   body=unicodedata.normalize('NFC',text[start.end():end.start()].lower());norm=''.join(c for c in body if c in ALPH[a]);assert len(norm)>100000,'short'
   # Both historical collapsed normalizations are included in the collision check.
   variants=[raw,norm.encode(),' '.join(norm.split()).encode(),' '.join(re.sub('[^'+ALPH[a][:-1]+']+',' ',body).split()).encode()]
   hs=[hashlib.sha256(v).hexdigest()for v in variants];assert not set(hs)&hashes,'hash collision'
   (G/f'books/A{a}_{bid}.txt').write_text(norm)
   chosen.append(dict(A=a,book=bid,role='pilot' if sum(x['A']==a for x in chosen)<2 else 'owner_gate_reserved',url=url,title=re.search(r'^Title:\s*(.*)',text,re.M)[1].strip(),raw_sha256=hs[0],normalized_sha256=hs[1],collapsed_sha256=hs[2],token_collapsed_sha256=hs[3],characters=len(norm)))
   ids.add(bid);hashes.update(hs);print('reserved',a,bid,flush=True)
  except Exception as e:rejected.append(dict(A=a,book=bid,reason=str(e)))
  if sum(x['A']==a for x in chosen)==6:break
 assert sum(x['A']==a for x in chosen)==6,'no fresh public source candidates'
write(R/'RESERVATIONS1025.json',dict(status='FROZEN_BEFORE_PLANTS',utc=dt.datetime.now(dt.timezone.utc).isoformat(),new_books=chosen,reserved_or_used_book_ids=[x['book']for x in chosen],prior_used_ids=inv['ids'],manifests=len(inv['files']),explicit_id_fields=len(inv['explicit_id_fields']),inventory=pin(G/'reservation_inventory_initial.json'),all_ids_and_hashes_disjoint=True,rejected=rejected,seeds='1025xxxxxx'))
clock('stage0_complete',books=[b['book']for b in chosen],missing=[p['path']for p in pins if p.get('missing')])
