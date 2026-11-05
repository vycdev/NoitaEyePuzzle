"""Prospective source-only correction: drama is not a natural-prose gate book."""
import sys;sys.dont_write_bytecode=True
from m81_1054_common import *
import urllib.request,unicodedata
clock('stage4_source_preflight_correction')
assert not (R/'GATE_INPUT_SEAL1054.json').exists()
old=read(R/'GATE_FREEZE1054.json');assert old['books']==[811,2804,1872,3836]
write(R/'GATE_FREEZE1054_INITIAL_SOURCE_REJECTED.json',old)
bid=1268;inv=read(G/'gate_reservation_inventory.json');assert bid not in inv['used_or_reserved_ids']
url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt';raw=urllib.request.urlopen(url,timeout=25).read();text=raw.decode('utf-8-sig')
title=re.search(r'^Title:\s*(.+)',text,re.M)[1].strip();language=re.search(r'^Language:\s*(.+)',text,re.M)[1].strip();assert language=='English'
assert 'mysterious island' in title.lower(),title
start=re.search(r'\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG EBOOK[^\n]*\n',text);end=re.search(r'\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG EBOOK',text);assert start and end
body=unicodedata.normalize('NFKD',text[start.end():end.start()].lower()).encode('ascii','ignore').decode();norm=re.sub('[^a-z]+',' ',body).strip();assert len(norm)>100000
hs=[hashlib.sha256(s).hexdigest() for s in [raw,norm.encode(),norm.replace(' ','').encode()]];assert not set(hs)&set(inv['hashes'])
(G/f'books/pg{bid}.txt').write_bytes(raw);(G/f'books/A27_{bid}.txt').write_text(norm)
book=dict(book=bid,title=title,url=url,language=language,raw_sha256=hs[0],normalized_sha256=hs[1],collapsed_sha256=hs[2],normalized_characters=len(norm),status='GATE_RESERVED_UNPLANTED',body_preview=norm[:500])
x=read(R/'RESERVATIONS1054.json');rejected=x['gate_books'][0];rejected['status']='REJECTED_PREPLANT_DRAMA';x['rejected_gate_sources']=[rejected];x['gate_books'][0]=book;write(R/'RESERVATIONS1054.json',x)
f=read(R/'FRESHNESS_GATE1054.json');f['books'][0]=book;f['attempts'].append(dict(book=811,status='REJECTED_PREPLANT_DRAMA',reason='Manual title review found Marlowe drama; no plant generated.'));write(R/'FRESHNESS_GATE1054.json',f)
old['books'][0]=bid;old['source_hashes'][0]={k:v for k,v in book.items() if k.endswith('sha256')};old['source_revision']=2;write(R/'GATE_FREEZE1054.json',old)
write(R/'GATE_SOURCE_CORRECTION1054.json',dict(status='PROSPECTIVE_SOURCE_ONLY_CORRECTION_BEFORE_ANY_GATE_PLANT',initial_freeze=pin(R/'GATE_FREEZE1054_INITIAL_SOURCE_REJECTED.json'),rejected_book=811,replacement=book,reason='The automated title guard missed the word Tragical. Manual preflight rejects drama; the four gate books are now novels. No model, solver, key/source seed, budget, success rule or scientific output changed.',gate_plants_generated=0))
print('replacement',bid,title,flush=True)
checkpoint('stage4 prose-source correction before any gate plants')
