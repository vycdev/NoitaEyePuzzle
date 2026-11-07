from bk1184_common import *
import urllib.request, unicodedata
def sources():
 # Administrative metadata only; concurrent scientific output paths are excluded before reads.
 paths=subprocess.check_output(['git','ls-files','--','results/*/RESERVATIONS*.json','results/*/RESERVATION*.json','results/*/SOURCES*.json'],text=True).splitlines()
 paths=[p for p in paths if len(Path(p).parts)==3 and not any(s in p for s in ('1182','1183','flexsolve','colbeam','fs1182','cb1183'))]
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
 for bid in range(75600,75760):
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
 write(R/'SOURCES1184.json',dict(books=books,attempts=attempts));write(R/'RESERVATIONS1184.json',dict(before_plants=True,books=[b['book'] for b in books],hashes=[b['normalized']['sha256'] for b in books],prior_metadata=audit,dev_plants=list(range(1184100000,1184100004)),dev_nulls=list(range(1184150000,1184150004)),gate_plants=list(range(1184400000,1184400004)),gate_nulls=list(range(1184450000,1184450004)),parent_nulls=list(range(1184300000,1184300004)),random_start=1184600000,protected='No lane2/3 scientific output read. Freshness conditional on accessible nonprotected administrative reservations.'))
def main():
 clock('stage0_start');pins=[];checks=[]
 for name in ('DECODER_FREEZE1180','FREEZE1180'):
  p=ROOT/f'results/letterphase_1180_20261107/{name}.json';pins.append(pin(p));x=read(p)
  for ent in x.get('inherited_code',[])+x.get('binaries',[])+(x.get('code',[]) if isinstance(x.get('code'),list) else [x['code']]):
   actual=pin(ent['path']);assert actual==ent,(actual,ent);checks.append(actual)
 for p in ('results/kclass_1106_20261106/KCLASS1106.json','scripts/kc1106_model.py','scripts/pd1086_models.py','scripts/pd1086_source.py','scripts/m101_1175_limit.py'):
  pins.append(pin(p))
 old=read(ROOT/'results/kclass_1106_20261106/POWER_K2_1106.json');comparison=[dict(host=r['recipe'],plants=[{k:c['call'].get(k) for k in ('branches','conflicts','h_nonsingleton','status')} for c in r['calls'] if c['kind']=='plant']) for r in old['rows']]
 write(R/'PINS1184.json',dict(start=START.isoformat(),deadline=DEADLINE.isoformat(),files=pins,historical_checks=checks,packet_sha256_metadata_only=SHA,hosts=['LP','TOPDECK'],host_reason='All five K2 plants capped. No certified closeness metric exists. Choose TOPDECK by largest mean explored branches at equal120s (3040396), a throughput tie-break only, not evidence of solution proximity; K2 historical label PLANT_FAIL, K3 PRICE_WALL.',historical_comparison=comparison,owned=['scripts/bk1184_*','generated/bk1184','results/binact_1184_20261107','notes/BINACT_20261107.md','notes/IDEAS.md','README.md','data/research-map.json','research-map.html']))
 rows=[]
 for script,args,cap,mem,want in [('scripts/m101_1175_dummy_exact.py',[],20,1024**3,'EXIT'),('scripts/m101_1175_dummy.py',['large'],20,1024**3,'MEMORY'),('scripts/m101_1175_dummy.py',['sleep'],3,1024**3,'TIME')]:
  r=child(script,args,cap,'preflight_'+want,mem);assert r['reason']==want;rows.append(r)
 write(R/'PREFLIGHT1184.json',dict(passed=True,rows=rows));r=child('scripts/bk1184_stage0.py',['sources'],400,'sources');assert r['reason']=='EXIT'
 fold();mapchecks();clock('stage0_complete');checkpoint('stage0 frozen pins reservations resource preflight and ledger handoffs')
if __name__=='__main__':sources() if len(sys.argv)>1 else main()
