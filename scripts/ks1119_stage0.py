"""Asserted administrative allowlist, read-only inherited verdicts, reservations."""
from ks1119_common import *
STEPS={1004,*range(1006,1120)}
DENY=['joint_long','jl964','longjob','long_job','long-job','lj1050','1045','1050','tt1015','tolerant','cl_census_anneal_1035','sp1083','starprop','jq1082','queue_run','m69_queue','er1087','embed_rebuild','jp1088','joint_passage','lb1097','latentbank_1097','ls1101','pc1118','passcore','m91w1117','marathon91whole','m91whole','/generated/','/raw/','/truth/','/answers/']
TAGS=['RESERV','SOURCE','BOOK','CORPUS','USAGE','SELECTION','FRESHNESS','MODELS','FREEZE','PROTOCOL','PINS','SELECTOR','SCORER']
def allowed(p):
    return len(Path(p).parts)==3 and not any(v in p.lower()for v in DENY)and not re.search(r'(?<!\d)(1117|1118)(?!\d)',p)and bool(re.search('|'.join(TAGS),Path(p).name,re.I))and not re.search('EYE|INPUT|PACKET|ANSWER|TRUTH|WITNESS|CALLS|FRAME|MENU|OUTPUT|GENERATED',Path(p).name,re.I)and any(re.search(r'(?<!\d)'+str(n)+r'(?!\d)',p)for n in STEPS)
def audit():
    # Reuse the repaired fail-closed audit body, replacing only its namespace.
    tree=ast.parse((ROOT/'scripts/nt1113_stage0.py').read_text())
    nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name=='audit'];assert len(nodes)==1
    guards=[n for n in ast.walk(nodes[0])if isinstance(n,ast.Assert)and 'allowed' in ast.unparse(n.test)]
    assert len(guards)==2,'Fail closed: both pre-batch and per-blob assertions required'
    ns=dict(globals());exec(compile(ast.Module(body=nodes,type_ignores=[]),'asserted_metadata1119','exec'),ns)
    return ns['audit']()
def fold():
    raw=(ROOT/'notes/IDEAS.md').read_bytes();rows=[];deferred=[]
    for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
        rel=str(p.relative_to(ROOT));m=re.fullmatch(r'step(\d+)_IDEAS_ROWS.md',p.name);step=m[1]if m else None
        log=subprocess.check_output(['git','log','origin/main','--format=%H %s','--grep='+step],text=True)if step else ''
        closes=[v for v in log.splitlines()if re.search(r'final.*(close|deliver|report|audit)|closeout|handoff|closing',v,re.I)]
        if not closes:deferred.append(dict(path=rel,reason='No final close commit on origin/main; payload not read'));continue
        blob=p.read_bytes();save=G/'ledger_fold'/p.name;save.parent.mkdir(parents=True,exist_ok=True);save.write_bytes(blob)
        if blob not in raw:raw+=b'\n\n'+blob
        rows.append(dict(path=rel,pin=pin(save),final_close_commit=closes[0].split()[0]));p.unlink()
    if rows:(ROOT/'notes/IDEAS.md').write_bytes(raw)
    write(R/'LEDGER_FOLD1119.json',dict(rows=rows,deferred=deferred,origin_main=subprocess.check_output(['git','rev-parse','origin/main'],text=True).strip()))
    return rows
def main():
    clock('stage0_before')
    tests={'results/passcore_1118_20261106/RESERVATIONS1118.json':False,'results/m91whole_1117_20261106/PINS1117.json':False,'results/m69_queue_1082/RESERVATIONS1082.json':False,'results/tolerant_bound_1006/RESERVATIONS1006.json':False,'results/tt1015/PINS1015.json':False,'results/foo/generated/BOOKS1100.json':False,'results/ktier_1110_20261106/RESERVATIONS1110.json':True,'results/kclass_1106_20261106/RESERVATIONS1106.json':True,'results/foo_1112/PACKET_INPUT1112.json':False,'results/nametree_1113_20261106/SOURCES1113.json':True}
    assert all(allowed(p)==v for p,v in tests.items());inv=audit();assert all(allowed(r['path'])for r in read(G/'freshness_inventory.json')['files'])
    catalog=[];pins=[]
    for offset in [2201,2226,2251,2276]:
        url=f'https://www.gutenberg.org/ebooks/search/?query=l.english&sort_order=downloads&start_index={offset}';p=G/f'catalogue_{offset}.html';p.write_bytes(urllib.request.urlopen(url,timeout=30).read());catalog+=list(map(int,re.findall(r'/ebooks/(\d+)',p.read_text())));pins.append(dict(url=url,pin=pin(p)))
    chosen=sorted(set(catalog)-set(inv['ids']));assert len(chosen)>=8
    write(R/'RESERVATIONS1119.json',dict(status='RESERVED_BEFORE_SOURCE_CONTENT_OR_PLANTS',reserved_ids=chosen,used_ids=[],books=[dict(book=b,role='prospective_prose_candidate')for b in chosen],required_steps=sorted(STEPS),audit={k:v for k,v in inv.items()if k not in ['ids','hashes']},filter_tests=tests,structural_audit_matches=1,asserted_guards=2,catalogues=pins,excluded_running_steps=[1117,1118],qualification='Accessible administrative descriptors only; no freshness claim against excluded namespaces or missing descriptors. Protected1066aliases excluded before content.'))
    prior=ROOT/'results/kshare_1116_20261106'
    opens=read(prior/'MEMBERS1116.json');assert len(opens)==40
    write(R/'MEMBERS1119.json',opens)
    oldpins=read(prior/'PINS1116.json')
    files=[r['path'] for r in oldpins['files'] if not r['path'].startswith('generated/kt1110/sweep/')]
    files += ['notes/KSHARE_20261106.md',*[str(p.relative_to(ROOT)) for p in sorted((ROOT/'scripts').glob('ks1116_*'))],*[str(p.relative_to(ROOT)) for p in sorted(prior.glob('*')) if p.is_file()]]
    for seal in ['PILOT_INPUT_SEAL1116.json','PILOT_OUTPUT_SEAL1116.json']:
        def walk(x):
            if isinstance(x,dict):
                if 'path' in x and 'sha256' in x: files.append(x['path'])
                else:
                    for v in x.values():walk(v)
            elif isinstance(x,list):
                for v in x:walk(v)
        walk(read(prior/seal))
    write(R/'PINS1119.json',dict(start_utc=START.isoformat(),workers=1,threads=1,hard_limit_seconds=12600,stage_deadlines_seconds=[900,4500,7500,9900,11400,12600],files=[pin(p)for p in sorted(set(files))],packet_sha256_metadata_only=oldpins['packet_sha256_metadata_only'],Eye_reads=0,Eye_hashes=0,owner_gate_sha256=oldpins['owner_gate_sha256'],owner_gate=oldpins['owner_gate'],readability_rule_sha256=oldpins['readability_rule_sha256'],forbidden=['pc1118','m91w1117','long-job copies','results/m69_queue_1082/generated/','scratch/finnish_language_fixture_private.json']))
    rows=fold()
    (ROOT/'notes/KSHARE2_20261106.md').write_text('# KSHARE — step 1119\n\nStart **2026-11-06T10:23:20Z**; 12,600 measured awake seconds maximum, one worker and one numerical thread. Stage 0 pins 40 inherited Eye-OPEN member IDs and verdict-only null statuses; no Eye ciphertext read or hash. Shared letter maps and naming will be tested on synthetic packets before any conditional Eye access.\n')
    if rows:
        subprocess.run([sys.executable,'-B','scripts/build_research_map.py'],check=True);subprocess.run(['node','tests/test_research_map.cjs'],check=True)
    clock('stage0_complete',observations=inv['observations'],reserved=len(chosen),members=len(opens),folded=len(rows))
    checkpoint('stage0 pins members fail-closed freshness reservations and terminal ledger fold',extra=['notes/IDEAS.md','research-map.html',*[r['path']for r in rows]]if rows else [])
if __name__=='__main__':main()
