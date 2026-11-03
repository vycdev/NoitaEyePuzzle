"""Public fresh-book audit through committed958–988 source metadata only."""
from m69c_989_common import *
import urllib.request,unicodedata

def main():
 clock('sources_before')
 old=read(ROOT/'results/marathon69_986_20261103/SOURCE_FREEZE.json');ids=set(old['excluded_ids']);hashes=set(old['excluded_hashes']);selected=set(x['path']for x in old['audit'])
 forbidden=['eye_counter_retry_987','cll988','cl_lookahead_988','jl964','joint_long_964','joint_longrun_962']
 # Git index names only; no broad content search. Source/book manifests only.
 paths=subprocess.check_output(['git','ls-files','results/*/*.json'],text=True).splitlines()
 for p in paths:
  if any(x in p for x in forbidden):continue
  dirname=Path(p).parent.name;nums=[int(x)for x in re.findall(r'(?<!\d)(\d{3})(?!\d)',dirname)]
  if not any(958<=x<=988 for x in nums):continue
  base=Path(p).name
  if any(x in base for x in ['SOURCE','BOOK','FRESHNESS','RESOURCES'])or base in ['FREEZE984.json','FREEZE985.json']:selected.add(p)
 selected={p for p in selected if not any(x in p for x in forbidden)}
 write(R/'SOURCE_ALLOWLIST989.json',dict(paths=sorted(selected),before_reads=True,excluded=forbidden,transitive='986 SOURCE_FREEZE inherits busy-job IDs/hashes without accessing prohibited paths.',candidate_order=list(range(54181,54381))))
 def walk(x):
  if isinstance(x,int)and 1<x<100000:ids.add(x)
  elif isinstance(x,str):
   if re.fullmatch('[a-f0-9]{64}',x):hashes.add(x)
   for n in re.findall(r'(?:pg|epub/)(\d+)',x):ids.add(int(n))
  elif isinstance(x,list):
   for y in x:walk(y)
  elif isinstance(x,dict):
   for k,v in x.items():
    if k.isdigit()and 1<int(k)<100000:ids.add(int(k))
    walk(v)
 audit=[]
 for p in sorted(selected):walk(read(ROOT/p));audit.append(dict(path=p,sha256=sha(ROOT/p)))
 write(R/'SOURCE_FREEZE989.json',dict(audit=audit,excluded_ids=sorted(ids),excluded_hashes=sorted(hashes),before_gate_plants=True,rule='First4 English PG54181..54380 with>=100000 retainedA27 characters and disjoint IDs/exact/collapsed hashes. Metadata/freshness only, no plants.'))
 rows=[];books=[]
 for bid in range(54181,54381):
  if bid in ids:continue
  p=G/'books'/f'pg{bid}.txt';url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt'
  try:
   if not p.exists():p.write_bytes(urllib.request.urlopen(url,timeout=25).read())
   raw=p.read_text(encoding='utf-8-sig');lang=re.search(r'^Language:\s*(.*)',raw,re.M);a=re.search(r'\*\*\* START OF .*?\*\*\*',raw);z=re.search(r'\*\*\* END OF .*?\*\*\*',raw)
   assert lang and lang[1].strip()=='English' and a and z,'metadata/nonEnglish'
   body=unicodedata.normalize('NFC',raw[a.end():z.start()].lower());norm=''.join(c for c in body if c in ABC);hc=hashlib.sha256(' '.join(norm.split()).encode()).hexdigest();h=hashlib.sha256(norm.encode()).hexdigest();assert len(norm)>=100000,'SHORT_BOOK';assert h not in hashes and hc not in hashes,'HASH_COLLISION'
   (G/'books'/f'A27_{bid}.txt').write_text(norm);books.append(bid);rows.append(dict(book=bid,title=re.search(r'^Title:\s*(.*)',raw,re.M)[1].strip(),url=url,raw_sha256=sha(p),normalized_sha256=h,collapsed_sha256=hc,characters=len(norm)))
  except Exception as e:rows.append(dict(book=bid,rejected=str(e)))
  clock('source_checkpoint',book=bid,chosen=len(books))
  if len(books)==4:break
 assert len(books)==4,'EXTERNAL_SOURCE_BLOCKER: 4fresh public books unavailable in frozen candidate menu'
 write(R/'SOURCES989.json',dict(label='FRESHNESS_PASS',books=books,rows=rows,inventory_sha256=sha(R/'SOURCE_FREEZE989.json'),normalization='NFC lowercase retain a-z SPACE; collapsed second hash'))
 clock('sources_checkpoint',books=books)
if __name__=='__main__':stage('sources',main)
