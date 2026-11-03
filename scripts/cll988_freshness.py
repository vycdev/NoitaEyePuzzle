"""Committed source-list inventory; no historical puzzle answers or raw inputs."""
from cll988_common import *
import urllib.request,unicodedata
def metadata(data):
 ids=set();hashes=set()
 def walk(x):
  if isinstance(x,dict):
   for k,v in x.items():
    if str(k).isdigit()and 100<int(k)<100000:ids.add(int(k))
    walk(v)
  elif isinstance(x,list):
   for v in x:walk(v)
  elif type(x)is int and 10<x<100000:ids.add(x)
  elif isinstance(x,str):
   hashes.update(re.findall(r'(?<![0-9a-f])[0-9a-f]{64}(?![0-9a-f])',x))
   ids.update(map(int,re.findall(r'(?:/ebooks/|/epub/|(?:text|pg|A27_|A30_))(\d{3,6})',x)))
 walk(data);return ids,hashes
def inventory():
 subprocess.run(['git','fetch','origin','main'],check=True,capture_output=True)
 allpaths=subprocess.check_output(['git','ls-tree','-r','--name-only','origin/main','results'],text=True).splitlines()
 reg=read(ROOT/'results/fn_beam_977_20261103/SOURCE_FREEZE.json')
 paths={r['path']for r in reg['registries']if r['path'].startswith('results/')and'/generated/'not in r['path']}
 for p in allpaths:
  if 'jl964' in p or 'joint_long_964' in p:continue
  task=bool(re.search(r'_(?:95[89]|96\d|97\d|98[0-7])_20261103/',p))or p.startswith('results/marathon66_20261103/')
  if task and re.search(r'/[^/]*(?:SOURCE|BOOK|FRESHNESS|MODEL_FREEZE|PILOT_FREEZE|RUN_FREEZE|FREEZE982)[^/]*\.json$',p):paths.add(p)
 paths.update(['results/marathon68c_982_20261103/FRESHNESS982.json','results/marathon68c_982_20261103/FREEZE982.json'])
 rows=[];ids=set();hashes=set()
 for p in sorted(paths):
  if p not in allpaths:continue
  raw=subprocess.check_output(['git','show','origin/main:'+p]);a,b=metadata(json.loads(raw));ids|=a;hashes|=b
  rows.append(dict(path=p,sha256=hashlib.sha256(raw).hexdigest(),ids=sorted(a),hashes=sorted(b)))
 return ids,hashes,rows
def main(close=False):
 clock('stage2_freshness_before'if not close else'closeout_freshness_before');t=time.monotonic();ids,hashes,rows=inventory()
 write(G/('inventory_close.json'if close else'inventory.json'),rows)
 if close:
  chosen=read(R/'FRESHNESS988.json')['chosen'];bad=[]
  for row in chosen:
   if row['book']in ids or row['normalized_sha256']in hashes or row['collapsed_sha256']in hashes:bad.append(row['book'])
  write(R/'FRESHNESS_CLOSE988.json',dict(collision_books=bad,credited=not bad,source_lists=len(rows),inventory_sha256=sha(G/'inventory_close.json'),rule='Later collision makes gate UNCREDITED; no replacement or regrading.'))
 else:
  chosen=[];rejected=[]
  for bid in list(range(33001,33150)):
   if bid in ids:rejected.append(dict(book=bid,reason='Conservative committed source-list ID union, including reservations/candidate IDs'));continue
   try:
    p=G/'books'/f'pg{bid}.txt';url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt'
    if not p.exists():p.write_bytes(urllib.request.urlopen(url,timeout=35).read())
    raw=p.read_text(encoding='utf-8-sig');start=re.search(r'\*\*\* START OF .*?\*\*\*',raw);end=re.search(r'\*\*\* END OF .*?\*\*\*',raw);lang=re.search(r'^Language:\s*(.*)',raw,re.M)
    assert start and end and lang and lang[1].strip()=='English','Language/header'
    body=unicodedata.normalize('NFC',raw[start.end():end.start()].lower());text=''.join(c for c in body if c in ABC);assert len(text)>30000,'Short'
    norm=hashlib.sha256(text.encode()).hexdigest();collapsed=hashlib.sha256(' '.join(re.sub('[^a-z]+',' ',body).split()).encode()).hexdigest()
    assert norm not in hashes and collapsed not in hashes,'Normalized hash collision'
    (G/'books'/f'A27_{bid}.txt').write_text(text)
    chosen.append(dict(book=bid,url=url,title=re.search(r'^Title:\s*(.*)',raw,re.M)[1].strip(),raw_sha256=sha(p),normalized_sha256=norm,collapsed_sha256=collapsed,characters=len(text)))
   except Exception as e:rejected.append(dict(book=bid,reason=str(e)));continue
   if len(chosen)==4:break
  assert len(chosen)==4
  write(R/'FRESHNESS988.json',dict(chosen=chosen,rejected=rejected,source_lists=len(rows),metadata_files=[dict(path=r['path'],sha256=r['sha256'])for r in rows],inventory_sha256=sha(G/'inventory.json'),rule='Conservative union of all committed958-987 source metadata plus inherited977 registry; reservations count as collisions. Replacement order33001..33149, English >30000 chars, ID and two normalized hashes fresh. Fetch again at closeout; later collision makes gate UNCREDITED.'))
 charge('freshness_close'if close else'freshness',time.monotonic()-t);clock('stage2_freshness_checkpoint'if not close else'closeout_freshness_checkpoint')
if __name__=='__main__':main('--close'in sys.argv)
