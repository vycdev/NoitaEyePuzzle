import sys;sys.dont_write_bytecode=True
from hy1019_common import *
import urllib.request,unicodedata

def metadata(obj):
 ids=set();hashes=set();identity={'book','bid','book_id','gutenberg_id','pg_id','ebook_id','text_id'}
 def walk(z,key='',trail=()):
  if isinstance(z,dict):
   for k,v in z.items():walk(v,str(k).lower(),trail+(key,))
  elif isinstance(z,list):
   relevant=any('reserv'in k or k in {'training','books','book_ids','source_books','used_books','used_ids','selected'}for k in trail+(key,));excluded=any(any(t in k for t in ['candidate','catalog','rejected'])for k in trail+(key,))
   if relevant and not excluded and all(type(v)is int for v in z):ids.update(v for v in z if 10<v<100000)
   for v in z:walk(v,key,trail)
  elif type(z)is int and 10<z<100000 and(key in identity or 'reserv'in key):ids.add(z)
  elif isinstance(z,str):
   hashes.update(re.findall(r'(?<![0-9a-f])[0-9a-f]{64}(?![0-9a-f])',z));ids.update(map(int,re.findall(r'(?:/ebooks/|/epub/|(?:text|pg|A27_|A30_))(\d{3,6})',z)))
 walk(obj);return ids,hashes

def inventory(tag=""):
 ids=set();hashes=set();rows=[];roots=[]
 for root in[LANE1,LANE2,ROOT]:
  head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=root,text=True).strip();roots.append(dict(root=str(root),commit=head))
  patterns=['results/*/SOURCE*.json','results/*/*SOURCE*.json','results/*/BOOK*.json','results/*/*BOOK*.json','results/*/*RESERV*.json','results/*/*FREEZE*.json','results/*/MODELS*.json','results/*/FRESHNESS*.json']
  paths=sorted(set(subprocess.check_output(['git','ls-files',*patterns],cwd=root,text=True).splitlines()))
  paths=[p for p in paths if len(Path(p).parts)==3 and not any(x in p for x in ['jl964','joint_long_964','hybrid_naming_1019_'])]
  write(G/f'reservation_allowlist_{root.name}{tag}.json',dict(root=str(root),head=head,paths=paths,scope='Committed source/reservation metadata only; no solver or source payloads.1015/1018metadata read-only.'))
  data=subprocess.check_output(['git','cat-file','--batch'],cwd=root,input=''.join(f'{head}:{p}\n'for p in paths).encode());offset=0
  for p in paths:
   end=data.index(b'\n',offset);header=data[offset:end].decode();offset=end+1
   if header.endswith(' missing'):continue
   size=int(header.split()[-1]);raw=data[offset:offset+size];offset+=size+1
   try:obj=json.loads(raw)
   except ValueError:continue
   aa,bb=metadata(obj);ids|=aa;hashes|=bb;rows.append(dict(root=str(root),path=p,sha256=hashlib.sha256(raw).hexdigest(),ids=sorted(aa)))
 reg=read(ROOT/'results/fn_beam_977_20261103/SOURCE_FREEZE.json');ids.update(reg['excluded_ids']);hashes.update(reg['excluded_hashes']);ids.update(read(PR/'RESERVATION_RELEASE1013.json')['all_reserved_or_used_ids']);hashes.update(read(PR/'RESERVATION_RESOLUTION1013.json')['comparison_hashes'])
 write(G/f'reservation_inventory{tag}.json',dict(roots=roots,rows=rows,ids=sorted(ids),hashes=sorted(hashes)))
 return ids,hashes,roots,rows

def main():
 clock('gate_source_reservations_begin');ids,hashes,roots,rows=inventory();listing=(PG/'books/fi_catalog.html').read_bytes();fi=sorted(set(map(int,re.findall(rb'/ebooks/(\d+)',listing))));random.Random(1019000000).shuffle(fi);chosen=[];rejected=[]
 for A,candidates in[(27,list(range(56300,56600))),(30,fi)]:
  for bid in candidates:
   if bid in ids:continue
   if(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds()>4500:raise RuntimeError('source preparation time limit')
   try:
    url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt';path=G/f'books/pg{bid}.txt';path.write_bytes(urllib.request.urlopen(url,timeout=15).read());raw=path.read_text(encoding='utf-8-sig');start=re.search(r'\*\*\* START OF .*?\*\*\*',raw);end=re.search(r'\*\*\* END OF .*?\*\*\*',raw);lang=re.search(r'^Language:\s*(.*)',raw,re.M);assert start and end and lang and lang[1].strip()==('English'if A==27 else'Finnish'),'language/header'
    body=unicodedata.normalize('NFC',raw[start.end():end.start()].lower());text=''.join(c for c in body if c in ALPH[A]);assert len(text)>100000,'short';norm=hashlib.sha256(text.encode()).hexdigest();collapsed=hashlib.sha256(' '.join(re.sub('[^'+ALPH[A][:-1]+']+',' ',body).split()).encode()).hexdigest();assert not{sha(path),norm,collapsed}&hashes,'hash collision'
    (G/f'books/A{A}_{bid}.txt').write_text(text);chosen.append(dict(A=A,book=bid,role='owner_gate_reserved',url=url,title=re.search(r'^Title:\s*(.*)',raw,re.M)[1].strip(),raw_sha256=sha(path),normalized_sha256=norm,collapsed_sha256=collapsed,characters=len(text)));ids.add(bid);hashes.update([sha(path),norm,collapsed]);print('reserved',A,bid,flush=True)
   except Exception as e:rejected.append(dict(A=A,book=bid,reason=str(e)))
   if sum(r['A']==A for r in chosen)==4:break
  assert sum(r['A']==A for r in chosen)==4,'PUBLIC_SOURCE_UNAVAILABLE'
 required={str(step):[r for r in rows if any(tag in r['path']for tag in {1013:['language_naming_1013_'],1015:['tolerant_windows_1015_'],1017:['relation_forms_1017_'],1018:['marathon75_1018_']}[step])]for step in[1013,1015,1017,1018]}
 write(R/'RESERVATIONS1019.json',dict(books=chosen,roots=roots,metadata_manifests=len(rows),inventory_sha256=sha(G/'reservation_inventory.json'),required_step_metadata={k:[dict(root=r['root'],path=r['path'],sha256=r['sha256'])for r in v]for k,v in required.items()},all_selected_ids_and_three_hashes_disjoint=True,rejected=rejected,seed=1019000000))
 clock('gate_sources_reserved',books=[b['book']for b in chosen])
if __name__=='__main__':main()
