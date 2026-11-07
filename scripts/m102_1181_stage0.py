"""Explicit administrative reservation basenames only; no payload traversal."""
from m102_1181_common import *
import urllib.request,unicodedata

def sources():
 paths=subprocess.check_output(['git','ls-tree','-r','--name-only','origin/main','results'],text=True).splitlines()
 paths=[p for p in paths if re.fullmatch(r'(?:RESERVATIONS?|RESERVE)[_0-9A-Za-z-]*\.json',Path(p).name,re.I)]
 ids=set();audit=[]
 def collect(x,k=''):
  if isinstance(x,dict):
   for a,b in x.items():collect(b,a.lower())
  elif isinstance(x,list):
   if any(t in k for t in ('books','ids')):ids.update(v for v in x if isinstance(v,int))
   for v in x:collect(v,k)
  elif isinstance(x,int) and k in ('book','book_id','bid','gutenberg_id'):ids.add(x)
  elif isinstance(x,str):ids.update(map(int,re.findall(r'(?:/ebooks/|/epub/|\bPG|A27_)(\d{2,6})',x)))
 for p in paths:
  raw=subprocess.check_output(['git','show','origin/main:'+p]);collect(json.loads(raw));audit.append(dict(path=p,sha256=hashlib.sha256(raw).hexdigest()))
 books=[];attempts=[]
 for bid in range(75100,75700):
  if len(books)==4:break
  if bid in ids:continue
  if (dt.datetime.now(dt.timezone.utc)-START).total_seconds()>780:break
  url=f'https://www.gutenberg.org/ebooks/{bid}.txt.utf-8'
  try:
   raw=urllib.request.urlopen(url,timeout=8).read();s=raw.decode('utf-8-sig');title=re.search(r'^Title:\s*(.+)$',s,re.M);lang=re.search(r'^Language:\s*(.+)$',s,re.M)
   title=title[1].strip() if title else '?';lang=lang[1].strip() if lang else '?'
   if lang!='English' or any(t in title.lower() for t in ('poem','verse','dictionary','catalogue','drama')):continue
   a=re.search(r'\*\*\* START OF .*?\*\*\*',s,re.I);z=re.search(r'\*\*\* END OF .*?\*\*\*',s,re.I);assert a and z
   norm=unicodedata.normalize('NFKD',s[a.end():z.start()].lower()).encode('ascii','ignore').decode();norm=re.sub('[^a-z]+',' ',norm).strip()
   if len(norm)<20000:continue
   rp=G/f'books/PG{bid}.raw.txt';np=G/f'books/PG{bid}.txt';rp.write_bytes(raw);np.write_text(norm);books.append(dict(book=bid,title=title,language=lang,url=url,raw=pin(rp),normalized=pin(np)));print('BOOK',bid,title,flush=True)
  except Exception as e:attempts.append(dict(book=bid,error=str(e)))
 write(R/'SOURCES1181.json',dict(books=books,attempts=attempts,required=4,complete=len(books)==4))
 write(R/'RESERVATIONS1181.json',dict(books=[b['book'] for b in books],prior_metadata=audit,prior_ids=sorted(ids),selector='basename fullmatch (RESERVATIONS?|RESERVE)[_0-9A-Za-z-]*.json; never preservation or incidental substring',plants=[1181100000,1181199999],nulls=[1181150000,1181199999],gate_plants=[1181400000,1181449999],gate_nulls=[1181450000,1181499999],eye_parent_nulls=list(range(1181300000,1181300004)),random_start=1181600000,before_plants=True))
 assert len(books)==4

def main():
 clock('stage0_start');rows=[]
 for script,args,cap,mem,want in [('m102_1181_dummy_exact.py',[],20,1024**3,'EXIT'),('m102_1181_dummy.py',['large'],20,1024**3,'MEMORY'),('m102_1181_dummy.py',['sleep'],3,1024**3,'TIME')]:
  row=child('scripts/'+script,args,cap,'preflight_'+want,mem);rows.append(row);assert row['reason']==want
 write(R/'PREFLIGHT1181.json',dict(passed=True,rows=rows,monitor='own direct PID libproc, wait4, no ps/top; timed foreground child',max_workers=1,threads=1))
 row=child('scripts/m102_1181_stage0.py',['sources'],600,'sources');assert row['reason']=='EXIT'
 paths=['AGENTS.md','notes/IDEAS.md','data/research-map.json','scripts/m101_1175_decoder.py','scripts/np1174_native.cpp','scripts/m101_1175_limit.py','scripts/m101_1175_measure.py','scripts/rt1065_screen.py','scripts/rt1065_native.cpp','scripts/m61_core751.cpp','scripts/cc1071_rule.py','results/copy_cores_1071_20261105/CERTRULE1071.json','results/marathon100_1169_20261107/COPYCORE_PROTOCOL1169.json','results/marathon100_1169_20261107/COPYCORE_PILOT1169.json']
 pins=[pin(p) for p in paths]
 write(R/'PINS1181.json',dict(start=START.isoformat(),deadline=DEADLINE.isoformat(),files=pins,framed_packet_sha256=PACKET_SHA,Eye_imports=0,owned=['scripts/m102_1181_*','generated/m102_1181','results/marathon102_1181_20261107','notes/MARATHON102_20261107.md','notes/pending/step1181_IDEAS_ROWS.md']))
 (ROOT/'notes/MARATHON102_20261107.md').write_text('# MARATHON102 — step1181, lane2\n\nStart **2026-11-07T17:51:15Z**; hard deadline **2026-11-07T21:21:15Z**. All elapsed seconds count as awake on the owner-declared nonsleeping Mac. One numerical worker, one library thread; each solver child capped at6GiB. Eye input remains closed until a pushed FREEZE1181 and a passed owner gate.\n\nStage0: exact200MiB, intentional memory kill and intentional time kill preflights pass. Four fresh public books are reserved using only explicit reservation/reserve basenames. No shared ledger/map files are edited.\n')
 clock('stage0_complete');checkpoint('stage0 pins reservations resource preflight')
if __name__=='__main__':sources() if len(sys.argv)>1 else main()
