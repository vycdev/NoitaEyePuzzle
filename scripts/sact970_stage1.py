"""Freeze families, build owned solvers, validate and commit-ready checkpoint."""
from sact970_source import *
from sact970_controls import controls

def main():
    start=boundary('stage1_start');tic=time.monotonic();machine_at_start=used()
    if (D/'ACTION_FAMILIES.json').exists():
        if read(D/'ACTION_FAMILIES.json')!=family_record():assert (D/'ENGINEERING_V0.json').exists();write(D/'ACTION_FAMILIES.json',family_record())
    else:write(D/'ACTION_FAMILIES.json',family_record())
    for script in ('sact970_build.py','sact970_joint_build.py'):
        subprocess.run([sys.executable,'-B',str(ROOT/'scripts'/script)],check=True)
    subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts/sact970_solver.cpp'),'-o',str(G/'solver')],check=True)
    fetch()
    # Controls are development only; no formal pilot input exists yet.
    controls()
    before=used()
    write(D/'SOLVER_FREEZE.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),families=pin(D/'ACTION_FAMILIES.json'),
       sources=[pin(p) for p in sorted((ROOT/'scripts').glob('sact970_*')) if p.is_file()],binary=pin(G/'solver'),
       controls=pin(D/'CONTROLS.json'),books=pin(D/'BOOKS.json'),pilot_generated=False,
       cap_seconds=180,null_cap_seconds=30,workers=1,
       provenance='Owned native fork of byte-preserved generated965 diagnostic_v2; latent-letter frontend copies948 formulation with family constraints, separate owned imports; no964 arm is run.'))
    rows=pilot_inputs()
    # Charge elapsed engineering work once; recovery calls already charged.
    charged_calls=used()-machine_at_start
    charge('stage1_build_source_controls_admin',max(0,time.monotonic()-tic-charged_calls))
    boundaries=[json.loads(line) for line in (D/'CLOCK.jsonl').read_text().splitlines()]
    first_start=next(row['utc'] for row in boundaries if row['stage']=='stage1_start')
    assert (dt.datetime.now(dt.timezone.utc)-dt.datetime.fromisoformat(first_start)).total_seconds()<2400
    write(D/'STAGE1.json',dict(label='CONTROLS_PASS',families=5,pilot_inputs=len(rows),checkpoint=boundary('stage1_complete')))
    print('Stage1 complete: five families and independent controls pass',flush=True)

if __name__=='__main__':main()
