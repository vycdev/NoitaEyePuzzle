"""Freeze authorized replays and safe metadata reservations before research."""
from er1087_common import *
STEPS={1004,*range(1006,1088)}
DENY=['joint_long','jl964','longjob','long_job','long-job','lj1050','1045','1050','tt1015','tolerant','cl_census_anneal_1035','/generated/','/raw/','/truth/','/answers/']
def main():
    clock('stage0_start',restart_at='2026-11-05T22:12:22Z',original_start_preserved=True)
    (G/'.gitignore').write_text('*\n')
    node=next(n for n in ast.parse((ROOT/'scripts/an1063_stage0.py').read_text()).body if isinstance(n,ast.FunctionDef) and n.name=='audit')
    src=ast.unparse(node).replace("'-e', '\"reserved_or_used_book_ids\"'","'-e', '\"reserved_or_used_book_ids\"', '-e', '\"books\"'")
    exec(compile(src,'corrected1066_metadata1087','exec'),globals())
    inv=globals()['audit']('1087');used=set(inv['ids'])
    chosen=[v for v in range(50000,77000) if v not in used][:320]
    assert len(chosen)==320
    write(R/'RESERVATIONS1087.json',dict(before_any_plant=True,reserved_ids=chosen,used_ids=[],books=[dict(book=v,slot=i//40,candidate=i%40) for i,v in enumerate(chosen)],required_steps=sorted(STEPS),audit={k:v for k,v in inv.items() if k not in ['ids','hashes']},seeds='1087xxxxxx',scope='Corrected1066 safe committed top-level descriptors, explicit used_ids and books; protected aliases excluded before reads; own1087 reservation follows audit.'))
    write(G/'foreign_union1087.json',dict(ids=inv['ids'],hashes=inv['hashes']))
    replay=[('CYL7',1079),('MATRIX9',1079),('TERNARY',1081),('LENSREV',1081),('P',1081),('CARILLON',1084),('VAULT',1084),('CYL7_FI29',1083),('MATRIX9_EN32',1083)]
    files=['AGENTS.md','results/copytransport_1085_20261105/DESIGN_FREEZE1085.json','results/copytransport_1085_20261105/INTERVAL_STALL1085.json','results/best_first_1080_20261105/SEARCH_BUDGET1080.json','results/best_first_1080_20261105/IMPLEMENTATION1080.json','results/free_select_1076_20261105/SELECTOR1076.json','results/free_select_1076_20261105/finnish/SELECTOR1076.json']
    dirs={1079:'marathon85_1079_20261105',1081:'steptable_1081_20261105',1084:'marathon86_1084_20261105',1083:'starprop_1083_20261105'}
    seals=[]
    for name,step in replay:
        d=ROOT/'results'/dirs[step]
        assert d.exists(),d
        for p in sorted(d.glob(name+'*')):
            if any(k in p.name for k in ['EYE_CLASS_SEAL','EYE_KEY_SEAL','EYE_NULLCERT','gate_OUTPUT_SEAL','gate_owner_OUTPUT_SEAL','gate_NULLCERT','gate_owner_NULLCERT']):seals.append(pin(p))
    # A27 pin is a safe metadata descriptor, never its protected alias.
    for p in (ROOT/'results').glob('*1075*/A27_V3_PIN1075.json'):files.append(str(p.relative_to(ROOT)))
    write(R/'PINS1087.json',dict(start_utc=START.isoformat(),packet_sha256_metadata_only=PACKET_SHA,files=[pin(ROOT/p) for p in files],replay_seals_and_certificates=seals,owner_rule='>=3/4 fresh cases; >=98% plaintext; every residual constructively ciphertext-equivalent under a legal key; every body reencryption exact; matched nulls unreadable; unique plaintext exact.',workers=2,threads_each=1,launcher=pin(ROOT/'scripts/er1087_common.py'),eye_access='Only nine named frozen census replays and their parent nulls; Stage2 only after fresh owner gates.',hard_seconds=12600))
    write(R/'REPLAY_FREEZE1087.json',dict(before_any_numerical_call=True,items=[dict(model=n,step=s,scope='Eye parent, all four Eye-parent nulls, four gate complete class sets',gate='gate_owner' if n=='MATRIX9_EN32' else 'gate') for n,s in replay],per_call_seconds=300,stop_on_disagreement=True,independence='No imports from m85_1079, st1081, sp1083 or m86_1084; independent transition construction, exact constraint solver and literal certificate checker.'))
    clock('stage0_complete',reserved=len(chosen),observations=inv['observations'],unique_blobs=inv['unique_blobs'],missing_steps=inv['missing_steps'])
    checkpoint('pin replay list, owners rule and fresh book reservations')
if __name__=='__main__':main()
