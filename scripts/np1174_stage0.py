from np1174_common import *
import urllib.request,unicodedata
clock('stage0_start');rows=[]
for mode,cap,mem,expect in [('small',20,1024**3,'EXIT'),('large',20,1024**3,'MEMORY'),('sleep',3,1024**3,'TIME')]:
 x=child('scripts/np1174_dummy.py',[mode],cap,'preflight_'+mode,mem);rows.append(dict(mode=mode,expected=expect,observed=x['reason'],passed=x['reason']==expect))
write(R/'PREFLIGHT1174.json',rows);assert all(x['passed'] for x in rows)
paths=[p for p in (G/'metadata_paths.txt').read_text().splitlines() if len(Path(p).parts)==3 and not any(v in p.lower() for v in ('1172','tf1172','toffcrib','1173','em1173','emsa'))]
prior=set();inventory=[]
def collect(x,k=''):
 if isinstance(x,dict):
  for a,v in x.items():collect(v,a.lower())
 elif isinstance(x,list):
  if any(v in k for v in ('book','used_ids','reserved_ids','candidate_ids','source_ids')):prior.update(v for v in x if isinstance(v,int))
  for v in x:collect(v,k)
 elif isinstance(x,int) and k in ('book','bid','book_id','gutenberg_id'):prior.add(x)
 elif isinstance(x,str):prior.update(map(int,re.findall(r'(?:/ebooks/|/epub/|\bPG|A27_)(\d{2,6})',x)))
for p in paths:
 raw=(ROOT/p).read_bytes()
 try:collect(json.loads(raw))
 except ValueError:continue
 inventory.append(pin(ROOT/p))
write(G/'reservation_inventory.json',dict(files=inventory,ids=sorted(prior)))
books=[];attempts=[]
for bid in range(30000,34000):
 if len(books)==8:break
 if bid in prior:continue
 try:
  url=f'https://www.gutenberg.org/ebooks/{bid}.txt.utf-8';raw=urllib.request.urlopen(url,timeout=12).read();s=raw.decode('utf-8-sig');lang=re.search(r'^Language:\s*(.+)$',s,re.M);title=re.search(r'^Title:\s*(.+)$',s,re.M)
  if not lang or lang.group(1).strip()!='English':continue
  a=re.search(r'\*\*\* START OF .*?\*\*\*',s,re.I);z=re.search(r'\*\*\* END OF .*?\*\*\*',s,re.I)
  if not(a and z):continue
  s=unicodedata.normalize('NFKD',s[a.end():z.start()].lower()).encode('ascii','ignore').decode();s=re.sub('[^a-z]+',' ',s).strip()
  if len(s)<30000:continue
  rp=G/f'books/PG{bid}.raw.txt';np=G/f'books/PG{bid}.txt';rp.write_bytes(raw);np.write_text(s);books.append(dict(book=bid,title=title.group(1).strip() if title else '?',url=url,raw=pin(rp),normalized=pin(np)));print('BOOK',bid,flush=True)
 except Exception as e:attempts.append(dict(book=bid,error=str(e)))
assert len(books)==8
write(R/'SOURCES1174.json',dict(books=books,attempts=attempts));write(R/'RESERVATIONS1174.json',dict(books=[x['book'] for x in books],inventory=pin(G/'reservation_inventory.json'),scope='Current committed administrative metadata; explicitly protected lanes excluded; uncommitted concurrent reservations unknown',plants=[1174100000,1174100001],nulls=[1174150000,1174150001],gate=list(range(1174400000,1174400004)),gate_null=list(range(1174450000,1174450004)),parent_null=list(range(1174300000,1174300004)),random=list(range(1174600000,1174600008))))
files=['notes/MARATHON100_20261107.md','scripts/m100_1169_models.py','scripts/m100_1169_named.py','scripts/m100_1169_common.py','scripts/m100_1169_limit.py','scripts/m100_1169_source.py','scripts/m97_1149_models.py','scripts/sd1151_common.py','results/marathon100_1169_20261107/PROPOSALS1169.json','results/marathon100_1169_20261107/NAMING_AMENDMENT1169.json','results/marathon100_1169_20261107/DECODE_PROBES1169.json','results/marathon100_1169_20261107/LADDER1169.json']
pins=[]
for p in files:
 raw=(ROOT/p).read_bytes();q=G/'pinned'/p;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(raw);pins.append(pin(ROOT/p))
write(R/'PINS1174.json',dict(start=START.isoformat(),deadline=DEADLINE.isoformat(),files=pins,owned=['scripts/np1174_*','generated/np1174','results/nameprop_1174_20261107','notes/NAMEPROP_20261107.md','notes/pending/step1174_IDEAS_ROWS.md'],workers=1,threads=1,child_rss_cap=6*1024**3))
(ROOT/'notes/NAMEPROP_20261107.md').write_text('# NAMEPROP — step 1174\n\nStart 2026-11-07 12:28:54 UTC; hard deadline 15:58:54 UTC. All elapsed time counts as awake on the owner-declared nonsleeping Mac. One numerical worker, one library thread, 6 GiB RSS cap per child. Stages 0–3 synthetic only.\n\nStage 0 pins inherited models and reserves eight public English books; resource preflights pass.\n')
clock('stage0_complete');checkpoint('stage0 model pins reservations and own-child preflight')
