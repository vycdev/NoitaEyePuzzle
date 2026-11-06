"""Fresh reserved prose, verbatim windows and disclosed framing joins."""
from nb1112_model import *
import numpy as np
PILOT_BOOKS=[224,767,1093,1164]
GATE_BOOKS=[1938,2021,2153,2360]
def fetch(book):
 res=read(R/'RESERVATIONS1112.json');assert book in res['reserved_ids']
 rawp=G/f'books/PG{book}.raw.txt';url=f'https://www.gutenberg.org/cache/epub/{book}/pg{book}.txt'
 if not rawp.exists():rawp.write_bytes(urllib.request.urlopen(url,timeout=30).read())
 raw=rawp.read_text(encoding='utf-8-sig');lang=re.search(r'^Language:\s*(.+)$',raw,re.M);title=re.search(r'^Title:\s*(.+)$',raw,re.M)
 assert lang and lang[1].strip()=='English'
 lo=re.search(r'\*\*\* START OF .*?\*\*\*',raw);hi=re.search(r'\*\*\* END OF .*?\*\*\*',raw);assert lo and hi
 norm=''.join(c for c in unicodedata.normalize('NFKD',raw[lo.end():hi.start()].lower())if not unicodedata.combining(c));norm=' '.join(re.sub('[^a-z]+',' ',norm).split());assert len(norm)>=20000
 p=G/f'books/A27_{book}.txt';p.write_text(norm);prior=read(G/'freshness_inventory.json')
 hashes=[sha(rawp),sha(p),hashlib.sha256(norm.replace(' ','').encode()).hexdigest()];assert not set(hashes)&set(prior['hashes']),'REUSED_SOURCE_HASH'
 assert book not in read(ROOT/'results/free_select_1076_20261105/SELECTOR1076.json')['training_ids']and book not in[11,84]
 return dict(book=book,title=title[1].strip()if title else'',url=url,characters=len(norm),raw=pin(rawp),normalized=pin(p),source_hashes=hashes)
def natural(m,seed,book):
 rng=random.Random(seed);naming=list(range(83));rng.shuffle(naming)
 # Reuse the established natural-window framing builder, with no copy overlays.
 # Only parity-conditioned four-character windows are resampled for mask49.
 ns=dict(globals(),ALPH=ABC,COPIES=[],target_lcp=fork,encode=lambda model,key,text:(encrypt(model,text,key),0))
 defs(ROOT/'scripts/m81_1054_model.py',{'plant'},ns)
 pt,source=ns['plant'](book,m,naming,seed);assert source['mask_source_status']=='PASS',source
 ct=encrypt(m,pt,naming)
 assert list(map(len,ct))==L and all(lcp(ct[i],ct[j])==f for i,j,f in TREE)
 assert[a==b for a,b in zip(ct[0][:49],ct[1][:49])]==MASK
 assert not any(a==b for row in ct for a,b in zip(row,row[1:]))
 assert literal_decrypt(m,ct,inverse(naming))==pt
 return dict(model=m,seed=seed,book=book,naming=naming,plaintext=pt,ciphertext=ct,source=source)
defs(ROOT/'scripts/rt1065_screen.py',{'independent_detect'},globals())
defs(ROOT/'scripts/m86_1084_nulls.py',{'make_null'},globals())
def prepare_nulls():
 subprocess.run(['clang++','-O2','-std=c++17','-dynamiclib',str(ROOT/'scripts/rt1065_native.cpp'),'-o',str(G/'independent.dylib')],check=True)
def source_plan():
 plan=dict(pilot_books=PILOT_BOOKS,gate_books=GATE_BOOKS,books=[dict(book=b,role='pilot'if b in PILOT_BOOKS else'gate')for b in PILOT_BOOKS+GATE_BOOKS],used_ids=[],selection='Prospective title review: novels/novellas only, ordered pilot A pair of blue eyes, Agnes Grey, The Beast in the Jungle, The iron heel; gate Resurrection, Nostromo, Mary Barton, The Riddle of the Sands. No source or decoder outcomes used.',source_law='Unchanged m81_1054 natural-window framing builder with COPIES=[] as in1076. Verbatim normalized prose windows, artificial joins disclosed, no random-character substitutions. Four-character windows at24/32 conditioned on exact first49mask using the literal member. Exact36forks, body lengths, same reset naming. No additional source fact is given to decoder.',source_builder=pin(ROOT/'scripts/m81_1054_model.py'),null_law=pin(ROOT/'scripts/m86_1084_nulls.py'))
 assert set(PILOT_BOOKS+GATE_BOOKS)<=set(read(R/'RESERVATIONS1112.json')['reserved_ids'])
 write(R/'SOURCE_PLAN1112.json',plan)
