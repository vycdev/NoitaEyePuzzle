"""Committed source-only reservation audit in the three task clones."""
from fl1024_common import *
import urllib.request
CLONES=[Path('/Users/vycdev/code')/('NoitaEyePuzzle'if i==1 else f'NoitaEyePuzzle-lane{i}')for i in range(1,16)if(Path('/Users/vycdev/code')/('NoitaEyePuzzle'if i==1 else f'NoitaEyePuzzle-lane{i}')/'.git').exists()]
def metadata():
 used=set();hashes=set();rows=[];inventory=[];objectmeta={}
 def walk(z,key='',trail=()):
  excluded=any(any(t in k for t in['candidate','excluded','rejected','catalog'])for k in trail+(key,))
  if isinstance(z,dict):
   for k,v in z.items():walk(v,k.lower(),trail+(key,))
  elif isinstance(z,list):
   if not excluded and any('reserv'in k or k in{'books','book_ids','source_books','used_books','used_ids','reserved_ids'}for k in trail+(key,)):
    used.update(int(v)for v in z if(type(v)is int or isinstance(v,str)and v.isdigit())and 10<int(v)<100000)
   for v in z:walk(v,key,trail)
  elif not excluded and key in{'book','bid','book_id','gutenberg_id','pg_id','ebook_id'}and(type(z)is int or isinstance(z,str)and z.isdigit()):used.add(int(z))
  elif isinstance(z,str):hashes.update(re.findall(r'\b[a-f0-9]{64}\b',z))
 for clone in CLONES:
  head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=clone,text=True).strip()
  names=subprocess.check_output(['git','ls-tree','-r','--name-only',head,'results','data/reference_texts'],cwd=clone,text=True).splitlines()
  selected=[]
  for n in names:
   bn=Path(n).name
   if '/generated/'in n or 'finnish_language_relation_1024_20261104'in n or any(t in n.lower()for t in['jl964','longjob','long_job']):continue
   if not re.search(r'pin|source|book|reserv|manifest|freshness|baseline|freeze|^gate\d',bn,re.I):continue
   if re.search(r'output|witness|recount|result|eye',bn,re.I)or Path(n).suffix not in['.json','.jsonl','.md']:continue
   # These are only reservation/pin metadata; never open implementation or run data.
   if any(str(i)in n for i in[1013,1015,1016,1017,1018,1019,1020,1021,1022,1023])and not re.search(r'pin|source|book|reserv|manifest|freeze',bn,re.I):continue
   selected.append(n)
  inventory.append(dict(clone=str(clone),head=head,paths=selected))
  for batch_start in range(0,len(selected),64):
   batch=selected[batch_start:batch_start+64];requests=''.join(f'{head}:{n}\n'for n in batch).encode();buf=subprocess.check_output(['git','cat-file','--batch'],cwd=clone,input=requests);pos=0
   for n in batch:
    e=buf.index(b'\n',pos);header=buf[pos:e].split();assert len(header)==3 and header[1]==b'blob',header;size=int(header[2]);data=buf[e+1:e+1+size];pos=e+1+size+1;assert buf[pos-1:pos]==b'\n';before=set(used);oid=header[0].decode();cached=objectmeta.get(oid)
    if cached is not None:
     rows.append(dict(clone=str(clone),commit=head,path=n,sha256=cached,new_book_ids=[],duplicate_git_blob=True));continue
    text=data.decode(errors='replace')
    try:
     if n.endswith('.jsonl'):
      for line in text.splitlines():walk(json.loads(line))
     else:walk(json.loads(text))
    except ValueError:used.update(map(int,re.findall(r'(?i)\bPG\s*[_-]?(\d{1,6})\b',text)))
    hashes.update(re.findall(r'\b[a-f0-9]{64}\b',text));objectmeta[oid]=hashlib.sha256(data).hexdigest();rows.append(dict(clone=str(clone),commit=head,path=n,sha256=hashlib.sha256(data).hexdigest(),new_book_ids=sorted(used-before)))
   assert pos==len(buf)
   if batch_start%640==0:print('metadata',clone.name,min(batch_start+64,len(selected)),'/',len(selected),flush=True)
 write(G/'RESERVATION_METADATA1024.json',rows);write(R/'RESERVATION_AUDIT1024.json',dict(inventory=[dict(clone=z['clone'],head=z['head'],files=len(z['paths']),paths_sha256=digest(z['paths']))for z in inventory],metadata_files=len(rows),metadata_manifest_sha256=sha(G/'RESERVATION_METADATA1024.json'),used_book_ids=sorted(used),hash_count=len(hashes),forbidden_inputs_read=False))
 return used,hashes,rows

def reserve():

 clock('stage3_sources_start');assert read(R/'PRICE1024.json')['proceed'];shutil.copy2(R/'RESERVATION_AUDIT1024.json',R/'RESERVATION_AUDIT_INITIAL1024.json');shutil.copy2(G/'RESERVATION_METADATA1024.json',G/'RESERVATION_METADATA_INITIAL1024.json');used,hashes,rows=metadata();books=[]
 url='https://www.gutenberg.org/browse/languages/fi';raw=urllib.request.urlopen(url,timeout=40).read();ids=list(dict.fromkeys(map(int,re.findall(r'href="/ebooks/(\d+)"',raw.decode()))));random.Random(1024000030).shuffle(ids)
 write(G/'CATALOG1024.json',dict(url=url,seed=1024000030,raw_sha256=hashlib.sha256(raw).hexdigest(),ids=ids))
 for bid in ids:
  if bid in used or bid in[10,100,29622]:continue
  try:
   p=G/'books'/f'pg{bid}.txt';p.write_bytes(urllib.request.urlopen(f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt',timeout=40).read());raw=p.read_text(encoding='utf-8-sig');lang=re.search(r'(?m)^Language:\s*(.*)',raw)
   if not lang or'Finnish'not in lang[1]:continue
   a=re.search(r'\*\*\* START OF .*?\*\*\*',raw);b=re.search(r'\*\*\* END OF .*?\*\*\*',raw);assert a and b
   text=unicodedata.normalize('NFC',raw[a.end():b.start()].lower());text=''.join(c for c in re.sub(r'\s+',' ',text)if c in ABC[30]).strip();assert len(text)>20000
  except(OSError,UnicodeError,AssertionError):continue
  hs=[sha(p),hashlib.sha256(text.encode()).hexdigest(),hashlib.sha256(text.replace(' ','').encode()).hexdigest()]
  if any(h in hashes for h in hs):continue
  q=G/'books'/f'A30_{bid}.txt';q.write_text(text);title=re.search(r'(?m)^Title:\s*(.*)',raw)
  books.append(dict(A=30,book=bid,title=title[1]if title else'',raw_sha256=hs[0],normalized_sha256=hs[1],collapsed_sha256=hs[2],characters=len(text),path=str(q.relative_to(ROOT)),role='fresh_Finnish_relation_owner_gate',status='reserved'));used.add(bid);hashes.update(hs)
  write(R/'RESERVATIONS1024.json',dict(seed=1024000030,fresh_books=books,frozen_before_plants=True,metadata_files=len(rows),audit_sha256=sha(R/'RESERVATION_AUDIT1024.json'),catalog_sha256=sha(G/'CATALOG1024.json'),rule='first4 language-verified >20000chars in seeded catalogue excluding committed identities and raw/normalized/collapsed hashes in all15existingclones; metadata-only reads of1013/1015-1023; concurrent later collisions qualify freshness'))
  print('reserved',bid,books[-1]['title'],flush=True)
  if len(books)==4:break
 assert len(books)==4,'fewer than4unused Finnish books';clock('stage3_sources_done',books=[b['book']for b in books])

if __name__=='__main__':
 if len(sys.argv)>1 and sys.argv[1]=='reserve':reserve()
 else:
  clock("stage0_reservations_start")
  used,hashes,rows=metadata()
  write(R/"RESERVATIONS1024.json",dict(used_ids=sorted(used),hash_count=len(hashes),metadata_files=len(rows),audit_sha256=sha(R/"RESERVATION_AUDIT1024.json"),fresh_books=[],exposed_development_only=[52999,51790,74577,50443,78723],includes_used_ids=True,includes_1021_1023_pins=True))
  clock("stage0_reservations_done",metadata_files=len(rows))
