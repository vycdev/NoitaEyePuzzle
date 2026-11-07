from lp1180_common import *
import urllib.request,unicodedata

def sources():
 # Only administrative reservation/source files; forbidden lane output paths excluded before content reads.
 paths=subprocess.check_output(['git','ls-files','--','results/*/RESERVATIONS*.json','results/*/RESERVATION*.json','results/*/SOURCES*.json'],text=True).splitlines()
 paths=[p for p in paths if len(Path(p).parts)==3 and re.match(r'(RESERVATION|SOURCES).*\.json$',Path(p).name) and not any(t in p for t in ('polegate_1178','pg1178','formgate_1179','fg1179'))]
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
  raw=subprocess.check_output(['git','show','origin/main:'+p]);collect(json.loads(raw));audit.append(dict(path=p,sha256=hashlib.sha256(raw).hexdigest()))
 books=[];attempts=[]
 for bid in range(75500,75650):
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
 write(R/'SOURCES1180.json',dict(books=books,attempts=attempts));write(R/'RESERVATIONS1180.json',dict(before_plants=True,books=[b['book'] for b in books],hashes=[b['normalized']['sha256'] for b in books],prior_metadata=audit,plants=list(range(1180100000,1180100002)),nulls=list(range(1180150000,1180150002)),gate_plants=list(range(1180400000,1180400004)),gate_nulls=list(range(1180450000,1180450004)),AF_gate_plants=list(range(1180410000,1180410004)),AF_gate_nulls=list(range(1180460000,1180460004)),parent_nulls=list(range(1180300000,1180300004)),random_start=1180600000,development=1180200000,protected='No pg1178/polegate1178/fg1179/formgate1179 outputs read.'))
def main():
 clock('stage0_start');pins=[]
 for name in ('DECODER_FREEZE1176','FREEZE1176'):
  f=ROOT/f'results/phasewide_1176_20261107/{name}.json';x=read(f);pins.append(pin(f))
  for p in x['code']:assert pin(p['path'])==p;pins.append(p)
  if x.get('binary'):assert pin(x['binary']['path'])==x['binary'];pins.append(x['binary'])
 write(R/'PINS1180.json',dict(start=START.isoformat(),deadline=DEADLINE.isoformat(),files=pins,packet_sha256=SHA,packet='933/959 public framing, c0 dropped,1027cells; bytes not opened until FREEZE1180',historical_pins_verified=True,owned=['scripts/lp1180_*','generated/lp1180','results/letterphase_1180_20261107','notes/LETTERPHASE_20261107.md','notes/IDEAS.md','README.md','data/research-map.json','research-map.html']))
 rows=[]
 for script,args,cap,mem,want in [('scripts/m101_1175_dummy_exact.py',[],20,1024**3,'EXIT'),('scripts/m101_1175_dummy.py',['large'],20,1024**3,'MEMORY'),('scripts/m101_1175_dummy.py',['sleep'],3,1024**3,'TIME')]:
  r=child(script,args,cap,'preflight_'+want,mem);assert r['reason']==want;rows.append(r)
 write(R/'PREFLIGHT1180.json',dict(passed=True,rows=rows));r=child('scripts/lp1180_stage0.py',['sources'],600,'sources');assert r['reason']=='EXIT'
 fold();mapchecks();clock('stage0_complete');checkpoint('stage0 pins reservations supervisor controls and pending ledger folds')
if __name__=='__main__':sources() if len(sys.argv)>1 else main()
