"""Committed source-reservation audit, fresh public books and synthetic replay."""
from m74g_1014_common import *
from m74g_1014_sources import catalog,fetch,strip
import shutil
OLD=ROOT/'results/marathon74_1012_20261104'
def audit():
 names=subprocess.check_output(['git','ls-files','results','data/reference_texts'],text=True).splitlines()
 used=set();hashes=set();rows=[];evidence=[]
 for name in names:
  p=ROOT/name;bn=p.name
  if '/generated/' in name or any(x in name.lower() for x in ['jl964','longjob','long_job']):continue
  # Source-only metadata; no result tables, witnesses or Eye outputs.
  if not re.search(r'pin|source|book|reserv|manifest|freshness|baseline|freeze',bn,re.I):continue
  if re.search(r'output|witness|recount|result|eye',bn,re.I):continue
  if p.suffix not in ['.json','.jsonl','.md']:continue
  txt=p.read_text(errors='replace');local=set()
  def walk(v,path=()):
   if isinstance(v,dict):
    bid=next((v[k]for k in ['book','book_id','bid','pg_id','gutenberg_id']if k in v and (isinstance(v[k],int)or isinstance(v[k],str)and v[k].isdigit())),None)
    actual=any(re.search(r'raw_sha|normalized_sha|text_sha|source_sha|plant_text_sha|collapsed_sha',k)for k in v)
    reserv=any('reserv' in x.lower() for x in path)
    excluded=any(any(y in x.lower() for y in ['candidate','excluded','rejected','catalog'])for x in path)
    if bid is not None and not excluded:local.add(int(bid))
    for k,w in v.items():
     if not excluded and re.search(r'reserv|^used.*id$|^used_books$|^source_books$',k,re.I)and isinstance(w,list):
      local.update(int(n)for n in w if isinstance(n,int)and 0<n<100000)
     walk(w,path+(k,))
   elif isinstance(v,list):
    for i,w in enumerate(v):walk(w,path+(str(i),))
  try:
   if p.suffix=='.jsonl':
    for line in txt.splitlines():walk(json.loads(line))
   else:walk(json.loads(txt))
  except ValueError:
   local.update(int(x)for x in re.findall(r'(?i)\bPG\s*[_-]?(\d{1,6})\b',txt))
  # URLs in source metadata denote sources even for older schemas.
  # Catalogue URLs and derived baseline book_ids do not demonstrate a reservation.
  used.update(local);hashes.update(re.findall(r'\b[a-f0-9]{64}\b',txt))
  rows.append(dict(path=name,sha256=sha(p),book_ids=sorted(local)))
 for name in ['results/finnish_wordstart_1009_20261104/PINS1009.json','results/finnish_wordstart_1009_20261104/INPUTS1009.json','results/tolerant_gate98_1011_20261104/GATE1011.json']:
  p=ROOT/name
  if p.exists() and name not in [r['path']for r in rows]:
   txt=p.read_text();local=set(int(x)for x in re.findall(r'"(?:book|book_id|bid|pg_id)"\s*:\s*"?(\d+)',txt));used.update(local);hashes.update(re.findall(r'\b[a-f0-9]{64}\b',txt));rows.append(dict(path=name,sha256=sha(p),book_ids=sorted(local)))
 write(G/'RESERVATION_METADATA1014.json',rows)
 # 1012 power sources explicitly excluded regardless of metadata schema.
 used.update(b['book']for b in read(OLD/'POWER_BOOKS1012.json')['books'])
 return used,hashes,rows

def main():
 clock('stage0_before');pins={}
 p=read(OLD/'PINS1012.json')
 for n,v in p['files'].items():
  f=Path(n)if n.startswith('/')else ROOT/n
  assert sha(f)==v['sha256'],n;pins[n]=v
 for n in ['MENU_FREEZE1012.json','GATE1012.md','EYE_RUN1012.md','PROPOSALS1012.json','PILOT_RULE1012.json','SKELETON1012.md']:
  pins[str((OLD/n).relative_to(ROOT))]=dict(sha256=sha(OLD/n),bytes=(OLD/n).stat().st_size)
 for n in ['engine27','engine30','null1004.dylib']:
  shutil.copyfile(OLD/'generated'/n,G/n)
  if n.startswith('engine'):(G/n).chmod(0o755)
 for f in (OLD/'generated/tables').glob('*.actions'):shutil.copyfile(f,G/'tables'/f.name)
 freeze=read(OLD/'MENU_FREEZE1012.json')
 for m in freeze['menus']:
  f=OLD/'generated'/f'menu_{m["family"]}_A{m["A"]}.json';assert sha(f)==m['sha256'];shutil.copyfile(f,G/f.name)
 # Replay exactly one saved1012 true call, same input bytes and non-clock fields.
 n='POWER_A27_MASS_p0_real_000_r1';ip=OLD/'generated/inputs'/(n+'.in');op=OLD/'generated/outputs'/(n+'.jsonl')
 out=G/'outputs/REPLAY1014.jsonl';newip=G/'inputs/REPLAY1014.in';shutil.copyfile(ip,newip)
 with ip.open()as fi,out.open('w')as fo:subprocess.run([str(G/'engine27'),str(G/'tables/M61_A4_A27.actions')],stdin=fi,stdout=fo,check=True,timeout=90)
 a=[json.loads(x)for x in op.read_text().splitlines()];b=[json.loads(x)for x in out.read_text().splitlines()]
 assert a[:-1]==b[:-1]
 for k in a[-1]:
  if k!='seconds':assert a[-1][k]==b[-1][k],k
 from m74g_1014_physical import replay
 ct=read(OLD/'generated/inputs/POWER_A27_MASS_p0.json')['ct']
 for h in b[:-1]:assert replay('M61_A4',h['w'],h['q'],h['text'],ct,27)==1027
 write(R/'REPLAY1014.json',dict(passed=True,name=n,input_sha256=sha(newip),output_sha256=sha(out),exact_witness=True,exact_nonclock_counters=True,characters=1027,summary=b[-1]))
 write(R/'PINS1014.json',dict(start_utc=START.isoformat(),files=pins,source_head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),packet_parsed=False,workers=1))
 used,hashes,rows=audit();books=[];candidate_receipts=[]
 for A,url in [(27,'https://www.gutenberg.org/ebooks/subject/2514?sort_order=release_date'),(30,'https://www.gutenberg.org/browse/languages/fi')]:
  candidates=catalog(url);random.Random(1014000000+A).shuffle(candidates)
  write(G/f'CATALOG_A{A}_1014.json',dict(url=url,seed=1014000000+A,candidates=candidates));candidate_receipts.append(dict(A=A,url=url,sha256=sha(G/f'CATALOG_A{A}_1014.json')))
  for bid in candidates:
   if bid in used or bid in [10,100,29622]:continue
   try:
    f=fetch(bid);raw=f.read_text(encoding='utf-8-sig');lang=re.search(r'(?m)^Language:\s*(.*)',raw)
    if not lang or ('English'if A==27 else'Finnish')not in lang[1]:continue
    s=strip(f,A)
   except (OSError,AssertionError,UnicodeError)as e:continue
   hs=[sha(f),hashlib.sha256(s.encode()).hexdigest(),hashlib.sha256(s.replace(' ','').encode()).hexdigest()]
   if any(h in hashes for h in hs):continue
   q=G/'books'/f'A{A}_{bid}.txt';q.write_text(s);title=re.search(r'(?m)^Title:\s*(.*)',raw)
   books.append(dict(A=A,book=bid,title=title[1]if title else'',raw_sha256=hs[0],normalized_sha256=hs[1],collapsed_sha256=hs[2],characters=len(s),path=str(q.relative_to(ROOT)),role='A4_owner_gate',status='reserved'))
   used.add(bid);hashes.update(hs)
   if sum(b['A']==A for b in books)==4:break
 write(R/'FRESHNESS1014.json',dict(scope='every committed selected source/reservation/pins/freeze/manifest metadata through pushed1013; source-only reads',metadata_files=len(rows),metadata_manifest_sha256=sha(G/'RESERVATION_METADATA1014.json'),reserved_or_used_book_ids=sorted(used-set(b['book']for b in books)),hash_union_count=len(hashes),catalogs=candidate_receipts,selection='Random(1014000000+A).shuffle public catalogue; first4 language-verified sources>20000chars disjoint IDs/raw/R1/collapsed hashes; exclude1012 power',fresh_books=books,availability={str(A):sum(b['A']==A for b in books)for A in [27,30]},qualification='Later1011/1013 reservations are reported as qualifications, not failures. Unused catalogue candidate lists do not reserve books.'))
 write(R/'RESERVATIONS1014.json',dict(seed=1014000000,books=books,excluded_power=[b['book']for b in read(OLD/'POWER_BOOKS1012.json')['books']],frozen_before_plants=True))
 clock('stage0_ready',books=[b['book']for b in books])
if __name__=='__main__':main()
