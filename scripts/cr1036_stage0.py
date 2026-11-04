from cr1036_common import *
import shutil
clock('stage0_before')
assets=['scripts/cr1033_roots.cpp','scripts/cr1033_checker.cpp','scripts/cr1033_census.py','scripts/cr1033_models.py','scripts/cr1033_physical.py','scripts/m77_1032_models.py','scripts/m77_1032_recount.py','scripts/hy1019_engine.cpp','scripts/tq1011_certificate.py','scripts/rt1023_common.py','scripts/efrt959_frame.py','scripts/efrt959_nulls.py','scripts/cl1030_nulls.py','scripts/cl1030_null_kernel.cpp','scripts/cl1030_null_detect.cpp','results/cl_census_anneal_1030_20261104/CENSUS_PROTOCOL1030.json','results/language_naming_1013_20261104/EYE_RUN_FREEZE1013.json','results/hybrid_naming_1019_20261104/BUILD1019.json']
f=read(ROOT/assets[-3]);menu=Path(f['menu']['path']);assert sha(menu)==f['menu']['sha256']
assert sha(H19/'generated/batch_engine')==read(ROOT/assets[-1])['binary_sha256'];shutil.copy2(H19/'generated/batch_engine',G/'p1')
write(R/'PINS1036.json',dict(start_utc=START.isoformat(),files=[pin(ROOT/p)for p in assets]+[pin(G/'p1'),pin(menu)],eye_packet_sha256=f['eye_packet_sha256'],eye_payload_read=False,workers=1,threads=1,limits=dict(awake_minutes=240,charged_machine_minutes=200,closeout_minutes=20),scope='Frozen opening legality first; no unknown-key Eye fit before pilot and owner gate. No subagents.'))
steps={1004,*range(1006,1036)};heads=[];rows=[];fields=[];desc=[];seen={};coverage=set()
def walk(z,path):
 if isinstance(z,dict):
  for k,v in z.items():
   low=k.lower()
   if low in {'book','bid','book_id','gutenberg_id','pg_id','pg','ebook_id','text_id'}and str(v).isdigit():desc.append(dict(path=path,field=k,book=int(v),role=z.get('role'),status=z.get('status')))
   if low.endswith('ids')and any(w in low for w in ['used','reserv','book','source','gutenberg']):
    vals=v if isinstance(v,list)else list(v)if isinstance(v,dict)else[v];fields.append(dict(path=path,field=k,ids=[int(t)for t in vals if str(t).isdigit()]))
   walk(v,path)
 elif isinstance(z,list):
  for v in z:walk(v,path)
for lane in range(1,16):
 root=ROOT if lane==1 else ROOT.with_name('NoitaEyePuzzle-lane'+str(lane))
 if not(root/'.git').exists():continue
 for ref in(['HEAD','origin/main']if lane==1 else['HEAD']):
  head=subprocess.check_output(['git','rev-parse',ref],cwd=root,text=True).strip();heads.append(dict(root=str(root),ref=ref,head=head))
  paths=subprocess.check_output(['git','ls-tree','-r','--name-only',head,'results'],cwd=root,text=True).splitlines()
  safe=[p for p in paths if len(Path(p).parts)==3 and p.endswith('.json')and any(re.search(r'(?<!\d)'+str(s)+r'(?!\d)',p)for s in steps)and not re.search(r'EYE|INPUT|PACKET|ANSWER|TRUTH|WITNESS|CALLS|FRAME|MENU',Path(p).name,re.I)and not any(v in p.lower()for v in ['joint_long','jl964','longjob','long_job'])]
  allow={p for p in safe if re.search(r'RESERV|SOURCE|BOOK|FRESHNESS|MODELS|PROTOCOL|FREEZE',Path(p).name,re.I)}
  for j in range(0,len(safe),200):
   found=subprocess.run(['git','grep','--threads=1','-I','-l','-e','"used_ids"','-e','"reserved_or_used_book_ids"',head,'--',*safe[j:j+200]],cwd=root,text=True,capture_output=True);assert found.returncode in[0,1]
   allow.update(v.split(':',1)[1]for v in found.stdout.splitlines())
  raw=subprocess.check_output(['git','cat-file','--batch'],cwd=root,input=''.join(head+':'+p+'\n'for p in sorted(allow)).encode());pos=0
  for p in sorted(allow):
   end=raw.index(b'\n',pos);header=raw[pos:end];pos=end+1;n=int(header.split()[-1]);data=raw[pos:pos+n];pos+=n+1;h=hashlib.sha256(data).hexdigest()
   rows.append(dict(root=str(root),ref=ref,head=head,path=p,bytes=n,sha256=h));coverage.update(s for s in steps if re.search(r'(?<!\d)'+str(s)+r'(?!\d)',p))
   if h in seen:continue
   seen[h]=p
   try:walk(json.loads(data),p)
   except ValueError:pass
write(G/'reservation_inventory.json',dict(heads=heads,files=rows,explicit_id_fields=fields,book_descriptors=desc))
books=[b for b in read(OLD/'RESERVATIONS1032.json')['new_books']if b['book']in[56602,56603,56605,56608]]
selected={b['book']for b in books};mentions=[z for z in desc if z['book']in selected]
write(R/'RESERVATIONS1036.json',dict(status='RESERVED_NOT_GENERATED_PENDING_FINAL_GATE_AUDIT',heads=heads,files=len(rows),unique_metadata=len(seen),explicit_id_fields=len(fields),coverage=sorted(coverage),missing_step_metadata=sorted(steps-coverage),missing_manifest='1009 has no manifest; all finite committed source/protocol metadata available is covered.',inventory=pin(G/'reservation_inventory.json'),books=books,reserved_or_used_book_ids=sorted(selected),used_ids=[],selected_mentions=mentions,reuse='1025 English gate-only books retained unplanted by1029 and1032; inherited used_ids mentions retained with provenance, not silently counted as actual plant use. Reaudit before any gate plant.',seeds='1036xxxxxx; Eye null1036900000+4*j+i'))

subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts/cr1033_roots.cpp'),'-o',str(G/'root_engine')],check=True)
subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/'scripts/cl1030_null_kernel.cpp'),str(ROOT/'scripts/cl1030_null_detect.cpp'),'-o',str(G/'null947.dylib')],check=True)
clock('stage0_complete',metadata_files=len(rows),coverage=sorted(coverage),gate_books=sorted(selected))
