"""Pin unchanged puzzle assets; audit committed corpus reservations in every lane."""
from sf1028_common import *
from sf1028_menu import parse
from sf1028_physical import encrypt,decode
PREV=ROOT/'results/skeleton_fields_1026_20261104';PG=PREV/'generated'
CLONES=[Path('/Users/vycdev/code')/('NoitaEyePuzzle'if i==1 else f'NoitaEyePuzzle-lane{i}')for i in range(1,16)]
def harvest(z,key='',trail=()):
 ids=set();hs=set();excluded=any(any(t in k for t in ['candidate','excluded','rejected','catalog'])for k in trail+(key,))
 if isinstance(z,dict):
  for k,v in z.items():
   a,b=harvest(v,k.lower(),trail+(key,));ids|=a;hs|=b
 elif isinstance(z,list):
  if not excluded and any('reserv'in k or k in {'books','book_ids','source_books','used_books','used_ids','reserved_ids'}for k in trail+(key,)):
   ids.update(int(v)for v in z if(type(v)is int or isinstance(v,str)and v.isdigit())and 10<int(v)<100000)
  for v in z:
   a,b=harvest(v,key,trail);ids|=a;hs|=b
 elif not excluded and key in {'book','bid','book_id','gutenberg_id','pg_id','ebook_id'}and(type(z)is int or isinstance(z,str)and z.isdigit()):ids.add(int(z))
 elif isinstance(z,str):hs.update(re.findall(r'\b[a-f0-9]{64}\b',z))
 return ids,hs
def audit(target):
 used=set();hashes=set();rows=[];inventory=[];cache={};conflicts=[]
 for clone in CLONES:
  assert (clone/'.git').exists(),clone
  head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=clone,text=True).strip()
  names=subprocess.check_output(['git','ls-tree','-r','--name-only',head,'results','data/reference_texts'],cwd=clone,text=True).splitlines();selected=[]
  for n in names:
   bn=Path(n).name
   if '/generated/'in n or any(s in n for s in ['skeleton_fields_1026_20261104','skeleton_fields_1028_20261104']):continue
   if any(t in n.lower()for t in ['jl964','longjob','long_job','joint_long_964']):continue
   if not re.search(r'pin|source|book|reserv|manifest|freshness|baseline|freeze|input_seal|^gate\d',bn,re.I):continue
   if re.search(r'output|witness|recount|result|eye',bn,re.I)or Path(n).suffix not in ['.json','.jsonl','.md']:continue
   selected.append(n)
  inventory.append(dict(clone=str(clone),head=head,files=len(selected),paths_sha256=digest(selected)))
  for start in range(0,len(selected),128):
   batch=selected[start:start+128];buf=subprocess.check_output(['git','cat-file','--batch'],cwd=clone,input=''.join(f'{head}:{n}\n'for n in batch).encode());pos=0
   for n in batch:
    end=buf.index(b'\n',pos);header=buf[pos:end].split();assert header[1]==b'blob';size=int(header[2]);data=buf[end+1:end+1+size];pos=end+size+2;oid=header[0].decode()
    if oid not in cache:
     txt=data.decode(errors='replace')
     try:
      if n.endswith('.jsonl'):
       ids=set();hs=set()
       for line in txt.splitlines():
        a,b=harvest(json.loads(line));ids|=a;hs|=b
      else:ids,hs=harvest(json.loads(txt))
     except ValueError:ids=set(map(int,re.findall(r'(?i)\bPG\s*[_-]?(\d{1,6})\b',txt)));hs=set()
     hs.update(re.findall(r'\b[a-f0-9]{64}\b',txt));cache[oid]=(ids,hs,hashlib.sha256(data).hexdigest())
    ids,hs,sh=cache[oid];used|=ids;hashes|=hs
    row=dict(clone=str(clone),commit=head,path=n,sha256=sh,book_ids=sorted(ids));rows.append(row)
    if ids&target:conflicts.append(dict(row,conflicting_ids=sorted(ids&target)))
   assert pos==len(buf)
  print('audit',clone.name,len(selected),'conflicts',len(conflicts),flush=True)
 write(G/'RESERVATION_METADATA1028.json',rows)
 write(R/'RESERVATION_AUDIT1028.json',dict(inventory=inventory,metadata_files=len(rows),unique_metadata_blobs=len(cache),used_ids=sorted(used),hash_count=len(hashes),conflicts=conflicts,previous1026reservation_excluded=True,includes1004and1006through1027=True,metadata_sha256=sha(G/'RESERVATION_METADATA1028.json'),all15clones=True))
 return used,hashes,conflicts
def main():
 clock('stage0_start');check(300,900);prev=read(PREV/'PINS1026.json');pins=[]
 for row in prev['files']:
  p=Path(row['path']);p=p if p.is_absolute()else ROOT/p;assert sha(p)==row['sha256'];pins.append(dict(path=str(p),sha256=sha(p),bytes=p.stat().st_size))
 for p in [PREV/'MENUS1026.json',PG/'engine',ROOT/'scripts/sf1026_relation.cpp',ROOT/'scripts/sf1026_physical.py',ROOT/'scripts/sf1026_certificate.py',ROOT/'scripts/sf1026_null959.py',ROOT/'scripts/sf1026_nulls.py',ROOT/'scripts/sf1026_menu.py']:
  pins.append(dict(path=str(p.relative_to(ROOT)),sha256=sha(p),bytes=p.stat().st_size))
 m=read(PREV/'MENUS1026.json');assert sha(PG/'engine')==m['binary_sha256']and sha(ROOT/'scripts/sf1026_relation.cpp')==m['source_sha256']
 for src,dst in [(PG/'engine',G/'engine'),(PG/'null1026.dylib',G/'null1028.dylib')]+[(p,G/p.name)for p in PG.glob('menu_*.json')]+[(PG/'tables'/n,G/'tables'/n)for n in ['27_M61_A4.actions','30_M61_A4.actions','reduced_A4.actions']]+[(ROOT/e['path'],G/Path(e['path']).name)for e in m['menus']]:
  shutil.copy2(src,dst);assert sha(src)==sha(dst)
 write(R/'PINS1028.json',dict(files=pins,start_utc=START.isoformat(),unchanged1026consumer=True,consumer_binary_sha256=sha(G/'engine'),consumer_source_sha256=m['source_sha256'],MENUS1026_sha256=sha(PREV/'MENUS1026.json'),harness_only_changes='Python imports,task output paths,seeds,control packet selection,pilot scheduling;production binary copied byte for byte',one_numerical_worker=True,seed_namespace='1028xxxxxx',eye_nulls='1028900000+4*j+i',no_eye_access=True))
 ip=G/'inputs/REPLAY1026.in';shutil.copy2(PG/'inputs/C_EXPOSED0.in',ip);s,hs=execute('REPLAY1026',ip,27,cap=30)
 old=records(PG/'outputs/C_EXPOSED0.jsonl');new=records(G/'outputs/REPLAY1026.jsonl')
 nc=lambda rr:[{k:v for k,v in z.items()if 'seconds'not in k}for z in rr]
 assert nc(old)==nc(new)and s['exhaustive']and len(hs)==1;p=parse(ip)
 for h in hs:assert encrypt('M61_A4',h['w'],h['q'],h['text'],27)==p['ct']and decode('M61_A4',h['w'],h['q'],p['ct'],27)==h['text']
 write(R/'REPLAY1028.json',dict(passed=True,prior='1026 C_EXPOSED0',exact_all_nonclock_fields=True,keys=len(hs),characters=sum(map(len,p['ct'])),input_sha256=sha(ip),old_output_sha256=sha(PG/'outputs/C_EXPOSED0.jsonl'),output_sha256=sha(G/'outputs/REPLAY1026.jsonl'),gate_credit=False))
 books=read(PREV/'RESERVATIONS1026.json')['fresh_books'];used,hashes,conflicts=audit({b['book']for b in books})
 assert not conflicts,('reserved1026books used/reserved elsewhere; must reserve replacements',conflicts)
 for b in books:
  p=ROOT/b['path'];assert sha(p)==b['normalized_sha256'];dst=G/'books'/p.name;shutil.copy2(p,dst);b.update(path=str(dst.relative_to(ROOT)),inherited_reservation='RESERVATIONS1026',status='reserved_not_planted',role='reserved_fresh_gate')
 write(R/'RESERVATIONS1028.json',dict(fresh_books=books,all15clones=True,audit_sha256=sha(R/'RESERVATION_AUDIT1028.json'),metadata_files=read(R/'RESERVATION_AUDIT1028.json')['metadata_files'],includes_used_ids=True,original_reservation1026_only=True,no_subsequent_reservation_plant_or_exposure_found=True,frozen_before_plants=True,concurrent_later_collisions_qualify_freshness=True))
 clock('stage0_done',books=[b['book']for b in books]);check(0,900)
if __name__=='__main__':main()
