"""Pins and committed book reservations, excluding protected job aliases."""
from sc1034_common import *
import urllib.request
DENY=['joint_long_964','jl964','longjob','long_job']
def harvest(z,key='',trail=()):
 out=set();ctx=trail+(key,)
 if isinstance(z,dict):
  for k,v in z.items():out|=harvest(v,k.lower(),ctx)
 elif isinstance(z,list):
  if any(k in {'used_ids','reserved_ids','book_ids','used_books','source_books','books'}for k in ctx):out|={int(v)for v in z if isinstance(v,(int,str))and str(v).isdigit()and 10<int(v)<100000}
  for v in z:out|=harvest(v,key,trail)
 elif key in {'book','bid','book_id','gutenberg_id','pg_id','ebook_id'}and str(z).isdigit()and 10<int(z)<100000:out.add(int(z))
 return out

def audit(tag=""):
 subprocess.run(['git','-c','pack.threads=1','fetch','origin','main'],check=True)
 specs=[f':(glob)results/*_{step}_*/*.json'for step in[1004,*range(1006,1034)]]
 # These pathspecs exclude generated data and protected aliases before git grep
 # returns a filename. Only reservation/source/pin/used-ID metadata is consumed.
 specs += [f':(exclude,glob)**/*{x}*/**'for x in DENY]+[f':(exclude,glob)**/*{x}*'for x in DENY]
 cache={};inventory=[];rows=[];used=set();hashes=set()
 clones=[ROOT.with_name('NoitaEyePuzzle'if i==1 else f'NoitaEyePuzzle-lane{i}')for i in range(1,16)]
 heads=[(c,subprocess.check_output(['git','rev-parse','HEAD'],cwd=c,text=True).strip(),'lane_head')for c in clones]
 heads.append((ROOT,subprocess.check_output(['git','rev-parse','origin/main'],text=True).strip(),'origin/main'))
 for clone,head,kind in heads:
  res=subprocess.run(['git','grep','-Il','-E','"(used_ids|reserved_ids|fresh_books|source_books|book_ids|books|book|bid|book_id|gutenberg_id|pg_id|ebook_id)"',head,'--',*specs],cwd=clone,text=True,capture_output=True);assert res.returncode in[0,1],res.stderr
  names=[]
  for s in res.stdout.splitlines():
   n=s.split(':',1)[1];assert not any(x in n.lower()for x in DENY)
   bn=Path(n).name
   if not re.search(r'reserv|source|book|pin|manifest|freshness|freeze|input.seal|baseline',bn,re.I)or re.search(r'INPUT_SCOPE_DEVIATION|GENERATED_MANIFEST',bn):continue
   names.append(n)
  inventory.append(dict(clone=str(clone),head=head,kind=kind,metadata_files=len(names),paths_sha256=digest(names)))
  for n in names:
   raw=subprocess.check_output(['git','show',f'{head}:{n}'],cwd=clone);h=hashlib.sha256(raw).hexdigest()
   if h not in cache:
    z=json.loads(raw);cache[h]=harvest(z);hashes.update(re.findall(r'\b[a-f0-9]{64}\b',raw.decode()))
   ids=cache[h];used|=ids;rows.append(dict(clone=str(clone),commit=head,path=n,sha256=h,used_or_reserved_ids=sorted(ids)))
  print('audit',clone.name,kind,len(names),flush=True)
 write(G/f'RESERVATION_METADATA{tag}1034.json',rows)
 write(R/f'RESERVATION_AUDIT{tag}1034.json',dict(inventory=inventory,all15laneheads_and_origin=True,steps=[1004,*range(1006,1034)],step1009='no manifest; every matching committed metadata file still included',explicit_used_ids=True,protected_aliases_excluded_before_filename_return=True,metadata_files=len(rows),unique_blobs=len(cache),used_ids=sorted(used),metadata=pin(G/f'RESERVATION_METADATA{tag}1034.json'),snapshot_only=True))
 return used,hashes

def reserve(used,hashes):
 books=[];reject=[]
 for A in[27,30]:
  ids=read(ROOT/f'results/skeleton_fields_1026_20261104/generated/CATALOG_A{A}.json')['ids'];random.Random(1034000000+A).shuffle(ids)
  for bid in ids:
   check(40,1200)
   if bid in used:continue
   try:
    raw=urllib.request.urlopen(f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt',timeout=15).read();txt=raw.decode('utf-8-sig');lang=re.search(r'(?m)^Language:\s*(.*)',txt);assert lang and('English'if A==27 else'Finnish')in lang[1]
    a=re.search(r'\*\*\* START OF .*?\*\*\*',txt);z=re.search(r'\*\*\* END OF .*?\*\*\*',txt);assert a and z
    norm=unicodedata.normalize('NFC',txt[a.end():z.start()].lower());norm=''.join(c for c in re.sub(r'\s+',' ',norm)if c in ABC[A]).strip();assert len(norm)>20000
    hs=[hashlib.sha256(raw).hexdigest(),hashlib.sha256(norm.encode()).hexdigest(),hashlib.sha256(norm.replace(' ','').encode()).hexdigest()];assert not(set(hs)&hashes)
   except(OSError,UnicodeError,AssertionError)as err:reject.append(dict(book=bid,reason=type(err).__name__));continue
   p=G/'books'/f'A{A}_{bid}.txt';p.write_text(norm);(G/'books'/f'pg{bid}.txt').write_bytes(raw);title=re.search(r'(?m)^Title:\s*(.*)',txt)
   books.append(dict(A=A,book=bid,title=title[1]if title else'',path=str(p.relative_to(ROOT)),characters=len(norm),raw_sha256=hs[0],normalized_sha256=hs[1],collapsed_sha256=hs[2],status='reserved_not_planted',role='fresh_gate'));used.add(bid);hashes.update(hs);print('reserve',A,bid,flush=True)
   if sum(b['A']==A for b in books)==4:break
  assert sum(b['A']==A for b in books)==4,'catalogue lacks eight fresh books'
 write(R/'RESERVATIONS1034.json',dict(fresh_books=books,frozen_before_plants=True,disjoint_from1028_gate_books=True,disjoint_from_all_audited_ids_and_hashes=True,audit_sha256=sha(R/'RESERVATION_AUDIT1034.json'),seed='1034000000+A',later_concurrent_reservations_qualify_freshness=True,rejected_downloads=reject))

def main():
 clock('stage0_start');files=[]
 names=['scripts/sf1026_relation.cpp','scripts/sf1028_physical.py','scripts/sf1028_null959.py','scripts/sf1028_nulls.py','scripts/fl1024_relation.cpp','scripts/fr1022_relation.cpp','scripts/fr1022_prune.inc','scripts/tq1011_certificate.py','scripts/efrt959_frame.py','scripts/efrt959_port_native.cpp','scripts/hy1019_engine.cpp','scripts/clrt992_common.py','results/skeleton_fields_1028_20261104/PINS1028.json','results/skeleton_fields_1028_20261104/PRUNE1028.json','results/skeleton_fields_1028_20261104/CONTROL_SUITE1028.json','results/skeleton_fields_1028_20261104/CONTROLS1028.json','results/skeleton_fields_1028_20261104/generated/engine','results/skeleton_fields_1026_20261104/MENUS1026.json','results/finnish_language_relation_1024_20261104/PRUNE1024.json','results/hybrid_naming_1019_20261104/BUILD1019.json','results/hybrid_naming_1019_20261104/generated/batch_engine','results/language_naming_1013_20261104/MODELS1013.json','results/cl_census_anneal_1030_20261104/CENSUS_PROTOCOL1030.json']
 for n in names:files.append(pin(ROOT/n))
 for b in read(ROOT/'results/language_naming_1013_20261104/MODELS1013.json')['models']:
  assert sha(b['path'])==b['sha256'];files.append(pin(b['path']))
 m=read(ROOT/'results/skeleton_fields_1026_20261104/MENUS1026.json');assert sha(OG/'engine')==m['binary_sha256']and sha(ROOT/'scripts/sf1026_relation.cpp')==m['source_sha256']
 for e in m['menus']:
  src=OG/Path(e['path']).name;assert sha(src)==e['sha256'];files.append(pin(src));shutil.copy2(src,G/src.name)
 for n in['27_M61_A4.actions','30_M61_A4.actions','reduced_A4.actions']:
  src=OG/'tables'/n;files.append(pin(src));shutil.copy2(src,G/'tables'/n)
 shutil.copy2(OG/'null1028.dylib',G/'null1034.dylib');files.append(pin(OG/'null1028.dylib'))
 prev=read(ROOT/'results/cl_census_anneal_1030_20261104/PINS1030.json');frame=Path(prev['framing_metadata']['path']);frame=ROOT/'results/language_naming_1013_20261104/EYE_RUN_FREEZE1013.json'if not frame.exists()else frame
 files.append(pin(frame));assert sha(frame)==prev['framing_metadata']['sha256']
 write(R/'PINS1034.json',dict(start_utc=START.isoformat(),files=files,eye_packet_sha256_from_committed_metadata=prev['eye_packet_sha256_from_committed_metadata'],framing_metadata=pin(frame),no_eye_input_read=True,menus_unchanged=True,seed_namespace='1034xxxxxx',eye_null_seeds='1034900000+4*j+i',workers=1,machine_budget_minutes=200,research_minutes=180,hard_awake_minutes=240))
 used,hashes=audit();reserve(used,hashes)
 clock('stage0_complete',books=[b['book']for b in read(R/'RESERVATIONS1034.json')['fresh_books']]);check(0,1200)
if __name__=='__main__':main()
