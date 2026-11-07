from rt1171_common import *
import urllib.request
clock('stage0_start')
write(R/'CLEANROOM1171.json',dict(status='ACTIVE',start=START.isoformat(),allowed=['notes/TC2DEC_20261107.md','notes/TCPATH_20261107.md','COUNT1152','scripts/tc2_1165_models.py and pure encrypter helpers','scripts/tp1168_limit.py','six1165 reduced input/answer files','1168 exposed development plant files'],closed_until_pushed='DECODER_FREEZE1171',forbidden_sources=['tc2_1165_e1.cpp','tc2_1165_cnf*.py','tc2_1165_links*.py','tp1168 solver/propagator source'],never_access=['scratch/finnish_language_fixture_private.json','em1170 / emdec_1170_*','m100_1169 / marathon100_1169_*','long-job copy','results/longjob/generated/'],independent_designs=['letter-ordered exact chronological explicit decks','score-guided action local search plus exact certificate']))
paths=['notes/TC2DEC_20261107.md','notes/TCPATH_20261107.md','results/k0count_1152_20261106/COUNT1152.json','scripts/tc2_1165_models.py','scripts/tc2_1165_common.py','scripts/kc1152_models.py','scripts/tp1168_limit.py','scripts/rt1171_limit.py','scripts/m74g_1014_v3.py','results/small_key_longjob_20261102/READABILITY_V3.md']
pins=[pin(ROOT/p) for p in paths]
assert pins[-1]['sha256']=='cc6867808a675554dfbcc516044727363b94fe4041ea63567a3fab7da863dd69'
write(R/'PINS1171.json',dict(pins=pins,model='COUNT1152 TC2, identity T0/reset,3a,emit then rotate then canonical zero/two swaps,exact no-double,free naming',safety='No Eye payload imported'))
rows=[]
for tag,arg,cap,lim,expect in [('normal200','200',8,1024**3,None),('memory1152','1152',10,1024**3,'MEMORY'),('time3','sleep',3,1024**3,'TIME')]:
 env=dict(os.environ,TC2_1165_MEMORY=str(lim))
 log=G/'tmp'/f'preflight_{tag}.log';out=R/f'MONITOR_{tag}1171.json'
 with log.open('w') as f:p=subprocess.run([sys.executable,str(ROOT/'scripts/rt1171_limit.py'),str(cap),str(out),str(ROOT/'scripts/rt1171_dummy.py'),arg],env=env,stdout=f,stderr=subprocess.STDOUT)
 r=read(out);assert r['reason']==expect and r['reaped'];rows.append(r)
write(R/'MONITOR_PREFLIGHT1171.json',dict(status='PASS',cases=rows,uses_setrlimit=False,process_inventory=False))
clock('reservation_scan')
raw=subprocess.check_output(['git','rev-list','--all','--objects'],text=True)
blocked=lambda p:any(s in p.lower() for s in ('em1170','emdec_1170','m100_1169','marathon100_1169','longjob','long_job'))
blobs={}
for line in raw.splitlines():
 bits=line.split(' ',1)
 if len(bits)==2:
  sha,p=bits
  if p.startswith('results/') and p.lower().endswith('.json') and 'reserv' in p.lower() and not blocked(p):blobs[sha]=p
ids=set();hashes=set();inventory=[]
for sha,p in sorted(blobs.items()):
 b=subprocess.check_output(['git','cat-file','blob',sha]);txt=b.decode('utf-8');
 try:x=json.loads(txt)
 except ValueError:continue
 def walk(v):
  if isinstance(v,dict):
   for z in v.values():walk(z)
  elif isinstance(v,list):
   for z in v:walk(z)
  elif isinstance(v,int) and 0<v<100000:ids.add(v)
  elif isinstance(v,str):
   hashes.update(re.findall(r'\b[0-9a-f]{64}\b',v));ids.update(int(m) for m in re.findall(r'(?:epub/|pg)(\d+)',v))
 walk(x);inventory.append(dict(blob=sha,path=p))
write(G/'reservation_inventory.json',dict(blobs=inventory,ids=sorted(ids),hashes=sorted(hashes)))
books=[];rejected=[]
for bid in range(31000,31100):
 if bid in ids:continue
 url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt'
 try:
  b=urllib.request.urlopen(url,timeout=25).read();s=b.decode('utf-8-sig');title=re.search(r'^Title: (.*)',s,re.M).group(1).strip();lang=re.search(r'^Language: (.*)',s,re.M).group(1).strip()
  if lang!='English' or any(w in title.lower() for w in ('poem','verse','poet','sonnet','play','drama','comedy','tragedy')):raise ValueError('not English prose')
  body=s.split('*** START OF',1)[1].split('***',1)[1].split('*** END OF',1)[0]
  norm=re.sub('[^a-z]+',' ',body.lower()).strip();collapse=re.sub(r'(.)\1+',r'\1',norm)
  hs=[hashlib.sha256(z).hexdigest() for z in (b,norm.encode(),collapse.encode())]
  if len(collapse)<25000 or set(hs)&hashes:raise ValueError('short or reserved hash')
  (G/f'books/pg{bid}.txt').write_bytes(b);(G/f'books/text{bid}.txt').write_text(collapse)
  books.append(dict(book=bid,title=title,url=url,characters=len(collapse),raw_sha256=hs[0],normalized_sha256=hs[1],collapsed_sha256=hs[2]));print('RESERVE',bid,title,flush=True)
  if len(books)==6:break
 except Exception as e:rejected.append(dict(book=bid,reason=str(e)))
assert len(books)==6
write(R/'RESERVATIONS1171.json',dict(status='RESERVED_BEFORE_FRESH_PLANTS',books=books,reserved_ids=[b['book']for b in books],roles=dict(ladder=[b['book']for b in books[:2]],gate=[b['book']for b in books[2:]]),plant_seeds=[1171100000,1171100001],null_seeds=[1171150000,1171150001],gate_seeds=list(range(1171400000,1171400004)),gate_null_seeds=list(range(1171450000,1171450004)),development_seeds=[1168100000,1168100001],inventory=pin(G/'reservation_inventory.json'),safe_committed_blobs=len(inventory),excluded='Explicit forbidden task namespaces and long-job names excluded before opening; unavailable in-flight reservations cannot be audited',origin=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),rejected=rejected))
clock('stage0_complete')
