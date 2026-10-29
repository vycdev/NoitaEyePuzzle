"""Closeout from retained receipts only. Does not launch any solver or gate."""
import collections,json
from common import ROOT,REPO,save,clock,digest

def fmt(v):return '—' if v is None else f'{v:.6f}'
def main():
    stage=json.loads((ROOT/'STAGE1.json').read_text());compute=json.loads((ROOT/'STAGE1_COMPUTE.json').read_text());control=json.loads((ROOT/'N7_SEED_CONTROL.json').read_text());exact=json.loads((ROOT/'KNOWN_EXACT_CONTROL.json').read_text());failure=json.loads((ROOT/'CONDITIONAL_ACTION_CHECK.json').read_text());audit=json.loads((ROOT/'AUDIT.json').read_text())
    assert failure['status']=='FAIL' and audit['status']=='PASS'
    assert not list((ROOT/'generated/solver').glob('packet3162*.input.json')) and not list((ROOT/'generated/solver').glob('packet3163*.input.json'))
    original=[r for r in stage['rows'] if r['tag'] in [289100001,289100003,289100005,289100007]];counts=collections.Counter(r['classification'] for r in original)
    now=clock('documentation_checkpoint');save('DOCUMENTATION_CHECKPOINT.json',now)
    save('SUMMARY.json',dict(stage1_original_miss_counts=dict(counts),stage1_requested_N9_runs=72,stage1_completed_N9_runs=sum(r['tag']!=197450000 for r in compute['rows']),stage1_missing_N9_runs=len(compute['missing']),N7_seed_control='PASS',conditional_action_control='FAIL',conditional_comparisons_passed=failure['passed'],conditional_comparisons_completed=failure['completed_comparisons'],N7_validation='NOT RUN',development_gate='NOT RUN',fresh_rung='NOT RUN',information_limit='NOT ESTABLISHED; N9 exact class posteriors unknown and seed-instability labels do not prove all accuracy failures are caused by noise',readable_text=False,owner_gate_credit=0,Eye_run=False,checkpoint=now))
    save('DO_NOT_USE.json',dict(status='INVALID_V3_CONTROL_FAILURE',reason='The frozen v3 DFS omits one legal conditional class/leaf. Do not use it for recovery or a gate until repaired and independently revalidated in a new authorized task.',changed_after_failure=False))
    save('PRESERVATION.json',dict(owned_paths=['results/ciphertext_only_n9_v3_20261029/','notes/CIPHERTEXT_ONLY_N9_V3_20261029.md','notes/pending/step316_IDEAS_ROWS.md'],synthetic_only=True,Eye_read_hash_or_fit=False,private_fixture_access=False,historical_Eye_answer_access=False,shared_ledger_or_map_edits=False,other_lane_writes=False,external_research_or_posts=False,game_saves_login=False,installation=False,other_process_intervention=False,power_settings_or_event_logs=False,workers=1,numerical_threads=1,all_temp_cache_bulk='task-local ignored generated/',gate_inputs_generated=False,frozen_failed_solver_preserved=True))
    lines=['# Ciphertext-only N9 v3 — step 316','',
        '**Original 289 misses: 3 NOISE, 1 DISCOVERY, 0 INFORMATION under the frozen classifier. V3: FAILED CONTROL. Fresh dev gate and rung: NOT RUN.** No readable text appeared; plaintexts are anonymous synthetic symbols. Zero owner recovery-gate credit; no Eye read, hash, fit or run.','',
        'Owner/orchestrator Tier 1, lane 5. Conservative UTC start **2026-10-29T21:15:55Z**, total cap **14,400 monotonic awake seconds**. The Stage 1 checkpoint was **2026-10-29T22:30:52.544310Z**, **4,497.538 seconds from task start** (74m57.5s); from its scoped protocol checkpoint, 73m10.8s. Stage 2 stopped at the binding control failure; documentation checkpoint '+now['utc']+f", **{now['awake_seconds']:.3f} seconds**. Artifact/Git closeout remains charged. One computational child at a time, numerical thread pools 1. No power/event logs or scheduling/settings changes. [Clock](../results/ciphertext_only_n9_v3_20261029/CLOCK.jsonl).",'',
        '## Stage 1 scope and unavoidable replication shortfall','',
        'The requested 18 N9 packets × 4 seeds × 120 native seconds require **8,640 native seconds (144 minutes)** before source scoring or the N7 control, exceeding the binding 75-minute stage limit. This conflict and a deterministic priority schedule were frozen before generation/search. The unchanged v2 source and per-run 120/210 native/whole-case caps were preserved. **30/72 N9 runs** completed: all 18 packets once, all four original misses four times; four additional N7 control runs completed. **42 N9 replications were not run because of the stage time limit.** No four-seed uncertainty claim is made for the other 14 packets. [Protocol](../results/ciphertext_only_n9_v3_20261029/STAGE1_PROTOCOL.json), [execution/missing list](../results/ciphertext_only_n9_v3_20261029/STAGE1_COMPUTE.json).','',
        'Readers/region/shuffle are sampled from unchanged TC prior conditional on the first label being in the bank. Conditional effective actions retain all ordered-recipe mass and full no-double normalizers. All physical representatives pass v2 replay before the unchanged exact rational source likelihood is applied. Raw class means are pooled by draw count, then normalized. The bootstrap enumerates all m^m ordered seed resamples (256 at four seeds); intervals below condition on the displayed centres and are not simultaneous posterior-completeness bounds. Full per-class means, seed values and SDs are in task-local generated/analysis/classes<TAG>.json, sealed by the compact receipt and manifest. Single-seed bootstrap intervals are degenerate descriptive values, **not uncertainty estimates**. [Analysis](../results/ciphertext_only_n9_v3_20261029/STAGE1.json).','',
        'All individual v2 outputs were closed and hashed before this task’s answer comparison. Pooling here is post-seal development diagnosis, not a blind recovery-gate output. The original diagnostic source is preserved; before first grading, its choice-reversal test was corrected to compare the old choice with the pooled winner, including a possible third centre. This implements the frozen choice-reversal rule without changing any solver, source, budget, input or bootstrap. [Correction](../results/ciphertext_only_n9_v3_20261029/ANALYSIS_CORRECTION.json).','',
        '## Original-miss attribution','',
        'DISCOVERY takes priority when the planted exact class is absent from the pooled catalogue. Otherwise differing selected radius-9 neighbourhoods, or a pooled reversal of the original choice, produce NOISE. INFORMATION requires all four seeds to agree on a non-98% ball, a positive lower bootstrap bound for selected-minus-planted ball mass, and a difference larger than seed SD. These are operational diagnostics; seed disagreement alone does not prove that removing noise would recover the planted text.','',
        '| Packet | Seed distances from planted | Class posterior selected / planted (estimated) | Pooled ball selected / planted | Delta bootstrap 95% | Pooled ≥98% | Label |',
        '|---:|---|---|---|---|---|---|']
    for r in original:
        dist='/'.join('none' if x is None else str(x) for x in r['seed_selected_distances']);ci=r['bootstrap_delta_95']
        lines.append(f"| {r['tag']} | {dist} | {fmt(r.get('pooled_selected_class_posterior'))} / {fmt(r.get('pooled_planted_class_posterior'))} | {fmt(r['selected_ball']['pooled_mass'])} / {fmt(r['planted_ball']['pooled_mass'])} | [{fmt(ci[0])}, {fmt(ci[1])}] | {r['pooled_success']} | {r['classification']} |")
    lines += ['',
        '**289100007:** only one of four seeds found a complete class; it is nine characters from the planted text, but the planted exact class itself remains absent. Its displayed planted posterior 0 means zero *discovered* mass, not an exact posterior of zero. The same qualification applies to any undiscovered class. All three noise-labelled packets still miss 98% after pooling. In 289100003 all four individual outputs also miss by 147–156 characters. Thus the requested labels do not establish that Monte Carlo noise is the sole cause of the recovery failures.','',
        '**Information-limit conclusion: NOT ESTABLISHED.** Pooled estimates continue to favour non-98% centres in the three noise-labelled packets, with positive displayed mass-difference intervals, but no complete N9 base/key census exists in these sampled catalogues. Exact source probabilities and exact rational arithmetic on reported decimal estimates do **not** make N9 class posteriors exact. A stable complete posterior comparison, or a validated fresh v3 gate, is absent. No family exclusion follows.','',
        '## Remaining packet diagnostics','',
        '| Packet | Seeds | Classes | Planted class found | Same selected ball across available seeds | Selected ball / planted ball | Label |',
        '|---:|---:|---:|---|---|---|---|']
    for r in stage['rows']:
        if r['tag'] in [x['tag'] for x in original] or r['tag']==197450000:continue
        lines.append(f"| {r['tag']} | {r['replicates']} | {r['classes']} | {r.get('planted_class_discovered')} | {r.get('same_98ball_all_seeds')} | {fmt(r.get('selected_ball',{}).get('pooled_mass'))} / {fmt(r.get('planted_ball',{}).get('pooled_mass'))} | {r.get('classification') or 'no pooled miss'} |")
    lines += ['',
        'Every row in this remaining-packet table has only one new seed; agreement is trivial and sampling spread is unknown. The two historical 270 rows can be labelled NOISE solely because their pooled/current choice reverses the earlier 289 choice. No new packet had its planted class absent in its single run; 316100001 was sparse (two discovered classes, two hits in 903,973 draws), but not an exact-class stall.','',
        '## N7 exact control','',
        'All four coefficient-tally posteriors exactly match 197 (**TV 0**). The complete coefficient census certifies conditional consistency mass **2.7595861019676715×10⁻⁵**. The four raw consistency estimates are within **1.519 native standard errors** of that value. Both positive exact classes have posterior **1/2**; their seed posterior SD is **0.0020319872**, and their four-seed t95 mean intervals contain 1/2 (first class [0.496892759, 0.503359449]). The mass equality is independently checked against the complete 197 TSV, not assumed from discovery. [Seed control](../results/ciphertext_only_n9_v3_20261029/N7_SEED_CONTROL.json), [complete-census check](../results/ciphertext_only_n9_v3_20261029/KNOWN_EXACT_CONTROL.json). The other 56 N7 posterior packets were untouched.','',
        '## V3 implementation and binding failure','',
        'Stage 1 justified raw-mass pooling for NOISE and exact-search changes for DISCOVERY. The prepared v3 pools four independent 60-second catalogues, reports bootstrap win probability against a preset 0.8 criterion, and returns the exact Fraction maximum radius-9 ball at budget exhaustion. The DFS restarts between natural/constrained/reversed-constrained body orders, selects the blocked action with fewest endpoint-feasible options, and attempts action-dependency conflict backjumping. The base prior and action-domain generator are unchanged; the source score, legality, framing, ball and null rules are unchanged. Body order changes conditional traversal work; it cannot make an inconsistent sampled base consistent. **This v3 is invalid and must not be used.** [Frozen implementation](../results/ciphertext_only_n9_v3_20261029/V3_FREEZE.json), [protocol](../results/ciphertext_only_n9_v3_20261029/V3_PROTOCOL.json).','',
        '**16/16 supplied-key controls passed** (8 N7, 8 N9), including independent physical re-encryption, one-symbol action corruption detection, valid wrong-key mismatch and movement to two distinct legal keys. These do not validate pruning. The stronger conditional-action comparison planned 32 supplied/perturbed bases × three body orders against unchanged exhaustive v2. It stopped after **64 passing comparisons and one failure**. [Model controls](../results/ciphertext_only_n9_v3_20261029/CONTROLS.json), [failure receipt](../results/ciphertext_only_n9_v3_20261029/CONDITIONAL_ACTION_CHECK.json).','',
        'The failing case is **316100002**, with supplied shuffle entries S[0] and S[1] swapped and body-order mode 1. V2 returns **4 classes / 13 complete leaves**; v3 returns **3 classes / 12 leaves**. One legal class/leaf was omitted, with no extra class. Input, both outputs and exact hashes are retained. This is a correctness failure, not search-budget exhaustion or an information result.','',
        'Static inspection suggests a specific defect: search316.cpp lines 104–107 collect endpoint rejection reasons in `rejected`, but discard them when some options remain; lines 109–116 form a later nogood from visited children alone. Such a nogood need not cover the omitted, prefiltered values. This is a **candidate explanation, not a validated fix or traced causal proof**. The failing frozen code is preserved unchanged; no repair or new solver run occurred after failure.','',
        'The task explicitly states **“any control failure stops the step.”** That rule forbids the remaining research stages. **N7 8/8 class-match validation: NOT RUN. 289100007 v3 repair probe: NOT RUN. Fresh eight-packet dev gate: NOT RUN (not 0/8). Sealed four-plant/four-null rung: NOT RUN.** No 316200000- or 316300000-series packet was generated. Prepared gate drivers assert the failed prerequisite, preventing accidental continuation. [Stage stop](../results/ciphertext_only_n9_v3_20261029/STAGE2.json), [do not use](../results/ciphertext_only_n9_v3_20261029/DO_NOT_USE.json).','',
        '## Closeout and scope','',
        f"Read-only closeout replays **{audit['seed_replays']} planted inputs** and **{audit['returned_physical_replays']} returned legal full ciphertext witnesses**, verifies frozen-code pins and input/output seals, and preserves all historical v2/270/197 sources. No new tests/search were launched after the binding failure. Bulk packets, native catalogues, full class-mass rows, compiler products, evaluator answers and logs stay ignored with sizes/hashes. [Audit](../results/ciphertext_only_n9_v3_20261029/AUDIT.json), [manifest](../results/ciphertext_only_n9_v3_20261029/GENERATED_MANIFEST.json), [reproduction](../results/ciphertext_only_n9_v3_20261029/REPRODUCE.md).",'',
        'No Eye or private fixture/historical Eye answer was accessed. No game, saves, login, installation, external research/contact/post, other-process intervention, power/event-log audit or persistent setting change occurred. All task/cache/temp/bulk writes are local. Shared IDEAS, README, AGENTS, research maps and other pending files remain untouched. This supplies no cipher SIGNAL, Tier 2 promotion, recovery-gate credit or actual-input authorization.','',
        'NEXT: Repair endpoint-rejection reason retention in the conditional backjump proof and independently reproduce exact v2 class masses before retrying N7/N9.','']
    (REPO/'notes/CIPHERTEXT_ONLY_N9_V3_20261029.md').write_text('\n'.join(lines))
    pending=REPO/'notes/pending/step316_IDEAS_ROWS.md';pending.parent.mkdir(parents=True,exist_ok=True)
    pending.write_text('''# Step 316 — lane 5 Tier 1 handoff

The four original N9 misses classify as three NOISE and one DISCOVERY under the frozen seed rule, but all three noise-labelled cases still miss 98% after pooling and no exact N9 information limit is established. V3 failed a conditional-action correctness control (4 classes/13 leaves became 3/12), so the explicit stop rule withheld N7 validation and both fresh gates; no readable text or Eye input appeared.

| ID | Tier | Idea / scope | Test and result | Verdict | Detail |
|---|---|---|---|---|---|
| S316-1 | 1 | N9/L476 v2 Monte Carlo versus information diagnostic | 30/72 requested N9 runs plus4 N7 controls within75min; all18 packets once and all4 original misses four times. 289100001/003/005 NOISE; 289100007 DISCOVERY. N7 exact TV0 and spread control pass. 42 replications time-blocked. | UNCLEAR; no information-limit proof or cipher SIGNAL | notes/CIPHERTEXT_ONLY_N9_V3_20261029.md; results/ciphertext_only_n9_v3_20261029/STAGE1.json |
| S316-2 | 1 | Pooled four-seed selection; endpoint-constrained ordering and conflict backjumping | 16 supplied-key/corruption/wrong-key controls pass. Conditional exhaustive check64pass/1fail: perturbed316100002, mode1 loses1class/1leaf (4/13 to3/12). Frozen failed code retained; suspected dropped endpoint-rejection reasons. | FAILED CONTROL; v3 invalid; no recovery credit | results/ciphertext_only_n9_v3_20261029/CONDITIONAL_ACTION_CHECK.json |
| S316-3 | 1 | Fresh N9 v3 dev gate and conditional sealed rung | NOT RUN: task’s explicit any-control-failure stop. No316200000/316300000 input generated; N7 8/8 validation and007 repair probe also withheld. | NOT RUN; rule-blocked, no new null claim, no Eye run | results/ciphertext_only_n9_v3_20261029/STAGE2.json |

NEXT: Repair endpoint-rejection reason retention in the conditional backjump proof and independently reproduce exact v2 class masses before retrying N7/N9.
''')
    (ROOT/'REPRODUCE.md').write_text('''# Step316 reproduction / failure preservation

The committed v3 is a failed experimental implementation. `DO_NOT_USE.json` and
`CONDITIONAL_ACTION_CHECK.json` are binding. Do not run a gate with it. Current
task stopped at that failure; the following commands describe reproduction in
a new authorized task/fresh task directory, not continuation of this run.

Use `/Users/vycdev/eyeloop/venv/bin/python` (3.12), NumPy, and clang++ C++17.
No installation/network/corpus is required. All numerical thread variables are
set to1 by `common.py`; one computational child is used. Create generated/tmp,
generated/solver, generated/evaluator and a fresh START.json with current UTC,
monotonic and14400s cap. Historical imports are exact paths under
full_partition_scaling_20261029 plus its read-only model dependencies. Only the
eight N7 development posteriors197450000..007 are allowed; other56 are excluded.

```sh
/Users/vycdev/eyeloop/venv/bin/python -B results/ciphertext_only_n9_v3_20261029/experiment316.py
/Users/vycdev/eyeloop/venv/bin/python -B results/ciphertext_only_n9_v3_20261029/verify316.py
/Users/vycdev/eyeloop/venv/bin/python -B results/ciphertext_only_n9_v3_20261029/exact_control316.py
/Users/vycdev/eyeloop/venv/bin/python -B results/ciphertext_only_n9_v3_20261029/analyze316.py
```

The protocol fixes the priority schedule and every seed before generation.
Timed counts vary with load. Stage1 requires144 native minutes for all72 N9
runs, so its75-minute stage cap produced30 N9 runs plus4 N7 controls. Native
per-run120s and whole-case210s remain unchanged. Saved seals/manifests identify
the actual run. This is partial requested replication, never72-run completion.

V3 construction: run build316.py, then compile search316.cpp with
`TMPDIR=<task>/generated/tmp clang++ -O3 -std=c++17 <task>/search316.cpp -o <task>/generated/search316`.
The builder preserves the v2 action-domain function byte-for-byte. The exact
frozen V3_PROTOCOL.json has four independent60s seeds,330s whole-case cap,
raw draw-weighted pooling, same exact source/ball/null rules and0.8 bootstrap
stability target. No adaptive extension beyond four seeds was allowed.

`controls316.py` reconstructs the fixed native reference harness and32 full-size
supplied/perturbed bases in natural/constrained/reversed orders. It is expected
to fail at316100002, perturbed S[0]/S[1], mode1 (generated/fixed10_1.*).
Do not execute validate316.py/campaign316.py after that failure. The gate
drivers were prepared but never executed; they check failed prerequisites.

Closeout alone uses audit316.py then finalize316.py. audit316 replays existing
seeds, physical outputs, pins and seals; it never searches. finalize316 writes
the note, own pending handoff and summaries, never any shared ledger/map.
GENERATED_MANIFEST.json lists ignored bulk with bytes/SHA256. A pre-grading
analysis correction retains generated/frozen_analysis316_v1.py and original
ANALYSIS_FREEZE.json alongside ANALYSIS_CORRECTION.json; no v2 code changed.

Stage only this result directory (excluding ignored generated), the exact note,
and notes/pending/step316_IDEAS_ROWS.md. Run the venv Python on
scripts/check_artifact_budget.py before committing. No research-map build.
''')
    print(json.dumps(dict(status='CLOSED_CONTROL_FAILURE',original_miss_counts=dict(counts),development='NOT RUN',rung='NOT RUN',documentation_seconds=now['awake_seconds'])),flush=True)

if __name__=='__main__':main()
