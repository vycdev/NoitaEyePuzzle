"""Pins and public-book reservations before synthetic puzzle generation."""
from sp1198_common import *
import urllib.request, unicodedata, html

def sources():
 paths=subprocess.check_output(['git','ls-files','--','results/*/RESERVATIONS*.json','results/*/RESERVATION*.json','results/*/SOURCES*.json'],text=True).splitlines()
 paths=[p for p in paths if len(Path(p).parts)==3 and not any(s in p for s in ('mg1189','fd1194','m104_1193')) and not (any(t in p for t in ('1196','1197')) and '/RESERVATIONS' not in p)]
 ids=set();audit=[]
 def collect(x,k=''):
  if isinstance(x,dict):
   for a,b in x.items():collect(b,a.lower())
  elif isinstance(x,list):
   if any(t in k for t in ('book','ids')):ids.update(v for v in x if isinstance(v,int))
   for v in x:collect(v,k)
  elif isinstance(x,int) and k in ('book','book_id','bid','gutenberg_id'):ids.add(x)
  elif isinstance(x,str):ids.update(map(int,re.findall(r'(?:/ebooks/|/epub/|\bPG|A27_)(\d{2,6})',x)))
 for p in paths:
  raw=(ROOT/p).read_bytes();collect(json.loads(raw));audit.append(dict(path=p,sha256=hashlib.sha256(raw).hexdigest()))
 books=[];attempts=[]
 # Gutenberg Finnish catalogue is administratively exhausted; reserve three
 # separate public Finnish reference volumes, with a declared prior change.
 catalogue=urllib.request.urlopen('https://www.gutenberg.org/browse/languages/fi',timeout=20).read()
 fiids=set(map(int,re.findall(rb'/ebooks/(\d+)',catalogue)))
 write(R/'FINNISH_SOURCE_CHANGE1198.json',dict(catalogue_ids=len(fiids),not_reserved=sorted(fiids-ids),reason='Every Finnish Gutenberg catalogue ID occurs in accessible prior reservations. Use separately reserved Finnish reference volumes from Runeberg, not an unseen-fiction claim.',urls=[f'https://runeberg.org/tieto/{v}/' for v in (4,5,6)],before_generation=True))
 metadata='\n'.join((ROOT/p).read_text() for p in paths)
 for vol in (4,5,6):
  url=f'https://runeberg.org/tieto/{vol}/';assert not any(url+f'{page:04d}.html' in metadata for page in range(31,43)), 'Reference pages already reserved'
  rawrows=[];chunks=[]
  for page in range(31,43):
   u=url+f'{page:04d}.html';raw=urllib.request.urlopen(u,timeout=12).read();text=raw.decode('utf8');assert '<html lang="fi">' in text
   block=text.split('<!-- mode=normal -->',1)[1].split('<!--',1)[0];block=re.sub(r'<[^>]*>',' ',block);block=html.unescape(block);rawrows.append(dict(url=u,html=text));chunks.append(block)
  raw=json.dumps(rawrows,ensure_ascii=False).encode();norm=unicodedata.normalize('NFKD',' '.join(chunks).lower()).encode('ascii','ignore').decode();norm=re.sub('[^a-z]+',' ',norm).strip();assert len(norm)>20000
  bid=1198000+vol;rp=G/f'books/PG{bid}.raw.txt';np=G/f'books/PG{bid}.txt';rp.write_bytes(raw);np.write_text(norm);books.append(dict(book=bid,language='Finnish',title=f'Tietosanakirja volume {vol}, pages31-42',url=url,raw=pin(rp),normalized=pin(np),source_type='Finnish reference book, OCR; internal numeric ID is not a Gutenberg ID'))
 for language,count,candidates in [('English',3,range(71400,71800))]:
  got=0
  for bid in candidates:
   if got==count:break
   if bid in ids:continue
   try:
    url=f'https://www.gutenberg.org/ebooks/{bid}.txt.utf-8';raw=urllib.request.urlopen(url,timeout=12).read();s=raw.decode('utf-8-sig');title=re.search(r'^Title:\s*(.+)$',s,re.M);lang=re.search(r'^Languages?:[ \t]*(.+)$',s,re.M)
    if not lang or language not in lang[1]:continue
    a=re.search(r'\*\*\* START OF .*?\*\*\*',s,re.I);z=re.search(r'\*\*\* END OF .*?\*\*\*',s,re.I);assert a and z
    norm=unicodedata.normalize('NFKD',s[a.end():z.start()].lower()).encode('ascii','ignore').decode();norm=re.sub('[^a-z]+',' ',norm).strip()
    if len(norm)<20000:continue
    rp=G/f'books/PG{bid}.raw.txt';np=G/f'books/PG{bid}.txt';rp.write_bytes(raw);np.write_text(norm);books.append(dict(book=bid,language=language,title=title[1].strip() if title else '?',url=url,raw=pin(rp),normalized=pin(np)));got+=1
   except Exception as e:attempts.append(dict(book=bid,error=str(e)))
  assert got==count,(language,got,attempts)
 fi=[b for b in books if b['language']=='Finnish'];en=[b for b in books if b['language']=='English'];order=[en[0],fi[0],en[1],fi[1],en[2],fi[2]]
 write(R/'SOURCES1198.json',dict(books=order,attempts=attempts))
 write(R/'RESERVATIONS1198.json',dict(before_plants=True,books=[b['book'] for b in order],roles=['gate_EN0','gate_FI0','gate_EN1','gate_FI1','order_training_EN','order_training_FI'],prior_metadata=audit,freshness='Not previously reserved in accessible administrative metadata; Freshness is conditional on accessible metadata. The discovery correction receipt records the two source-catalog metadata reads outside the requested reservation-only scope.',gate_seeds=list(range(1198400000,1198400004)),null_seeds=list(range(1198450000,1198450004)),power_seeds=list(range(1198500000,1198500002)),parent_seeds=list(range(1198300000,1198300004))))
 train=' '.join((ROOT/b['normalized']['path']).read_text() for b in (en[2],fi[2]));uni=collections.Counter(train);bi=collections.Counter(zip(train,train[1:]));order=sorted(range(27),key=lambda a:(-uni[ABC[a]],a));conditional={str(a):sorted(range(27),key=lambda b:(-bi[ABC[a],ABC[b]],-uni[ABC[b]],b)) for a in range(27)}
 write(R/'LETTER_ORDER1198.json',dict(before_tree_calls=True,training=[en[2],fi[2]],unigram_order=order,unigram_counts=[uni[c] for c in ABC],bigram_counts=[[bi[a,b] for b in ABC] for a in ABC],conditional_order=conditional,smoothing=1,rule='Add-one unigram for first letter, add-one conditional bigram thereafter. Descending cumulative log probability best-first, lexicographic alphabet indices for ties. Order never proves a rejection.'))

def main():
 clock('stage0_start');paths=['results/namefirst_1192_20261108/'+n+'.json' for n in ('DECODER_FREEZE1192','GATE_FREEZE1192','NAMING_RULE1192','READABILITY1192','OWNER_GATE1192')]
 paths+=['scripts/nf1192_solver.cpp','scripts/nf1192_driver.py','generated/nf1192/nf1192_solver','scripts/pp1191_solver.cpp','generated/pp1191/pp1191_solver','scripts/lp1180_model.py','scripts/m101_1175_models.py','scripts/m97_1149_models.py','scripts/ct1195_limit.py','results/lpfront_1188_20261108/DEV_INPUT_SEAL1188.json','results/marathon104_1193_20261108/BANK1193.jsonl']
 paths += ['results/cribtree_1195_20261108/'+n+'.json' for n in ('PINS1195','PILOT1195','SUPERVISOR_REPAIR1195','TREE_pilot_plant0','TREE_pilot_plant1')]
 pins=[pin(p) for p in paths];old=read(ROOT/paths[0]);assert old['model']==host('LP') and old['engine']=='A'
 for p in old['code']+[old['binary']]:assert pin(p['path'])==p
 (G/'independent.dylib').write_bytes((ROOT/'generated/pp1191/independent.dylib').read_bytes());(G/'lm27.npy').write_bytes((ROOT/'generated/nf1192/lm27.npy').read_bytes())
 write(R/'PINS1198.json',dict(start=START.isoformat(),deadline=DEADLINE.isoformat(),files=pins,packet_sha256_metadata_only=SHA,alphabet=ABC,framing=L,owned=['scripts/sp1198_*','generated/sp1198','results/cribtree_1198_20261108','notes/SIBPROP_20261108.md'],readonly_generated=['nf1192','pp1191','mf1188','lp1180'],eye_bytes_read=False))
 assert child('scripts/sp1198_stage0.py',['sources'],300,'sources')['reason']=='EXIT'
 fold();mapchecks();clock('stage0_complete');checkpoint('stage0 frozen decoder pins bilingual source reservations and letter order')
if __name__=='__main__':sources() if len(sys.argv)>1 else main()
