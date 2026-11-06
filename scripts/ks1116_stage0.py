"""Asserted administrative allowlist, read-only inherited verdicts, reservations."""
from ks1116_common import *
STEPS={1004,*range(1006,1117)}
DENY=['joint_long','jl964','longjob','long_job','long-job','lj1050','1045','1050','tt1015','tolerant','cl_census_anneal_1035','sp1083','starprop','jq1082','queue_run','m69_queue','er1087','embed_rebuild','jp1088','joint_passage','lb1097','latentbank_1097','ls1101','pe1115','passeq','m91_1114','marathon91','/generated/','/raw/','/truth/','/answers/']
TAGS=['RESERV','SOURCE','BOOK','CORPUS','USAGE','SELECTION','FRESHNESS','MODELS','FREEZE','PROTOCOL','PINS','SELECTOR','SCORER']
def allowed(p):
    return len(Path(p).parts)==3 and not any(v in p.lower()for v in DENY)and not re.search(r'(?<!\d)(1114|1115)(?!\d)',p)and bool(re.search('|'.join(TAGS),Path(p).name,re.I))and not re.search('EYE|INPUT|PACKET|ANSWER|TRUTH|WITNESS|CALLS|FRAME|MENU|OUTPUT|GENERATED',Path(p).name,re.I)and any(re.search(r'(?<!\d)'+str(n)+r'(?!\d)',p)for n in STEPS)
def audit():
    # Reuse the repaired fail-closed audit body, replacing only its namespace.
    tree=ast.parse((ROOT/'scripts/nt1113_stage0.py').read_text())
    nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name=='audit'];assert len(nodes)==1
    guards=[n for n in ast.walk(nodes[0])if isinstance(n,ast.Assert)and 'allowed' in ast.unparse(n.test)]
    assert len(guards)==2,'Fail closed: both pre-batch and per-blob assertions required'
    ns=dict(globals());exec(compile(ast.Module(body=nodes,type_ignores=[]),'asserted_metadata1116','exec'),ns)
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
    write(R/'LEDGER_FOLD1116.json',dict(rows=rows,deferred=deferred,origin_main=subprocess.check_output(['git','rev-parse','origin/main'],text=True).strip()))
    return rows
def main():
    clock('stage0_before')
    tests={'results/passeq_1115_20261106/RESERVATIONS1115.json':False,'results/marathon91_1114_20261106/PINS1114.json':False,'results/m69_queue_1082/RESERVATIONS1082.json':False,'results/tolerant_bound_1006/RESERVATIONS1006.json':False,'results/tt1015/PINS1015.json':False,'results/foo/generated/BOOKS1100.json':False,'results/ktier_1110_20261106/RESERVATIONS1110.json':True,'results/kclass_1106_20261106/RESERVATIONS1106.json':True,'results/foo_1112/PACKET_INPUT1112.json':False,'results/nametree_1113_20261106/SOURCES1113.json':True}
    assert all(allowed(p)==v for p,v in tests.items());inv=audit();assert all(allowed(r['path'])for r in read(G/'freshness_inventory.json')['files'])
    catalog=[];pins=[]
    for offset in [2001,2026,2051,2076]:
        url=f'https://www.gutenberg.org/ebooks/search/?query=l.english&sort_order=downloads&start_index={offset}';p=G/f'catalogue_{offset}.html';p.write_bytes(urllib.request.urlopen(url,timeout=30).read());catalog+=list(map(int,re.findall(r'/ebooks/(\d+)',p.read_text())));pins.append(dict(url=url,pin=pin(p)))
    chosen=sorted(set(catalog)-set(inv['ids']));assert len(chosen)>=8
    write(R/'RESERVATIONS1116.json',dict(status='RESERVED_BEFORE_SOURCE_CONTENT_OR_PLANTS',reserved_ids=chosen,used_ids=[],books=[dict(book=b,role='prospective_prose_candidate')for b in chosen],required_steps=sorted(STEPS),audit={k:v for k,v in inv.items()if k not in ['ids','hashes']},filter_tests=tests,structural_audit_matches=1,asserted_guards=2,catalogues=pins,excluded_running_steps=[1114,1115],qualification='Accessible administrative descriptors only; no freshness claim against excluded namespaces or missing descriptors. Protected1066aliases excluded before content.'))
    old=ROOT/'results/ktier_1110_20261106';meta=read(old/'SWEEP1110.json');members={r['uid']:r for r in read(ROOT/'generated/kt1110/sweep_members.json')}
    def rows(p):
        with Path(p).open()as f:return {int(r['id']):r for r in csv.DictReader(f)}
    eyes=rows(ROOT/'generated/kt1110/sweep/Eye.csv');nulls=[rows(ROOT/f'generated/kt1110/sweep/Eye_null{i}.csv')for i in range(4)]
    opens=[]
    for uid,r in sorted(eyes.items()):
        if int(r['tier']):continue
        m=members[uid];assert m['model']['arm']=='U'and m['subfamily']=='B_shared'
        opens.append(dict(**m,null_OPEN=[int(n[uid]['tier'])==0 for n in nulls]))
    assert len(opens)==meta['OPEN']==40
    write(R/'MEMBERS1116.json',opens)
    files=['AGENTS.md','scripts/c1k1_eye_frame933.py','scripts/efrt959_frame.py','scripts/kt1110_native.cpp','scripts/kt1110_independent.py','scripts/kt1110_mincores.py','scripts/m86_1084_nulls.py','scripts/rt1065_screen.py','scripts/rt1065_native.cpp','scripts/fs1076_selector.py','scripts/fs1076_readability.py','scripts/m74g_1014_v3.py','scripts/kc1106_model.py','notes/KCLASS_20261106.md','notes/KTIER_20261106.md','notes/NAMEBEAM_20261106.md','notes/NAMETREE_20261106.md','results/free_select_1076_20261105/SELECTOR1076.json','results/free_select_1076_20261105/SCORER1076.json',*['results/ktier_1110_20261106/'+f for f in ['KTIER1110.json','SWEEP1110.json','MINCORE_ATLAS1110.json','DOMAIN_SOUNDNESS1110.md']],'generated/kt1110/sweep_members.json','generated/kt1110/sweep/Eye.csv',*['generated/kt1110/sweep/Eye_null'+str(i)+'.csv'for i in range(4)]]
    write(R/'PINS1116.json',dict(start_utc=START.isoformat(),workers=1,threads=1,hard_limit_seconds=12600,stage_deadlines_seconds=[900,3900,7200,9600,11400,12600],files=[pin(p)for p in files],packet_sha256_metadata_only='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f',Eye_reads=0,Eye_hashes=0,owner_gate_sha256=hashlib.sha256((ROOT/'AGENTS.md').read_text().split('# Superseded:')[0].encode()).hexdigest(),owner_gate='3/4fresh >=98%correct; all residual differences ciphertext-equivalent under a legal exact-reencrypting key; matched nulls readable-free; unique plaintext exact.',readability_rule_sha256='cc6867808a675554dfbcc516044727363b94fe4041ea63567a3fab7da863dd69',owned=['scripts/ks1116_*','generated/ks1116/','results/kshare_1116_20261106/','notes/KSHARE_20261106.md','notes/IDEAS.md','research-map.html'],forbidden=['pe1115','m91_1114','long-job copies','results/m69_queue_1082/generated/','scratch/finnish_language_fixture_private.json']))
    rows=fold()
    (ROOT/'notes/KSHARE_20261106.md').write_text('# KSHARE — step 1116\n\nStart **2026-11-06T09:20:34Z**; 12,600 measured awake seconds maximum, one worker and one numerical thread. Stage 0 pins 40 inherited Eye-OPEN member IDs and verdict-only null statuses; no Eye ciphertext read or hash. Shared letter maps and naming will be tested on synthetic packets before any conditional Eye access.\n')
    if rows:
        subprocess.run([sys.executable,'-B','scripts/build_research_map.py'],check=True);subprocess.run(['node','tests/test_research_map.cjs'],check=True)
    clock('stage0_complete',observations=inv['observations'],reserved=len(chosen),members=len(opens),folded=len(rows))
    checkpoint('stage0 pins members fail-closed freshness reservations and terminal ledger fold',extra=['notes/IDEAS.md','research-map.html',*[r['path']for r in rows]]if rows else [])
if __name__=='__main__':main()
