"""Fresh Finnish public books and conservative committed source-ID audit."""
from fn1004_common import *
import urllib.request
from fn1004_extract import normalized_map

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
   hashes.update(re.findall(r'(?<![0-9a-f])[0-9a-f]{64}(?![0-9a-f])',z));ids.update(map(int,re.findall(r'(?:/ebooks/|/epub/|(?:text|pg|A27_|A30_))(\d{3,6})',z)))
 walk(x);return ids,hashes

def inventory():
 subprocess.run(['git','fetch','origin','main'],check=True,capture_output=True)
 # Discover only top-level task directories, then their top-level public source
 # metadata. Never recursively enumerate results or inspect generated/truth data.
 dirs=subprocess.check_output(['git','ls-tree','--name-only','origin/main:results'],text=True).splitlines();reg=read(ROOT/'results/fn_beam_977_20261103/SOURCE_FREEZE.json');selected={r['path']for r in reg['registries']if r['path'].startswith('results/')and'/generated/'not in r['path']and'jl964'not in r['path']and'joint_long_964'not in r['path']}
 for d in dirs:
  if 'jl964'in d or'joint_long_964'in d:continue
  task=bool(re.search(r'_(?:95[89]|9[6-9]\d|100[0-3])_2026110[34]$',d))or d=='marathon66_20261103'
  if not task:continue
  names=subprocess.check_output(['git','ls-tree','--name-only','origin/main:results/'+d],text=True).splitlines()
  for n in names:
   if re.fullmatch(r'[^/]*(?:SOURCE|BOOK|FRESHNESS|FREEZE)[^/]*\.(?:json|md)',n):selected.add('results/'+d+'/'+n)
 ids=set();hashes=set();rows=[]
 for p in sorted(selected):
  if 'jl964'in p or'joint_long_964'in p:continue
  try:raw=subprocess.check_output(['git','show','origin/main:'+p],stderr=subprocess.DEVNULL)
  except subprocess.CalledProcessError:continue
  x=json.loads(raw)if p.endswith('.json')else raw.decode();a,b=metadata(x);ids|=a;hashes|=b;rows.append(dict(path=p,sha256=hashlib.sha256(raw).hexdigest(),ids=sorted(a),hashes=sorted(b)))
 return ids,hashes,rows

def main(close=False):
 clock('freshness_close_before'if close else'freshness_before');ids,hashes,rows=inventory();write(G/('fresh_inventory_close.json'if close else'fresh_inventory.json'),rows)
 if close:
  chosen=read(R/'FRESHNESS1004.json')['chosen'];bad=[x['book']for x in chosen if x['book']in ids or any(x[k]in hashes for k in ['normalized_sha256','collapsed_sha256','plant_text_sha256'])];write(R/'FRESHNESS_CLOSE1004.json',dict(collision_books=bad,credited=not bad,source_lists=len(rows),range='958-1003 plus inherited977 registry; jl964 excluded'));clock('freshness_close_checkpoint',collisions=bad);return
 ids.update([7000,7078,5186]);chosen=[];rejected=[]
 catalog=urllib.request.urlopen('https://www.gutenberg.org/browse/languages/fi',timeout=40).read();(G/'books/finnish_catalog.html').write_bytes(catalog);candidates=sorted(set(map(int,re.findall(rb'/ebooks/(\d+)',catalog))),reverse=True);random.Random(1004600000).shuffle(candidates)
 active=read(G/'active_arms.json');eligible={x['arm']for x in read(R/'POWER1004.json')['arms']if x['eligible']}
 for a in active:
  if a['arm']not in eligible:continue
  count=0
  for bid in candidates:
   if bid in ids:continue
   try:
    path=G/'books'/f'pg{bid}.txt';url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt'
    if not path.exists():path.write_bytes(urllib.request.urlopen(url,timeout=30).read())
    raw=path.read_text(encoding='utf-8-sig');start=re.search(r'\*\*\* START OF .*?\*\*\*',raw);end=re.search(r'\*\*\* END OF .*?\*\*\*',raw);lang=re.search(r'^Language:\s*(.*)',raw,re.M);assert start and end and lang and lang[1].strip()=='Finnish','language/header'
    body=unicodedata.normalize('NFC',raw[start.end():end.start()].lower());text=''.join(c for c in body if c in ALPH[a['A']]);assert len(text)>30000,'short';norm=hashlib.sha256(text.encode()).hexdigest();collapsed=hashlib.sha256(' '.join(re.sub('[^'+ALPH[a['A']].strip()+']+',' ',body).split()).encode()).hexdigest();plant=normalized_map(body,a['A'],'R1')[1]if a['representation']=='R1'else text.replace(' ','');ph=hashlib.sha256(plant.encode()).hexdigest();assert not{norm,collapsed,ph}&hashes,'hash collision';(G/'books'/f'A{a["A"]}_{bid}.txt').write_text(plant)
    row=dict(arm=a['arm'],A=a['A'],book=bid,url=url,title=re.search(r'^Title:\s*(.*)',raw,re.M)[1].strip(),raw_sha256=sha(path),normalized_sha256=norm,collapsed_sha256=collapsed,plant_text_sha256=ph,plant_representation=a['representation'],characters=len(plant),licence='Public domain USA; Project Gutenberg footer');chosen.append(row);ids.add(bid);hashes.update([norm,collapsed,ph]);count+=1;print('fresh',a['arm'],bid,len(plant),flush=True)
   except Exception as e:rejected.append(dict(arm=a['arm'],book=bid,reason=str(e)))
   if count==4:break
  assert count==4,('public Finnish book shortage',a['arm'],count)
 write(R/'FRESHNESS1004.json',dict(chosen=chosen,rejected=rejected,source_lists=len(rows),inventory_sha256=sha(G/'fresh_inventory.json'),range='958-1003 plus inherited977 registry; jl964 excluded',candidate_order_seed=1004600000,rule='Four fresh Finnish books per eligible arm; no reused ID or normalized/collapsed/plant hash. Closeout collision removes gate credit.'));clock('freshness_checkpoint',books=[x['book']for x in chosen])
if __name__=='__main__':main('--close'in sys.argv)
