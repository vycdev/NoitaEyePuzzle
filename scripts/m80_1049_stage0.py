"""Pins and committed reservations only; no Eye payload or protected job access."""
import sys; sys.dont_write_bytecode = True
from m80_1049_common import *
import shutil
clock('stage0_start')
subprocess.run(['git','fetch','origin','main'],check=True)
assets=['scripts/efrt959_frame.py','scripts/efrt959_nulls.py',
 'scripts/cl1030_nulls.py','scripts/cl1030_null_kernel.cpp','scripts/cl1030_null_detect.cpp',
 'scripts/cl1030_roots.cpp','scripts/cr1033_census.py','scripts/cr1033_roots.cpp',
 'scripts/cr1033_checker.cpp','scripts/cr1033_physical.py',
 'scripts/cr1036_census.py','scripts/cr1036_physical.py',
 'scripts/lf1046_census.py','scripts/lf1046_roots.cpp','scripts/lf1046_checker.cpp',
 'scripts/hy1019_engine.cpp','scripts/hy1019_actions.py','scripts/hy1019_physical.py',
 'scripts/hy1019_sourceplant.py','scripts/cl1031_portfolio.cpp','scripts/cl1031_roots.cpp',
 'scripts/rt1037_engine.cpp','scripts/rt1037_physical.py','scripts/fcl1041_physical.py',
 'scripts/tq1011_certificate.py','scripts/m61_core751.cpp',
 'results/cl_short_1035_20261104/SCOPE_AUDIT1035.json',
 'results/cl_census_anneal_1030_20261104/CENSUS_PROTOCOL1030.json',
 'results/eye_framing_redteam_959_20261103/PINS.json',
 'results/eye_framing_redteam_959_20261103/EYE959_FREEZE.json',
 'results/hybrid_naming_1019_20261104/BUILD1019.json',
 'results/cl_ladder_1031_20261104/PORTFOLIO_BUILD1031.json',
 'results/cl_redteam_1037_20261104/PINS1037.json',
 'results/root_prior_1048_20261105/PINS1048.json',
 'results/root_prior_1048_20261105/ROOTPRIOR1048.json',
 'results/marathon78_1038_20261105/PROPOSALS1038.json',
 'results/marathon79_1044_20261105/PROPOSALS1044.json']
files=[pin(ROOT/p) for p in assets]
binaries=[]
for name,rel in [('p1','results/hybrid_naming_1019_20261104/generated/batch_engine'),
                 ('cl_portfolio','results/cl_ladder_1031_20261104/generated/portfolio'),
                 ('checker1037','results/cl_redteam_1037_20261104/generated/engine')]:
    src=locate(rel);dst=G/name;shutil.copy2(src,dst)
    binaries.append(dict(name=name,source=pin(src),copied=pin(dst)))
assert sha(G/'p1')==read(ROOT/'results/hybrid_naming_1019_20261104/BUILD1019.json')['binary_sha256']
assert sha(G/'cl_portfolio')==read(ROOT/'results/cl_ladder_1031_20261104/PORTFOLIO_BUILD1031.json')['binary']['sha256']

# Apply Git path exclusions BEFORE metadata discovery or grep. 1045/1047
# have exactly named owner-permitted exceptions below, never traversed.
excluded=['joint_long','jl964','tt1015','tolerant_windows_1015','longjob','long_job','1045','1047']
pathspec=[':(glob)results/*/*.json']+[':(exclude,icase)results/*'+v+'*' for v in excluded]
steps={1004,*range(1006,1049)};inventory=[];unique={};fields=[];ids=set();coverage=set();heads=[]
def scan(z,context,trail=''):
    if isinstance(z,dict):
        for k,v in z.items():
            low=k.lower();path=trail+'/'+k
            if low in {'book','bid','book_id','gutenberg_id','pg_id','pg','ebook_id','text_id'} and str(v).isdigit():ids.add(int(v))
            if low=='id' and 'book' in trail.lower() and str(v).isdigit():ids.add(int(v))
            if low=='books' or ('ids' in low and any(s in low for s in ['used','reserv','book','source','gutenberg'])):
                fields.append(dict(**context,field=path,value=v))
                if isinstance(v,list):ids.update(int(t) for t in v if str(t).isdigit())
            scan(v,context,path)
    elif isinstance(z,list):
        for i,v in enumerate(z):scan(v,context,trail+'/'+str(i))
    elif isinstance(z,str):
        ids.update(map(int,re.findall(r'(?:gutenberg\.org/(?:ebooks|cache/epub)/|\bPG|\bpg|A27_|A30_)(\d{3,6})',z)))
for lane in range(1,16):
    clone=ROOT.with_name('NoitaEyePuzzle'+('' if lane==1 else '-lane'+str(lane)))
    if not (clone/'.git').exists():continue
    refs=['HEAD','origin/main'] if clone==ROOT else ['HEAD']
    for ref in refs:
        head=subprocess.check_output(['git','rev-parse',ref],cwd=clone,text=True).strip()
        heads.append(dict(clone=str(clone),ref=ref,head=head))
        paths=subprocess.check_output(['git','ls-files','--',*pathspec],cwd=clone,text=True).splitlines()
        if ref!='HEAD':
            paths+=subprocess.check_output(['git','diff','--name-only','--diff-filter=AM','HEAD',head,'--',*pathspec],cwd=clone,text=True).splitlines()
        paths=sorted(set(paths))
        safe=[p for p in paths if len(Path(p).parts)==3 and p.endswith('.json')
              and not any(x in p.lower() for x in excluded)
              and any(re.search(r'(?<!\d)'+str(s)+r'(?!\d)',p) for s in steps)
              and not re.search('EYE|INPUT|PACKET|ANSWER|TRUTH|WITNESS|CALLS|FRAME|MENU|OUTPUT',Path(p).name,re.I)]
        allow={p for p in safe if re.search('RESERV|SOURCE|BOOK|FRESH|MODEL|CORPUS|FREEZE|PROTOCOL|USAGE',Path(p).name,re.I)}
        for j in range(0,len(safe),200):
            got=subprocess.run(['git','grep','--threads=1','-I','-l','-e','"used_ids"','-e','"books"',head,'--',*safe[j:j+200]],cwd=clone,text=True,capture_output=True)
            assert got.returncode in [0,1]
            allow.update(s.split(':',1)[1] for s in got.stdout.splitlines())
        # These are the only exceptions to the protected-path exclusion.
        for p in ['results/longjob_handover_1045_20261105/PINS1045.json',
                  'results/longjob_handover_1045_20261105/RESERVATIONS1045.json',
                  'results/cl_naming_1047_20261105/PINS1047.json',
                  'results/cl_naming_1047_20261105/RESERVATIONS1047.json']:
            allow.add(p)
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
# The protected1015reservation is covered through the prior allowed union,
# never by opening its own alias. A union is conservative for no-gate pilots.
inherited=read(ROOT/'results/root_prior_1048_20261105/RESERVATIONS1048.json')
scan(inherited,dict(path='results/root_prior_1048_20261105/RESERVATIONS1048.json',blob='inherited'))
explicit={56900,56902,56903,56904,56602,56603,56605,56608,57210,57211,57212,57215}
ids.update(explicit)
write(G/'reservation_inventory.json',dict(heads=heads,files=inventory,fields=fields,used_or_reserved_ids=sorted(ids)))
write(R/'RESERVATIONS1049.json',dict(status='EXPOSED_PROSE_PILOTS_ONLY_NO_GATE_BOOKS_SELECTED',
    pilot_books=[56600,56601],used_ids=[56600,56601],reserved_ids=[],
    forbidden_union=sorted(ids),coverage=sorted(coverage),missing_direct_metadata=sorted(steps-coverage),
    inherited_coverage=inherited.get('coverage',[]),inventory=pin(G/'reservation_inventory.json'),
    records=len(inventory),unique_blobs=len(unique),explicit_books_and_used_ids_fields=len(fields),
    protected1015='Only inherited reservation union; no own path or alias accessed',
    running1045_1047='Only committed exact PINS/RESERVATIONS files read; no followed paths or other outputs',
    gate_freshness='No fresh recovery gate proposed in this stage; refresh audit and select books if REQUEST_DRAFT is required',
    seeds='1049xxxxxx; Eye nulls1049900000+4*j+i'))
write(R/'PINS1049.json',dict(start_utc=START.isoformat(),files=files,binaries=binaries,
    eye_payload_read_or_hashed=False,packet_hash_from_metadata='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f',
    packet_path_from_metadata=read(ROOT/'results/eye_framing_redteam_959_20261103/PINS.json').get('packet_path'),
    lengths=L,opening_cuts=OPEN,workers=1,threads=1,owned=OWNED,
    limits=dict(awake_minutes=210,machine_minutes=200,closeout_minutes=20)))
write(R/'SCOPE_AUDIT1049.json',dict(initial_filename_discovery='One initial git ls-files query listed PINS filenames including protected names before the scope audit was read. No protected content read or hashed in that discovery. Subsequent discovery applies corrected filter before reads.',
    forbidden_contents_read=False,private_fixture_access=False,eye_payload_access=False,
    protected_exceptions='Only explicitly permitted committed1045/1047 PINS/RESERVATIONS metadata; no referenced protected file followed',
    shared_files_modified=False,long_job_status_or_process_access=False))
clock('stage0_complete',records=len(inventory),unique_blobs=len(unique),coverage=sorted(coverage))
checkpoint('stage0 pins and reservation audit')
