"""Post-seal replay and readable report; no solver settings are changed."""
from fs1124_close import *
from fs1124_anatomy import main as anatomy
NEXT='Test an exact Boolean step-set encoding against exhaustive tiny packets and full-size synthetic nulls.'

def readable_report():
 c=read(R/'CONTROLS1124.json');p=read(R/'PILOT_VERDICTS1124.json');a=read(R/'ANATOMY1124.json');replay=read(R/'REENCRYPTION1124.json');seeds=read(R/'SEED_REPLAY1124.json');models=read(R/'PINS1124.json')['models'];clockrows=[json.loads(z) for z in (R/'CLOCK1124.jsonl').read_text().splitlines()];elapsed=clockrows[-1]['awake_seconds'];assert c['status']=='PASS' and p['verdict']=='FREESTEP_WALL'
 def times(values):return ', '.join(f'{x:.2f}' for x in values)
 lines=[]
 for row in p['pairs']:
  lines.append(f"| {row['model']} | {row['rung']} | {row['EXCLUDES']} | {row['POWERED']} | {row['plant_keys']} | {row['null_keys']} | {times(row['plant_seconds'])} | {times(row['null_seconds'])} |")
 table='\n'.join(lines);groups='\n'.join(f"| {x['rung']} | {x['calls']} | {x['statuses']} | {x['build']['minimum']:.3f}–{x['build']['maximum']:.3f} | {x['search_or_remaining']['minimum']:.3f}–{x['search_or_remaining']['maximum']:.3f} | {x['total']['minimum']:.3f}–{x['total']['maximum']:.3f} | {x['hard_kills']} |" for x in a['groups'])
 control='\n'.join(f"| {x['model']} | {x['i']} | {x['calls'][0]['keys']} | {x['calls'][0]['correct']}/1027 | {x['calls'][0]['seconds']:.3f} | {x['calls'][1]['keys']} | {x['calls'][1]['seconds']:.3f} | {x['calls'][1]['independent_seconds']:.3f} |" for x in c['R1_at16_replays'])
 gate=read(R/'GATE1124.json');assert gate['Eye_decodes']==0
 text=f'''# FREESTEP2 — repaired symbolic step-codebook controls

No readable Eye text appeared. **FREESTEP_WALL: all 64 fresh pilot calls capped; no rung qualified for Eye access.**

The run started at **2026-11-06 12:58:16 UTC** on the owner's never-sleeping Mac. The hard limit was 12,600 measured awake seconds. At this report the recorded elapsed time is {elapsed:.3f} seconds; the final closeout clock is in [CLOCK1124](../results/freestep2_1124_20261106/CLOCK1124.jsonl). At most two numerical workers ran, each with one thread; the pilot used one. Only this task's files were edited. Every stage was committed and pushed, rebasing when another lane pushed first.

## Diagnosis and repairs

The exact 1123 full0 independent check returned **Z3 UNKNOWN, reason `timeout`**, after 30.311442 seconds (30.674272 seconds including its child boundary). It did not return UNSAT. The old harness asserted SAT before saving that status and before writing the plant packet. We reconstructed the packet with seed 1123110000 and verified equality of the entire reset, naming, codebook and plaintext against the retained 1123 first witness. No 1123 output was modified.

The repaired independent fixed-key check grounds the supplied puzzle key before constructing forward-chart constraints. It retains the coordinate/step domains, injectivity, rung restrictions and every transition. The exact old plant now confirms SAT in **3.312840 seconds**. No violated constraint group or soundness contradiction was found. A preliminary late-substitution attempt exceeded the new 40-second watchdog; that development repair is preserved without control credit. [Diagnosis and receipts](../results/freestep2_1124_20261106/DIAGNOSIS1124.md).

Every solver request now runs in an owned child process, with a hard process-group watchdog at cap plus 10 seconds. Imports and model construction count; a late result is CAPPED. Results, reasons, times and key-stream hashes are persisted before control assertions. An intentionally overdue child was killed as required. CP-SAT explicit nogoods forbid the complete `(X, q, D)` key and repeat until INFEASIBLE. Callback enumeration remains a separate comparison arm. The allowed 1121 per-value hybrid also makes a second pass that explicitly blocks every reported key and must exhaust without finding another. [Soundness](../results/freestep2_1124_20261106/SOUNDNESS1124.md).

## Controls

All required controls passed:

- **12/12** fresh reduced packets match exhaustive enumeration over every reset, full glyph naming and legal codebook, both by callbacks and by explicit nogood exhaustion.
- **4/4** fresh full-size supplied-key plants retain exactly one fixed key; the independent forward Z3 encoding confirms SAT. Seeds start at 1124100000; exact allocations are in the receipts.
- **4/4** deliberate same-chart equal-glyph faults are UNSAT in CP-SAT and independently in Z3. Their contradiction requires a forbidden zero step and holds for every nonzero codebook.
- The four R0 replays reproduce **7, 6, 3 and 4** keys by explicit nogood exhaustion, in {times([r['seconds'] for r in c['R0_replays']])} seconds. Every supplied R0 replay key also passes fixed-key Z3 confirmation.
- All four fresh reduced R4 quotient sets lift through every source-label permutation and equal the full ordered-codebook exhaustive sets: orbit sizes 2, 2, 6 and 6. [Quotient audit](../results/freestep2_1124_20261106/QUOTIENT1124.json).

The symbolic R1-at-16 development replay capped with zero keys: 40.961193 seconds of construction, then a hard kill at 70.087229 seconds under a 60-second requested budget. The allowed per-value hybrid reproduces both 1121 powered pairs. Every null is independently UNSAT in the separate literal forward-walk solver; each plant's supplied key is independently SAT in Z3.

| Recipe | Case | Plant keys | Selected correct | Plant seconds | Null keys | Null seconds | Independent null seconds |
|---|---|---|---|---|---|---|---|
{control}

These are required historical replays, not fresh owner-gate credit. Full statuses, stream pins and independent confirmations are in [CONTROLS1124](../results/freestep2_1124_20261106/CONTROLS1124.json) and [R0 confirmations](../results/freestep2_1124_20261106/R0_INDEPENDENT1124.json).

## Frozen pilot

The packet metadata hash beginning `92163ee3`, 933/959 framing, WHOLE1117 recipes, 1121 engine, starting 1123 scripts, 1117/1121 cores, strict null law and builder, SELECTOR1076, A27 v3 and the owner recovery rule were pinned before inputs. The fail-closed book audit asserts its allowlist before content access. Running 1120/1122, 1119, protected 1066 aliases and long-job paths are excluded. Freshness is conditional on accessible administrative metadata; missing/protected descriptors give no unconditional assurance. The current step's own reservations are distinguished from prior-use IDs before fetching books. [Reservations](../results/freestep2_1124_20261106/RESERVATIONS1124.json).

Fresh books are Gutenberg **20629, _Torchy as a Pa_**, and **20630, _The Borough Treasurer_**. Both source and normalized hashes passed the frozen freshness filter. All 32 joined-prose plants and all 32 strict nulls built successfully without a source/key/null redraw. They retain the frozen first-49 mask and strict copy/fork/histogram constraints. The pilot uses CUBIC and CUBIC_JUMP to compare regular and irregular steps, plus BITREVERSE and GRAY for cycle-walk charts and their powered 1121 ADD-at-16 precedents.

The rungs retain the disclosed definitions: R1 has 56 ADD books; R2 has 4,592 AFFINE books; R3 is the 70,127-entry BANK/AFFINE union; R4 permits every 27-element nonzero subset, sorted only to quotient the 27! source relabellings. No coordinate or reset quotient is removed. No passage or LETTER_TICK equation enters.

All calls use the **symbolic explicit-nogood arm**, with a 60-second budget including construction and selection. The hybrid is control-only. SELECTOR1076 can rank only a complete set; R4 additionally has a frozen source-substitution search. A27 v3 is report-only. Inputs were pushed before calls and the complete output seal was pushed before answer grading. Separation is procedural, using input-only solver requests by the same executor; it is not OS-enforced answer isolation. Every frozen pilot script hash remains unchanged.

**Every entry below has two capped plants and two capped nulls. Zero means keys found before the cap, not zero legal keys.**

| Recipe | Rung | EXCLUDES | POWERED | Plant keys found | Null keys found | Plant seconds | Null seconds |
|---|---|---|---|---|---|---|---|
{table}

Thus **EXCLUDES = {p['EXCLUDES']}/16**, **POWERED = {p['POWERED']}/16**, completed plant censuses **0/32**, and completed null censuses **0/32**. There was no complete candidate set to select or grade for readability. [Output seal](../results/freestep2_1124_20261106/PILOT_OUTPUT_SEAL1124.json), [pilot verdicts](../results/freestep2_1124_20261106/PILOT_VERDICTS1124.json).

## Where the time went

| Rung | Calls | Statuses | Build seconds | Search/remaining seconds | Outer seconds | Hard kills |
|---|---|---|---|---|---|---|
{groups}

The broad symbolic calls spend nearly all their budget in search/presolve. R1 uses one offset and modular step equations; R2 uses an affine multiplier/offset; R3 has the joint 70,127-by-27 codebook table; R4 has sorted distinct steps. All share inverse public-chart coordinate Elements and modular edge deltas with Element membership in the same codebook. Broad R1 has no cached fixed-codebook pair-support table; the R1-at-16 control's stronger pair-table build instead costs about 41 seconds. The phase receipts separate these cases. No timeout identifies an impossible puzzle family. [Timing and constraint anatomy](../results/freestep2_1124_20261106/ANATOMY1124.json).

## Eye and gate disposition

The task explicitly sends a pilot with no EXCLUDES result to Stage 5. This is the rule forbidding progression, not a missing helper or data blocker. **FREEZE1124 was not created; Eye source imports = 0.** All 15 recipes have verdict **NOT_RUN_FREESTEP_WALL**:

{', '.join(models)}.

None has a widest qualifying rung, Eye key count, Eye-parent null rate or certified Eye core. No core is established for every codebook. Four Eye-parent nulls were not generated. Fresh owner gates = **0**; passes = **0**; frozen Eye decodes = **0**. The owner rule remains at least 98% characters with proven ciphertext-equivalent residuals in at least three of four fresh cases, exact re-encryption and readable-free matched nulls. No gate credit or new cipher SIGNAL is claimed. [All 15 dispositions](../results/freestep2_1124_20261106/EYE_DISPOSITION1124.json).

## Closeout

Independent literal unit-step re-encryption checks **{replay['records']:,} key records / {replay['characters']:,} characters** across {replay['key_streams']} streams, with exact naming/reset/codebook legality and recounts. **{seeds['cases']}** scientific seed/null replays pass. Historical input hashes and the owner gate are unchanged. [Re-encryption](../results/freestep2_1124_20261106/REENCRYPTION1124.json), [seed replay](../results/freestep2_1124_20261106/SEED_REPLAY1124.json), [generated manifest](../results/freestep2_1124_20261106/GENERATED_MANIFEST1124.json).

All bulk, temporary files and caches remain under this repository's ignored `generated/fs1124`. No private fixture, historical Eye answer, protected concurrent namespace, game/Steam/login, external post/contact, global install, other-process intervention, power/event logs or settings changes occurred. Only owned child processes were stopped. Shared ledgers and research map were not edited; the two-sentence summary and Tier 1 rows are in [the pending note](pending/step1124_IDEAS_ROWS.md).

NEXT: {NEXT}
'''
 (ROOT/'notes/FREESTEP2_20261106.md').write_text(text)
 pending=f'''FREESTEP2 diagnosed the 1123 failure as a lost Z3 timeout result and repaired fixed-key confirmation, persisted receipts, hard watchdogs and explicit key-nogood exhaustion. All required controls pass, but all 64 fresh symbolic pilot calls cap, yielding zero excluding or powered rungs and no Eye import or readable Eye text.

| Step | Hypothesis | Expected observation | Test | Result | Numbers |
|---|---|---|---|---|---|
| 1124 | Repaired symbolic step-codebook census controls preserve exact puzzle keys | Exhaustive sets agree and independent encodings confirm legal keys and faults | Fresh reduced packets, supplied-key plants, proven faults, 1117/1121 replays | NOTHING: controls pass | 12/12 exhaustive sets; 4/4 plants; 4/4 faults; R0 keys 7/6/3/4; four R1-at-16 pairs reproduced |
| 1124 | Symbolic unknown codebooks retain null exclusion and prose recovery at 60 seconds | Both strict nulls complete empty; both plants at least 98% with certified residuals | Four recipes × R1–R4 × two plants/two nulls | UNCLEAR: FREESTEP_WALL | 64/64 capped; 0 keys found; EXCLUDES 0/16; POWERED 0/16; 0 Eye imports/gates/decodes |

NEXT: {NEXT}
'''
 (ROOT/'notes/pending/step1124_IDEAS_ROWS.md').write_text(pending)

def canonical_seed_replay():
 # JSON is the committed comparison domain: tuples serialize as arrays.
 # Only this post-seal verifier is wrapped; frozen generation/solving is untouched.
 import fs1124_close as close
 original_source,original_null=close.source_join_d,close.strict_null
 def source(*args,**kwargs):return json.loads(json.dumps(original_source(*args,**kwargs)))
 def null(*args,**kwargs):return json.loads(json.dumps(original_null(*args,**kwargs)))
 try:
  close.source_join_d=source;close.strict_null=null;close.replay_seeds()
 finally:close.source_join_d=original_source;close.strict_null=original_null

def main():
 clock('stage5_before');assert read(R/'PILOT_VERDICTS1124.json')['verdict']=='FREESTEP_WALL';reencrypt();canonical_seed_replay();preservation();report();anatomy();clock('stage5_scientific_checks_complete');readable_report();clock('stage5_complete');manifest();checkpoint('stage5 literal replay seed recount wall anatomy manifest and final report')
if __name__=='__main__':main()
