import sys;sys.dont_write_bytecode=True
"""Source-only metadata audit. Forbidden task paths filtered before content access."""
from lg1013_common import *
import urllib.request,unicodedata
FORBIDDEN=('tq1011_','tolerant_gate98_1011_','m74_1012_','marathon74_1012_','jl964','joint_long_964')
def metadata(obj):
 ids=set();hashes=set();identity={'book','bid','book_id','gutenberg_id','pg_id','ebook_id','text_id'}
 def walk(z,key='',trail=()):
  if isinstance(z,dict):
   for k,v in z.items():walk(v,str(k).lower(),trail+(key,))
  elif isinstance(z,list):
   relevant=any('reserv'in k or k in {'training','books','book_ids','source_books','used_books','used_ids','selected'}for k in trail+(key,))
   excluded=any(any(t in k for t in ['candidate','excluded','catalog','rejected'])for k in trail+(key,))
   if relevant and not excluded and all(type(v)is int for v in z):ids.update(v for v in z if 10<v<100000)
   for v in z:walk(v,key,trail)
  elif type(z)is int and 10<z<100000 and(key in identity or 'reserv'in key):ids.add(z)
  elif isinstance(z,str):
   hashes.update(re.findall(r'(?<![0-9a-f])[0-9a-f]{64}(?![0-9a-f])',z));ids.update(map(int,re.findall(r'(?:/ebooks/|/epub/|(?:text|pg|A27_|A30_))(\d{3,6})',z)))
 walk(obj);return ids,hashes

def inventory(suffix=""):
 rows=[];ids=set();hashes=set();filtered=0
 for root in [LANE1,LANE2,ROOT]:
  # Owner explicitly requests all source manifests across these three clones.
  # Git index filename selection only; no recursive filesystem/results search.
  args=['git','ls-files','results/*/SOURCE*.json','results/*/SOURCES*.json','results/*/BOOK*.json','results/*/FRESHNESS*.json','results/*/FREEZE*.json','results/*/*SOURCE*.json','results/*/*BOOK*.json','results/*/*RESERV*.json','results/*/MODELS*.json']
  paths=sorted(set(subprocess.check_output(args,cwd=root,text=True).splitlines()))
  allowed=[]
  for p in paths:
   if any(f in p for f in FORBIDDEN):filtered+=1;continue
   if len(Path(p).parts)!=3 or p.startswith('results/language_naming_1013_'):continue
   if (root/p).is_file():allowed.append(p)
  # Write exact input allowlist before reading the selected content.
  write(G/f'source_allowlist_{root.name}{suffix}.json',dict(root=str(root),paths=allowed,forbidden_names_filtered_before_content=True))
  for p in allowed:
   raw=(root/p).read_bytes()
   try:obj=json.loads(raw)
   except ValueError:continue
   a,b=metadata(obj);ids|=a;hashes|=b;rows.append(dict(root=str(root),path=p,sha256=hashlib.sha256(raw).hexdigest(),book_ids=sorted(a)))
 reg=read(ROOT/'results/fn_beam_977_20261103/SOURCE_FREEZE.json');ids.update(reg['excluded_ids']);hashes.update(reg['excluded_hashes'])
 # Published permitted1012 report explicitly exports these consumed pilot IDs.
 ids.update([76985,78723,77114,57717])
 write(G/('source_inventory'+suffix+'.json'),dict(rows=rows,excluded_ids=sorted(ids),excluded_hashes=sorted(hashes)))
 return ids,hashes,rows,filtered

def main():
 clock('stage2_source_audit_begin');ids,hashes,rows,filtered=inventory();chosen=[];rejected=[]
 listing=urllib.request.urlopen('https://www.gutenberg.org/browse/languages/fi',timeout=30).read();(G/'books/fi_catalog.html').write_bytes(listing)
 candidates={27:list(range(56001,56200)),30:sorted(set(map(int,re.findall(rb'/ebooks/(\d+)',listing))))}
 random.Random(1013020000).shuffle(candidates[30])
 write(R/'SOURCE_SELECTION1013.json',dict(seed=1013020000,candidate_order=candidates,training_book_ids=[2956,4300,13745,11967],metadata_manifests=len(rows),forbidden_metadata_names_filtered=filtered,full_freshness_status='BLOCKED_FORBIDDEN_RESERVATIONS',blocking_artifact='A source-only release of1011/1012 IDs/raw/normalized/collapsed hashes and reservation status in a permitted path is unavailable. No forbidden content read. New pilot remains qualified and earns no gate freshness credit.',source_law='Unconditioned991/995 verbatim-window law with36 opening forks and18 copied34-character blocks; disclosed seams, not continuous documents.'))
 for A in [27,30]:
  for bid in candidates[A]:
   if bid in ids:continue
   if (datetime.datetime.now(datetime.timezone.utc)-START).total_seconds()>1800:raise RuntimeError('Source stage time budget')
   try:
    url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt';p=G/f'books/pg{bid}.txt'
    if not p.exists():p.write_bytes(urllib.request.urlopen(url,timeout=20).read())
    raw=p.read_text(encoding='utf-8-sig');start=re.search(r'\*\*\* START OF .*?\*\*\*',raw);end=re.search(r'\*\*\* END OF .*?\*\*\*',raw);lang=re.search(r'^Language:\s*(.*)',raw,re.M)
    assert start and end and lang and lang[1].strip()==('English'if A==27 else'Finnish'),'language/header'
    body=unicodedata.normalize('NFC',raw[start.end():end.start()].lower());text=''.join(c for c in body if c in ALPH[A]);assert len(text)>100000,'short'
    norm=hashlib.sha256(text.encode()).hexdigest();collapsed=hashlib.sha256(' '.join(re.sub('[^'+ALPH[A][:-1]+']+',' ',body).split()).encode()).hexdigest()
    assert not {sha(p),norm,collapsed}&hashes,'source hash collision'
    (G/f'books/A{A}_{bid}.txt').write_text(text);chosen.append(dict(A=A,book=bid,url=url,title=re.search(r'^Title:\s*(.*)',raw,re.M)[1].strip(),raw_sha256=sha(p),normalized_sha256=norm,collapsed_sha256=collapsed,characters=len(text)))
    ids.add(bid);hashes|={norm,collapsed,sha(p)};print('source',A,bid,len(text),flush=True)
   except Exception as e:rejected.append(dict(A=A,book=bid,reason=str(e)))
   if sum(x['A']==A for x in chosen)==2:break
  assert sum(x['A']==A for x in chosen)==2,'PUBLIC_SOURCE_UNAVAILABLE'
 write(R/'SOURCES1013.json',dict(chosen=chosen,rejected=rejected,metadata_manifests=len(rows),source_inventory_sha256=sha(G/('source_inventory'+suffix+'.json')),disjoint_from_permitted_manifests=True,unavailable_forbidden_reservations=True,gate_freshness_credit=False))
 clock('stage2_sources_complete',books=[x['book']for x in chosen],qualification='Forbidden reservation provenance unresolved')
if __name__=='__main__':main()
