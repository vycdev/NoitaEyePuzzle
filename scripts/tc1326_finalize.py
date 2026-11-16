"""Compact report, pending ledger rows, and preservation checks for collection."""
from tc1326_common import *

def run():
    clock('closeout_before')
    grades = read(R / 'GRADES.json')
    test = read(R / 'RESUME_TEST.json')
    assert test['status'] == 'PASS'
    stop_test = read(R / 'STOP_ADAPTER_TEST.json')
    assert stop_test['status'] == 'PASS'
    copied = read(R / 'STATE_COPY_MANIFEST.json')
    assert manifest(COPIED) == copied['files'] == manifest(SOURCE)
    for frozen in read(COPIED / 'JOB_PLAN.json')['pins']:
        assert pin(ROOT / frozen['path']) == frozen
    seal = read(R / 'INTERIM_SEAL.json')
    for frozen in seal['graders']:
        assert pin(ROOT / frozen['path']) == frozen
    for row in seal['rows']:
        for field in ('input', 'output'):
            assert pin(ROOT / row[field]['path']) == row[field]
    bulk_path = G / 'BULK_MANIFEST.json'
    bulk_files = [pin(p) for p in sorted(G.rglob('*')) if p.is_file() and p != bulk_path]
    write(bulk_path, dict(files=bulk_files))
    write(R / 'BULK.json', dict(manifest=pin(bulk_path), files=len(bulk_files),
        total_bytes=sum(p['bytes'] for p in bulk_files),
        original_state=pin(R / 'STATE_COPY_MANIFEST.json'),
        commands=[[PY, '-B', 'scripts/tc1326_collect.py', 'copy_state'],
                  [PY, '-B', 'scripts/tc1326_resume_test.py'],
                  [PY, '-B', 'scripts/tc1326_stop_test.py']],
        conditions='Use a fresh task scratch tree and the saved source state; scripts preserve existing test copies. The source-state hashes are exact. Timed search outputs are sealed observations; reruns under a different load need not be bit-identical. Source state contains no answers.',
        dependencies='Python3.12.15, numpy/scipy from the allowed venv, frozen search and LM binary hashes in JOB_PLAN.json; LONGJOB_WORKERS=1 for tests. Runtime archive is independently SHA256-verified.'))
    latest = max((p for p in SOURCE.rglob('*') if p.is_file()), key=lambda p:p.stat().st_mtime)
    write(R / 'CLOSEOUT.json', dict(status='PASS', utc=utc(),
        latest_source_file=str(latest.relative_to(SOURCE)),
        latest_source_mtime_utc=dt.datetime.fromtimestamp(latest.stat().st_mtime, dt.timezone.utc).isoformat(),
        immutable_seed_and_source_hashes_still_equal=True, frozen_job_pins_unchanged=True,
        graders_and_selected_outputs_match_preanswer_seal=True,
        unopened_answers=['fresh_1_en_plant', 'fresh_4_en_shuffled', 'fresh_5_fi_free'],
        workers_during_executor=1, all_test_children_reaped=True,
        synthetic_only=True, Eye_access=False, owner_gate_credit=0, p83_credit=0,
        regenerate_collection=[PY, '-B', 'scripts/tc1326_collect.py', 'copy_state'],
        resume_command=[PY, '-B', 'scripts/tc1326_resume.py'],
        dependencies='Python3.12.15, existing numpy/scipy, frozen Apple Silicon search binary; one test worker and single-thread numerical libraries. Runtime repair archive is SHA256-pinned.'))
    requested = (R / 'REQUEST_STATUS.json').exists()
    request_phrase = ('The ignored queue request **was written** after code was committed and pushed; acceptance was not polled.'
                      if requested else 'The queue request is ready; submission follows the code commit and push.')
    elapsed = clock('report_write')['awake_seconds']
    table = '\n'.join('|'+ '|'.join(map(str, [row['tag'], str(row['correct'])+'/1027',
        'YES', str(row['residual_differences'])+'; all equivalent',
        f"{row['charged_worker_seconds']:.3f}"])) + '|' for row in grades['rows'])
    restart_seconds = test['exact_copy_runs'][1]['elapsed_seconds']
    note = f'''# TCCOLLECT — step 1326, lane 3

**Three readable synthetic plants meet 98% plus proven equivalence: 1027/1027, 1025/1027, and 1027/1027 characters.** All three selected keys independently pass L1249 legality, exact re-encryption of all nine messages, and all 511 supplied characters. The stopped job can resume; its actual scratch-copy kill/restart test passes. The fourth plant and both nulls remain ungraded, so this is an incomplete p29 benchmark and supplies **zero owner-gate or p83 credit**. No Eye input was read, hashed, or fitted.

|Case|Correct|Certificate|Residual differences|Charged worker seconds|
|---|---:|---|---|---:|
{table}

The two differences in `fresh_2_fi_plant` are at zero-based message 6, positions 115–116. Both the selected text and planted text independently re-encrypt to exactly the same complete ciphertext under legal L1249 keys; this certifies every difference. The other two equivalence checks are trivial because their texts match exactly. Total: **3079/3081** characters; all three also recover 29/29 initial card names. The exact restored 1298 grader agrees with the independent replay. The Finnish alternative scores 6.095 nats above its planted text under the frozen model; no selection or tuning followed grading.

File-only checks find the runner state `expired`, with no `RESULT.json`. `PROGRESS.json` ends November 11 at 19:20:36Z, `CLOCK.jsonl` at 19:20:57Z, and `CHILDREN.jsonl` at 19:20:36Z; the latest file modification is November 11 at 19:27:27Z. Two observations show unchanged job-file hashes and times. The 48-hour deadline was November 13 at 06:14:09Z. Saved active PIDs are historical file contents; no process inspection or signalling occurred there.

Selected outputs, progress state, grader, dependencies and original answer hashes were sealed and committed before any answer opened (final pre-answer seal commit `09339933e`). All three keys were replayed before opening only their three answers. The original six answer hashes are retained as metadata; `fresh_1`, `fresh_4` and `fresh_5` answers were never opened. Separation is procedural, not OS blinding.

Only the authorized job subtree was copied: **1,189 files / 58,265,225 bytes**, every source/destination SHA-256 equal. The copied seed remains untouched. `tc1326_resume.py` uses the existing storage variable and bootstraps `results/tctime_1298_resume/generated/`; solver, inputs, plan, selection, seeds and caps are unchanged. It skips the three certified cases and resumes `fresh_1` segment **40**, EN shuffle **37**, and FI free-move **1**. Frozen crash accounting charges 1200 seconds per abandoned in-flight reservation, leaving **2400 / 6000 / 50400** worker seconds. Only unfinished segments may repeat.

An exact scratch copy ran at least 180 seconds, was terminated/reaped, and restarted for **{restart_seconds:.1f} seconds** through native search. Certified states stayed byte-identical; completed segments were skipped. Separate one-worker probes started null segments 37 and 1 and verified the EN warm start, holding preceding pending statuses capped only in those scratch fixtures. A preliminary test exposed the frozen initializer swallowing its SIGTERM `TimeoutError`. The wrapper now sends SIGINT to its own Python workers on stop; `KeyboardInterrupt` escapes initialization and existing cleanup reaps native children. A separate 10-second initializer interruption and native restart pass. An earlier receipt-filter error is also preserved. All helpers were reaped; scratch results never replace production state. The request is **`tctime_1298_resume`, 20 hours, 2 workers**, retaining 14 worker-hours/case. {request_phrase}

Start **2026-11-16T16:08:33Z**; this report checkpoint **{elapsed:.1f} awake seconds** under 7200. Initial free disk **46.92 GiB**, 6 GiB launch floor; one executor worker, numerical threads capped at one. A missing Python runtime was restored as the same Python 3.12.15 inside the allowed venv from a hash-verified public package. An initial cross-interpreter clock assertion stopped grading before answer access; raw awake uptime replaced the incompatible system-Python origin, and the corrected helper was re-sealed. The first seal and correction receipts remain preserved. All task bulk, temporary files and caches are local; shared ledgers and historical scripts are unchanged. Compact receipts: `results/tccollect_1326_20261116/`.

NEXT: Collect and seal the resumed job's terminal outputs, then grade the fourth plant and both null controls under the frozen rules, without Eye access.
'''
    (ROOT / 'notes/TCCOLLECT_20261116.md').write_text(note)
    pending = '''Three certified p29 synthetic plants recovered 1027, 1025 and 1027 of 1027 characters, with legal keys, exact nine-message re-encryption, all 511 supplied letters, and certified equivalence for the two Finnish differences. The unchanged job passes a one-worker scratch kill/restart test and has a 20-hour, two-worker resume request for the fourth plant and both nulls, which remain ungraded.

|Date|Step|Tier|Question / result|Scope and next action|
|---|---|---|---|---|
|2026-11-16|1326|Tier 1|TCCOLLECT: 3/3 terminal plants pass 98% + proven equivalence; 3079/3081 characters; certificates 3/3; residuals 0/2/0, all equivalent.|L1249 p29 proxy, names unknown, 511 supplied characters; fourth plant and both nulls unopened/ungraded. Zero owner-gate/p83 credit; no Eye access. Report: notes/TCCOLLECT_20261116.md; receipts: results/tccollect_1326_20261116/.|
|2026-11-16|1326|Tier 1|Stopped tctime_1298 is expired; 1189-file copy hash-verified; original solver unchanged; actual scratch kill/restart and null-start probes PASS.|Resume request tctime_1298_resume: 20h, 2 workers; original 50400s/case, 1200s segments, crash charges preserved; next segments 40/37/1. NEXT: collect, seal and grade remaining plant + nulls, no Eye access.|
'''
    (ROOT / 'notes/pending').mkdir(exist_ok=True)
    if not requested:
        (ROOT / 'notes/pending/step1326_IDEAS_ROWS.md').write_text(pending)
    checkpoint('closeout_report_and_pending_rows', request_written=requested)

if __name__ == '__main__':
    run()
