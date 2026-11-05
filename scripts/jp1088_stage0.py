"""Exact dependency pins plus the corrected 1066 safe reservation audit."""
from jp1088_common import *
STEPS = {1004, *range(1006,1089)}
DENY = ['joint_long','jl964','longjob','long_job','long-job','lj1050','1045','1050',
        'tt1015','tolerant_windows_1015','cl_census_anneal_1035','m69_queue_1082',
        '/generated/','/raw/','/truth/','/answers/']
def main():
    clock('stage0_before'); status('stage0')
    paths = ['AGENTS.md','notes/B2EYE_JOINTLONG_20261103.md',
      'notes/JOINT_LONGRUN_PRICE_20261103.md','notes/LONGJOB_HANDOVER_20261105.md',
      'notes/KNOWN_PLAINTEXT_REDTEAM_20261103.md','notes/STRUCTURED_ACTIONS_CRIB_20261103.md',
      'notes/COPY_CORES_20261105.md','notes/COPYTRANSPORT_20261105.md','notes/QUEUE_RUN_20261105.md',
      'scripts/jl964_smt.py','scripts/jl964_cube.py','scripts/jl964_native.cpp',
      'scripts/jl964_geometry.py','scripts/jl964_prepare.py','scripts/jl964_source.py',
      'scripts/jl964_independent.py','scripts/kprt965_pilot_v1.cpp',
      'scripts/kprt965_diagnostic_v2.cpp','scripts/sact970_solver.cpp',
      'scripts/sact970_joint.py','scripts/sact970_model.py',
      'scripts/jq1082_m69.py','scripts/jq1082_common.py',
      'results/joint_long_964_20261103/JOINT_LONG_PROTOCOL.json',
      'results/joint_long_964_20261103/CODE_FREEZE.json',
      'results/joint_long_964_20261103/INPUTS.json',
      'results/joint_long_964_20261103/BOOKS.json',
      'results/longjob_handover_1045_20261105/COLLECTED964.json',
      'results/kp_redteam_965_20261103/KP_RESULTS.json',
      'results/kp_redteam_965_20261103/PILOT_RUNGS.json',
      'results/kp_redteam_965_20261103/NULLS.json',
      'results/kp_redteam_965_20261103/SHA_MANIFEST.json',
      'results/struct_actions_970_20261103/ACTION_FAMILIES.json',
      'results/struct_actions_970_20261103/RECOUNT.json',
      'results/struct_actions_970_20261103/SHA_MANIFEST.json',
      'results/copy_cores_1071_20261105/CORES1071.json',
      'results/copytransport_1085_20261105/TRANSPORT_THEORY1085.md',
      'results/queue_run_1082_20261105/REQUEST_DRAFT_1082_READY.json',
      'results/queue_run_1082_20261105/JOBQUEUE1082.json',
      'results/a27_speed_20261102/READABILITY_V3.md']
    checks=[]; missing=[]
    for name in paths:
        p=ROOT/name
        if p.exists(): checks.append(pin(p))
        else: missing.append(name)
    v=next(x for x in checks if x['path'].endswith('READABILITY_V3.md'))
    assert v['sha256']=='cc6867808a675554dfbcc516044727363b94fe4041ea63567a3fab7da863dd69'
    packets=[]
    for row in read(OLD/'INPUTS.json')['jobs']:
        for kind in ('input','answer'):
            x=row[kind];p=ROOT/'results/joint_long_964_20261103/generated'/('inputs' if kind=='input' else 'answers')/(row['id']+'.json')
            z=dict(id=row['id'],kind=kind,expected_sha256=x['sha256'],exists=p.exists())
            if p.exists():
                z.update(pin(p));assert z['sha256']==x['sha256']
            packets.append(z)
    write(R/'PINS1088.json',dict(files=checks,missing=missing,packets=packets,
          owner_rule='98% plus proven ciphertext-equivalence; >=3/4 fresh frozen plants; exact all-body re-encryption; matched nulls unreadable',
          A27_v3='report-only',Eye_access=False,live_tree_access=False,
          owned=['scripts/jp1088_*','generated/jp1088','results/joint_passage_1088_20261106',
                 'notes/JOINT_PASSAGE_20261106.md','notes/pending/step1088_IDEAS_ROWS.md'],
          discovery_exception='Initial filename-only rg --files over notes/scripts/results was broader than exact-path guidance. No protected content was opened or hashed; all subsequent reads use exact paths or namespace-filtered committed metadata.'))
    node=next(n for n in ast.parse((ROOT/'scripts/an1063_stage0.py').read_text()).body
              if isinstance(n,ast.FunctionDef) and n.name=='audit')
    src=ast.unparse(node).replace("'-e', '\"reserved_or_used_book_ids\"'", "'-e', '\"reserved_or_used_book_ids\"', '-e', '\"books\"'")
    if '--local-refs' in sys.argv:
        # Reservation authority is current local commits in every lane. Avoid
        # an optional network refresh delaying the bounded precheck.
        src=src.replace("subprocess.run(['git', '-c', 'pack.threads=1', 'fetch', 'origin', 'main'], check=True)", 'pass')
    exec(compile(src,'corrected1066_safe_audit1088','exec'),globals())
    inv=globals()['audit']('1088');used=set(inv['ids'])
    chosen=[v for v in range(58000,65000) if v not in used][:32]
    assert len(chosen)==32
    write(R/'RESERVATIONS1088.json',dict(before_any_new_plant=True,
          reserved_ids=chosen,used_ids=[],books=[dict(book=v,role='fresh-plant-candidate') for v in chosen],
          required_steps=sorted(STEPS),audit={k:v for k,v in inv.items() if k not in ('ids','hashes')},
          seeds='1088xxxxxx',scope='safe committed metadata; explicit used_ids/books; protected namespaces excluded before content reads; no claim about inaccessible reservations'))
    clock('stage0_checkpoint',pins=len(checks),missing=missing,packet_files_available=sum(z['exists'] for z in packets),
          reservation_observations=inv['observations'],reserved=chosen)
if __name__=='__main__':main()
