from rd1039_common import *
clock('stage0_before')
assets=['scripts/cr1033_roots.cpp','scripts/cr1033_checker.cpp','scripts/cr1033_models.py','scripts/cr1033_physical.py',
        'scripts/cr1036_models.py','scripts/cr1036_physical.py','scripts/cr1036_controls.py','scripts/cr1036_pilot.py',
        'scripts/sc1034_roots.cpp','scripts/sc1034_independent.py','scripts/sc1034_physical.py',
        'scripts/hy1019_engine.cpp','scripts/hy1019_actions.py','scripts/hy1019_physical.py','scripts/hy1019_v3.py',
        'scripts/hy1019_run.py','scripts/hy1019_batch.py','scripts/tq1011_certificate.py','scripts/rt1023_common.py',
        'scripts/efrt959_frame.py','scripts/efrt959_nulls.py','scripts/cl1030_nulls.py',
        'scripts/cl1030_null_kernel.cpp','scripts/cl1030_null_detect.cpp',
        'results/cl_census_anneal_1030_20261104/CENSUS_PROTOCOL1030.json',
        'results/hybrid_naming_1019_20261104/BUILD1019.json','results/hybrid_naming_1019_20261104/HYBRID1019.json',
        'results/hybrid_naming_1019_20261104/EYE_RUN1019.json','results/hybrid_naming_1019_20261104/GATE_A27.json',
        'results/hybrid_naming_1019_20261104/GATE_OUTPUT_SEAL_A27.json',
        'results/redteam_hybrid_1023_20261104/CONTROLS1023.json',
        'results/rule_sweep_1036_20261105/CONTROLS1036.json',
        'results/skeleton_census_1034_20261105/CENSUS_PROTOCOL1034.json',
        'results/cl_short_1035_20261104/SCOPE_AUDIT1035.json']
f=read(ROOT/assets[24]);menu=Path(f['menu']['path'])
assert sha(menu)==f['menu']['sha256']
m=read(menu);entries=[e for e in m['real'] if e['eligible']]+m['D1'];assert len(entries)==1534
binary=LANE3/'results/hybrid_naming_1019_20261104/generated/batch_engine'
assert sha(binary)==read(ROOT/'results/hybrid_naming_1019_20261104/BUILD1019.json')['binary_sha256']
score_rule=ROOT/'results/a27_speed_20261102/READABILITY_V3.md'
assert sha(score_rule)=='cc6867808a675554dfbcc516044727363b94fe4041ea63567a3fab7da863dd69'
write(R/'PINS1039.json',dict(start_utc=START.isoformat(),files=[pin(ROOT/p) for p in assets]+[pin(menu),pin(binary),pin(score_rule)],
      eye_packet_sha256_from_committed_metadata=f['eye_packet_sha256'],eye_payload_read_or_hashed=False,
      menu_entries=1534,framing=dict(lengths=L,opening_lengths=SHAPE,total_letters=151),
      readability_sha256=sha(score_rule),readability_implementation_sha256=sha(ROOT/'scripts/hy1019_v3.py'),
      limits=dict(awake_minutes=240,charged_machine_minutes=280,closeout_minutes=20,numerical_worker_limit=2),
      owned=['scripts/rd1039_*','results/root_domain_1039_20261105/','notes/ROOT_DOMAIN_EYE_20261105.md','notes/pending/step1039_IDEAS_ROWS.md'],
      setup='Shell PATH lacked python; all Python calls use the supplied venv absolute path. The first pin attempt incorrectly compared the implementation hash to the rule-document hash; fixed before any scientific call. No packages installed.'))
write(R/'DOMAIN1039.json',dict(status='PROVED_COMMON_INITIAL_OFFSETS_ARE_GAUGE',
      pinned_root=dict(x='0..26, enters bank shift b+x and reserve shift 3b+x when b=(letter+k)mod27 is nonzero',
                       k='0..26, both b and the physical reader chart depend on k',
                       third='fixed zero placeholder; no A4 action or initial-state code reads this coordinate',
                       fourth='fixed zero placeholder; no A4 action or initial-state code reads this coordinate'),
      explicit_extension=dict(bank_offset='u in0..26: rotate the27even physical bank sites once before each body',
                              reserve_offset='v in0..55: rotate the56remaining physical sites once before each body',
                              common_reset='same u,v and same free initial naming in all9bodies',orientation='forward physical group rotation'),
      raw_roots_per_entry=27**3*56,offset_pairs_per_xk=27*56,quotient_roots_per_entry=729,
      proof='Let H_k map chart sites to physical positions and R_uv be the common initial position permutation. With free bijective card naming q, set q0=H_k^-1 R_uv H_k q. Every offset initial physical card position R_uv(H_k(q[y])) equals H_k(q0[y]). Readers and every subsequent A4 action are unchanged. Thus all9plaintexts and ciphertexts coincide in both directions, with inverse q=H_k^-1 R_uv^-1 H_k q0. For each x,k the offset key spaces are bijective copies. In origin propagation, all bindings transform by one common permutation, preserving equalities, injectivity, forced suffix decoding and the first contradiction location. This remains true for arbitrary cribs and skeleton field constraints.',
      distinction='Adding offsets to every character shuffle, moving readers relative to the update, or choosing different offsets per body would change the model; these are not common initial offsets and are not silently substituted here.',
      pilot_implication='Every correct nonzero-offset plant must keep the same x,k under the narrow free-naming domain. The requested4/4narrow deaths are mathematically impossible. Run the frozen pilot anyway to demonstrate this before any Eye contact.',
      no_new_eye_inference='Existing counts can transfer by this proof, but will be labelled historical rather than reported as a new census.'))

# Safe pathspec exclusions are applied by git itself, before any path listing or
# text discovery. Only finite committed metadata blobs are read by object id.
excluded=['joint_long_964','jl964','longjob','long_job']
pathspec=[':(glob)results/*/*.json']+[':(exclude,icase)results/*'+v+'*' for v in excluded]
steps={1004,*range(1006,1039)};heads=[];inventory=[];blobs={};coverage=set();fields=[];mentions=[]
def scan(z,path,trail=''):
    if isinstance(z,dict):
        for k,v in z.items():
            low=k.lower();where=trail+'/'+k
            if low in {'book','bid','book_id','gutenberg_id','pg_id','pg','ebook_id','text_id'} and str(v).isdigit():
                mentions.append(dict(path=path,field=where,book=int(v),role=z.get('role'),status=z.get('status'),seed=z.get('seed')))
            if low.endswith('ids') and any(s in low for s in ['used','reserv','book','source','gutenberg']):
                vals=v if isinstance(v,list) else list(v) if isinstance(v,dict) else [v]
                fields.append(dict(path=path,field=where,ids=[int(t) for t in vals if str(t).isdigit()]))
            scan(v,path,where)
    elif isinstance(z,list):
        for i,v in enumerate(z):scan(v,path,trail+'/'+str(i))
for lane in range(1,16):
    root=LANE1 if lane==1 else ROOT.with_name('NoitaEyePuzzle-lane'+str(lane))
    if not (root/'.git').exists():continue
    # Side-lane origin/main was fetched at task start. HEADs include other lanes'
    # pushed pins without ever accessing their working scientific packets.
    for ref in ['HEAD','origin/main'] if root==ROOT else ['HEAD']:
        head=subprocess.check_output(['git','rev-parse',ref],cwd=root,text=True).strip()
        heads.append(dict(root=str(root),ref=ref,head=head))
        tracked=subprocess.check_output(['git','ls-files','--',*pathspec],cwd=root,text=True).splitlines()
        safe=[p for p in tracked if any(re.search(r'(?<!\d)'+str(s)+r'(?!\d)',p) for s in steps)
              and not re.search('EYE|INPUT|PACKET|ANSWER|TRUTH|WITNESS|CALLS|FRAME|MENU',Path(p).name,re.I)]
        assert not any(any(v in p.lower() for v in excluded) for p in safe)
        allow={p for p in safe if re.search('RESERV|SOURCE|BOOK|FRESHNESS|MODELS|CORPUS|FREEZE|PROTOCOL',Path(p).name,re.I)}
        for i in range(0,len(safe),200):
            got=subprocess.run(['git','grep','--threads=1','-I','-l','-e','"used_ids"','-e','"reserved_or_used_book_ids"',head,'--',*safe[i:i+200]],cwd=root,text=True,capture_output=True)
            assert got.returncode in [0,1]
            allow.update(s.split(':',1)[1] for s in got.stdout.splitlines())
        if not allow:continue
        lines=subprocess.check_output(['git','ls-tree','-r',head,'--',*sorted(allow)],cwd=root,text=True).splitlines()
        for line in lines:
            meta,p=line.split('\t');oid=meta.split()[2]
            if p not in allow:continue
            coverage.update(s for s in steps if re.search(r'(?<!\d)'+str(s)+r'(?!\d)',p))
            if oid not in blobs:
                data=subprocess.check_output(['git','cat-file','blob',oid],cwd=root)
                blobs[oid]=dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest(),path=p)
                try:scan(json.loads(data),p)
                except (ValueError,UnicodeError):pass
            inventory.append(dict(root=str(root),ref=ref,head=head,path=p,blob=oid,**{k:v for k,v in blobs[oid].items() if k!='path'}))
write(G/'reservation_inventory.json',dict(heads=heads,files=inventory,explicit_id_fields=fields,book_descriptors=mentions))
old=read(ROOT/'results/cl_short_1035_20261104/RESERVATIONS1035.json')
books=old['reserved_gate_books'];chosen={z['book'] for z in books}
selected_mentions=[z for z in mentions if z['book'] in chosen]
selected_fields=[z for z in fields if chosen.intersection(z['ids'])]
# Candidate reservations are not actual plant use. Preserve every mention for
# final review; no gate book content is read or generated in this stage.
write(R/'RESERVATIONS1039.json',dict(status='RESERVED_PENDING_ACTUAL_USE_DELTA_BEFORE_GATE',books=books,
      reserved_or_used_book_ids=sorted(chosen),used_ids=[],gate_plants_generated=0,
      heads=heads,metadata_file_ref_records=len(inventory),unique_metadata_blobs=len(blobs),
      coverage=sorted(coverage),missing_step_metadata=sorted(steps-coverage),
      missing_explanation='1009 has no committed source manifest in the audited finite metadata.',
      inventory=pin(G/'reservation_inventory.json'),selected_mentions=selected_mentions,selected_id_fields=selected_fields,
      filter='1035 corrected namespace exclusions, strengthened to git pathspec exclusions before filename discovery; no protected metadata read or hash.',
      seeds='1039xxxxxx; Eye null1039900000+4*j+i; no Eye null generated before Stage3'))
clock('stage0_complete',raw_roots=27**3*56,quotient_roots=729,metadata_records=len(inventory),unique_metadata=len(blobs),
      coverage=sorted(coverage),eye_payload_read=False)
