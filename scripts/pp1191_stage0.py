from pp1191_common import *
import urllib.request, unicodedata
def sources():
 # Administrative metadata only; concurrent scientific output paths are excluded before reads.
 paths=subprocess.check_output(['git','ls-files','--','results/*/RESERVATIONS*.json','results/*/RESERVATION*.json','results/*/SOURCES*.json'],text=True).splitlines()
 paths=[p for p in paths if len(Path(p).parts)==3 and not any(s in p for s in ('1189','1190','jf1190','jointfit','mg1189','m1gate'))]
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
 for bid in range(70000,75500):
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
 write(R/'SOURCES1191.json',dict(books=books,attempts=attempts));write(R/'RESERVATIONS1191.json',dict(before_plants=True,books=[b['book'] for b in books],hashes=[b['normalized']['sha256'] for b in books],prior_metadata=audit,spare_dev_plants=list(range(1191100000,1191100002)),spare_dev_nulls=list(range(1191150000,1191150002)),gate_plants=list(range(1191400000,1191400004)),gate_nulls=list(range(1191450000,1191450004)),parent_nulls=list(range(1191300000,1191300004)),random_start=1191600000,protected='No lane2/3 scientific output read. Freshness conditional on accessible nonprotected administrative reservations.'))

def main():
 clock('stage0_start');pins=[];checks=[]
 for folder,name in [('binact_1184_20261107','DECODER_FREEZE1184'),('binact_1184_20261107','FREEZE1184')]:
  p=ROOT/f'results/{folder}/{name}.json';pins.append(pin(p));x=read(p)
  for ent in x['code']+[x['binary']]:
   actual=pin(ent['path']);assert actual==ent,(actual,ent);checks.append(actual)
 for p in ['scripts/bk1184_solver.cpp','generated/bk1184/bk1184_solver','scripts/mf1188_solver.cpp','generated/mf1188/mf1188_solver','scripts/mf1188_probe.cpp','generated/mf1188/mf1188_probe','scripts/mf1188_driver.py','scripts/mf1188_bounds.py','scripts/lp1180_model.py','scripts/m101_1175_models.py','scripts/m97_1149_models.py','scripts/m101_1175_limit.py']:
  pins.append(pin(p))
 for name in ['DEV_INPUT_SEAL1188','TERNARY_INPUT_SEAL1188']:
  p=ROOT/f'results/lpfront_1188_20261108/{name}.json';pins.append(pin(p));x=read(p)
  for row in x['packets']:
   packet=row.get('packet',row)
   for ent in [packet['answer'],packet['input']]+([row['null']] if 'null' in row else []):
    actual=pin(ent['path']);assert actual==ent,(actual,ent);checks.append(actual)
 for name in ['DEV_LADDER1188','TERNARY_LADDER1188','LOOKAHEAD_FREEZE1188','PROBE_CONTROLS1188','PINS1188']:
  pins.append(pin(ROOT/f'results/lpfront_1188_20261108/{name}.json'))
 write(R/'PINS1191.json',dict(start=START.isoformat(),deadline=DEADLINE.isoformat(),files=pins,historical_checks=checks,packet_sha256_metadata_only=SHA,controls=read(ROOT/'results/binact_1184_20261107/FREEZE1184.json')['controls'],protected='No jf1190/jointfit1190 or mg1189/m1gate1189 scientific paths. Only named pending ledger handoffs eligible for byte-exact folding.'))
 rows=[]
 for script,args,cap,mem,want in [('scripts/m101_1175_dummy_exact.py',[],20,1024**3,'EXIT'),('scripts/m101_1175_dummy.py',['large'],20,1024**3,'MEMORY'),('scripts/m101_1175_dummy.py',['sleep'],3,1024**3,'TIME')]:
  r=child(script,args,cap,'preflight_'+want,mem);assert r['reason']==want;rows.append(r)
 write(R/'PREFLIGHT1191.json',dict(passed=True,rows=rows))
 assert child('scripts/pp1191_stage0.py',['sources'],400,'sources')['reason']=='EXIT'
 fold();mapchecks();clock('stage0_complete');checkpoint('stage0 pins synthetic packet reuse reservations and libproc preflight')
if __name__=='__main__':sources() if len(sys.argv)>1 else main()
