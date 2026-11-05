"""Finite committed metadata only; protected namespaces excluded by Git first."""
from lf1046_common import *
import shutil, urllib.request, unicodedata
clock('stage0_start')
subprocess.run(['git','fetch','origin','main'],check=True)
assets=['scripts/hy1019_engine.cpp','scripts/hy1019_actions.py','scripts/hy1019_physical.py',
 'scripts/cl1031_portfolio.cpp','scripts/rt1037_engine.cpp','scripts/rt1037_physical.py',
 'scripts/cr1033_roots.cpp','scripts/cr1033_checker.cpp','scripts/cr1033_physical.py',
 'scripts/cr1036_census.py','scripts/cr1036_physical.py','scripts/sc1034_roots.cpp',
 'scripts/sc1034_physical.py','scripts/efrt959_frame.py','scripts/efrt959_nulls.py',
 'scripts/cl1030_nulls.py','scripts/cl1030_null_kernel.cpp','scripts/cl1030_null_detect.cpp',
 'scripts/tq1011_certificate.py','scripts/rt1023_common.py','scripts/m61_core751.cpp',
 'results/cl_census_anneal_1030_20261104/CENSUS_PROTOCOL1030.json',
 'results/hybrid_naming_1019_20261104/BUILD1019.json',
 'results/cl_ladder_1031_20261104/PINS1031.json','results/cl_redteam_1037_20261104/PINS1037.json',
 'results/skeleton_census_1034_20261105/CENSUS_PROTOCOL1034.json',
 'results/root_domain_1039_20261105/DOMAIN1039.json','results/first_symbol_framing_1020_20261104/PROOFS1020.md',
 'results/first_symbol_framing_1020_20261104/ROLES1020.json','results/eye_framing_redteam_959_20261103/PINS.json',
 'results/marathon79_1044_20261105/PINS1044.json','results/marathon79_1044_20261105/PINS_SUPPLEMENT1044.json',
 'results/cl_short_1035_20261104/SCOPE_AUDIT1035.json']
files=[pin(ROOT/p) for p in assets]
for a in [27,30]:
    rel=f'results/language_naming_1013_20261104/generated/EYE_MENU_A{a}.json'
    menu=next(c/rel for c in [ROOT,ROOT.with_name('NoitaEyePuzzle-lane3')] if (c/rel).exists())
    files.append(pin(menu))
write(R/'SCOPE_AUDIT1046.json',dict(status='PASS',excluded_before_discovery=['joint_long_964','jl964','longjob','long_job','tt1015_remainder_1045'],private_fixture_access=False,eye_payload_access=False))

# Only these exact generated paths are checked, never a generated-directory walk.
binary_paths=[('p1','NoitaEyePuzzle-lane3','results/hybrid_naming_1019_20261104/generated/batch_engine'),
 ('cl_portfolio','NoitaEyePuzzle-lane2','results/cl_ladder_1031_20261104/generated/portfolio'),
 ('checker1037','NoitaEyePuzzle-lane2','results/cl_redteam_1037_20261104/generated/engine')]
binaries=[]
for name,clone,rel in binary_paths:
    source=ROOT.with_name(clone)/rel
    if source.exists():
        shutil.copy2(source,G/name);binaries.append(dict(name=name,status='COPIED_EXACT',**pin(G/name)))
    else:
        src={'p1':'hy1019_engine.cpp','cl_portfolio':'cl1031_portfolio.cpp','checker1037':'rt1037_engine.cpp'}[name]
        subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts'/src),'-o',str(G/name)],check=True)
        binaries.append(dict(name=name,status='REBUILT_FROM_PINNED_SOURCE',**pin(G/name)))
assert sha(G/'p1')==read(ROOT/'results/hybrid_naming_1019_20261104/BUILD1019.json')['binary_sha256']
excluded=['joint_long_964','jl964','longjob','long_job','tt1015_remainder_1045']
pathspec=[':(glob)results/*/*.json']+[':(exclude,icase)results/*'+v+'*' for v in excluded]
steps={1004,*range(1006,1046)};heads=[];inventory=[];unique={};fields=[];ids=set();coverage=set()
def scan(z,context,trail=''):
    if isinstance(z,dict):
        for k,v in z.items():
            p=trail+'/'+k;low=k.lower()
            if low in {'book','bid','book_id','gutenberg_id','pg_id','pg','ebook_id','text_id'} and str(v).isdigit():ids.add(int(v))
            if low=='books' or ('ids' in low and any(s in low for s in ['used','reserv','book','source','gutenberg'])):
                fields.append(dict(**context,field=p,value=v))
                if isinstance(v,list):ids.update(int(t) for t in v if str(t).isdigit())
            scan(v,context,p)
    elif isinstance(z,list):
        for i,v in enumerate(z):scan(v,context,trail+'/'+str(i))
    elif isinstance(z,str):
        for pattern in [r'gutenberg\.org/(?:ebooks|cache/epub)/(\d+)',r'\bPG(\d+)(?:[./_\-]|\b)']:
            ids.update(map(int,re.findall(pattern,z,re.I)))
for lane in range(1,16):
    clone=ROOT.with_name('NoitaEyePuzzle'+('' if lane==1 else '-lane'+str(lane)))
    if not (clone/'.git').exists():continue
    for ref in ['HEAD','origin/main'] if clone==ROOT else ['HEAD']:
        head=subprocess.check_output(['git','rev-parse',ref],cwd=clone,text=True).strip()
        heads.append(dict(clone=str(clone),ref=ref,head=head))
        paths=subprocess.check_output(['git','ls-files','--',*pathspec],cwd=clone,text=True).splitlines()
        if ref!='HEAD':
            paths+=subprocess.check_output(['git','diff','--name-only','--diff-filter=AM','HEAD',head,'--',*pathspec],cwd=clone,text=True).splitlines()
        paths=sorted(set(paths))
        safe=[p for p in paths if len(Path(p).parts)==3 and p.endswith('.json') and any(re.search(r'(?<!\d)'+str(s)+r'(?!\d)',p) for s in steps)
              and not re.search('EYE|INPUT|PACKET|ANSWER|TRUTH|WITNESS|CALLS|FRAME|MENU',Path(p).name,re.I)]
        assert not any(any(x in p.lower() for x in excluded) for p in safe)
        allow={p for p in safe if re.search('RESERV|SOURCE|BOOK|FRESHNESS|MODELS|CORPUS|FREEZE|PROTOCOL',Path(p).name,re.I)}
        for j in range(0,len(safe),200):
            got=subprocess.run(['git','grep','--threads=1','-I','-l','-e','"used_ids"','-e','"books"','-e','"reserved_or_used_book_ids"',head,'--',*safe[j:j+200]],cwd=clone,text=True,capture_output=True)
            assert got.returncode in [0,1];allow.update(s.split(':',1)[1] for s in got.stdout.splitlines())
        for p in sorted(allow):
            lookup=subprocess.run(['git','rev-parse','--verify',head+':'+p],cwd=clone,text=True,capture_output=True)
            if lookup.returncode:continue
            oid=lookup.stdout.strip()
            coverage.update(s for s in steps if re.search(r'(?<!\d)'+str(s)+r'(?!\d)',p))
            if oid not in unique:
                raw=subprocess.check_output(['git','cat-file','blob',oid],cwd=clone)
                unique[oid]=dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
                try:scan(json.loads(raw),dict(path=p,blob=oid))
                except (ValueError,UnicodeError):pass
            inventory.append(dict(clone=str(clone),ref=ref,path=p,blob=oid,**unique[oid]))
assert len(inventory)>100 and len(coverage)>30,('INCOMPLETE_FRESHNESS_AUDIT',len(inventory),sorted(coverage))
write(G/'reservation_inventory.json',dict(heads=heads,files=inventory,fields=fields,all_mentioned_ids=sorted(ids)))
explicit_excluded={56900,56902,56903,56904,56602,56603,56605,56608,57210,57211,57212,57215}
books=[]
for bid in range(57400,57500):
    if bid in ids or bid in explicit_excluded:continue
    try:
        data=urllib.request.urlopen(f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt',timeout=15).read()
    except Exception:continue
    txt=data.decode('utf-8-sig')
    if 'Language: English' not in txt[:16000]:continue
    raw=G/'books'/f'PG{bid}.txt';raw.write_bytes(data)
    body=re.split(r'\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG EBOOK[^\n]*\n',txt,maxsplit=1,flags=re.I)[-1]
    body=re.split(r'\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG EBOOK',body,maxsplit=1,flags=re.I)[0]
    body=''.join(c for c in unicodedata.normalize('NFKD',body.lower()) if not unicodedata.combining(c))
    body=re.sub('[^a-z]+',' ',body).strip();body=re.sub(r'(.)\1+',r'\1',body)
    if len(body)<15000:continue
    norm=G/'books'/f'A27_{bid}.txt';norm.write_text(body)
    books.append(dict(book=bid,language='English',status='reserved_unplanted',raw=pin(raw),normalized=pin(norm),characters=len(body)))
    if len(books)==4:break
assert len(books)==4,'Four English gate reservations required'
write(R/'RESERVATIONS1046.json',dict(status='FRESH_RESERVED_NOT_PLANTED',books=books,used_ids=[],gate_plants_generated=0,
    audit=pin(G/'reservation_inventory.json'),file_ref_records=len(inventory),unique_metadata_blobs=len(unique),explicit_fields=len(fields),
    coverage=sorted(coverage),missing_step_metadata=sorted(steps-coverage),heads=heads,
    freshness='No selected ID appears anywhere in audited books/used_ids/source/reservation metadata; explicit excluded books plus all mentioned1041/1042/1034 books forbidden. Corrected1035 filter applied by Git before discovery.',
    pilot_books=[56600,56601],seeds='1046xxxxxx; Eye null1046900000+4*j+i'))
write(R/'PINS1046.json',dict(start_utc=START.isoformat(),files=files,binaries=binaries,eye_payload_read_or_hashed=False,
    framing=dict(lengths=L,opening_lengths=SHAPE,total=1027),workers=1,thread_limit=1,
    limits=dict(awake_minutes=240,machine_minutes=220,closeout_minutes=20),
    owned=['scripts/m79_1046_*','results/marathon79_1046_20261105/','notes/MARATHON79_20261105.md','notes/pending/step1046_IDEAS_ROWS.md'],
    setup_disclosure='1044 workflow copied with corrected1035 Git exclusions plus explicit1045protected prefix; exact named scientific inputs only. No broad scratch or results content scan.',
    scope='Only synthetic packets before Stage3. Actual packet hash inherited from959 metadata; no actual packet hash or read in stages0..2.'))
clock('stage0_complete',gate_books=[x['book'] for x in books],metadata_records=len(inventory),unique_metadata=len(unique))
checkpoint('stage0 pins and fresh gate book reservations')
