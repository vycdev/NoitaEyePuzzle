from m78_1038_common import *
clock('stage0_before')
assets=['scripts/cr1033_roots.cpp','scripts/cr1033_checker.cpp','scripts/cr1033_census.py','scripts/cr1036_census.py','scripts/cr1036_physical.py','scripts/cr1036_models.py','scripts/sc1034_roots.cpp','scripts/m77_1032_models.py','scripts/m77_1032_recount.py','scripts/hy1019_engine.cpp','scripts/cl1031_portfolio.cpp','scripts/cl1031_calls.py','scripts/cl1031_build.py','scripts/tq1011_certificate.py','scripts/rt1023_common.py','scripts/rt1023_sources.py','scripts/efrt959_frame.py','scripts/efrt959_nulls.py','scripts/cl1030_nulls.py','scripts/cl1030_null_kernel.cpp','scripts/cl1030_null_detect.cpp','scripts/hy1019_v3.py','results/cl_census_anneal_1030_20261104/CENSUS_PROTOCOL1030.json','results/language_naming_1013_20261104/EYE_RUN_FREEZE1013.json','results/hybrid_naming_1019_20261104/BUILD1019.json','results/cl_ladder_1031_20261104/BUILD1031.json']
freeze=read(ROOT/'results/cl_census_anneal_1030_20261104/CENSUS_PROTOCOL1030.json')
menu=Path(freeze['menu']['path']);assert sha(menu)==freeze['menu']['sha256']
assert sha(H19/'generated/batch_engine')==read(ROOT/'results/hybrid_naming_1019_20261104/BUILD1019.json')['binary_sha256']
shutil.copy2(H19/'generated/batch_engine',G/'p1')
write(R/'PINS1038.json',dict(start_utc=START.isoformat(),files=[pin(ROOT/p)for p in assets]+[pin(G/'p1'),pin(menu)],eye_packet_sha256=freeze['eye_packet_sha256'],eye_payload_read=False,workers=1,threads=1,limits=dict(awake_minutes=240,charged_machine_minutes=200,closeout_minutes=20),scope='Synthetic proposals/controls/pilots only; frozen counts-first Stage3 and gate-admitted survivor Stage4 are sole Eye accesses. No subagents. CL source/build/portfolio pinned read-only; no CL candidate selected.'))

# List tracked filenames first, then construct a finite committed-metadata
# allowlist BEFORE any git grep, content read or hash. Protected aliases never
# enter that allowlist. No generated inputs, outputs or answers are read.
steps={1004,*range(1006,1038)};heads=[];rows=[];fields=[];desc=[];seen={};coverage=set();missing=[]
def walk(z,path,trail=''):
    if isinstance(z,dict):
        for k,v in z.items():
            low=k.lower();where=trail+'/'+k
            if low in {'book','bid','book_id','gutenberg_id','pg_id','pg','ebook_id','text_id'}and str(v).isdigit():desc.append(dict(path=path,field=where,book=int(v),role=z.get('role'),status=z.get('status')))
            if low.endswith('ids')and any(w in low for w in ['used','reserv','book','source','gutenberg']):
                vals=v if isinstance(v,list)else list(v)if isinstance(v,dict)else[v]
                fields.append(dict(path=path,field=where,ids=[int(t)for t in vals if str(t).isdigit()]))
            walk(v,path,where)
    elif isinstance(z,list):
        for i,v in enumerate(z):walk(v,path,trail+'/'+str(i))
for lane in range(1,16):
    root=ROOT if lane==1 else ROOT.with_name('NoitaEyePuzzle-lane'+str(lane))
    if not(root/'.git').exists():continue
    for ref in (['HEAD','origin/main']if lane==1 else['HEAD']):
        head=subprocess.check_output(['git','rev-parse',ref],cwd=root,text=True).strip();heads.append(dict(lane=lane,root=str(root),ref=ref,head=head))
        paths=subprocess.check_output(['git','ls-tree','-r','--name-only',head,'results'],cwd=root,text=True).splitlines()
        allow=[p for p in paths if len(Path(p).parts)==3 and p.endswith('.json')and any(re.search(r'(?<!\d)'+str(s)+r'(?!\d)',p)for s in steps)and not any(v in p.lower()for v in ['joint_long','jl964','longjob','long_job'])and re.search(r'RESERV|SOURCE|BOOK|FRESHNESS|MODELS|PROTOCOL|FREEZE',Path(p).name,re.I)and not re.search(r'EYE|INPUT|PACKET|ANSWER|TRUTH|WITNESS|CALLS|FRAME|MENU',Path(p).name,re.I)]
        raw=subprocess.check_output(['git','cat-file','--batch'],cwd=root,input=''.join(head+':'+p+'\n'for p in sorted(allow)).encode());pos=0
        for p in sorted(allow):
            end=raw.index(b'\n',pos);header=raw[pos:end];pos=end+1;n=int(header.split()[-1]);data=raw[pos:pos+n];pos+=n+1;h=hashlib.sha256(data).hexdigest()
            rows.append(dict(root=str(root),ref=ref,head=head,path=p,bytes=n,sha256=h));coverage.update(s for s in steps if re.search(r'(?<!\d)'+str(s)+r'(?!\d)',p))
            if h in seen:continue
            seen[h]=p
            try:walk(json.loads(data),p)
            except ValueError:pass
write(G/'reservation_inventory.json',dict(heads=heads,allowlist_rule='Exactly three path components; requested step; committed source/reservation/book/freshness/model/protocol/freeze JSON only; protected alias exclusion before all content operations.',files=rows,explicit_id_fields=fields,book_descriptors=desc))
books=[b for b in read(OLD/'RESERVATIONS1032.json')['new_books']if b['book']in[56602,56603,56605,56608]]
selected={b['book']for b in books};mentions=[z for z in desc if z['book']in selected]
write(R/'RESERVATIONS1038.json',dict(status='RESERVED_NOT_PLANTED_PENDING_FINAL_ACTUAL_USE_AUDIT',heads=heads,files=len(rows),unique_metadata=len(seen),explicit_id_fields=len(fields),coverage=sorted(coverage),missing_step_metadata=sorted(steps-coverage),missing_manifest='1009 has no manifest; absence retained explicitly.',inventory=pin(G/'reservation_inventory.json'),books=books,reserved_or_used_book_ids=sorted(selected),used_ids=[],selected_mentions=mentions,reuse='Preferred four EN reservations inherited through1025/1029/1032/1033/1036; never planted there. Finite descriptor audit distinguishes inherited used_ids from actual source use; re-audit before any gate.',seeds='1038xxxxxx; Eye null1038900000+4*j+i'))
write(R/'SETUP1038.json',dict(initial_scope_correction='An initial rg --files filename-only discovery over notes/scripts/results/tests/data exceeded the repository exact-path discovery preference. No payload was read or hashed by that discovery. Subsequent result contents use exact paths or finite committed-metadata allowlists with protected aliases excluded before access.',initial_clock='2026-11-05T00:01:14Z',all_task_writes='Task-owned repository paths; temp/cache/bulk under ignored generated. Other lanes read-only. No protected alias content, private fixture or historical answer access.',numerical_workers=1,numerical_threads=1))
for src,dst in [('cr1033_roots.cpp','root_engine'),('cr1033_checker.cpp','physical_checker')]:
    subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts'/src),'-o',str(G/dst)],check=True)
subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/'scripts/cl1030_null_kernel.cpp'),str(ROOT/'scripts/cl1030_null_detect.cpp'),'-o',str(G/'null947.dylib')],check=True)
clock('stage0_complete',metadata_files=len(rows),coverage=sorted(coverage),gate_books=sorted(selected),eye_payload_read=False)
