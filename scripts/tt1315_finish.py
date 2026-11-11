"""Write compact43-card frontier receipts and side-lane handoff."""
from tt1315_common import *

def run():
    clock('closeout_before');v=read(R/'VERDICT.json');assert v['verdict']=='PLATEAU' and not v['job_qualifies']
    assert read(R/'AUDIT.json')['status']=='PASS'
    runs=v['runs'];en=runs[:3];fi=runs[3]
    assert all(not r['success'] and r['reduction_fraction']<.4 for r in en) and fi['success']
    dump('REQUEST_STATUS',dict(name='tctime43_1315',requested=False,accepted=False,reason='Frozen pilot rule: PLATEAU; Stage2 not admitted.',proposed_max_hours=48,proposed_workers=2,proposed_case_worker_hours=14,fresh_plants_generated=0,nulls_generated=0,sealed_answer_sha256=None,queue_file_written=False,running1298_job_untouched=True))
    clocks=[json.loads(x) for x in (R/'CLOCK.jsonl').read_text().splitlines()];elapsed=clock('research_complete');minimum=min(x['free_bytes'] for x in clocks)
    init=[r for r in read(R/'INITIALIZATION.json')['rows'] if r['tag'].startswith('en_')]
    table='\n'.join(f'|EN {r["seed"]}|{r["correct"]}/1027|{r["names"]}/43|{r["gap1200"]:.2f} → {r["gap2400"]:.2f}|{100*r["reduction_fraction"]:.2f}%|No|' for r in en)
    table+=f'\n|FI {fi["seed"]}|1027/1027|43/43|0.00 (one segment)|—|Yes|'
    next_task='Test prefix initialization with fewer identity moves against the unchanged initializer on fresh 43-card EN/FI plants with 75% known, keeping the annealer and exact certifier fixed.'
    text=f'''# TCTIME43 — step 1315, lane 3

**PLATEAU: no EN seed certified after 2,400 seconds; the FI control recovered the exact synthetic plaintext. No long job was requested.** The frozen rule stops here: all three EN gaps shrink by less than 40%. No fresh 43-card tracked-number row is earned; the prior frontier remains 43 FI / 29 bilingual. No Eye input was read, hashed or fitted; owner-gate credit 0.

|Language / base seed|Correct|Names|Objective gap, 1200 → 2400 s|Gap reduction|Exact replay certificate|
|---|---:|---:|---:|---:|---|
{table}

Counts include 766 supplied prefix characters. Failed selections are invalid projections, not complete physical decodes. A pilot pass requires a legal L1249 key, exact independent re-encryption of all nine messages, prefix consistency and at least 1007/1027 correct; any residual must have a constructive same-ciphertext legal-key witness. FI is exact, so its residual is empty. Gaps use **true penalized objective minus selected penalized objective**, rather than LM alone; LM gaps are recorded separately. The true EN score is 12982.551296606. All EN failures select a lower-scoring key.

Each EN schedule consists of two independent, inclusive 1200 s calls, using the listed base seed and base+100000. Both proposal and annealer use that call's seed. These are the first two segments of the 1298 schedule: original ≤120 s / 480-iteration prefix proposal, unchanged exhaustive legal rounding and native annealing, with the original 3 s release reserve. Retain certificates first, otherwise the original objective; certificate ties use LM. No search setting changed after the freeze. The FI positive control ran first, once, at 1200 s. Six EN calls return 0 certificates; FI returns 1. Gap forecasts also miss 14 worker-hours for all EN seeds; these extrapolations are diagnostics, not runtime guarantees.

**Stage 0 PASS.** The original 1283 C++ source was rebuilt with `clang++ -O3 -std=c++17`; both native LM tables and NPZ tables match 1292 exactly. Two 43-card supplied-key native evaluations and independent push/pull round trips pass, 2054 characters. Saved 1292 receipt replay reproduces EN 789/1027, 30 names, objective 360.736508973 versus 12982.551296606; FI 1027/1027, 43 names, objective 13124.064750347 and exact replay. This is saved-output replay, not another 1200 s historical search. A 45 s timed 43-card harness child was reaped, its output sealed and replayed, and a checkpoint written. The copied 1298 native changes only add observational snapshots. An initial optional short native search changed the supplied key to an equivalent text; the direct supplied-key check uses zero search time. PRECHECK_CORRECTION preserves that wrapper correction.

**Failure mode:** the six EN rounded initializations contain {min(r['identity_moves'] for r in init)}–{max(r['identity_moves'] for r in init)} identity moves versus 1 planted, and only {min(r['move_rows_exact'] for r in init)}–{max(r['move_rows_exact'] for r in init)} exact action rows out of 27. Selected endpoints retain 5–6 identities and miss 367/415/401 supplied-letter constraints. This repeats the identity-heavy initialization symptom; causal attribution still needs an ablation. Scope is one reused EN plant, one reused FI plant and this restart schedule; longer uninterrupted search and family exclusion remain untested/UNKNOWN.

Start **2026-11-11T10:52:13Z**; research close **{utc()}**, **{elapsed:.1f} s** charged awake under 10800 s. Initial free disk 98.80 GiB; minimum recorded {minimum/1024**3:.2f} GiB; launch floor 6 GiB. One numerical worker, numerical threads 1, background native calls. All 8 timed children are reaped; independent final replay checks every raw selection, retained-best selection, score and seal. Stage checkpoints are recorded. No installs, prohibited access/actions, shared-ledger edits or changes to another lane.

Stage 2 was not admitted: 0 fresh plants, 0 new nulls, no answer bundle/hash, no request or queue acceptance for `tctime43_1315`. The running 1298 job and its clone were untouched. Compact receipts: `results/tctime43_1315_20261111/`; ignored bulk/cache/temp: `generated/tt1315/`. BULK_MANIFEST gives hashes, restoration commands and the preserved bootstrap-log relocation. Shared ledgers/maps are left to lane 1.

NEXT: {next_task}
'''
    (ROOT/'notes/TCTIME43_20261111.md').write_text(text)
    summary='The frozen 43-card pilot with 75% known certifies 0/3 EN schedules after 2400 s each, while the FI control recovers all 1027 synthetic characters and 43 names in 1200 s. Gap reductions 7.81%/0%/0% trigger PLATEAU, so no fresh plants, nulls or long-job request are produced; owner-gate and 83-card credit remain 0.'
    rows=f'''# Step 1315 — pending lane 1 ledger fold

{summary}

|Date|Step / tier|Hypothesis / test|Result / evidence|
|---|---|---|---|
|2026-11-11|1315 / Tier 1 synthetic performance|TCTIME43: restarts/time rescue unknown names at 43 cards, supplied readers, 75% known|PLATEAU: EN 0/3 schedules at 2×1200 s; FI 1/1 at 1200 s. EN correct 791/795/792, names 30/33/32, gaps 11559.86/12492.97/12164.32; FI 1027/1027, 43/43, gap 0, exact replay. Gap reductions 7.81%/0%/0%. [report](notes/TCTIME43_20261111.md).|
|2026-11-11|TRACKED_NUMBER1315|1283 annealer / L1249 A27, 43 cards, names unknown, 766/1027 supplied (75% per-message floor)|Reused-dev pilot only: EN 0/3, FI 1/1. Budget 2400 s per EN seed, 1200 s FI; 1 worker. Fresh 0/0; prior 43 FI/29 bilingual frontier unchanged; no owner-gate or 83-card credit.|
|2026-11-11|1315 / Tier 1 mechanism/control|Supplied-key and historical replay; initialization diagnostics|Stage 0 PASS: 2 native/physical round trips, 2054 characters; 1292 EN 789/30 and FI 1027/43 reproduce with scores; 45 s child checkpoint. EN initializations 8–11 identities versus 1 true, 11–13 exact action rows/27; all 8 timed children reaped. No causal ablation. Stage 2 not admitted; tctime43_1315 not requested/accepted; fresh-answer hash NA.|

Receipts: results/tctime43_1315_20261111/. No Eye read/hash/fit, private fixture/historical Eye answers, other job clone/process intervention, settings changes, installation or external posting; shared ledgers left to lane 1.

NEXT: {next_task}
'''
    (ROOT/'notes/pending/step1315_IDEAS_ROWS.md').write_text(rows)
    dump('CLOSE',dict(utc=utc(),charged_awake_seconds=elapsed,limit_seconds=LIMIT,verdict=v['verdict'],minimum_recorded_free_bytes=minimum,initial_free_GiB=98.8006591796875,worker_limit=1,nominal_pilot_worker_seconds=8400,all_timed_children_reaped=True,job_requested=False,job_accepted=False,fresh_answers_sha256=None,report_words=len(text.split()),owner_gate_credit=0,p83_credit=0,synthetic_only=True,installs=0,next=next_task))
    checkpoint('final_report_and_pending_rows')
    print(json.dumps(dict(report_words=len(text.split()),request=False,verdict=v['verdict'])))

if __name__=='__main__':run()
