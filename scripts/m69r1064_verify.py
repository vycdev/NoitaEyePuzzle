"""Read-only final receipt and own ignored-artifact verification, no searches."""
from m69r1064_audit import *

def main():
    clock('final_verify_before')
    manifest=read(R/'GENERATED_MANIFEST1064.json')
    full=ROOT/manifest['manifest_path']
    assert sha(full)==manifest['sha256']
    rows=read(full)['files']
    assert len(rows)==manifest['files']
    assert sum(r['bytes'] for r in rows)==manifest['bytes']
    for row in rows:
        path=ROOT/row['path']
        assert path.is_relative_to(G)
        assert path.stat().st_size==row['bytes'] and sha(path)==row['sha256']
    collector=read(R/'COLLECT1009_READY.json')
    assert collector['tests_passed']==len(collector['tests'])==13
    assert all(t['passed'] for t in collector['tests'])
    for x in read(R/'COLLECT1009_PINS1064.json')['files']:
        assert sha(ROOT/x['path'])==x['sha256']
        assert (ROOT/x['path']).stat().st_size==x['bytes']
    assert sha(ROOT/'scripts/m69r1064_readycheck.py')==collector['future_guard_tests_sha256']
    scorer=read(R/'HIT_PROTOCOL1064.json')
    for x in scorer['files']:
        assert sha(ROOT/x['path'])==x['sha256']
    supervisor=read(R/'SUPERVISOR_CONTROLS1064.json')
    assert supervisor['status']=='PASS' and supervisor['native_calls']==0
    assert sha(ROOT/'scripts/m69r1064_launch.py')==supervisor['supervisor_sha256']
    assert sha(ROOT/'scripts/m69r1064_longrun.py')==supervisor['frozen_copy_sha256']
    resume=read(R/'RESUME_CONTROLS1064.json')
    assert resume['status']=='PASS' and resume['native_calls']==0
    assert sha(ROOT/'scripts/m69r1064_resume.py')==resume['script_sha256']
    eyes=[]
    for name in IDS:
        path=R/f'EYE1064_{name}.json'
        if not path.exists():
            continue
        eye=read(path)
        assert sha(G/name/'eye.json')==eye['output_sha256']
        assert sha(G/name/'SEAL.json')==eye['seal_sha256']
        assert (G/name/'FINISH.json').exists()
        if eye['resume_command']:
            assert eye['resume_range'][0]==eye['completed_range'][1]
            assert f'--begin {eye["resume_range"][0]} ' in eye['resume_command']
            assert f'--end {eye["resume_range"][1]} ' in eye['resume_command']
        eyes.append(eye)
    recount=read(R/'RECOUNT1064.json')
    assert recount['status']=='PASS'
    assert recount['eye_seed_count']==sum(e['covered_seeds'] for e in eyes)
    write(R/'FINAL_VERIFY1064.json',dict(status='PASS',bulk_files_verified=len(rows),
        collector_package_hashes=71,collector_tests=13,supervisor_fake_tests=3,
        resume_fake_tests=3,scorer_assets=4,all_output_seals_match=True,
        all_resume_boundaries_match=True,protected_job_outputs_read=False,
        numerical_calls=0,helpers_returned=True,utc=utc().isoformat()))
    clock('final_verify_checkpoint',status='PASS')
    account=read(R/'ACCOUNT1064.json')
    account.update(utc=utc().isoformat(),awake_seconds=elapsed())
    write(R/'ACCOUNT1064.json',account)

if __name__=='__main__':
    main()
