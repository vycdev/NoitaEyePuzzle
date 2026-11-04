"""Committed source-only reservation audit in the three task clones."""
from sf1026_common import *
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
   if '/generated/'in n or 'skeleton_fields_1026_20261104'in n or any(t in n.lower()for t in['jl964','longjob','long_job']):continue
   if not re.search(r'pin|source|book|reserv|manifest|freshness|baseline|freeze|^gate\d',bn,re.I):continue
   if re.search(r'output|witness|recount|result|eye',bn,re.I)or Path(n).suffix not in['.json','.jsonl','.md']:continue
   # These are only reservation/pin metadata; never open implementation or run data.
   if any(str(i)in n for i in list(range(1004,1027)))and not re.search(r'pin|source|book|reserv|manifest|freeze',bn,re.I):continue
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
 write(G/'RESERVATION_METADATA1026.json',rows);write(R/'RESERVATION_AUDIT1026.json',dict(inventory=[dict(clone=z['clone'],head=z['head'],files=len(z['paths']),paths_sha256=digest(z['paths']))for z in inventory],metadata_files=len(rows),metadata_manifest_sha256=sha(G/'RESERVATION_METADATA1026.json'),used_book_ids=sorted(used),hash_count=len(hashes),forbidden_inputs_read=False))
 return used,hashes,rows
