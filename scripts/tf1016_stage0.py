"""Pin public puzzle assets, replay historical controls, reserve fresh books."""
from tf1016_common import *
from tf1016_packet import parse_input,witnesses
from tf1016_physical import replay
import shutil,urllib.request
OLD=ROOT/'results/marathon74_1012_20261104'
LANE1=Path('/Users/vycdev/code/NoitaEyePuzzle')

def metadata():
 names=subprocess.check_output(['git','ls-files','results','data/reference_texts'],text=True).splitlines();used=set();hashes=set();rows=[]
 def walk(z,key='',trail=()):
  if isinstance(z,dict):
   for k,v in z.items():walk(v,k.lower(),trail+(key,))
  elif isinstance(z,list):
   excluded=any(any(t in k for t in ['candidate','excluded','rejected','catalog'])for k in trail+(key,))
   if not excluded and any('reserv'in k or k in {'books','book_ids','source_books','used_books','used_ids','reserved_ids'}for k in trail+(key,)):
    used.update(int(v)for v in z if(type(v)is int or isinstance(v,str)and v.isdigit())and 10<int(v)<100000)
   for v in z:walk(v,key,trail)
  elif key in {'book','bid','book_id','gutenberg_id','pg_id','ebook_id'}and(type(z)is int or isinstance(z,str)and z.isdigit()):used.add(int(z))
  elif isinstance(z,str):hashes.update(re.findall(r'\b[a-f0-9]{64}\b',z))
 for name in names:
  p=ROOT/name;bn=p.name
  if '/generated/'in name or any(t in name.lower()for t in ['jl964','longjob','long_job']):continue
  if not re.search(r'pin|source|book|reserv|manifest|freshness|baseline|freeze|^gate\d',bn,re.I):continue
  if re.search(r'output|witness|recount|result|eye',bn,re.I)or p.suffix not in ['.json','.jsonl','.md']:continue
  txt=p.read_text(errors='replace');before=set(used)
  try:
   if p.suffix=='.jsonl':
    for line in txt.splitlines():walk(json.loads(line))
   else:walk(json.loads(txt))
  except ValueError:used.update(map(int,re.findall(r'(?i)\bPG\s*[_-]?(\d{1,6})\b',txt)))
  hashes.update(re.findall(r'\b[a-f0-9]{64}\b',txt));rows.append(dict(path=name,sha256=sha(p),new_book_ids=sorted(used-before)))
 used.update(b['book']for b in read(OLD/'POWER_BOOKS1012.json')['books'])
 write(G/'RESERVATION_METADATA1016.json',rows)
 return used,hashes,rows

def main():
 clock('stage0_before');build=read(ROOT/'results/tolerant_gate98_1011_20261104/BUILD1011.json');pins=[]
 for name,expected in [('engine',build['binary_sha256']),('null1011.dylib',build['null_binary_sha256'])]:
  p=LANE1/'results/tolerant_gate98_1011_20261104/generated'/name;assert sha(p)==expected
  dst=G/('null1016.dylib'if name.startswith('null')else name);shutil.copy2(p,dst);pins.append(dict(source=str(p),owned=str(dst.relative_to(ROOT)),sha256=expected))
 assert sha(ROOT/'scripts/jb1008_engine.cpp')==build['engine_sha256']
 for tab in build['tables']:
  n=f'{tab["A"]}_M61_A4.actions';p=LANE1/'results/tolerant_gate98_1011_20261104/generated/tables'/n;assert sha(p)==tab['sha256'];shutil.copy2(p,G/'tables'/n)
 freeze=read(OLD/'MENU_FREEZE1012.json')
 for m in freeze['menus']:
  n=f'menu_{m["family"]}_A{m["A"]}.json';p=OLD/'generated'/n;assert sha(p)==m['sha256'];shutil.copy2(p,G/n)
 # Replay the saved1011 truth with exact input bytes and all nonclock outputs.
 n='GATE_A27_p0_m0655';base=LANE1/'results/tolerant_gate98_1011_20261104/generated'
 ip=base/'inputs'/(n+'.in');op=base/'outputs'/(n+'.jsonl');d=parse_input(ip);out=G/'outputs/REPLAY1011.jsonl';shutil.copy2(ip,G/'inputs/REPLAY1011.in')
 with ip.open()as fi,out.open('w')as fo:subprocess.run([str(G/'engine'),str(G/'tables/27_M61_A4.actions')],stdin=fi,stdout=fo,check=True,timeout=75)
 a=[json.loads(s)for s in op.read_text().splitlines()];b=[json.loads(s)for s in out.read_text().splitlines()];assert [{k:v for k,v in z.items()if not k.endswith("seconds")}for z in a]==[{k:v for k,v in z.items()if not k.endswith("seconds")}for z in b]
 assert {k:v for k,v in a[-1].items()if not k.endswith('seconds')}=={k:v for k,v in b[-1].items()if not k.endswith('seconds')}
 for h in witnesses(out):assert replay('M61_A4',h['w'],h['q'],h['text'],d['ct'],27)==1027
 reps=[dict(stage=1011,name=n,input_sha256=sha(ip),historical_output_sha256=sha(op),output_sha256=sha(out),exact_nonclock=True,keys=len(witnesses(out)))]
 # 1014 stage0 replay is the preserved A27 power truth of the same exact consumer.
 base=ROOT/'results/marathon74_gates_1014_20261104/generated';ip=base/'inputs/REPLAY1014.in';op=base/'outputs/REPLAY1014.jsonl';out=G/'outputs/REPLAY1014.jsonl';shutil.copy2(ip,G/'inputs/REPLAY1014.in')
 shutil.copy2(base/'engine27',G/'exact_engine27')
 with ip.open()as fi,out.open('w')as fo:subprocess.run([str(G/'exact_engine27'),str(G/'tables/27_M61_A4.actions')],stdin=fi,stdout=fo,check=True,timeout=75)
 a=[json.loads(s)for s in op.read_text().splitlines()];b=[json.loads(s)for s in out.read_text().splitlines()];assert [{k:v for k,v in z.items()if not k.endswith("seconds")}for z in a]==[{k:v for k,v in z.items()if not k.endswith("seconds")}for z in b]
 assert {k:v for k,v in a[-1].items()if not k.endswith('seconds')}=={k:v for k,v in b[-1].items()if not k.endswith('seconds')}
 reps.append(dict(stage=1014,input_sha256=sha(ip),historical_output_sha256=sha(op),output_sha256=sha(out),exact_nonclock=True,keys=sum('q'in h for h in b)))
 write(R/'REPLAY1016.json',dict(passed=True,replays=reps,gate_credit=False))
 files=['scripts/tq1011_certificate.py','results/tolerant_gate98_1011_20261104/GATE1011.json','results/marathon74_1012_20261104/MENU_FREEZE1012.json','results/marathon74_1012_20261104/GATE1012.md','scripts/jb1008_engine.cpp']
 write(R/'PINS1016.json',dict(start_utc=START.isoformat(),source_head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),build1011=build,assets=pins,files={n:sha(ROOT/n)for n in files},packet_sha256='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08',packet_read=False))
 used,hashes,rows=metadata();books=[];catalogs=[]
 for A,url in [(27,'https://www.gutenberg.org/ebooks/subject/2514?sort_order=release_date'),(30,'https://www.gutenberg.org/browse/languages/fi')]:
  raw=urllib.request.urlopen(url,timeout=40).read();candidates=list(dict.fromkeys(map(int,re.findall(r'href="/ebooks/(\d+)"',raw.decode()))));random.Random(1016000000+A).shuffle(candidates)
  write(G/f'CATALOG_A{A}.json',dict(url=url,seed=1016000000+A,raw_sha256=hashlib.sha256(raw).hexdigest(),ids=candidates));catalogs.append(dict(A=A,path=str((G/f'CATALOG_A{A}.json').relative_to(ROOT)),sha256=sha(G/f'CATALOG_A{A}.json')))
  for bid in candidates:
   if bid in used or bid in [10,100,29622]:continue
   try:
    p=G/'books'/f'pg{bid}.txt';p.write_bytes(urllib.request.urlopen(f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt',timeout=40).read());raw=p.read_text(encoding='utf-8-sig');lang=re.search(r'(?m)^Language:\s*(.*)',raw)
    if not lang or ('English'if A==27 else'Finnish')not in lang[1]:continue
    a=re.search(r'\*\*\* START OF .*?\*\*\*',raw);b=re.search(r'\*\*\* END OF .*?\*\*\*',raw);assert a and b
    s=unicodedata.normalize('NFC',raw[a.end():b.start()].lower());s=re.sub(r'\s+',' ',s);s=''.join(c for c in s if c in ABC[A]).strip();assert len(s)>20000
   except(OSError,UnicodeError,AssertionError):continue
   hs=[sha(p),hashlib.sha256(s.encode()).hexdigest(),hashlib.sha256(s.replace(' ','').encode()).hexdigest()]
   if any(h in hashes for h in hs):continue
   q=G/'books'/f'A{A}_{bid}.txt';q.write_text(s);title=re.search(r'(?m)^Title:\s*(.*)',raw)
   book=dict(A=A,book=bid,title=title[1]if title else'',raw_sha256=hs[0],normalized_sha256=hs[1],collapsed_sha256=hs[2],characters=len(s),path=str(q.relative_to(ROOT)),role='tolerant_form_owner_gate',status='reserved');books.append(book);used.add(bid);hashes.update(hs)
   print('reserved',A,bid,book['title'],flush=True)
   write(R/'RESERVATIONS1016.json',dict(seed=1016000000,books=books,frozen_before_plants=True,metadata_files=len(rows),metadata_manifest_sha256=sha(G/'RESERVATION_METADATA1016.json'),catalogs=catalogs,rule='seed-shuffled public catalog; first4 language-verified >20000 characters; disjoint committed source/reservation IDs and raw/normalized/collapsed hashes; explicit1012/1014 exclusion',concurrent_reservation_collision='qualification only'))
   if sum(b['A']==A for b in books)==4:break
 clock('stage0_ready',books=[b['book']for b in books])
if __name__=='__main__':main()
