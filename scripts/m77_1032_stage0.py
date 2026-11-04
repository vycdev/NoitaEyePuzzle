from m77_1032_common import *
clock('stage0_before')
steps={1004,*range(1006,1032)};rows=[];roots=[];fields=[];desc=[];ids=set();hashes=set()
def walk(z,path,key=''):
 if isinstance(z,dict):
  for k,v in z.items():
   low=k.lower()
   if low in {'book','bid','book_id','gutenberg_id','pg_id','pg','ebook_id','text_id'}and str(v).isdigit():
    ids.add(int(v));desc.append(dict(path=path,field=k,book=int(v),role=z.get('role'),status=z.get('status')))
   if low.endswith('ids')and any(w in low for w in ['used','reserv','book','source','gutenberg']):
    vals=v if isinstance(v,list)else list(v)if isinstance(v,dict)else[v];vals=[int(t)for t in vals if str(t).isdigit()];ids.update(vals);fields.append(dict(path=path,field=k,ids=vals))
   walk(v,path,low)
 elif isinstance(z,list):
  for v in z:walk(v,path,key)
 elif isinstance(z,str):hashes.update(re.findall(r'(?<![0-9a-f])[0-9a-f]{64}(?![0-9a-f])',z))
for lane in range(1,16):
 root=ROOT if lane==1 else ROOT.with_name('NoitaEyePuzzle-lane'+str(lane))
 if not(root/'.git').exists():continue
 refs=['HEAD','origin/main']if lane==1 else['HEAD']
 for ref in refs:
  head=subprocess.check_output(['git','rev-parse',ref],cwd=root,text=True).strip();roots.append(dict(root=str(root),ref=ref,head=head))
  paths=subprocess.check_output(['git','ls-tree','-r','--name-only',head,'results'],cwd=root,text=True).splitlines()
  allow=[p for p in paths if len(Path(p).parts)==3 and p.endswith('.json')and any(re.search(r'(?<!\d)'+str(s)+r'(?!\d)',p)for s in steps)and re.search(r'RESERV|SOURCE|BOOK|FRESHNESS|MODELS|PROTOCOL|FREEZE',Path(p).name,re.I)and not any(v in p.lower()for v in ['joint_long','jl964','longjob','long_job'])]
  raw=subprocess.check_output(['git','cat-file','--batch'],cwd=root,input=''.join(head+':'+p+'\n'for p in allow).encode());pos=0
  for p in allow:
   end=raw.index(b'\n',pos);header=raw[pos:end];pos=end+1
   if header.endswith(b' missing'):continue
   n=int(header.split()[-1]);data=raw[pos:pos+n];pos+=n+1
   try:z=json.loads(data)
   except ValueError:continue
   loc=str(root/p);walk(z,loc);rows.append(dict(path=loc,ref=ref,head=head,bytes=n,sha256=hashlib.sha256(data).hexdigest()))
inv=dict(roots=roots,files=rows,explicit_id_fields=fields,book_descriptors=desc,used_ids=sorted(ids),hashes=sorted(hashes))
write(G/'reservation_inventory.json',inv)
books=read(ROOT/'results/grow2_1029_20261104/RESERVATIONS1029.json')['new_books']
selected={b['book']for b in books}
actual=[z for z in desc if z['book']in selected and not any(x in z['path']for x in ['1025','1029'])]
# Inherited audit inventories name books; actual reservations and source lists
# are distinguished by their field provenance below, never silently ignored.
write(R/'RESERVATIONS1032.json',dict(status='RESERVED_PENDING_PREFLIGHT',new_books=books,reserved_or_used_book_ids=sorted(selected),used_ids=[],audit_files=len(rows),heads=roots,explicit_id_fields=len(fields),selected_mentions=actual,inventory=pin(G/'reservation_inventory.json'),reuse='Owner permits the eight 1025 books retained never-planted by1029; pilot uses other exposed public books, not these gate reservations.',seeds='1032xxxxxx;Eye-null1032900000+4*j+i',missing_manifest='1009 has no reservation manifest; all its committed source/protocol metadata included where present.'))
assets=['scripts/efrt959_frame.py','scripts/efrt959_nulls.py','scripts/a27_eye947_null759.cpp','scripts/a27_eye947_detect759.cpp','scripts/tq1011_certificate.py','scripts/hy1019_certificate.py','scripts/rt1023_common.py','scripts/rt1023_sources.py','scripts/rt1023_nulls.py','scripts/hy1019_engine.cpp','scripts/hy1019_actions.py','scripts/hy1019_physical.py','scripts/m76_1025_null.cpp','results/eye_framing_redteam_959_20261103/FRAMING_SPEC959.md','results/eye_framing_redteam_959_20261103/FRAMING_RESULT.json','results/hybrid_naming_1019_20261104/BUILD1019.json','results/language_naming_1013_20261104/MODELS1013.json','notes/IDEAS.md','data/research-map.json']
files=[pin(ROOT/p)for p in assets]+[pin(H19/'generated/batch_engine')]
for a in [27,30]:files +=[pin(H13/f'generated/models/A{a}_order5.bin'),pin(H13/f'generated/A{a}_N83.actions')]
assert not any(p.get('missing')for p in files)
assert sha(H19/'generated/batch_engine')==read(ROOT/'results/hybrid_naming_1019_20261104/BUILD1019.json')['binary_sha256']
write(R/'PINS1032.json',dict(start_utc=START.isoformat(),files=files,eye_packet='Metadata only; no Eye input read or hashed.',workers=1,thread_limit=1,limits=dict(awake_minutes=240,conservative_machine_minutes=210,closeout_minutes=20),owned_paths=['scripts/m77_1032_*','results/marathon77_1032_20261104/','notes/MARATHON77_20261104.md','notes/IDEAS.md','notes/pending/*_IDEAS_ROWS.md fold/delete','data/research-map.json','research-map.html','README.md']))
clock('stage0_pins_and_inventory_complete',manifests=len(rows),heads=len(roots),explicit_fields=len(fields),selected_foreign_mentions=len(actual))
