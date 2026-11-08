from mf1188_common import *
import urllib.request, unicodedata
def sources():
 # Administrative metadata only; concurrent scientific output paths are excluded before reads.
 paths=subprocess.check_output(['git','ls-files','--','results/*/RESERVATIONS*.json','results/*/RESERVATION*.json','results/*/SOURCES*.json'],text=True).splitlines()
 paths=[p for p in paths if len(Path(p).parts)==3 and not any(s in p for s in ('1186','1187','cd1186','coldecay','m103_1187','marathon103'))]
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
 for bid in range(75800,76000):
  if len(books)==8:break
  if bid in ids:continue
  try:
   url=f'https://www.gutenberg.org/ebooks/{bid}.txt.utf-8';raw=urllib.request.urlopen(url,timeout=12).read();s=raw.decode('utf-8-sig');title=re.search(r'^Title:\s*(.+)$',s,re.M);lang=re.search(r'^Language:\s*(.+)$',s,re.M)
   if not lang or lang[1].strip()!='English':continue
   title=title[1].strip() if title else '?'
   if any(t in title.lower() for t in ('poem','verse','dictionary','catalogue','drama')):continue
   a=re.search(r'\*\*\* START OF .*?\*\*\*',s,re.I);z=re.search(r'\*\*\* END OF .*?\*\*\*',s,re.I);assert a and z
   norm=unicodedata.normalize('NFKD',s[a.end():z.start()].lower()).encode('ascii','ignore').decode();norm=re.sub('[^a-z]+',' ',norm).strip()
   if len(norm)<20000:continue
   rp=G/f'books/PG{bid}.raw.txt';np=G/f'books/PG{bid}.txt';rp.write_bytes(raw);np.write_text(norm);books.append(dict(book=bid,title=title,url=url,raw=pin(rp),normalized=pin(np)));print('BOOK',bid,title,flush=True)
  except Exception as e:attempts.append(dict(book=bid,error=str(e)))
 assert len(books)==8,(books,attempts)
 write(R/'SOURCES1188.json',dict(books=books,attempts=attempts));write(R/'RESERVATIONS1188.json',dict(before_plants=True,books=[b['book'] for b in books],hashes=[b['normalized']['sha256'] for b in books],prior_metadata=audit,dev_plants=list(range(1188100000,1188100004)),dev_nulls=list(range(1188150000,1188150004)),fresh_ladder_plants=list(range(1188200000,1188200004)),fresh_ladder_nulls=list(range(1188250000,1188250004)),gate_plants=list(range(1188400000,1188400004)),gate_nulls=list(range(1188450000,1188450004)),parent_nulls=list(range(1188300000,1188300004)),random_start=1188600000,protected='No lane2/3 scientific output read. Freshness conditional on accessible nonprotected administrative reservations.'))
def main():
 clock('stage0_start');pins=[];checks=[]
 for name in ('DECODER_FREEZE1184','FREEZE1184'):
  p=ROOT/f'results/binact_1184_20261107/{name}.json';pins.append(pin(p));x=read(p)
  for ent in x['code']+[x['binary']]:
   actual=pin(ent['path']);assert actual==ent,(actual,ent);checks.append(actual)
 for p in ('scripts/lp1180_model.py','scripts/lp1180_solver.cpp','scripts/m101_1175_limit.py','scripts/bk1184_solver.cpp','generated/bk1184/bk1184_solver'):
  pins.append(pin(p))
 write(R/'PINS1188.json',dict(start=START.isoformat(),deadline=DEADLINE.isoformat(),files=pins,historical_checks=checks,packet_sha256_metadata_only=SHA,controls=read(ROOT/'results/binact_1184_20261107/FREEZE1184.json')['controls'],reset_rule='At zero-based t49 (50th cell), overwrite phase with (49-ALIGN[b])mod13 before emitting under public post49 body chart. The phase before this overwrite is discarded and unconstrained. Known P13, rank0,u1,e5,offset0, ALIGN and charts; hidden reusable h[a] in {0,1}, step1+h[a], plaintext and shared83symbol naming. Prefix phase is not public; later suffix phase depends on hidden letters/h.',owned=['scripts/mf1188_*','generated/mf1188','results/lpfront_1188_20261108','notes/LPFRONT_20261108.md','notes/IDEAS.md','README.md','data/research-map.json','research-map.html'],protected='No1186/1187scientific reads. Eye hash metadata only; packet untouched untilFREEZE1188.'))
 rows=[]
 for script,args,cap,mem,want in [('scripts/m101_1175_dummy_exact.py',[],20,1024**3,'EXIT'),('scripts/m101_1175_dummy.py',['large'],20,1024**3,'MEMORY'),('scripts/m101_1175_dummy.py',['sleep'],3,1024**3,'TIME')]:
  r=child(script,args,cap,'preflight_'+want,mem);assert r['reason']==want;rows.append(r)
 write(R/'PREFLIGHT1188.json',dict(passed=True,rows=rows));r=child('scripts/mf1188_stage0.py',['sources'],400,'sources');assert r['reason']=='EXIT'
 fold();mapchecks();clock('stage0_complete');checkpoint('stage0 prior pins reset contract fresh reservations and own-child preflight')
if __name__=='__main__':sources() if len(sys.argv)>1 else main()
