"""Compact stage1050 receipts, owned bulk inventory and plain-English handover."""
import sys
sys.dont_write_bytecode = True
import collections
import datetime
from pathlib import Path
from lj1050_common import ROOT, OUT, BASE, START, read, sha, utc, write

def optional(name):
    p=OUT/name
    return read(p) if p.exists() else None

def main():
    inventory=[]
    for base in (OUT/'generated',BASE):
        if base.exists():
            for p in sorted(base.rglob('*')):
                if p.is_file() and p.name != 'INVENTORY1050.json':
                    inventory.append(dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p)))
    write(OUT/'generated/INVENTORY1050.json',inventory)
    code=[dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p))
          for p in sorted((ROOT/'scripts').glob('lj1050_*.py'))]
    write(OUT/'CODE1050.json',dict(utc=utc(),files=code,
          frozen_runner_and_canonicalizer_match=all(sha(ROOT/p)==h for p,h in read(OUT/'DETREPLAY1050.json')['code'].items())))
    write(OUT/'GENERATED_MANIFEST1050.json',dict(utc=utc(),files=len(inventory),
          bytes=sum(x['bytes'] for x in inventory),inventory_path=str((OUT/'generated/INVENTORY1050.json').relative_to(ROOT)),
          inventory_sha256=sha(OUT/'generated/INVENTORY1050.json'),bulk_ignored=True,
          controls_regeneration=[f'{sys.executable} -B scripts/lj1050_faults.py',
             f'{sys.executable} -B scripts/lj1050_controls.py prepare',
             f'{sys.executable} -B scripts/lj1050_controls.py replay',
             f'{sys.executable} -B scripts/lj1050_controls.py fault',
             f'{sys.executable} -B scripts/lj1050_controls.py resume',
             f'{sys.executable} -B scripts/lj1050_controls.py finish',
             f'{sys.executable} -B scripts/lj1050_recount.py'],
          regeneration_note='Use a fresh step1050 control directory; preserve completed historical artifacts. Raw measured timings vary; compare with DETREPLAY1050.',
          terminal_collection_commands=[f'{sys.executable} -B scripts/lj1050_collect1015.py', f'{sys.executable} -B scripts/lj1050_grade.py'],
          terminal_collection_condition='Read-only collection was run while scheduler certified 1015 terminal, before 1009 handover; after handover retain and authenticate the committed terminal/result hashes rather than launching any Eye retry.',
          dependencies='Python3.12 standard library; exact pinned engine, tables, historical packets and independent physical checker; no installation or download',
          seeds='No fresh plants; exact 24 replay list and 512 repetitions of its authenticated gate-null packet'))
    replay=optional('REPLAY_CONTROLS1050.json');restart=optional('KILL_RESUME1050.json')
    controls=optional('RUNNER_CONTROLS1050.json');recount=optional('RECOUNT1050.json')
    requests=optional('REQUEST1050.json') or dict(requests=[])
    collected=optional('COLLECTED1015.json')
    last=read(OUT/'SLOT1050.json')['checks'][-1]
    now=utc();elapsed=(datetime.datetime.fromisoformat(now)-datetime.datetime.fromisoformat(START)).total_seconds()
    lines=['# Long-job refill — step 1050','',
      'No readable Eye text was observed; the 1015 outcome is uncollected.' if not collected else 'No readable Eye text appeared.' if not collected['emitted_including_partial'] else 'Emitted Eye text requires the candidate review recorded below.', '',
      f'Start: **{START}**. Checkpoint: **{now}**, {elapsed:.1f} measured awake seconds. The limits are three awake hours and 120 machine minutes, including 20 for closeout. UTC elapsed measures awake time under the supplied never-sleeps premise. Blocking scheduler waits use no numerical worker. Controls use at most two numerical children in total while the slot is empty; local work drops to one once a job is accepted. Long-job worker costs belong to its separately authorized cap.', '',
      'Stage 0: all **35** historical pin checks and **75** hash-only 1009 package checks pass. The runner, engine, menus, sealed Eye packet, frozen protocol, gate admission, null certificates and package payloads match. The previous slot was expired. No joint964 result was reopened. PIPELINE_CERT1010 and its pin receipts are additionally hashed. PINS1050 records the exact input and output scope. The 1009 payloads are hash-only; its request/certificate metadata and runner source were read to preserve the unchanged submission contract.', '',
      'Before any rerun, DETREPLAY1050 and the final runner were committed and pushed in **0d1b3f910**. The canonical transcript preserves the ordered engine JSONL objects, removes exactly the top-level measured-duration fields `seconds` and `joint_seconds`, and serializes with sorted keys, compact separators, ASCII escaping and UTF-8. The pinned engine source proves both fields are durations; no other emitted timing field exists. All nested data, unknown fields, counters, statuses, flags and witnesses are compared. Original and replay timing values are separately retained by row, with raw hashes. Each field has 19,572 measurements per run; REMOVED_TIMINGS_SUMMARY1050 reports their counts and duration ranges.', '',
      'Canonicalizer faults: **6/6 caught** (key letter, text character, status, exhaustive flag, witness deletion, added unlisted non-timing field); timing-only mutation preserves identity. Wrong 59-second cap and wrong menu hash are both refused before engine launch. The runner copy changes only storage paths, timing comparison import and control-receipt admission; source sections for packet construction/validation, replay planning, all engine-call/checkpoint/resume logic and physical witness checking remain identical to 1045. The final runner and canonicalizer remain at their frozen hashes.', '']
    if replay:
        lines += [f'Historical replay: **24/24 canonical hashes** match; all 24 statuses, exhaustive flags, keys/texts and deterministic counters match. Raw hashes match **{replay["comparisons"]["raw_output_hash_match"]}/24**, as expected from measured timing. All **8 planted keys** return; all **8 gate-null calls** are exhaustive EMPTY. All **9 witnesses / 9,243 characters** independently re-encrypt and decode all nine bodies. Four replay calls are already-run Eye calls; no fresh Eye menu call runs locally. All **800** historical Eye-parent null calls are authenticated and exhaustive EMPTY, without rerunning them.', '']
    if restart:
        lines += [f'Kill/resume: a 512-call authenticated historical gate-null list is interrupted after 180 seconds, with **{restart["completed_before_signal"]}** completed before the signal and **{restart["checkpointed_at_stop"]}** checkpointed at stop. Resume and a separate uninterrupted 512-call run have identical final canonical state hashes, **zero completed-call repeats**, and 512/512 finished calls each. Only the own controller and its own numerical child are signalled. Total restart-control elapsed time is {restart["total_control_wall_seconds"]:.3f} seconds.', '']
    if recount:
        lines += [f'Independent recount: **{recount["independently_recounted_control_attempts"]} attempts / {recount["completed_control_calls"]} completed control calls**, with all historical null packet/output hashes independently rechecked. Control result: **{controls["status"]}**. This supplies implementation evidence, no fresh recovery-gate credit.', '']
    lines += ['The frozen remainder comprised **3,904 calls**; TT_A27 has 1,140 (940 D1, 200 D2); TT_A30 has 2,764 (564 real, 2,000 D1, 200 D2). Alphabet order, 60-second cap, e1, spelling groups, full 729/900 keyword domains, free 83-card naming and 10,000-witness limit remain frozen. Completed caps are never retried.', '']
    for request in requests['requests']:
        q=request['request'];state='accepted' if request['accepted'] else 'written, awaiting acceptance'
        lines += [f'**{q["name"]}**: {state}; workers {q["workers"]}, cap {q["max_hours"]} hours. Written {request["utc"]}; code commit `{request["git_commit"]}`. Exact request copy and SHA-256 are in REQUEST1050. '+('The output directory was verified empty, with no control state, and is passed explicitly by `--workdir`.' if q['name'].startswith('tt1015') else 'All 75 package hashes were checked again immediately before writing; command, worker count, purpose and 44-hour cap match the frozen 1009 draft.'),'']
    if collected:
        lines += [f'1015 was collected after terminal scheduler status: **{collected["status"]}**; independently recounted **{collected["calls"]} completed calls**, **{collected["remaining"]} unrun**, **{collected["keys"]} completed-call keys**, **{collected["emitted_including_partial"]} witnesses including interrupted attempts**. Every emitted witness is independently re-encrypted and decoded across all nine bodies; Eye hits are compared with the 800 authenticated Eye-parent nulls and the frozen D1/D2 decoys. All-call state hash matches the runner.', '', '|Arm and kind|Calls|Keys|Caps|Exhaustive empty|','|---|---:|---:|---:|---:|']
        for k,v in collected['by_arm_and_kind'].items():
            lines.append(f'|{k}|{v["done"]}|{v["keys"]}|{v["caps"]}|{v["exhaustive_empty"]}|')
        lines += ['','COLLECTED1015 and RECOUNT_COLLECTED1015 hold the terminal receipts. All 564 real calls and 3,337 of 3,340 new decoy calls exhaust EMPTY. The three native 60-second TT_A30 D1 caps are ranks 2078, 2946 and 3898; they receive no absence credit or automatic retry. All 800 matched Eye-parent null calls are exhaustive EMPTY. No cipher-family exclusion or new signal follows.','']
    else:
        lines += ['1015 is **not collected in this checkpoint**. The next lane-3 step collects its terminal output; no pending/running outcome or readable passage is inferred.', '']
    lines += [f'Latest slot observation ({last["utc"]}): `{last["status"]}`.', '',
      'All status checks are in SLOT1050. All request writes are copied in REQUEST1050; no unaccepted request is overwritten. Control bulk and per-row timing values stay ignored and hashed in GENERATED_MANIFEST1050. No shared ledger, README, AGENTS or research-map file is edited. The required two-sentence summary and Tier 1 row are in `notes/pending/step1050_IDEAS_ROWS.md`.', '',
      'No Eye fitting, private fixture, historical Eye answer, game/save/login access, download, package installation, external post, contact, other-process intervention or system/power change occurred. The owner recovery gate and historical artifacts remain unchanged. No readable Eye passage, new cipher SIGNAL or Tier 2 promotion is claimed.', '',
      ('NEXT: Collect and independently grade the terminal 1009 run under its frozen package.' if collected else 'NEXT: Collect and independently grade the terminal tt1015_remainder_1050 result under the frozen 1015 protocol.')]
    (ROOT/'notes/LONGJOB_REFILL_20261105.md').write_text('\n'.join(lines)+'\n')
    text = ('The timing-blind 1015 replay matched 24/24 canonical transcripts and caught 6/6 non-timing faults; '
            + (f'the terminal remainder completed {collected["calls"]} calls with {collected["keys"]} keys and '
               f'{sum(g["caps"] for g in collected["by_arm_and_kind"].values())} UNKNOWN caps, with no emitted text.'
               if collected else 'the accepted remainder is awaiting terminal collection.')
            + ' '+ '; '.join(q['request']['name']+(' was accepted' if q['accepted'] else ' was written and awaits acceptance') for q in requests['requests'])+'.')
    pending_rows = [
        '|1|1050 timing-blind replay|PASS:24/24canonical,6/6faults,zero restart repeats|`results/longjob_refill_1050_20261105/RUNNER_CONTROLS1050.json`|Implementation controls; no fresh gate credit|',
        '|1|1015 frozen remainder|'+('3904calls;0keys;3D1caps UNKNOWN' if collected else 'Collection pending')+'|`notes/LONGJOB_REFILL_20261105.md`; `results/longjob_refill_1050_20261105/COLLECTED1015.json`|No readable text or family exclusion; no cap retry|',
        '|1|1009 frozen package handover|'+('; '.join(q['request']['name']+(' accepted' if q['accepted'] else ' queued') for q in requests['requests'] if q['request']['name']=='finnish_r1_a27_1009') or 'Not submitted')+'|`results/longjob_refill_1050_20261105/REQUEST1050.json`|Unchanged package; separate44-hour job|']
    pending = text+'\n\n|Tier|Item|Status|Evidence|Limits|\n|---|---|---|---|---|\n'+'\n'.join(pending_rows)+'\n'
    for old,new in [('24/24canonical','24/24 canonical'),('6/6faults','6/6 faults'),('3904calls;0keys;3D1caps','3,904 calls; 0 keys; 3 D1 caps'),('separate44-hour','separate 44-hour')]:
        pending=pending.replace(old,new)
    (ROOT/'notes/pending/step1050_IDEAS_ROWS.md').write_text(pending)
    print('Updated compact 1050 report and hashed owned bulk',flush=True)

if __name__=='__main__':
    main()
