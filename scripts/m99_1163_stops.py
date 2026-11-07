"""Honor the frozen positive-pilot stop; checkpoint unused later stages."""
from m99_1163_common import *
def main(stage):
    pilot=read(R/'COPYSTRUCT_PILOT1163.json');assert not pilot['admitted']
    assert read(R/'KILL_TABLE1163.json')['survivors']==[]
    clock(f'stage{stage}_start',reason='Frozen positive-copy pilot stop')
    if stage==3:
        ladder=dict(status='UNRUN',reason='COPYSTRUCT1163pilot wins3/8, required6/8. Frozen stop forbids candidate admission and decoder promotion.',survivors=0,exact_consumers_validated=0,reduced_oracles='NOT_REACHED',faults_and_mutants='NOT_REACHED',rungs={k:dict(status='UNRUN',plants_attempted=0,nulls_attempted=0) for k in ('K','C24','C12','R')},L_star=None,REQUEST_DRAFT_1163_READY=False,pilot_seeds_unused=[1163100000,1163100001,1163150000,1163150001])
        write(R/'LADDER1163.json',ladder)
        write(R/'OWNER_GATE1163.json',dict(status='NOT_RUN',reason=ladder['reason'],eligible_designs=[],plants_attempted=0,plants_planned=4,nulls_attempted=0,nulls_planned=4,correct_counts=[],residual_equivalence_certificates=[],pass_count=None,passed=[],owner_rule_unchanged=True,gate_seeds_unused=list(range(1163400000,1163400004)),null_seeds_unused=list(range(1163450000,1163450004))))
        with (ROOT/'notes/MARATHON99_20261107.md').open('a') as f:f.write('\n## Stage 3 — frozen stop\n\nNo candidate is admitted because the positive screen fails its own frozen pilot. K, C24, C12 and R are all UNRUN; no first-plant WALL or recovery failure is inferred. L* is not established. No candidate consumer/oracle/fault/mutant validation is claimed, no owner gate is generated or run, and no long-job request is issued. This is the explicit pilot-stop rule, not a missing implementation or an execution failure. All recovery/gate seeds remain unused.\n')
        clock('stage3_complete',ladder='UNRUN',gate='NOT_RUN');checkpoint('stage3 honor failed positive pilot no decoder or gate promotion')
    else:
        freeze=dict(status='FROZEN_STOP_NO_ADMITTED_DESIGN',reason='Explicit owner instruction: if COPYSTRUCTcannot separate a positive reference at n8, stop the screen. Frozen wins3/8<6/8.',eye_imports=0,packet_read=False,packet_hashed=False,framing='933/959c0dropped; nine reset bodies,1027cells; not opened in this task',known_packet_sha256='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f',models=[],decoder_attempts=0,per_admitted_design_calls=0,no_eye_run_released=True,pilot_protocol=pin(R/'COPYSTRUCT_PROTOCOL1163.json'),pilot_result=pin(R/'COPYSTRUCT_PILOT1163.json'))
        write(R/'FREEZE1163.json',freeze)
        write(R/'EYE_VERDICTS1163.json',dict(status='UNRUN',reason=freeze['reason'],eye_imports=0,rows=[],admitted_designs=0,eye_calls_attempted=0,eye_parent_nulls=dict(SAT=0,UNSAT=0,CAPPED=0,UNRUN=4),iid=dict(SAT=0,UNSAT=0,CAPPED=0,UNRUN=8),opening_conditioned=dict(SAT=0,UNSAT=0,CAPPED=0,UNRUN=8),scope='Requested comparison slots are unrun, not generated and not negative results. No per-design trial exists with zero admitted designs.',readable_eye_outputs=0,SAT_keys_returned=0,random_shared_UNSAT=None,first_deaths=[]))
        with (ROOT/'notes/MARATHON99_20261107.md').open('a') as f:f.write('\n## Stage 4 — no Eye release\n\nFREEZE1163 records the binding no-admitted-design stop. The actual Eye packet is neither read nor hashed; there is no decoder invocation, legality result, first death or random-shared UNSAT. The four Eye-parent, eight independent random and eight opening-conditioned comparison slots are UNRUN, not zero-SAT completed controls. No readable Eye text or new cipher signal is produced.\n')
        clock('stage4_complete',eye_imports=0,eye_calls=0);checkpoint('stage4 frozen no-Eye disposition after admission stop')
if __name__=='__main__':main(int(sys.argv[1]))
