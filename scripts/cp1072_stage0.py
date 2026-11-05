"""Committed metadata audit, with protected namespaces excluded before listing."""
from cp1072_common import *
STEPS={1004,*range(1006,1073)}
DENY=['joint_long','jl964','longjob','long_job','long-job','lj1050','1045','1050','tt1015','tolerant','cl_census_anneal_1035','/generated/','/raw/','/truth/','/answers/']
def main():
    clock('stage0_before')
    # Extract only the previously corrected audit; never import its campaign.
    node=next(n for n in ast.parse((ROOT/'scripts/an1063_stage0.py').read_text()).body if isinstance(n,ast.FunctionDef)and n.name=='audit')
    src=ast.unparse(node).replace("'-e', '\"reserved_or_used_book_ids\"'","'-e', '\"reserved_or_used_book_ids\"', '-e', '\"books\"'")
    exec(compile(src,'corrected1066_metadata_filter1072','exec'),globals())
    inv=globals()['audit']('1072')
    write(R/'RESERVATIONS1072.json',dict(status='AUDITED_BEFORE_PLANTS',audit={k:v for k,v in inv.items()if k not in ['ids','hashes']},inherited_used_or_reserved_ids=inv['ids'],reserved_ids=[],used_ids=[],books=[],source='Locally generated integer-symbol proof plants; no new public corpus used or reserved.',seeds='1072xxxxxx',requested_steps=sorted(STEPS),own1072_metadata='This reservation; not present in pre-write inventory.',protected_policy=DENY,discovery_correction='Initial filename-only rg inventory over scripts/notes/results/data was broader than exact-path rule. No protected/private content opened or hashed. All later result reads use named allowlisted files or corrected committed metadata audit.'))
    files=[]
    groups={1:['m81_1054_engine.cpp','m81_1054_independent.cpp','m81_1054_eye.py','m81_1054_solver.py','m81_1054_model.py'],2:['m82_1061_engine.cpp','m82_1061_independent.cpp','m82_1061_models.py','m82_1061_eye.py','ss1062_engine.cpp','ss1062_fold.py','rt1065_decode_v3.cpp','rt1065_decode_v3.py','rt1065_eye_v3.py'],3:['m69c_989_menu.cpp','m69c_989_rng.cpp','m69c_989_native.py','m69c_989_engine.py','m69c_989_reference.py','m69c_989_source.py','m69c_989_run.py','m69c_989_nulls.py','m69c_989_nullcert.py','m69r1064_resume.py']}
    for lane,names in groups.items():
        for name in names:files.append(pin(clone(lane)/'scripts'/name))
    for rel in ['results/m69c_989_20261103/FREEZE989.json','results/m69c_989_20261103/GATE_RESULTS989.json','results/m69c_989_20261103/REQUEST_DRAFT_989.json','results/m69run_1064_20261105/PINS1064.json','results/m69run_1064_20261105/NULLS1064_M69-05.json','results/m69run_1064_20261105/EYE1064_M69-05.json']:
        files.append(pin(ROOT/rel))
    maps=clone(2)/'results/redteam_invariant_1065_20261105/MAPS1065.json';files.append(pin(maps))
    passages=[{k:m[k]for k in ['i','j','s','t','u','v','n','d']}for m in read(maps)]
    write(R/'MAPS1072.json',dict(coordinates='Zero-based half-open c1-framed bodies; body order E1,W1,E2,W2,E3,W3,E4,W4,E5.',detected_passages=passages,consumer_use='None of the native legality kernels consumes this list. Null makers protect actual detected isomorphs; synthetic source builders use separate declared copied-span lists.',opening_forks=TREE))
    # Pin existing exact named binaries if available; rebuild only under owned storage if needed.
    binaries=[]
    for rel,lanes in [('results/m69c_989_20261103/generated/sweep.dylib',(3,)),('results/m69c_989_20261103/generated/menu.dylib',(3,)),('results/m69c_989_20261103/generated/null.dylib',(3,)),('results/marathon81_1054_20261105/generated/engine',(1,)),('results/marathon82_1061_20261105/generated/engine',(2,)),('results/source_seams_1062_20261105/generated/engine',(2,)),('results/redteam_invariant_1065_20261105/generated/v3/decode_engine',(2,))]:
        try:binaries.append(pin(locate(rel,lanes)))
        except FileNotFoundError:binaries.append(dict(path=rel,status='MISSING_NAMED_BINARY; owned rebuild from pinned source planned'))
    raw=ROOT/'data/derived/messages.json';assert sha(raw)==RAW_SHA
    write(R/'PINS1072.json',dict(start_utc=START.isoformat(),workers=1,numerical_cutoff_utc=(START+dt.timedelta(minutes=160)).isoformat(),closeout_cutoff_utc=(START+dt.timedelta(minutes=200)).isoformat(),hard_cutoff_utc=(START+dt.timedelta(minutes=210)).isoformat(),files=files,binaries=binaries,raw=pin(raw),framed_packet_sha256=PACKET_SHA,eye_content_not_yet_opened=True,protected_long_job_touched=False,owned=['scripts/cp1072_*','results/copy_premise_1072_20261105/','generated/cp1072/','notes/COPY_PREMISE_20261105.md','notes/pending/step1072_IDEAS_ROWS.md']))
    clock('stage0_checkpoint',metadata_observations=inv['observations'],coverage=inv['coverage'],missing=inv['missing_steps'],pins=len(files),passages=len(passages))
if __name__=='__main__':main()
