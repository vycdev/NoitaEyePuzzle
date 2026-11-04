"""Pins, independent port controls, and fresh Finnish public-source inventory."""
from a30fn993_common import *
from a30fn993_models import *
from a30fn993_physical import encrypt,decode
import urllib.request,unicodedata

def metadata(x):
 ids=set();hashes=set()
 def walk(z):
  if isinstance(z,dict):
   for k,v in z.items():
    if str(k).isdigit()and 100<int(k)<100000:ids.add(int(k))
    walk(v)
  elif isinstance(z,list):
   for v in z:walk(v)
  elif type(z)is int and 10<z<100000:ids.add(z)
  elif isinstance(z,str):
   hashes.update(re.findall(r'(?<![0-9a-f])[0-9a-f]{64}(?![0-9a-f])',z))
   ids.update(map(int,re.findall(r'(?:/ebooks/|/epub/|(?:text|pg|A27_|A30_))(\d{3,6})',z)))
 walk(x);return ids,hashes

def inventory():
 subprocess.run(['git','fetch','origin','main'],check=True,capture_output=True)
 paths=subprocess.check_output(['git','ls-tree','-r','--name-only','origin/main','results'],text=True).splitlines()
 reg=read(ROOT/'results/fn_beam_977_20261103/SOURCE_FREEZE.json')
 selected={r['path']for r in reg['registries']if r['path'].startswith('results/')and'/generated/'not in r['path']}
 for p in paths:
  if 'jl964'in p or'joint_long_964'in p:continue
  task=bool(re.search(r'_(?:95[89]|9[6-8]\d|99[0-2])_2026110[34]/',p))or p.startswith('results/marathon66_20261103/')
  if task and re.search(r'/[^/]*(?:SOURCE|BOOK|FRESHNESS|FREEZE)[^/]*\.json$',p):selected.add(p)
 ids=set();hashes=set();rows=[]
 for p in sorted(selected):
  if p not in paths or'jl964'in p or'joint_long_964'in p:continue
  raw=subprocess.check_output(['git','show','origin/main:'+p]);a,b=metadata(json.loads(raw));ids|=a;hashes|=b
  rows.append(dict(path=p,sha256=hashlib.sha256(raw).hexdigest(),ids=sorted(a),hashes=sorted(b)))
 return ids,hashes,rows

def freshness(close=False):
 clock('freshness_close_before'if close else'freshness_before')
 ids,hashes,rows=inventory();write(G/('source_inventory_close.json'if close else'source_inventory.json'),rows)
 if close:
  bad=[x['book']for x in read(R/'FRESHNESS993.json')['chosen']if x['book']in ids or x['normalized_sha256']in hashes or x['collapsed_sha256']in hashes]
  write(R/'FRESHNESS_CLOSE993.json',dict(collision_books=bad,credited=not bad,source_lists=len(rows)));clock('freshness_close_checkpoint',collisions=bad);return
 url='https://www.gutenberg.org/browse/languages/fi'
 listing=urllib.request.urlopen(url,timeout=40).read();(G/'books/finnish_catalog.html').write_bytes(listing)
 candidates=sorted(set(map(int,re.findall(rb'/ebooks/(\d+)',listing))),reverse=True)
 chosen=[];rejected=[]
 for bid in candidates:
  if bid in ids:rejected.append(dict(book=bid,reason='Conservative committed958-992metadata union'));continue
  try:
   p=G/'books'/f'pg{bid}.txt';url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt'
   if not p.exists():p.write_bytes(urllib.request.urlopen(url,timeout=30).read())
   raw=p.read_text(encoding='utf-8-sig');start=re.search(r'\*\*\* START OF .*?\*\*\*',raw);end=re.search(r'\*\*\* END OF .*?\*\*\*',raw);lang=re.search(r'^Language:\s*(.*)',raw,re.M)
   assert start and end and lang and lang[1].strip()=='Finnish','language/header'
   body=unicodedata.normalize('NFC',raw[start.end():end.start()].lower());text=''.join(c for c in body if c in ABC)
   assert len(text)>30000,'short'
   norm=hashlib.sha256(text.encode()).hexdigest();collapsed=hashlib.sha256(' '.join(re.sub('[^a-zäöå]+',' ',body).split()).encode()).hexdigest()
   assert norm not in hashes and collapsed not in hashes,'hash collision'
   (G/'books'/f'A30_{bid}.txt').write_text(text)
   chosen.append(dict(book=bid,url=url,title=re.search(r'^Title:\s*(.*)',raw,re.M)[1].strip(),raw_sha256=sha(p),normalized_sha256=norm,collapsed_sha256=collapsed,characters=len(text)))
   ids.add(bid);hashes.update([norm,collapsed]);print('Finnish source',bid,len(text),flush=True)
  except Exception as e:rejected.append(dict(book=bid,reason=str(e)))
  if len(chosen)==8:break
 assert len(chosen)==8,('Public Finnish source shortage',len(chosen))
 write(R/'FRESHNESS993.json',dict(chosen=chosen,ladder_books=chosen[:4],gate_books=chosen[4:],rejected=rejected,source_lists=len(rows),metadata_files=[dict(path=r['path'],sha256=r['sha256'])for r in rows],inventory_sha256=sha(G/'source_inventory.json'),catalog_sha256=sha(G/'books/finnish_catalog.html'),normalization='NFC lowercase; retain exact A30 letters and space. Collapsed hash replaces nonalphabet letters by space then collapses whitespace.',rule='Conservative committed958-992union including977inherited registry, all reservations/IDs/hashfields. Four ladder and four disjoint gate books. No corpus language scores. Closeout collision removes credit.'))
 clock('freshness_checkpoint',books=len(chosen),source_lists=len(rows))

def build():
 clock('stage1_build_before')
 subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts/a30fn993_engine.cpp'),'-o',str(G/'engine')],check=True,capture_output=True)
 subprocess.run(['clang++','-O3','-std=c++17','-shared','-fPIC',str(ROOT/'scripts/lfn981_null_kernel.cpp'),str(ROOT/'scripts/lfn981_null_detect.cpp'),'-o',str(G/'null993.dylib')],check=True,capture_output=True)
 tables=[write_table(m,G/'tables'/(m+'.actions'))for m in ORDER]
 write(R/'BUILD993.json',dict(binary_sha256=sha(G/'engine'),tables=tables,engine_source_sha256=sha(ROOT/'scripts/a30fn993_engine.cpp')))
 clock('stage1_build_checkpoint')

if __name__=='__main__':
 if '--close'in sys.argv:freshness(True)
 elif '--sources'in sys.argv:freshness()
 else:build()
