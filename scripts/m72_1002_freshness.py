"""Public-book freshness using committed, explicitly selected source metadata."""
from m72_1002_common import *
import urllib.request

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
  task=bool(re.search(r'_(?:95[89]|9[6-9]\d|100[01])_2026110[34]/',p))or p.startswith('results/marathon66_20261103/')
  if task and re.search(r'/[^/]*(?:SOURCE|BOOK|FRESHNESS|FREEZE)[^/]*\.(?:json|md)$',p):selected.add(p)
 ids=set();hashes=set();rows=[]
 for p in sorted(selected):
  if p not in paths or'jl964'in p or'joint_long_964'in p:continue
  raw=subprocess.check_output(['git','show','origin/main:'+p]);x=json.loads(raw)if p.endswith('.json')else raw.decode();a,b=metadata(x);ids|=a;hashes|=b
  rows.append(dict(path=p,sha256=hashlib.sha256(raw).hexdigest(),ids=sorted(a),hashes=sorted(b)))
 return ids,hashes,rows

def main(close=False):
 clock('freshness_close_before'if close else'freshness_before');ids,hashes,rows=inventory();write(G/('fresh_inventory_close.json'if close else'fresh_inventory.json'),rows)
 if close:
  chosen=read(R/'FRESHNESS1002.json')['chosen'];bad=[x['book']for x in chosen if x['book']in ids or x['normalized_sha256']in hashes or x['collapsed_sha256']in hashes or x['plant_text_sha256']in hashes]
  write(R/'FRESHNESS_CLOSE1002.json',dict(collision_books=bad,credited=not bad,source_lists=len(rows),range='958-1001, including inherited977registry; jl964 excluded by rule'))
  clock('freshness_close_checkpoint',collisions=bad);return
 # Reserve sources before any gate generation. The proposals' own source books
 # cannot double as fresh gate books.
 ids.update(s['book_id']for s in read(R/'PROPOSALS1002.json')['sources']if s['book_id'])
 chosen=[];rejected=[]
 for A in [x['A']for x in read(R/'POWER1002.json')['arms']if x['eligible']]:
  if A==27:candidates=list(range(41301,41500))
  else:
   catalog=urllib.request.urlopen('https://www.gutenberg.org/browse/languages/fi',timeout=40).read();(G/'books/finnish_catalog.html').write_bytes(catalog);candidates=sorted(set(map(int,re.findall(rb'/ebooks/(\d+)',catalog))),reverse=True)
  arm=[]
  for bid in candidates:
   if bid in ids:rejected.append(dict(A=A,book=bid,reason='Prior metadata reservation'));continue
   try:
    path=G/'books'/f'pg{bid}.txt';url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt'
    if not path.exists():path.write_bytes(urllib.request.urlopen(url,timeout=30).read())
    raw=path.read_text(encoding='utf-8-sig');start=re.search(r'\*\*\* START OF .*?\*\*\*',raw);end=re.search(r'\*\*\* END OF .*?\*\*\*',raw);lang=re.search(r'^Language:\s*(.*)',raw,re.M)
    assert start and end and lang and lang[1].strip()==('English'if A==27 else'Finnish'),'language/header'
    body=unicodedata.normalize('NFC',raw[start.end():end.start()].lower());text=''.join(c for c in body if c in ALPH[A]);assert len(text)>30000,'short'
    norm=hashlib.sha256(text.encode()).hexdigest();collapsed=hashlib.sha256(' '.join(re.sub('[^'+ALPH[A].strip()+']+',' ',body).split()).encode()).hexdigest()
    assert norm not in hashes and collapsed not in hashes,'hash collision'
    plant_text=text if A==27 else text.replace(' ','');plant_sha=hashlib.sha256(plant_text.encode()).hexdigest();assert plant_sha not in hashes,'plant representation hash collision'
    (G/'books'/f'A{A}_{bid}.txt').write_text(plant_text)
    row=dict(A=A,book=bid,url=url,title=re.search(r'^Title:\s*(.*)',raw,re.M)[1].strip(),raw_sha256=sha(path),normalized_sha256=norm,collapsed_sha256=collapsed,characters=len(text),plant_characters=len(plant_text),plant_representation='R0'if A==27 else'R2',plant_text_sha256=plant_sha,licence='Public domain USA, Project Gutenberg source footer')
    chosen.append(row);arm.append(row);ids.add(bid);hashes.update([norm,collapsed,plant_sha]);print('fresh',A,bid,len(text),flush=True)
   except Exception as e:rejected.append(dict(A=A,book=bid,reason=str(e)))
   if len(arm)==4:break
  assert len(arm)==4,('public book shortage',A,len(arm))
 write(R/'FRESHNESS1002.json',dict(chosen=chosen,rejected=rejected,source_lists=len(rows),inventory_sha256=sha(G/'fresh_inventory.json'),range='958-1001; current metadata snapshot plus inherited977 registry; jl964 excluded',rule='Four books per power-qualified alphabet; IDs and normalized/collapsed hashes fresh, all reservations count. Closeout collision removes gate credit, no regrade.'))
 clock('freshness_checkpoint',books=[x['book']for x in chosen])
if __name__=='__main__':main('--close'in sys.argv)
