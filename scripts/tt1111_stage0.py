"""Fail-closed administrative source audit; no puzzle-input content access."""
from tt1111_common import *
STEPS={1004,*range(1006,1112)}
DENY=['joint_long','jl964','longjob','long_job','long-job','lj1050','1045','1050','tt1015','tolerant','cl_census_anneal_1035','sp1083','starprop','jq1082','queue_run','m69_queue','er1087','embed_rebuild','jp1088','joint_passage','m88_1098','marathon88_1098','lb1097','latentbank_1097','ls1101','mc1109','kt1110','job_copy','job-copy','/generated/','/raw/','/truth/','/answers/']
def safe_metadata_path(p):
    # Positive basename allowlist: no arbitrary scientific metadata is opened.
    return len(Path(p).parts)==3 and not any(v in p.lower() for v in DENY) and bool(re.fullmatch(r'RESERVATIONS\d{4}\.json',Path(p).name))
def main():
    clock('stage0_before')
    cases={'results/lettertick_1105_20261106/RESERVATIONS1105.json':True,'results/deckfamily_1107_20261106/RESERVATIONS1107.json':True,'results/mc1109/RESERVATIONS1109.json':False,'results/kt1110/RESERVATIONS1110.json':False,'results/m69_queue_1082/RESERVATIONS1082.json':False,'results/x/generated/RESERVATIONS1111.json':False,'results/tolerant_bound_1006/RESERVATIONS1006.json':False,'results/lettertick_1105_20261106/EYE_NULL_INPUT_SEAL1105.json':False}
    assert all(safe_metadata_path(p)==v for p,v in cases.items())
    tree=ast.parse((ROOT/'scripts/an1063_stage0.py').read_text())
    node=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='audit')
    candidates=[n for n in ast.walk(node) if isinstance(n,ast.If) and any(isinstance(b,ast.Continue)for b in n.body) and any(isinstance(v,ast.Name)and v.id=='DENY'for v in ast.walk(n.test))]
    assert len(candidates)==1,'Fail closed: upstream audit filter shape changed'
    candidates[0].test=ast.UnaryOp(op=ast.Not(),operand=ast.Call(func=ast.Name(id='safe_metadata_path',ctx=ast.Load()),args=[ast.Name(id='p',ctx=ast.Load())],keywords=[]))
    lists=[n for n in ast.walk(node)if isinstance(n,ast.List)and {'"used_ids"','"reserved_or_used_book_ids"'}<={v.value for v in n.elts if isinstance(v,ast.Constant)and isinstance(v.value,str)}]
    assert len(lists)==1
    lists[0].elts.extend([ast.Constant(value='-e'),ast.Constant(value='"books"')])
    ns=dict(globals());exec(compile(ast.fix_missing_locations(ast.Module(body=[node],type_ignores=[])),'safe_reservations1111','exec'),ns)
    inv=ns['audit']('1111');assert all(safe_metadata_path(r['path'])for r in read(G/'freshness_1111_inventory.json')['files'])
    used=set(inv['ids']);pool=[i for i in range(60000,75000)if i not in used];random.Random(1111000000).shuffle(pool);chosen=pool[:320];assert len(chosen)==320
    write(R/'RESERVATIONS1111.json',dict(before_plants=True,reserved_ids=chosen,used_ids=[],books=[dict(book=b,slot=i//40)for i,b in enumerate(chosen)],required_steps=sorted(STEPS),audit={k:v for k,v in inv.items()if k not in ['ids','hashes']},scope='Positive RESERVATIONSdddd.json allowlist only, asserted AST filter before every content read; used_ids and books traversed recursively. Freshness conditional on accessible committed reservation disclosures; nonreservation source descriptors deliberately excluded.',path_tests=cases,seeds=dict(controls=1111100000,power=1111200000,gate=1111400000)))
    seal=read(OLD/'EYE_NULL_INPUT_SEAL1105.json')
    # The seal contains paths and hashes only. Never touch these packet paths here.
    assert seal['parent']['sha256']==PACKET_SHA
    files=['results/lettertick_1105_20261106/CATALOGUE_FREEZE1105.json','results/lettertick_1105_20261106/SOUNDNESS1105.md','results/lettertick_1105_20261106/SOUNDNESS_EXTENDED1105.md','results/lettertick_1105_20261106/SCREEN1105.json','results/lettertick_1105_20261106/CONTROLS1105.json','results/lettertick_1105_20261106/EYE_NULL_INPUT_SEAL1105.json','scripts/m86_1084_nulls.py','scripts/lt1105_model.py','scripts/lt1105_facts.py','scripts/lt1105_arc.py','scripts/df1107_independent.py','results/deckfamily_1107_20261106/DOMAIN_SOUNDNESS1107.md','generated/lt1105/retained_members.json']
    ms=read(ROOT/'generated/lt1105/retained_members.json');assert len(ms)==341
    write(G/'letter_members.json',ms)
    write(R/'PINS1111.json',dict(start_utc=START.isoformat(),hard_awake_seconds=12600,workers=1,files=[pin(ROOT/p)for p in files],packet_metadata=seal,parent_packet_not_read_or_hashed=True,retained_count=len(ms),retained=pin(G/'letter_members.json'),protected=DENY,owner=pin(ROOT/'AGENTS.md'),stages1_2='Synthetic only; all Eye packet paths unopened',stage3='Only powered arm, after committed FREEZE1111',stage4='Only Eye-open powered qualified subset after fresh owner gate'))
    (ROOT/'notes/TICKTIER_20261106.md').write_text('No readable Eye text appeared.\n\n# TICKTIER — step 1111, lane 3\n\nStart: 2026-11-06T07:18:56Z; 12,600-second measured awake cap, one serial worker. Stage 0 pins and source reservations are sealed; synthetic checker qualification is next. No Eye packet has been read or hashed in this task.\n')
    (ROOT/'notes/pending/step1111_IDEAS_ROWS.md').write_text('Step 1111 is qualifying a sound clock/tick relaxation on synthetic puzzle packets. Eye access remains conditional on a powered frozen pilot.\n\n| Tier | Step | Proposal | Status | Evidence |\n|---|---|---|---|---|\n| 1 | 1111 | LETTER_TICK pair and clock-domain relaxation | IN PROGRESS | notes/TICKTIER_20261106.md |\n')
    clock('stage0_complete',observations=inv['observations'],missing=inv['missing_steps'],reserved=len(chosen))
    checkpoint('stage 0 pins and fail-closed source reservations')
if __name__=='__main__':main()
