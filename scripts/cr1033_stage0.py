from cr1033_models import *
from cr1033_nulls import null
import shutil
clock('stage0_before')
assert not(R/'PINS1033.json').exists()
assets=['scripts/hy1019_engine.cpp','scripts/m77_1032_models.py','scripts/m77_1032_recount.py','scripts/tq1011_certificate.py','scripts/rt1023_common.py','scripts/efrt959_frame.py','scripts/efrt959_nulls.py','scripts/cl1030_nulls.py','scripts/cl1030_null_kernel.cpp','scripts/cl1030_null_detect.cpp','results/cl_census_anneal_1030_20261104/CENSUS_PROTOCOL1030.json','results/language_naming_1013_20261104/EYE_RUN_FREEZE1013.json','results/marathon77_1032_20261104/PROPOSALS1032.json','results/eye_framing_redteam_959_20261103/FRAMING_SPEC959.md','results/eye_framing_redteam_959_20261103/FRAMING_RESULT.json','results/hybrid_naming_1019_20261104/BUILD1019.json']
f=read(ROOT/assets[10]);menu=Path(f['menu']['path']);assert sha(menu)==f['menu']['sha256']
assert sha(H19/'generated/batch_engine')==read(ROOT/assets[-1])['binary_sha256'];shutil.copy2(H19/'generated/batch_engine',G/'p1')
write(R/'PINS1033.json',dict(start_utc=START.isoformat(),files=[pin(ROOT/p)for p in assets]+[pin(G/'p1'),pin(menu),pin(H13/'generated/models/A27_order5.bin')],eye_packet_sha256=f['eye_packet_sha256'],eye_payload_read=False,workers=1,threads=1,limits=dict(awake_minutes=240,machine_minutes=210,closeout_minutes=20),interpretation='All five rules are deterministic per-letter permutations with bijective readers, exactly expressible by the unchanged1019 P1 table interface. HINGESELECT replaces the bank rotation by the specified prefix reversal and retains reserve3b+x; no additional bank rotation is introduced.'))
# Read committed metadata only, from every lane head and origin/main. Explicit
# used_ids fields are included even when the file is not a reservation filename.
steps={1004,*range(1006,1033)};heads=[];rows=[];fields=[];desc=[];seen={};coverage=set()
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
write(R/'RESERVATIONS1033.json',dict(status='RESERVED_NOT_GENERATED_PENDING_FINAL_GATE_AUDIT',heads=heads,files=len(rows),unique_metadata=len(seen),explicit_id_fields=len(fields),coverage=sorted(coverage),missing_step_metadata=sorted(steps-coverage),missing_manifest='1009 has no manifest; all finite committed source/protocol metadata available is covered.',inventory=pin(G/'reservation_inventory.json'),books=books,reserved_or_used_book_ids=sorted(selected),used_ids=[],selected_mentions=mentions,reuse='1025 English gate-only books retained unplanted by1029 and1032; inherited used_ids mentions retained with provenance, not silently counted as actual plant use. Reaudit before any gate plant.',seeds='1033xxxxxx; Eye null1033900000+4*j+i'))
for src,out in [('cr1033_roots.cpp','root_engine'),('cr1033_checker.cpp','physical_checker')]:subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts'/src),'-o',str(G/out)],check=True)
subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/'scripts/cl1030_null_kernel.cpp'),str(ROOT/'scripts/cl1030_null_detect.cpp'),'-o',str(G/'null947.dylib')],check=True)
for model in RULES:table(model)
menuobj=read(menu);entries=[e for e in menuobj['real']if e['eligible']]+menuobj['D1'];assert len(entries)==1534
# Synthetic pricing uses an exposed1032 parent, never an Eye-parent packet.
sp=OG/'inputs/pilot_PRETURN_0_plant.json';assert sha(sp)==next(j['sha256']for j in read(OLD/'PILOT_INPUT_SEAL1032.json')['jobs']if j['name']=='pilot_PRETURN_0_plant')
parent=read(sp)['ct'];packets=[];null_seconds=0;certs=[]
for j in range(20):
 t=time.monotonic();child,cert=null(parent,1033000000+j);null_seconds+=time.monotonic()-t
 write(G/f'inputs/price_null{j}.json',dict(ciphertext=child,certificate=cert));certs.append(pin(G/f'inputs/price_null{j}.json'))
 cr=[[ALPH.index(c)for c in s]for s in entries[j]['prefixes']];assert list(map(len,cr))==SHAPE;packets.append(packet(child,cr))
prices=[];total=0;admitted=[]
for model in RULES:
 clock('stage0_price_before',model=model)
 out,rec=batch('price_'+model,model,packets);assert all(x['status']=='ROOT_CENSUS'and x['words']==729 for x in out)
 # Fourfold margin includes slower Eye/null parents and rechecks. Fixed per-call
 # cap below is still a cap, never evidence of a dead entry.
 estimate=4*(rec['wall_seconds']*1534/20*2+null_seconds*1534/20)/60
 fits=total+estimate<=110
 if fits:admitted.append(model);total+=estimate
 prices.append(dict(model=model,sample=20,call=rec,null_construction_seconds=null_seconds,projected_machine_minutes_with_factor4=estimate,admitted=fits))
write(R/'PRICING1033.json',dict(status='FROZEN',rules=RULES,admitted=admitted,uncensused=[m for m in RULES if m not in admitted],pricing_parent=pin(sp),price_nulls=certs,eye_payload_read=False,projection_rule='20 null entries per rule on one exposed1032 synthetic parent; multiply total serial census+null estimate by4; admit in frozen order while cumulative<=110machine minutes.',projected_machine_minutes=total,prices=prices))
write(R/'BUILD1033.json',dict(p1=pin(G/'p1'),root_source=pin(ROOT/'scripts/cr1033_roots.cpp'),root_binary=pin(G/'root_engine'),independent_source=pin(ROOT/'scripts/cr1033_checker.cpp'),independent_binary=pin(G/'physical_checker'),table_builder=pin(ROOT/'scripts/cr1033_models.py'),tables=[pin(tablepath(m))for m in RULES],workers=1,threads=1))
clock('stage0_complete',rules=admitted,projected_machine_minutes=total)
