"""Fresh public prose inventory; metadata-only historical source discovery."""
from geo998_common import *
import urllib.request,unicodedata

def meta(z):
 ids=set();hs=set()
 def walk(x):
  if isinstance(x,dict):
   for k,v in x.items():
    if str(k).isdigit()and 100<int(k)<100000:ids.add(int(k))
    walk(v)
  elif isinstance(x,list):
   for v in x:walk(v)
  elif type(x)is int and 10<x<100000:ids.add(x)
  elif isinstance(x,str):
   hs.update(re.findall(r'(?<![0-9a-f])[0-9a-f]{64}(?![0-9a-f])',x));ids.update(map(int,re.findall(r'(?:/ebooks/|/epub/|(?:text|pg|A27_|A30_))(\d{3,6})',x)))
 walk(z);return ids,hs

def inventory():
 subprocess.run(['git','fetch','origin','main'],check=True,capture_output=True)
 paths=subprocess.check_output(['git','ls-tree','-r','--name-only','origin/main','results'],text=True).splitlines()
 reg=read(ROOT/'results/fn_beam_977_20261103/SOURCE_FREEZE.json')
 selected={r['path']for r in reg['registries']if r['path'].startswith('results/')and '/generated/'not in r['path']}
 for p in paths:
  if re.search(r'_(?:95[89]|96\d|97\d|98\d|99[0-7])_2026110[234]/',p)or p.startswith('results/marathon66_20261103/'):
   if re.search(r'/[^/]*(?:SOURCE|BOOK|FRESHNESS|FREEZE)[^/]*\.json$',p):selected.add(p)
 ids=set();hs=set();rows=[]
 for p in sorted(selected):
  if p not in paths or '964'in p or '/generated/'in p:continue
  raw=subprocess.check_output(['git','show','origin/main:'+p]);a,b=meta(json.loads(raw));ids|=a;hs|=b
  rows.append(dict(path=p,sha256=hashlib.sha256(raw).hexdigest(),ids=sorted(a),hashes=sorted(b)))
 return ids,hs,rows

def getbook(bid,lang='English',alpha='A27'):
 p=G/'books'/f'pg{bid}.txt';url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt'
 if not p.exists():p.write_bytes(urllib.request.urlopen(url,timeout=25).read())
 raw=p.read_text(encoding='utf-8-sig');start=re.search(r'\*\*\* START OF .*?\*\*\*',raw);end=re.search(r'\*\*\* END OF .*?\*\*\*',raw);language=re.search(r'^Language:\s*(.*)',raw,re.M)
 assert start and end and language and language[1].strip()==lang,'language/header'
 body=unicodedata.normalize('NFC',raw[start.end():end.start()].lower());alphabet=ABC if alpha=='A27'else ABC+'äöå'
 text=''.join(c for c in body if c in alphabet);assert len(text)>30000,'short'
 norm=hashlib.sha256(text.encode()).hexdigest();collapsed=hashlib.sha256(' '.join(re.sub('[^a-zäöå]+',' ',body).split()).encode()).hexdigest()
 (G/'books'/f'{alpha}_{bid}.txt').write_text(text)
 return dict(book=bid,url=url,title=re.search(r'^Title:\s*(.*)',raw,re.M)[1].strip(),language=lang,raw_sha256=sha(p),normalized_sha256=norm,collapsed_sha256=collapsed,characters=len(text))

def main():
 clock('source_inventory_before')
 ids,hs,rows=inventory();write(G/'source_inventory998.json',rows)
 chosen=[];rejected=[]
 for bid in range(48001,48200):
  if bid in ids:continue
  try:
   x=getbook(bid);assert x['normalized_sha256']not in hs and x['collapsed_sha256']not in hs,'hash collision';chosen.append(x);print('reserved',bid,x['title'],flush=True)
  except Exception as e:rejected.append(dict(book=bid,reason=str(e)))
  if len(chosen)==4:break
 assert len(chosen)==4
 # Pilot texts are explicitly development only, from991's public pinned books.
 pilot=[]
 for x in read(ROOT/'results/free_prior_menu_991_20261104/FRESHNESS991.json')['ladder_books'][:2]:
  bid=x['book'];src=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/free_prior_menu_991_20261104/generated/books')/f'A27_{bid}.txt'
  if src.exists():
   text=src.read_text();assert hashlib.sha256(text.encode()).hexdigest()==x['normalized_sha256'];(G/'books'/src.name).write_text(text);pilot.append(x)
  else:pilot.append(getbook(bid))
 write(R/'FRESHNESS998.json',dict(gate_books=chosen,pilot_books=pilot,rejected=rejected,source_lists=len(rows),source_inventory_sha256=sha(G/'source_inventory998.json'),metadata_files=[dict(path=r['path'],sha256=r['sha256'])for r in rows],rule='Fresh IDs and normalized/collapsed hashes disjoint from committed958-997metadata union plus inherited977reservations. No964job/path reads. Pilot books are development only. Repeat closeout collision audit against concurrent metadata.',all_books_frozen_before_gate_generation=True))
 clock('source_inventory_checkpoint',gate_books=[x['book']for x in chosen])
if __name__=='__main__':main()
