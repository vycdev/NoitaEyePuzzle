"""Exact committed-metadata allowlist, including every explicit used_ids field.

The field-name locator receives a finite list of committed metadata JSON paths;
no recursive scratch/raw/truth/generated search, Eye packet or answer is read.
"""
from cg1027_common import *
ids=set();hs=set();files=[];fields=[];heads={};coverage=set();field_extra=[]
def scan(x,p):
 if isinstance(x,dict):
  for k,v in x.items():
   if k.lower()in ['book','book_id','gutenberg_id','pg_id','pg','ebook_id']and str(v).isdigit():ids.add(int(v))
   if k.lower().endswith('ids')and any(z in k.lower()for z in ['used','reserved','book','source','gutenberg']):
    vs=v if isinstance(v,list)else list(v)if isinstance(v,dict)else [v];ids.update(int(z)for z in vs if str(z).isdigit());fields.append(dict(path=str(p),field=k))
   scan(v,p)
 elif isinstance(x,list):
  for v in x:scan(v,p)
 elif isinstance(x,str):
  if re.fullmatch('[0-9a-f]{64}',x):hs.add(x)
  for pat in [r'gutenberg\.org/(?:ebooks|cache/epub)/(\d+)',r'\bpg(\d+)(?:[.\-/]|\b)']:ids.update(map(int,re.findall(pat,x)))
for c in [L1]+[ROOT.with_name('NoitaEyePuzzle-lane'+str(i))for i in range(2,16)]:
 if not(c/'.git').exists():continue
 heads[str(c)]=subprocess.check_output(['git','rev-parse','HEAD'],cwd=c,text=True).strip()
 tracked=subprocess.check_output(['git','ls-files','-z','results'],cwd=c,text=True).split('\0')
 candidates=[p for p in tracked if p.endswith('.json')and '/generated/'not in p and not any(z in p.lower()for z in ['jl964','longjob','long_job','/raw/','/truth/','/answers/'])and not p.startswith('results/cl_language_1027_')]
 allow={p for p in candidates if re.search('RESERV|SOURCE|BOOK|FRESHNESS|MODELS|CORPUS|FREEZE|PROTOCOL',Path(p).name,re.I)}
 # Locate field names in other compact committed receipts, excluding scientific
 # ciphertext/answer containers before opening any content.
 safe=[p for p in candidates if not re.search('EYE|INPUT|PACKET|ANSWER|TRUTH|WITNESS|CALLS|FRAME|MENU',Path(p).name,re.I)]
 for k in range(0,len(safe),300):
  chunk=safe[k:k+300]
  if not chunk:continue
  found=subprocess.run(['git','grep','--threads=1','-I','-l','-e','"used_ids"','-e','"reserved_or_used_book_ids"','--',*chunk],cwd=c,text=True,capture_output=True)
  assert found.returncode in [0,1]
  for p in found.stdout.splitlines():allow.add(p);field_extra.append(str(c/p))
 for rel in sorted(allow):
  p=c/rel
  if not p.exists():continue
  try:scan(read(p),p)
  except (ValueError,UnicodeError):continue
  files.append(pin(p))
  for n in [1004,*range(1006,1027)]:
   if re.search(r'(?<!\d)'+str(n)+r'(?!\d)',rel):coverage.add(n)
chosen=read(R/'RESERVATIONS1027.json')['books'];collisions=[b['book']for b in chosen if b['book']in ids or any(b[k]in hs for k in ['raw_sha256','normalized_sha256','collapsed_sha256'])]
write(G/'freshness_inventory.json',dict(files=files,ids=sorted(ids),hashes=sorted(hs),fields=fields,extra_field_files=sorted(set(field_extra))))
write(R/'FRESHNESS1027.json',dict(status='PASS'if not collisions else'COLLISION_UNCREDITED',collisions=collisions,manifests=len(files),explicit_fields=len(fields),heads=heads,required_steps_with_metadata=sorted(coverage),required_steps_without_numbered_metadata=sorted({1004,*range(1006,1027)}-coverage),inventory=pin(G/'freshness_inventory.json'),field_audit='Finite committed JSON allowlist; every located used_ids/reserved_or_used_book_ids field recursively consumed; scientific packet/answer containers excluded',stage='Before any gate plants; power plants already sealed'))
assert not collisions
