import sys;sys.dont_write_bytecode=True
from cl1031_common import *
clock('stage0_start')
old=read(ROOT/'results/cl_census_anneal_1030_20261104/PINS1030.json');assets=[Path(x['path'])for x in old['files']]+[ROOT/'scripts/cl1030_roots.cpp',ROOT/'results/cl_census_anneal_1030_20261104/generated/root_engine',ROOT/'results/cl_census_anneal_1030_20261104/CENSUS_PROTOCOL1030.json',ROOT/'results/cl_census_anneal_1030_20261104/ANNEAL_BUILD1030.json',ROOT/'results/cl_census_anneal_1030_20261104/generated/anneal_engine',ROOT/'scripts/cl1030_anneal.cpp',ROOT/'scripts/cl1030_sources.py',ROOT/'scripts/tq1011_certificate.py',H19/'EYE_A27.json']
files=[]
for p in assets:
 x=pin(p);expected=next((v['sha256']for v in old['files']if v['path']==str(p)),None)
 if expected:assert x['sha256']==expected,('PIN_CHANGED',p)
 files.append(x)
f=read(ROOT/'results/language_naming_1013_20261104/EYE_RUN_FREEZE1013.json')
write(R/'PINS1031.json',dict(start_utc=START.isoformat(),files=files,eye_packet_sha256_from_committed_metadata=f['packet_sha256'],framing_metadata=pin(ROOT/'results/language_naming_1013_20261104/EYE_RUN_FREEZE1013.json'),eye_packet_read=False,menu_read=False,model='981 CL; A27; body reset; emit at3*a then CL pull update;151 crib letters; common unknown card naming'))
# Locate only finite committed metadata; never traverse scientific input containers.
ids=set();hashes=set();files=[];heads={};coverage=set();book_mentions=[];fields=[]
def scan(x,p):
 if isinstance(x,dict):
  for k,v in x.items():
   low=k.lower()
   if low in ['book','book_id','gutenberg_id','pg_id','pg','ebook_id'] and str(v).isdigit():
    ids.add(int(v))
    if 56400<=int(v)<=56408:book_mentions.append(dict(path=str(p),book=int(v),role=x.get('role'),seed=x.get('seed')))
   if low.endswith('ids') and any(z in low for z in ['used','reserved','book','source','gutenberg']):
    vs=v if isinstance(v,list)else list(v)if isinstance(v,dict)else[v];ids.update(int(z)for z in vs if str(z).isdigit());fields.append(dict(path=str(p),field=k))
   scan(v,p)
 elif isinstance(x,list):
  for v in x:scan(v,p)
 elif isinstance(x,str):
  if re.fullmatch('[0-9a-f]{64}',x):hashes.add(x)
  for pat in [r'gutenberg\.org/(?:ebooks|cache/epub)/(\d+)',r'\bpg(\d+)(?:[.\-/]|\b)']:ids.update(map(int,re.findall(pat,x)))
for c in [L1]+[ROOT.with_name('NoitaEyePuzzle-lane'+str(i))for i in range(2,16)]:
 if not(c/'.git').exists():continue
 heads[str(c)]=subprocess.check_output(['git','rev-parse','HEAD'],cwd=c,text=True).strip()
 tracked=subprocess.check_output(['git','ls-files','-z','results'],cwd=c,text=True).split('\0')
 candidates=[p for p in tracked if p.endswith('.json') and '/generated/'not in p and not any(z in p.lower()for z in ['jl964','longjob','long_job','/raw/','/truth/','/answers/']) and not p.startswith('results/cl_census_anneal_1031_')]
 allow={p for p in candidates if re.search('RESERV|SOURCE|BOOK|FRESHNESS|MODELS|CORPUS|FREEZE|PROTOCOL',Path(p).name,re.I)}
 safe=[p for p in candidates if not re.search('EYE|INPUT|PACKET|ANSWER|TRUTH|WITNESS|CALLS|FRAME|MENU',Path(p).name,re.I)]
 for k in range(0,len(safe),300):
  if not safe[k:k+300]:continue
  found=subprocess.run(['git','grep','--threads=1','-I','-l','-e','"used_ids"','-e','"reserved_or_used_book_ids"','--',*safe[k:k+300]],cwd=c,text=True,capture_output=True);assert found.returncode in [0,1];allow.update(found.stdout.splitlines())
 for rel in sorted(allow):
  p=c/rel
  if not p.exists():continue
  try:scan(read(p),p)
  except(ValueError,UnicodeError):continue
  files.append(pin(p))
  for n in [1004,*range(1006,1031)]:
   if re.search(r'(?<!\d)'+str(n)+r'(?!\d)',rel):coverage.add(n)
write(G/'reservation_inventory.json',dict(files=files,ids=sorted(ids),hashes=sorted(hashes),fields=fields,book_mentions=book_mentions))
# Metadata reservations do not generate plants. All non-reservation mentions are disclosed.
books=read(OLD/'RESERVATIONS1027.json')['books'][:4]
write(R/'RESERVATIONS1031.json',dict(status='AUDITED',heads=heads,manifests=len(files),explicit_fields=len(fields),coverage=sorted(coverage),missing_step_metadata=sorted({1004,*range(1006,1031)}-coverage),inventory=pin(G/'reservation_inventory.json'),reserved_gate_books=books,book_mentions=book_mentions,seeds='1031xxxxxx',eye_null_seeds='1031900000+4*j+i',freshness_rule='1027 gate-only reservations may transfer; any actual plant/use of these books makes them ineligible; fresh gate requires final audit',gate_plants_generated=0))
subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts/cl1031_roots.cpp'),'-o',str(G/'root_engine')],check=True)
subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts/clrt992_engine.cpp'),'-o',str(G/'independent992')],check=True)
write(R/'BUILD1031.json',dict(root_source=pin(ROOT/'scripts/cl1031_roots.cpp'),root_binary=pin(G/'root_engine'),independent_source=pin(ROOT/'scripts/clrt992_engine.cpp'),independent_binary=pin(G/'independent992'),threads=1,workers_max=2))
clock('stage0_complete',metadata=len(files),coverage=sorted(coverage))
