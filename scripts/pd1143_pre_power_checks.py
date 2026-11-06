"""Serial exact validation after automatic search/opening-filter refinement."""
from pd1143_common import *
def main():
    for script in ['drive_controls','drive_core']:
        clock('stage3_latest_'+script+'_before')
        subprocess.run([sys.executable,'-B',str(ROOT/f'scripts/pd1143_{script}.py')],check=True,cwd=ROOT)
    import pd1143_drive_models as dm
    import pd1143_drive_core as dc
    import pd1143_eye as independent
    d=next(x for x in dm.DESIGNS if x['id']=='P_ECHO');rr=random.Random(1143298000);ct=[[rr.randrange(83) for _ in range(n)] for n in L];cert=dc.core(d,ct);assert cert['status']=='CHECKED_DELETION_MINIMAL' and cert['direct_opening_core'];check=independent.check_core(d,ct,cert)
    p=G/'outputs/software_direct_opening_P_ECHO.json';write(p,cert)
    write(R/'DIRECT_OPENING_CORE_CONTROL1143.json',dict(status='PASS',design=d['id'],seed=1143298000,certificate=pin(p),check=check,full_literal_extensions=all(x['literal_full_extension_checked'] for x in cert['deletions']),synthetic_only=True))
    assert not (R/'PILOT_INPUT_SEAL_DRIVE1143.json').exists()
    write(R/'POWER_IMPLEMENTATION_FREEZE1143.json',dict(status='FROZEN_BEFORE_NEW_PILOT_INPUTS',implementation='Same mathematical12rules; exact independent opening-dial empty-domain precheck, then automatic CP for P; C/E exact intersections. Selectionfirstlegalautomatickey, no language.',power_call_cap_seconds=10,CP_solver_cap_seconds=9,auxiliary_first_death_budget_seconds=10,calibration='Pexactopeningprecheckplus1secondautomaticCP;64iidand64fork/maskconditionedpackets. Unknowntruth gives ratebounds, not a0pointestimate. Actualpower/gate/Eye retain9seconds.',core='Opening-only83offset exhaustive proofs with literal full extensions first; otherwise exact sparse CP, batch reductions and checked one-atom deletions. Stage5shared2400seconddeadline; WALL gets no exclusion.',controls=pin(R/'CONTROLS_DRIVE1143.json'),fullkey=pin(R/'FULLKEY_CONTROLS1143.json'),feedback=pin(R/'FEEDBACK_CORE_CONTROLS1143.json'),direct_opening=pin(R/'DIRECT_OPENING_CORE_CONTROL1143.json'),runtime=[pin(ROOT/'scripts'/n) for n in ['pd1143_drive_models.py','pd1143_power_solver.py','pd1143_drive_core.py','pd1143_drive_consumer.py','pd1143_drive_campaign.py','pd1143_finaleye.py']],Eye_reads=0))
    checkpoint('stage3 final exact automatic controls and implementation freeze before new fresh pilot inputs')
if __name__=='__main__':main()
