"""Archive an explicit capability stop; cannot evaluate or authorize an Eye run."""
from common import *
from finalizer import finalize


def main():
    clock('stage4 eligibility check before any binding seal')
    check_policy()
    cap=read(OUT/'CAPABILITY.json')
    assert cap['status']=='STOP_CAPABILITY_FAIL'
    assert read(OUT/'INDEPENDENT.json')['status']=='PASS'
    assert read(OUT/'VALIDATION.json')['status']=='PASS'
    reg=read(OUT/'PILOT_REGISTRATION.json')
    save('FREEZE.json',dict(status='NOT_ELIGIBLE_CAPABILITY_FAILED',
        binding_protocol_sealed=False,binding_frozen_utc=None,
        archival_utc=dt.datetime.now(dt.timezone.utc).isoformat(),
        protocol_sha256=pin(OUT/'PROTOCOL.md')['sha256'],
        pilot_registration_utc=reg['utc'],pilot_registration_sha256=pin(OUT/'PILOT_REGISTRATION.json')['sha256'],
        capability_sha256=pin(OUT/'CAPABILITY.json')['sha256'],
        rehearsals_sha256=pin(OUT/'VALIDATION.json')['sha256'],
        independent_sha256=pin(OUT/'INDEPENDENT.json')['sha256'],
        code_pins=[pin(OUT/n) for n in ('common.py','prepare.py','orthant.py','pilot.py',
                  'independent.py','validate.py','finalizer.py','closeout.py')],
        failed_conditions=cap['failed_conditions'],Eye_evaluated=False,
        reason='Explicit Stage3 stop after failures(b,c). This archival record is not a binding seal or permission to evaluate the Eye.'))
    save('EYE_RESULT.json',finalize(False,
        reason='Stage3(b) moderate shift and(c) Q4 -> TB3 both fail0/64; Stage4 prohibited',
        binding_reference_complete_n=read(OUT/'REFERENCE.json')['complete_n'],
        primary_p_status='NOT_COMPUTED',secondary_card_p_status='NOT_COMPUTED',
        secondary_mahalanobis_p_status='NOT_COMPUTED',
        orthant_signs=None,beyond_5th_95th=None,
        descriptive_cohort_ps=None,readable_text=False))
    clock('stage4 checkpoint NOT_RUN_BY_CAPABILITY_GATE')
    clock('stage5 eligibility check; no target or direction computations')
    g=groups();L=legacy()
    save('DIRECTION.json',dict(status='NOT_RUN_BY_CAPABILITY_GATE',Eye_evaluated=False,
        leave_one_coordinate_out=None,top_knob_direction=None,
        later_64_pair_preregistration=None,
        reason='Stage5 depends on a completed Stage4. No target p, sign, ranking or projected direction is permissible after the failed capability gate.',
        saved_cohort_inventory=[dict(cohort=k,total=len(v),complete=len(L.matrix(v)[0]),
             orthant_p=None,median_movement=None,ranking=None) for k,v in sorted(g.items())],
        other_requested_families_status='QM8, source arms A-E and further m/L saved-cohort expansion not opened after stop; not a missing-input claim.'))
    clock('stage5 checkpoint NOT_RUN_BY_CAPABILITY_GATE')
    save('RUN_NOTES.json',dict(access_deviations=[],
        precheck_events=[
            dict(event='python command absent from shell PATH',resolution='Explicit owner venv interpreter used for all computations'),
            dict(event='nice -n10 returned Operation not permitted in sandbox',resolution='Priority reduction unavailable; one serial worker and numerical pools1 maintained; no other process changed'),
            dict(event='Exact float equality in preparation rejected a5e-19 slope difference',resolution='Before scoring, replaced preparation-only marginal audit with documented1e-12 relative/1e-14 absolute tolerance; max difference5.551115123125783e-17 over3200 rows. Cached vectors and scoring definitions untouched')],
        no_new_key_source_cipher_draws=True,synthetic_only=True,
        target_scalar_definitions_known=True,raw_Eye_reads=0,Eye_depth_evaluations=0,
        downloads=0,installs=0,private_fixture_access=0,external_posts=0,
        shared_files_edited=[],other_clone_writes=0,recovery_gate_credit=0))
    files=[pin(p) for p in sorted(GEN.iterdir()) if p.is_file()]
    for a in files:a['path']=str(Path(a['path']).relative_to(ROOT))
    save('GENERATED_MANIFEST.json',dict(files=files,total_bytes=sum(p['bytes'] for p in files),
        regeneration='REPRODUCE.md',content='Authenticated saved synthetic vectors, numeric pilot arrays, labelled finalizer-routing fixtures only.'))
    save('STATUS.json',dict(status='COMPLETE_CAPABILITY_STOP',failed_conditions=cap['failed_conditions'],
        stages={'1':'PASS','2':'REGISTERED','3':'FAIL_b_c_VERIFIED','4':'NOT_RUN_BY_GATE','5':'NOT_RUN_BY_GATE'},
        Eye_evaluated=False,readable_text=False,cipher_SIGNAL=False,Tier2=False,recovery_credit=0))
    clock('research and receipt closeout checkpoint')


if __name__=='__main__':main()
