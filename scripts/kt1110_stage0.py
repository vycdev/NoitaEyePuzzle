"""Administrative pins and structurally fail-closed freshness before any plant."""
from kt1110_common import *
STEPS={1004,*range(1006,1111)}
DENY=['joint_long','jl964','longjob','long_job','long-job','lj1050','1045','1050','tt1015','tolerant','cl_census_anneal_1035','sp1083','starprop','jq1082','queue_run','m69_queue','er1087','embed_rebuild','jp1088','joint_passage','m88_1098','marathon88_1098','lb1097','latentbank_1097','ls1101','mc1109','multicard','lt1105','lettertick','/generated/','/raw/','/truth/','/answers/']
def safe_metadata_path(p):
    return len(Path(p).parts)==3 and not any(v in p.lower() for v in DENY) and not re.search(r'(?<!\d)(1105|1109)(?!\d)',p)
def audit_builder():
    tree=ast.parse((ROOT/'scripts/an1063_stage0.py').read_text())
    node=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='audit')
    candidates=[n for n in ast.walk(node) if isinstance(n,ast.If) and any(isinstance(b,ast.Continue) for b in n.body) and any(isinstance(v,ast.Name) and v.id=='DENY' for v in ast.walk(n.test))]
    assert len(candidates)==1,'Fail closed: audit upstream filter shape changed'
    candidates[0].test=ast.UnaryOp(op=ast.Not(),operand=ast.Call(func=ast.Name(id='safe_metadata_path',ctx=ast.Load()),args=[ast.Name(id='p',ctx=ast.Load())],keywords=[]))
    lists=[n for n in ast.walk(node) if isinstance(n,ast.List) and {'"used_ids"','"reserved_or_used_book_ids"'}<={v.value for v in n.elts if isinstance(v,ast.Constant) and isinstance(v.value,str)}]
    assert len(lists)==1,'Fail closed: reservation grep shape changed'
    lists[0].elts.extend([ast.Constant(value='-e'),ast.Constant(value='"books"')])
    ns=dict(globals());exec(compile(ast.fix_missing_locations(ast.Module(body=[node],type_ignores=[])),'kt1110_checked_audit','exec'),ns)
    return ns['audit']
def fold():
    raw=(ROOT/'notes/IDEAS.md').read_bytes();rows=[];deferred=[]
    for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
        rel=str(p.relative_to(ROOT));match=re.search(r'step(\d+)',p.name)
        step=match[1] if match else None
        log=subprocess.check_output(['git','log','origin/main','--format=%H %s','--',rel],text=True)
        if step and log:
            log+='\n'+subprocess.check_output(['git','log','origin/main','--format=%H %s','--grep='+step],text=True)
        closed=bool(log and re.search(r'(?im)^\w+ .*'+(step or '(?!)')+r'.*(closeout|finish|final.*(close|deliver|report|audit)|handoff|closing)',log))
        if not closed and step:
            # Some lanes publish the report at stage5, then a terminal validation
            # commit without editing the pending payload a second time.
            closed=bool(re.search(r'(?im)^\w+ .*'+step+r'.*stage ?5.*(report|manifest)',log) and re.search(r'(?im)^\w+ .*'+step+r'.*final validation',log))
        if not closed:deferred.append(dict(path=rel,reason='No final close commit for this pending payload is on origin/main'));continue
        payload=p.read_bytes();save=G/'ledger_fold'/p.name;save.parent.mkdir(parents=True,exist_ok=True);save.write_bytes(payload)
        if payload not in raw:raw+=b'\n\n'+payload
        rows.append(dict(path=rel,sha256=hashlib.sha256(payload).hexdigest(),bytes=len(payload),on_origin_main=True));p.unlink()
    if rows:(ROOT/'notes/IDEAS.md').write_bytes(raw)
    old=read(R/'LEDGER_FOLD1110.json') if (R/'LEDGER_FOLD1110.json').exists() else dict(rows=[])
    write(R/'LEDGER_FOLD1110.json',dict(rows=old['rows']+rows,deferred=deferred,origin_main_snapshot=subprocess.check_output(['git','rev-parse','origin/main'],text=True).strip(),rule='Only step-final-close committed on origin/main; 1109 content remains forbidden until its final close. Commit metadata may establish a close without requiring a second edit of the pending file. No pending payload duplicated.'))
    return rows

def main():
    clock('stage0_before')
    tests={'results/multicard_1109_20261106/RESERVATIONS1109.json':False,'results/lettertick_1105_20261106/RESERVATIONS1105.json':False,'results/m69_queue_1082/RESERVATIONS1082.json':False,'results/tolerant_bound_1006/RESERVATIONS1006.json':False,'results/tt1015/PINS1015.json':False,'results/foo/generated/BOOKS1100.json':False,'results/deckfamily_1107_20261106/RESERVATIONS1107.json':True,'results/kclass_1106_20261106/RESERVATIONS1106.json':True,'results/unarydeath_1100_20261106/RESERVATIONS1100.json':True}
    assert all(safe_metadata_path(p)==want for p,want in tests.items())
    inv=audit_builder()('1110');inventory=read(G/'freshness_1110_inventory.json')
    assert all(safe_metadata_path(r['path']) for r in inventory['files'])
    used=set(inv['ids']);chosen=[v for v in range(100000,120000) if v not in used][:160]
    write(R/'RESERVATIONS1110.json',dict(before_any_plant=True,reserved_ids=chosen,used_ids=[],books=[dict(book=v,slot=i//40) for i,v in enumerate(chosen)],required_steps=sorted(STEPS),audit={k:v for k,v in inv.items() if k not in ['ids','hashes']},filter_tests=tests,structural_filter_matches=1,protected_steps_excluded_before_content=[1105,1109],qualification='Accessible committed administrative descriptors only. 1105/1109 prohibited outputs excluded entirely; no book novelty claim over those inaccessible namespaces. Synthetic-only stages do not consume books.'))
    paths=['AGENTS.md','scripts/c1k1_eye_frame933.py','scripts/efrt959_frame.py','scripts/df1107_common.py','scripts/df1107_independent.py','scripts/df1107_native.cpp','scripts/df1107_family.py','scripts/df1107_certify.py','scripts/kc1106_model.py','scripts/kc1106_freshness_safe.py','scripts/m86_1084_nulls.py','scripts/m85_1079_nulls.py','scripts/rt1065_screen.py','scripts/rt1065_native.cpp','scripts/fs1076_selector.py','results/free_select_1076_20261105/SELECTOR1076.json','results/kclass_1106_20261106/KCLASS1106.json','results/unarydeath_1100_20261106/UNARY_SCREEN1100.json','results/deckfamily_1107_20261106/DOMAIN_SOUNDNESS1107.md','results/deckfamily_1107_20261106/REDTEAM_CONTROLS1107.json','results/deckfamily_1107_20261106/EXPLICIT_CERTIFICATES1107.json','results/deckfamily_1107_20261106/CORE_ATLAS1107.json','results/deckdomain_1104_20261106/CORE_REPLAY1104.json','results/deckdomain_1104_20261106/EYE_DOMAIN1104.json','notes/KCLASS_20261106.md','notes/DECKFAMILY_20261106.md','notes/WIRESELECT_20261106.md']
    owner=(ROOT/'AGENTS.md').read_text().split('# Superseded:')[0]
    write(R/'PINS1110.json',dict(start_utc=START.isoformat(),hard_limit_seconds=12600,workers=1,threads=1,files=[pin(p) for p in paths],packet_sha256_metadata_only='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f',packet_hash_to_verify_from_933_adapter_at_access=True,Eye_raw_read_or_hash=False,owner_gate_sha256=hashlib.sha256(owner.encode()).hexdigest(),forbidden=['mc1109/multicard_1109_20261106/MULTICARD','lt1105/lettertick_1105_20261106/LETTERTICK','m69_queue_1082','scratch/finnish_language_fixture_private.json'],owned=['scripts/kt1110_*','generated/kt1110/','results/ktier_1110_20261106/','notes/KTIER_20261106.md','notes/IDEAS.md','research-map.html'],bulk1107_readonly_root='/Users/vycdev/code/NoitaEyePuzzle-lane2/generated/df1107'))
    rows=fold()
    (ROOT/'notes/KTIER_20261106.md').write_text('# KTIER1110 — sparse public deck actions\n\nStart: 2026-11-06T06:58:16Z. Hard cap: 12,600 continuous awake seconds; one worker.\n\nStage 0 pins and fail-closed administrative freshness complete before any plant. No raw Eye input read or hashed. Inherited core summaries are explicitly allowed calibration facts, not a fresh Eye test.\n')
    if rows:
        subprocess.run([sys.executable,'-B','scripts/build_research_map.py'],check=True);subprocess.run(['node','tests/test_research_map.cjs'],check=True)
    clock('stage0_complete',observations=inv['observations'],missing=inv['missing_steps'],folded=len(rows))
    checkpoint('stage0 pins fail-closed freshness and ledger fold',extra=['notes/IDEAS.md','research-map.html',*[r['path'] for r in rows]] if rows else [])
if __name__=='__main__':main()
