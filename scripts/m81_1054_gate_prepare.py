"""Refresh permitted reservations and freeze fresh prose gates before generation."""
import sys;sys.dont_write_bytecode=True
from m81_1054_common import *
import urllib.request,unicodedata
clock('stage4_gate_prepare_start')
subprocess.run(['git','fetch','origin','main'],check=True)
# Reuse only the audited metadata-discovery prefix; do not rerun source selection,
# pins, plants, or any previous scientific phase. The exact source is pinned.
source=(ROOT/'scripts/m81_1054_stage0.py').read_text()
prefix=source[source.index('excluded='):source.index("write(G/'reservation_inventory.json'")]
exec(compile(prefix,'m81_1054_stage0_metadata_prefix','exec'),globals())
write(G/'gate_reservation_inventory.json',dict(heads=heads,records=records,used_or_reserved_ids=sorted(ids),hashes=sorted(hashes)))
books=[];attempts=[]
for bid in [811,2804,1872,3836,1268,8599,4526,2568,2028,1037,6328]:
    if len(books)==4:break
    if bid in ids:continue
    url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt'
    try:
        raw=urllib.request.urlopen(url,timeout=25).read();text=raw.decode('utf-8-sig')
        title=re.search(r'^Title:\s*(.+)',text,re.M);language=re.search(r'^Language:\s*(.+)',text,re.M)
        title=title[1].strip() if title else ''
        start=re.search(r'\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG EBOOK[^\n]*\n',text);end=re.search(r'\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG EBOOK',text)
        assert start and end and language and language[1].strip()=='English'
        body=text[start.end():end.start()].lower();body=unicodedata.normalize('NFKD',body).encode('ascii','ignore').decode();norm=re.sub('[^a-z]+',' ',body).strip()
        assert len(norm)>60000
        assert not any(s in title.lower() for s in ['dictionary','cookbook','cook book','poem','tragedy','comedy','play in','catalogue','grammar','manual'])
        hs=[hashlib.sha256(s).hexdigest() for s in [raw,norm.encode(),norm.replace(' ','').encode()]];assert not set(hs)&hashes
        (G/f'books/pg{bid}.txt').write_bytes(raw);(G/f'books/A27_{bid}.txt').write_text(norm)
        books.append(dict(book=bid,title=title,url=url,raw_sha256=hs[0],normalized_sha256=hs[1],collapsed_sha256=hs[2],normalized_characters=len(norm),status='GATE_RESERVED_UNPLANTED',language='English',body_preview=norm[:500]))
        print('gate_book',bid,title,norm[:160],flush=True)
    except Exception as e:attempts.append(dict(book=bid,status='REJECTED_PREPLANT',reason=type(e).__name__+':'+str(e)[:160]));print('gate_source_rejected',bid,str(e)[:120],flush=True)
assert len(books)==4,'Four new English prose books required'
old=read(R/'RESERVATIONS1054.json');old['gate_books']=books;old['gate_refresh']=dict(records=len(records),unique_blobs=len(blobs),direct_coverage=sorted(coverage),inventory=pin(G/'gate_reservation_inventory.json'),hash_union_count=len(hashes),before_gate_plants=True);write(R/'RESERVATIONS1054.json',old)
write(R/'FRESHNESS_GATE1054.json',dict(status='FRESH_VERSUS_ALL_AVAILABLE_PERMITTED_COMMITTED_METADATA',books=books,attempts=attempts,records=len(records),unique_blobs=len(blobs),coverage=sorted(coverage),missing_direct=sorted(steps-coverage),coverage_qualifications={'1009':'No independent committed source manifest; public1009 report explicitly reuses1004 source/gates and1002 sections. Their committed metadata is covered. No forbidden generated output opened.','1015_1045_1050':'Protected namespaces excluded before discovery; inherited conservative source unions cover these without tree/status access.1050 has no new prose plant per already delivered ledger handoff.','1047':'Conservative inherited1051/1052 reservation union covers the excluded1047 metadata.'},extra_read_pins=[pin(ROOT/p) for p in ['notes/FINNISH_WORDSTART_CRIBS_20261104.md','notes/TOLERANT_GATE98_20261104.md','notes/SKELETON_CENSUS_EYE_20261105.md']],no_new_source_id_or_hash_collision=True,gate_plants_generated=0,source_audit_code=pin(ROOT/'scripts/m81_1054_stage0.py')))
models=[x['model'] for x in read(R/'PILOT1054.json')['models'] if x['status']=='PASS_POWER']
write(R/'GATE_FREEZE1054.json',dict(models=models,books=[b['book'] for b in books],source_hashes=[{k:v for k,v in b.items() if k.endswith('sha256')} for b in books],model=pin(ROOT/'scripts/m81_1054_model.py'),solver=pin(ROOT/'scripts/m81_1054_engine.cpp'),binary=pin(G/'engine'),null=pin(ROOT/'scripts/m81_1054_nulls.py'),grader=pin(ROOT/'scripts/m81_1054_pilot.py'),selection='Lexicographically smallest complete legal key; no language score or readability judge.',plants_per_model=4,nulls_per_model=4,source_seed='1054400000+100*m+i',key_seed='1054410000+100*m+i',null_seed='1054420000+100*m+i',budget_seconds_per_call=60,domain=82**3*83,starts=82**3*27,framing=read(R/'PROPOSALS1054.json')['framing'],success='>=3/4 recover>=98% with every difference certified by exact legal same-ciphertext reencryption of all9 bodies; unique plaintext exact; zero null emissions.',seal='All16 output files sealed before answer grading.',eye_admission='Only gate-passing models, one frozen Eye call each, matched Eye-parent nulls first,20min total per candidate, one numerical worker. Any null key blocks its parent. No readability judge; independent physical replay and Eye/null contrast only. Eye nulls protect every detected isomorph and first49 E1/W1 cells; the arbitrary synthetic copy coordinates are not asserted on the Eye packet.'))
clock('stage4_gate_frozen',models=models,books=[b['book'] for b in books])
checkpoint('stage4 fresh source reservations and owner gates frozen before plants')
