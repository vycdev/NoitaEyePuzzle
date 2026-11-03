"""Source metadata reduction only; never opens in-flight research artifacts."""
from m68c982_common import *
import urllib.request,html

def metadata(data):
 ids=set();hashes=set()
 def walk(x):
  if isinstance(x,dict):
   for k,v in x.items():
    if str(k).isdigit()and 100<int(k)<100000:ids.add(int(k))
    walk(v)
  elif isinstance(x,list):
   for v in x:walk(v)
  elif isinstance(x,int)and 10<x<100000:ids.add(x) # conservative superset
  elif isinstance(x,str):
   hashes.update(re.findall(r'(?<![0-9a-f])[0-9a-f]{64}(?![0-9a-f])',x))
   ids.update(int(s)for s in re.findall(r'(?:/ebooks/|/epub/|(?:text|pg|A27_|A30_|A30P_))(\d{3,6})',x))
 walk(data);return ids,hashes

def remote_lists():
 subprocess.run(['git','fetch','origin','main'],check=True,capture_output=True)
 paths=subprocess.run(['git','ls-tree','-r','--name-only','origin/main','results'],check=True,capture_output=True,text=True).stdout.splitlines()
 # Only source-list files, by published basename; no research notes/code/results.
 return[p for p in paths if re.search(r'(?:979|981)_20261103/',p)and re.search(r'/(?:SOURCE(?:S|_FREEZE|_LIST)?|BOOK(?:S|_PINS|_LIST)?|BASELINE_BOOKS)\d*\.json$',p)]

def inventory():
 reg=load(ROOT/'results/fn_beam_977_20261103/SOURCE_FREEZE.json');paths={r['path']for r in reg['registries']if not re.search(r'(?:joint_long_964|jl964|979|981)',r['path'])}
 tracked=subprocess.run(['git','ls-files','results'],capture_output=True,text=True,check=True).stdout.splitlines()
 dirs=set(p.split('/')[1]for p in paths)
 dirs.update(p.split('/')[1]for p in tracked if re.search(r'_(?:95[89]|96\d|97[0-8]|980)_20261103/',p)and not re.search(r'(?:joint_long_964|jl964)',p))
 for p in tracked:
  if p.split('/')[1]in dirs and re.search(r'/(?:[^/]*(?:SOURCE|BOOK|MODEL_FREEZE|PILOT_FREEZE)[^/]*)\.json$',p):paths.add(p)
 paths.update(['results/fn_beam_977_20261103/SOURCE_FREEZE.json','results/fn_beam_977_20261103/H_BOOK_LEAK_CHECK.json','results/fn_redteam_976_20261103/LADDER_FREEZE976.json','results/marathon68_980_20261103/FRESHNESS980.json','results/lm_tied_one_978_20261103/BASELINE_BOOKS.json','results/lm_tied_one_978_20261103/MODEL_FREEZE.json','results/lm_tied_one_978_20261103/PILOT_FREEZE.json'])
 ids=set(reg['excluded_ids']);hashes=set(reg['excluded_hashes']);receipts=[]
 for p in sorted(paths):
  if not(ROOT/p).exists():continue
  # 978 scope is exactly the three permitted source-bearing lists.
  if '/lm_tied_one_978_'in p and p.rsplit('/',1)[-1]not in['BASELINE_BOOKS.json','MODEL_FREEZE.json','PILOT_FREEZE.json']:continue
  data=load(ROOT/p);a,b=metadata(data);ids|=a;hashes|=b;receipts.append(dict(path=p,sha256=sha(ROOT/p),ids=sorted(a),hashes=sorted(b)))
 rem=[]
 for p in remote_lists():
  raw=subprocess.run(['git','show','origin/main:'+p],check=True,capture_output=True).stdout;a,b=metadata(json.loads(raw));ids|=a;hashes|=b;rem.append(dict(path=p,sha256=hashlib.sha256(raw).hexdigest(),ids=sorted(a),hashes=sorted(b)))
 return ids,hashes,receipts,rem

def main():
 boundary('1 metadata freshness begin');t=time.monotonic()
 save(OUT/'FRESHNESS_RULE982.json',dict(rule='Before plants, exclude the conservative union of all source IDs and hashes in committed958-978 and980 lists,972/976/977 freezes and H metadata. At closeout fetch again; overlap with published979/981 source IDs or normalized hashes makes affected alphabet cells UNCREDITED and Eye results uncredited observations.',selection='English fixed candidate sequence4298,4303,4310,4308,4309,4342,4526; Finnish first eligible catalogue entries with kertom/tarina/romaani in title; four validated books per language. No source selection by puzzle performance.',normalization='strip Gutenberg START/END; lowercase; retain exact alphabet, plus whitespace-collapsed companion hash; normalize into both A27/A30; >10000 characters; verify Language header.'))
 ids,hashes,receipts,remote=inventory();save(GEN/'inventory.json',dict(ids=sorted(ids),hashes=sorted(hashes),receipts=receipts,remote=remote))
 url='https://www.gutenberg.org/browse/languages/fi';raw=urllib.request.urlopen(url,timeout=40).read();(GEN/'catalogue_fi.html').write_bytes(raw)
 candidates=[(int(b),html.unescape(re.sub('<.*?>','',title)))for b,title in re.findall(r'<a href="/ebooks/(\d+)"[^>]*>(.*?)</a>',raw.decode(),re.S)]
 fi=[]
 for b,title in candidates:
  if b not in fi and re.search('kertom|tarina|romaani',title,re.I):fi.append(b)
 chosen={};rejections=[]
 for A,bids,lang in[(27,[4298,4303,4310,4308,4309,4342,4526],'English'),(30,fi,'Finnish')]:
  chosen[str(A)]=[]
  for bid in bids:
   if bid in ids:continue
   try:
    url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt';raw=urllib.request.urlopen(url,timeout=30).read();p=GEN/'books'/f'pg{bid}.txt';p.parent.mkdir(exist_ok=True);p.write_bytes(raw);text=raw.decode('utf-8-sig');language=re.search(r'^Language:\s*(.*)',text,re.M);start=re.search(r'\*\*\* START OF .*?\*\*\*',text);end=re.search(r'\*\*\* END OF .*?\*\*\*',text)
    assert language and lang in language[1]and start and end
    body=text[start.end():end.start()].lower();norms={}
    for a in[27,30]:
     norm=''.join(c for c in body if c in alphabet(a));np=GEN/'books'/f'A{a}_{bid}.txt';np.write_text(norm);norms[str(a)]=dict(path=str(np.relative_to(ROOT)),sha256=sha(np),collapsed_sha256=hashlib.sha256(' '.join(norm.split()).encode()).hexdigest(),characters=len(norm))
    assert norms[str(A)]['characters']>10000
    assert not any(n[k]in hashes for n in norms.values()for k in['sha256','collapsed_sha256'])
    chosen[str(A)].append(dict(book=bid,title=re.search(r'^Title:\s*(.*)',text,re.M)[1],language=lang,url=url,raw_sha256=sha(p),normalized=norms));print('fresh',A,bid,flush=True)
   except Exception as e:rejections.append(dict(book=bid,reason=str(e)));continue
   if len(chosen[str(A)])==4:break
  assert len(chosen[str(A)])==4,(A,chosen,rejections)
 save(OUT/'FRESHNESS982.json',dict(status='PASS',excluded_ids=sorted(ids),excluded_hashes=sorted(hashes),inventory_sha256=sha(GEN/'inventory.json'),local_metadata_files=[dict(path=r['path'],sha256=r['sha256'])for r in receipts],remote_source_lists=remote,chosen=chosen,rejections=rejections,closeout_rule=load(OUT/'FRESHNESS_RULE982.json')['rule'],metadata_only=True,source_catalogue_sha256=sha(GEN/'catalogue_fi.html')))
 charge('source_freshness_inclusive',time.monotonic()-t);boundary('1 freshness pass checkpoint')
if __name__=='__main__':main()
