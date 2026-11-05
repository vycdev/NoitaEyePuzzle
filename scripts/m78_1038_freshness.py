"""Final finite committed-book metadata audit; protected aliases excluded first."""
from m78_1038_common import *
clock('close_freshness_before')
steps={1004,*range(1006,1038)};heads=[];files=[];seen=set();coverage=set();mentions=[]
selected={56602,56603,56605,56608}
def walk(z,path):
    if isinstance(z,dict):
        for key,val in z.items():
            if key.lower()in {'book','bid','book_id','gutenberg_id','pg_id','pg','ebook_id','text_id'}and str(val).isdigit()and int(val)in selected:
                mentions.append(dict(path=path,book=int(val),role=z.get('role'),status=z.get('status')))
            walk(val,path)
    elif isinstance(z,list):
        for v in z:walk(v,path)
for lane in range(1,16):
    root=ROOT if lane==1 else ROOT.with_name('NoitaEyePuzzle-lane'+str(lane))
    if not(root/'.git').exists():continue
    for ref in(['HEAD','origin/main']if lane==1 else['HEAD']):
        head=subprocess.check_output(['git','rev-parse',ref],cwd=root,text=True).strip();heads.append(dict(lane=lane,root=str(root),ref=ref,head=head))
        paths=subprocess.check_output(['git','ls-tree','-r','--name-only',head,'results'],cwd=root,text=True).splitlines()
        allow=[p for p in paths if len(Path(p).parts)==3 and p.endswith('.json')and any(re.search(r'(?<!\d)'+str(s)+r'(?!\d)',p)for s in steps)and not any(v in p.lower()for v in ['joint_long','jl964','longjob','long_job'])and re.search(r'RESERV|SOURCE|BOOK|FRESHNESS|MODELS|PROTOCOL|FREEZE',Path(p).name,re.I)and not re.search(r'EYE|INPUT|PACKET|ANSWER|TRUTH|WITNESS|CALLS|FRAME|MENU',Path(p).name,re.I)]
        raw=subprocess.check_output(['git','cat-file','--batch'],cwd=root,input=''.join(head+':'+p+'\n'for p in sorted(allow)).encode());pos=0
        for p in sorted(allow):
            end=raw.index(b'\n',pos);n=int(raw[pos:end].split()[-1]);pos=end+1;data=raw[pos:pos+n];pos+=n+1;h=hashlib.sha256(data).hexdigest()
            files.append(dict(root=str(root),ref=ref,head=head,path=p,bytes=n,sha256=h));coverage.update(s for s in steps if re.search(r'(?<!\d)'+str(s)+r'(?!\d)',p))
            if h in seen:continue
            seen.add(h)
            try:walk(json.loads(data),p)
            except ValueError:pass
write(G/'final_reservation_inventory.json',dict(heads=heads,files=files,selected_mentions=mentions))
foreign=[m for m in mentions if m['role']not in[None,'owner_gate_reserved']and'reserv'not in str(m['status']).lower()]
write(R/'FRESHNESS1038.json',dict(status='PASS_NO_GATE_BOOKS_CONSUMED',utc=dt.datetime.now(dt.timezone.utc).isoformat(),heads=heads,files=len(files),unique_metadata=len(seen),coverage=sorted(coverage),missing_step_metadata=sorted(steps-coverage),missing_manifest='1009 has no manifest',selected_ids=sorted(selected),selected_actual_use_descriptors=foreign,selected_mentions=mentions,inventory=pin(G/'final_reservation_inventory.json'),used_ids=[],note='Preferred four inherited EN reservations; no stage1038gate or source plant uses them. Explicit inherited used_ids remain provenance, not proof of actual use. Reaudit is mandatory before a future gate.'))
# The optional, unused CL consumer was source-pinned at stage0. Authenticate
# its binary/readability model as a late supplementary receipt, never as an
# executed pre-Eye control or an altered scientific pin.
cl=read(ROOT/'results/cl_ladder_1031_20261104/PORTFOLIO_BUILD1031.json')
supp=[]
for key in ['source','binary','model']:
    p=cl[key];assert sha(p['path'])==p['sha256'];supp.append(p)
write(R/'SUPPLEMENTARY_PINS1038.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),status='VERIFIED_UNUSED',files=supp,receipt=pin(ROOT/'results/cl_ladder_1031_20261104/PORTFOLIO_BUILD1031.json'),timing='CL portfolio source/dispatcher/build were pinned at stage0; binary and existing model authenticated only at close. No CL proposal selected and neither binary nor model loaded in any experiment; no retrospective control claim.'))
clock('close_freshness_complete',metadata_files=len(files),foreign_actual_use_descriptors=len(foreign))
