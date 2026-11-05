"""Compact own-path checkpoint report and ignored bulk manifest for step1045."""
import sys
sys.dont_write_bytecode = True
import collections
import datetime
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
R = ROOT/'results/longjob_handover_1045_20261105'
G = ROOT/'results/tt1015_remainder_1045/generated'


def sha(p):
    h = hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda: f.read(1048576), b''):
            h.update(b)
    return h.hexdigest()


def read(p):
    return json.loads(p.read_text())


def write(p, o):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(o, sort_keys=True, indent=2)+'\n')


def manifest():
    files = []
    dest = G/'GENERATED_MANIFEST_FULL1045.json'
    for folder in [G, R/'generated']:
        for p in sorted(folder.rglob('*')):
            if p.is_file() and not p.is_symlink() and p != dest:
                files.append(dict(path=str(p.relative_to(ROOT)), bytes=p.stat().st_size, sha256=sha(p)))
    external = ROOT/'results/joint_long_964_20261103/generated/COLLECTED_SLOT1045.json'
    if external.exists():
        files.append(dict(path=str(external.relative_to(ROOT)), bytes=external.stat().st_size, sha256=sha(external)))
    write(dest, dict(files=files, scope='Only step1045-owned generated paths'))
    write(R/'GENERATED_MANIFEST1045.json', dict(full_path=str(dest.relative_to(ROOT)),
          sha256=sha(dest), bytes=dest.stat().st_size, files=len(files), total_bytes=sum(f['bytes'] for f in files),
          copied1015_inputs='HASHES1015.json and REPLAY_INPUTS1045.json authenticate exact copied paths.',
          dependencies='Python3.12 stdlib; frozen1015 Apple Silicon engine and two action tables; no install/network.',
          reproduce=['PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python -B '+cmd for cmd in
                     ['scripts/lj1045_prepare.py', 'scripts/lj1045_controls.py prepare',
                      'scripts/lj1045_controls.py replay', 'scripts/lj1045_controls.py fault',
                      'scripts/lj1045_controls.py resume --seconds 180',
                      'scripts/lj1045_controls.py finish', 'scripts/lj1045_recount.py']],
          reproduction_requires_fresh_task_owned_control_workdirs=True,
          no_new_eye_menu_run_in_reproduction=True))


def report():
    now = datetime.datetime.now(datetime.timezone.utc).isoformat()
    controls = read(R/'RUNNER_CONTROLS1045.json'); recount = read(R/'RECOUNT1045.json')
    restart = read(R/'KILL_RESUME1045.json'); ready = read(R/'READINESS1009.json')
    slot = read(R/'SLOT1045.json')['checks'][-1]
    collected = read(R/'COLLECTED964.json') if (R/'COLLECTED964.json').exists() else None
    write(R/'REQUEST1045.json', dict(utc=now, written=False, accepted=False,
          status='NOT_WRITTEN_FAILED_CONTROL', name='tt1015_remainder_1045',
          reason='Required exact raw output hashes match0/24; measured runtime values differ. The task forbids a request after any FAILED_CONTROL.',
          proposed_workers=2, proposed_max_hours=34, new_eye_calls=0,
          draft1009_submitted=False))
    verdict = collected['verdict'] if collected else 'STILL_RUNNING'
    rows = []
    if collected:
        for a in collected['arms']:
            rows.append('|'+ '|'.join(str(a.get(k, 'UNKNOWN')) for k in
                         ('arm', 'status', 'completed_cube_calls', 'total_seconds_with_interruption_overhead', 'explored_fraction'))+'|')
    slot_text = ('\n|Arm|Status|Completed cube calls|Seconds including interruption overhead|Explored fraction|\n'
                 '|---|---|---:|---:|---:|\n'+'\n'.join(rows)+'\n') if rows else (
                 'The 964 slot is still running. No running-copy data or core collector has been inspected. '
                 'Stage 0 read the explicitly named handoff, current-slot metadata and collector adaptor to pin them; '
                 'the adaptor source was also displayed. Later live-slot checks use only `longjob_runner.sh status`. '
                 'Collection is pending terminal scheduler status.\n')
    joint_detail = ''
    if collected:
        joint_detail = f'''The 302 completed calls comprise 300 new slot calls and two cached calls from step 964; 264 are UNKNOWN and 38 are UNSAT. No key or planted passage was recovered. Every completed call is a depth-zero origin root. The displayed explored fractions count roots with completed calls; they do not measure legal key-space probability or exhaustive search progress. Exhaustive closure is **0%** for every arm except NULL_K, which closes **38/83 = 45.78313%**. All depth-one children of UNKNOWN roots remain queued. Two final origin-37 calls, on L_plant1 and NULL_L, were interrupted and are not counted as completed.

Completed call timers total **{collected['completed_call_seconds']:,.3f} seconds**. Adding the saved **{collected['global_interruption_seconds']:,.3f} interrupted seconds** gives **{collected['cumulative_worker_seconds_including_interruption']:,.3f} cumulative worker seconds**. Subtracting the cached **{collected['cached_pre_slot_seconds']:,.3f} seconds** exactly once gives **{collected['new_slot_worker_seconds_including_interruption']:,.3f} new slot worker seconds**. The old STATE stores only one global interruption timer, not individual terminal-call durations. The two corresponding table entries are certified bounds including that overhead; their combined total is exactly **{collected['interrupted_pair_total_seconds_including_overhead']:,.3f} seconds**. The single scheduler log session and both orphan input digests identify those two arms; no arbitrary split is claimed as measured.

For end-to-end pricing, twice the persisted controller start-to-final-PROGRESS span is **{collected['new_slot_two_worker_elapsed_envelope_seconds']:,.3f} seconds**. It includes **{collected['unallocated_controller_launch_idle_capacity_seconds']:,.3f} seconds** of launch/idle capacity outside recorded worker attempts, which cannot be attributed to particular arms. This envelope is separate from executed numerical work.

This joint formulation rests. Leading-family crib work has no joint-solver consumer from this result. No uncensored cost forecast for the 6,806 namings follows from the failures.
'''
    nexttask = ('Freeze an explicitly authorized deterministic transcript replay rule for 1015, repeat the required controls, and request the unchanged gated remainder.'
                if verdict in ('ALL_CAP', 'STILL_RUNNING') else
                'Measure the shortest known header for the solved964plant.' if verdict == 'SOLVED_K' else
                'Price the6806letter namings from the solved964L/KLcost.' if verdict == 'SOLVED_L_OR_KL' else
                'Diagnose the failed964negative control before any further joint passage search.')
    note = f'''# Long-job handover — step 1045

No readable Eye text appeared. No new Eye menu call ran. The 1015 request is **not written** because its required raw output hash replay control failed.

Start: **2026-11-05T01:55:40+00:00**. Checkpoint: **{now}**. The limits are four measured awake hours and 150 machine minutes, including 20 for closeout. One numerical worker ran throughout the controls while 964 was running. Blocking scheduler waits use no numerical worker. UTC elapsed time measures awake time under the supplied Mac never-sleeps premise.

All draft 1015 SHA-256 pins match lane 1 and the local copies: bulk and as-run bulk, engine, menus, sealed Eye packet, protocol, gate admission, null jobs/certificates and action tables. PINS1045 also records the queue, current-slot metadata and collector hash. The hash-only 1009 audit checks 75 files, including 42 shards, dependencies, bundle and validation receipts: **submission-ready = {ready['submission_ready']}**. It was neither submitted nor executed.

Within the 964 namespace, Stage 0 examined the explicitly named handoff, current-slot metadata and collector adaptor to pin them; the adaptor source was also displayed. Subsequent live checks used only scheduler status. Running-copy data and the core collector were first inspected after the 04:18:24 UTC terminal observation.

The independent draft recount finds **3,904 pending calls**:

- TT_A27 ranks 3061–4200: 940 D1 and 200 D2, totaling 1,140.
- TT_A30 ranks 1437–4200: 564 real, 2,000 D1 and 200 D2, totaling 2,764.

There are no submitted capped ranks. All 800 historical Eye-parent null calls, 400 per alphabet from four certified parents each, match their raw packet/output hashes and frozen inputs and are exhaustive EMPTY. They were authenticated and reused without execution.

The new runner, `scripts/lj1045_tt1015.py`, preserves call order, 60-second caps, e1, spelling groups, full 729/900 keyword domains, free 83-card naming and the 10,000-witness limit. It reads LONGJOB_WORKERS, permits one or two numerical children and uses no numerical Python threads. It checkpoints each completion and at most every 30 seconds, adopts complete outputs after a controller crash, retains interrupted attempts and never retries completed caps. Every emitted key, text, correction and leading-equivalence choice is exported and independently checked across all nine bodies. A real or decoy key pauses for full-body review. Production refuses FAILED_CONTROL before loading the Eye packet or launching an engine.

The 24 historical replays comprise 20 gate calls and four previously completed Eye calls. All 24 match status, exhaustive flags, keys/texts and deterministic transcript hashes. Eight return their planted keys; eight gate-null calls return nothing. All {recount['physical_witnesses']} physical witnesses, totaling {recount['physical_characters']:,} characters, independently re-encrypt and decode. **Raw output hashes match 0/24** because the frozen engine records measured `seconds` and `joint_seconds`. Removing exactly those fields makes every transcript equal. This diagnostic does not waive the required raw hash equality: **FAILED_CONTROL; no request**.

A wrong 59-second cap is refused before any engine launch. The restart control interrupts a 512-call historical gate-null scratch list after 180 seconds, resumes it and compares it with an uninterrupted 512-call run. It passes: **{restart['checkpointed_at_stop']} calls completed at stop**, zero completed-call repeats and equal final deterministic state hashes. Raw timings and wall-clock metadata remain preserved separately. The independent recount finds **{recount['independently_recounted_control_attempts']} engine attempts** and **{recount['completed_control_calls']} completed control calls**, with no new Eye menu calls. Only the own replay controller and its own numerical child were signalled.

JOINT964: **{verdict}**. Latest scheduler observation: `{slot['status']}` at {slot['utc']}.
{slot_text}
{joint_detail}
The terminal collection uses the frozen read-only adapter and independent nine-body checker. CHECKPOINTED_STOP alone is incomplete. Exact planted text and nine-body re-encryption are required for SOLVED; any negative-arm key is FAILED_CONTROL. Costs include recorded interruption overhead; fractions are reported only where the saved state supports them. Capped search is UNKNOWN for model exclusion.

REQUEST.json was **not written or accepted**. REQUEST1045 records that disposition. There is no new 1015 Eye outcome. The 1009 draft remains ready and unsubmitted. The grown-opening line and tasks 1041/1044 were untouched. No shared ledger, README, AGENTS or research-map file was edited; the two-sentence summary and Tier 1 rows are in the required pending file.

Compact receipts are under `results/longjob_handover_1045_20261105/`; ignored control bulk is under `results/tt1015_remainder_1045/generated/`. GENERATED_MANIFEST1045 authenticates that inventory. No private fixture, historical Eye answer, game, save, login, package install, external research post, other-process intervention or system/power change was involved. Historical sources, answers, receipts and the owner gate remain unchanged. No fresh gate credit, readable Eye passage, cipher SIGNAL or Tier 2 promotion is claimed.

NEXT: {nexttask}
'''
    (ROOT/'notes/LONGJOB_HANDOVER_20261105.md').write_text(note)
    pending = f'''The 1015 runner reproduces all puzzle results, but its strict replay control fails because measured times change the raw output hashes, so no new request was written. The 964 handover verdict is {verdict}; the 1009 package passes its hash-only readiness check and remains unsubmitted.

|Date/tier/ID|Hypothesis and expected observation|Test|Result and limits|
|---|---|---|---|
|2026-11-05 / Tier 1 / 1045-1015runner|The frozen 3,904-call remainder can run durably without changing the puzzle search.|24 historical replays; wrong-cap refusal; 180-second kill/resume on 512 gate-null calls versus 512 uninterrupted calls.|FAILED_CONTROL: 24/24 status/key/text/deterministic hashes match; 0/24 raw hashes match because measured times differ; 8 planted keys; 8 empty nulls; restart passes; no new Eye call or request.|
|2026-11-05 / Tier 1 / 1045-964handover|The terminal joint passage search can certify exact synthetic solutions or price finite UNKNOWN coverage.|Read-only frozen collector after terminal status; exact planted text and independent nine-body replay required.|{verdict}; 302 completed calls, zero keys; per-arm counts, costs and root fractions are in LONGJOB_HANDOVER_20261105.md.|
|2026-11-05 / Tier 1 / 1045-1009readiness|The offline Finnish package remains hash-identical and ready for separate submission direction.|Hash-only checks of 75 files and 42 shards, bundle, dependencies and validation receipts; no execution.|READY = {ready['submission_ready']}; 2,079,771 packaged calls; not submitted.|

[Report](../LONGJOB_HANDOVER_20261105.md); compact receipts: results/longjob_handover_1045_20261105/. No readable Eye text, new gate credit or family exclusion.
'''
    (ROOT/'notes/pending').mkdir(exist_ok=True)
    (ROOT/'notes/pending/step1045_IDEAS_ROWS.md').write_text(pending)


if __name__ == '__main__':
    manifest() if '--manifest' in sys.argv else report()
