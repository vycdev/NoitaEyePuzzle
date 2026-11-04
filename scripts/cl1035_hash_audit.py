import sys;sys.dont_write_bytecode=True
from cl1035_common import *
clock('stage0_source_hash_supplement')
f=read(R/'RESERVATIONS1035.json');old=set(read(G/'reservation_inventory.json')['hashes']);books=[]
for b in f['reserved_gate_books']:
 p=G/f'books/A27_{b["book"]}.txt';text=p.read_text();raw=G/f'books/pg{b["book"]}.txt';collapsed=hashlib.sha256(text.replace(' ','').encode()).hexdigest()
 assert sha(p)==b['normalized_sha256']and sha(raw)==b['raw_sha256'];assert not({sha(p),sha(raw),collapsed}&old),('HISTORICAL_SOURCE_HASH_COLLISION',b['book'])
 books.append(dict(book=b['book'],raw_sha256=sha(raw),normalized_sha256=sha(p),collapsed_sha256=collapsed))
write(R/'SOURCE_HASH_AUDIT1035.json',dict(status='PASS',historical_hashes=len(old),books=books,gate_plants_generated=0,qualification='source-only supplemental check before any fresh gate;no plant answers generated'))
