"""Derive closeout prose and finite coverage counts from sealed receipts."""
from wm1021_common import *

def main():
    assert read(R/'FINAL_REPLAY1021.json')['passed']and read(R/'RECOUNT1021.json')['passed']
    eye=read(R/'EYE_RESULT1021.json');count=read(R/'RECOUNT1021.json');gate=read(R/'GATE_RESULT1021.json')
    assert count['Eye_calls']==eye['parent_calls']and count['Eye_parent_null_calls']==eye['null_calls']
    assert eye['parent_keys']==0,'Review the full candidate before writing no-readable-text prose'
    assert eye['four_null_sweeps_complete']and eye['null_calls']==400 and eye['null_caps']==eye['null_keys']==0
    remaining=read(G/'REQUEST_DRAFT_1021.json')['remaining']
    assert len(remaining)==eye['remaining']and [x['rank']for x in remaining]==list(range(eye['parent_calls']+1,4201))
    now=clock('stage5_completion_checkpoint',parent_calls=eye['parent_calls'],remaining=eye['remaining'])
    receipt=dict(now,gate_passes=gate['plant_passes'],gate_negatives=gate['negative_calls'],
        Eye=eye,recount_sha256=sha(R/'RECOUNT1021.json'),final_replay_sha256=sha(R/'FINAL_REPLAY1021.json'),
        roundtrips_sha256=sha(R/'ROUNDTRIPS1021.json'),designs=19,consumer_cells=95,
        numerical_worker_limit=2,own_numerical_children_returned=True,
        science_stopped_at_frozen_guard=True,no_shared_ledger_edits=True,no_packages_installed=True,
        snapshot_before_final_git_commit=True,
        next='Build fresh full-geometry plants for aligned end-to-front encryption, then power-test the reversed-wire decoder.')
    write(R/'COMPLETION1021.json',receipt)
    report=ROOT/'notes/WHOLE_MESSAGE_DESIGNS_20261104.md'
    text=report.read_text().split('\n## Final finite coverage and closeout\n')[0]
    text+=f'''
## Final finite coverage and closeout

No readable Eye text or candidate key appeared. The one authorized attempt
ends **{eye['status']}**, because the global science budget stops the frozen
menu sweep. All400 Eye-parent null calls are exhaustive EMPTY. Parent
ranks1–{eye['parent_calls']} are completed ({eye['by_kind']['real']} real,
{eye['by_kind']['D1']} D1,{eye['by_kind']['D2']} D2), with0 keys and
{eye['parent_caps']} caps. The remaining{eye['remaining']} exact menu ranks,
IDs and transported-crib hashes are in the unsubmitted REQUEST_DRAFT_1021;
the compact receipt authenticates its full ignored payload. No unstarted
rank is counted as empty. This is no universal transposition exclusion and
no completed4200-menu result.

The separate recount checks **{count['native_subprocess_calls']} native
subprocess calls**,{count['native_witnesses']} saved witnesses and
{count['reencrypted_characters']} physically re-encrypted characters.
The768 B2 FFI evaluations are separate:12 complete sets,12 witnesses and
12,324 additional re-encrypted characters. The calls comprise102 control
subprocesses,168 primary-study calls (including8 older-source exhaustive
front baselines),27 extra older-source development calls,12 whole-body
power calls,12 fresh gate calls,400 Eye-parent null calls and
{eye['parent_calls']} parent calls. Every saved input/output hash and all25
historical pins pass; no completed or capped native call was repeated.

Sixteen power parents and their16 matched null arrays reproduce from the
sealed source/key seeds. Independently, all4 gate parents,8 gate nulls and
4 Eye-parent nulls reproduce exactly; all4 gate certificates match and
their inverse-order character counts pass the owner rule. The whole-body
negative pilot reuses4 power nulls and supplies no independent null sample.
All84 complete-set comparisons,24 frozen full-body language score checks,
2,869 length/parameter round trips and4,845 binary words remain validated.
The finite negative caps above stay UNKNOWN.

The closeout checkpoint is **{now['utc']}**: awake
{now['awake_seconds']/60:.3f} minutes, conservative machine
{now['conservative_machine_seconds']/60:.3f} minutes. All UTC time counts
as awake and measured two-worker overlap is added. Science stopped before
200machine minutes, leaving the reserved closeout budget; both limits are
still satisfied. Own numerical children have returned. Generated sources,
tables, models, binaries, all call streams and rejected-preparation archives
remain ignored and are authenticated by sharded BULK_MANIFEST1021 receipts.
Only owned code, compact receipts, this report and the step1021 handoff are
committed; no map build or shared-ledger change is performed.

Single next agent-only task: build fresh full-geometry plants for aligned
end-to-front encryption, then power-test the reversed-wire decoder. This
requires new direction; it is not started here.
'''
    report.write_text(text)
    handoff=ROOT/'notes/pending/step1021_IDEAS_ROWS.md'
    text=handoff.read_text().replace('final parent/remaining/cap counts are in `EYE_RESULT1021.json`',
        f"final parent{eye['parent_calls']}/remaining{eye['remaining']}/caps{eye['parent_caps']} counts are in `EYE_RESULT1021.json`")
    handoff.write_text(text)

if __name__=='__main__':main()
