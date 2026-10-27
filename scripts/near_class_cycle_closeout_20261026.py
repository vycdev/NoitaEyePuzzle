"""Render compact tables, research notes and the requested closeout record."""
import ast
import csv
import json
import re
import subprocess
import sys
import near_class_cycle_view_20261026 as f

NEXT='Build swap explanations that account for every repeated occurrence of a letter, starting with the six-card one-unknown-swap counterexample.'

def tables():
    v=f.read(f.OUT/'EYE_SCREEN.json')
    with (f.OUT/'EYE_SPECTRUM.csv').open('x',newline='') as out:
        w=csv.writer(out);w.writerow(['lag','within_pairs','cross_pairs','within_plus_cross','primary_L_plus_2L','pooled_reference_mean','pooled_reference_sd','studentized_excess'])
        for L in range(1,136):w.writerow([L,v['within'][L],v['cross'][L],v['within'][L]+v['cross'][L],v['counts'][L-2] if 2<=L<=83 else '',v['pooled_mean'][L-2] if 2<=L<=83 else '',v['pooled_sd'][L-2] if 2<=L<=83 else '',v['z'][L-2] if 2<=L<=83 else ''])
    f.put(f.OUT/'ENVIRONMENT.json',dict(python=sys.version,clang=subprocess.check_output(['clang++','--version'],text=True).splitlines()[0],node=subprocess.check_output(['node','--version'],text=True).strip(),git=subprocess.check_output(['git','--version'],text=True).strip(),clock='Windows QueryUnbiasedInterruptTime; UTC for wall-minus-awake gap receipts; no power/event logs.',clock_checkpoint=f.clock('Tables/environment checkpoint')))

def full_within():
    f.clock('Before full-body within spectrum export, no additional test');it=iter(map(int,(f.GEN/'screen/eye.txt').read_text().split()));assert (next(it),next(it))==(83,9);ct=[]
    for length,cut in zip(f.LENGTHS,f.CRIBS):
        assert (next(it),next(it))==(length,cut+1);ct.append([next(it) for _ in range(length)])
    assert next(it,None) is None;v=f.read(f.OUT/'EYE_SCREEN.json')
    with (f.OUT/'EYE_FULL_WITHIN.csv').open('x',newline='') as out:
        w=csv.writer(out);w.writerow(['lag','within_all_body_positions','within_primary_prefix_excluded','cross_primary_prefix_excluded'])
        for lag in range(1,136):w.writerow([lag,sum(sum(a==b for a,b in zip(row,row[lag:])) for row in ct),v['within'][lag],v['cross'][lag]])
    f.put(f.OUT/'FULL_WITHIN_EXPORT.json',dict(scope='Descriptive all-position within-body counts exported from the already saved task packet after scoring. Not another hypothesis test, primary-statistic change, target-file access or null rescore. Frozen decision continues to use prefix-excluded counts at both endpoints.',clock=f.clock('Full-body within spectrum export checkpoint')))

def docs():
    a=f.read(f.OUT/'SUMMARY_A.json');bb=f.read(f.OUT/'SUMMARY_B.json');s,u=bb['rungs'];finite=f.read(f.OUT/'FINITE_PROPOSALS.json');no=f.read(f.OUT/'NO_SWAP_COORDINATE_CONTROLS.json');eye=f.read(f.OUT/'EYE_SCREEN.json');ca=f.read(f.OUT/'CONTROLS_A.json');cb=f.read(f.OUT/'CONTROLS_B.json');cp=f.clock('Before documentation closeout')
    assert s['successes']==1 and u['successes']==0,'Rewrite findings if the final unknown rung succeeds'
    power_table='\n'.join(f"| {'Generic legal shuffle' if r['mode']=='generic' else 'Single 83-cycle'} | {r['language']} | {r['detected']}/{r['cases']} | {100*r['power']:.2f}% | {r['top_true']}/{r['cases']} |" for r in a['power'])
    lag_table='\n'.join(f"| {r['L']} | {r['within_L']} | {r['cross_L']} | {r['within_2L']+r['cross_2L']} | {r['combined']} | {r['null_mean']:.3f} | {r['z']:.3f} |" for r in a['eye_top'])
    rung_table='\n'.join(f"| {'S and reads supplied' if r['rung']=='supplied' else 'Nothing supplied'} | {r['successes']}/{r['cases']} | {120 if r['rung']=='supplied' else 240}s | {r['min_seconds']:.3f}–{r['max_seconds']:.3f}s | {r['sum_seconds']:.3f}s | {r['nodes']:,} | {r['max_prefix']}/1,027 |" for r in bb['rungs'])
    ss=f.read(f.OUT/'LADDER_SUPPLIED.json')['rows'];uu=f.read(f.OUT/'LADDER_UNKNOWN.json')['rows']
    case_table='\n'.join(f"| {x['id']} | {x['status']} / {x['awake_seconds']:.3f}s | {y['id']} | {y['status']} / {y['total_seconds']:.3f}s | {y['initial_Q_correct']}/83; {y['initial_reads_correct']}/{27 if y['language']=='en' else 30} |" for x,y in zip(ss,uu))
    report=f'''# Near-class cycle view — October 26–27, 2026

**No cycle-length foothold passes the frozen screen.** The strongest Eye candidate is **83**, followed by **49 and 16**; the single corrected p-value is **{eye['p_corrected']:.9f}** over all 82 candidates. Generic-shuffle planted power is **63/64 (98.44%)**, while a single 83-cycle gives **54/64 (84.38%)**. This is strong conditional evidence against the tested generic-shuffle/source prior, not an exclusion of near-class ciphers. The clean-card cycle equation holds, but the proposed discrepancy moves are incomplete even with only one unknown active letter swap. Supplied S/read recovery reaches **1/8** in 0.070 seconds on one Finnish case; nothing-supplied recovery reaches **0/8**. There is no Eye key fit, readable decryption, recovery-gate credit, new cipher SIGNAL or Tier 2 promotion.

## Scope, clocks and preservation

Owner/orchestrator Tier 1 direction; start **2026-10-26 21:02:34 UTC**, cap **14,400 measured awake elapsed seconds including closeout**. Preparation before the first Windows clock sample is conservatively charged as wall time. Part A's sole Eye score is checkpointed at **2026-10-26 21:07:51 UTC**, well inside its 90-minute cap. A later wall-minus-awake gap of about **17.15 hours** crosses into October 27. This is a clock observation, with no cause or power/event-log audit. Native budgets use QueryUnbiasedInterruptTime; continuing the same frozen run is authorized by the awake-time instruction. Research/benchmarks complete at **{bb['clock']['utc']}**, **{bb['clock']['active_seconds']:.3f} measured awake seconds**; closeout continues under the same cap. Current accounting is recorded in the [clock journal](../results/near_class_cycle_view_20261026/CLOCK.jsonl).

All task writes, temporary files, caches, binaries and evaluator material stay inside the repository. No software is installed or downloaded. Only task-owned child computations run; per-process wake requests reset on exit. There is no private-fixture or historical-answer access, game/saves/login/contact/external research post, other-process intervention, persistent setting change, or power/event-log access. Requested commit/push is closeout. The owner exact-plaintext gate and all historical pinned sources/receipts remain unchanged. One agent, no subagents. [Scope](../results/near_class_cycle_view_20261026/SCOPE.json), [preservation](../results/near_class_cycle_view_20261026/PRESERVATION.json).

## The verified equation and its limits

The unchanged legal model emits `D[read[b]]` before `Dnext = D S T_b`, resets all bodies to the identity-deck gauge, and uses `Q = inverse(S)`. Hence a card's position evolves by `p_next = T_b(Q(p))`. If that card is never swapped between times `t1` and `t2`, then

```
Q^(t2-t1)(read[a]) = read[b].
x_b - x_a = t2 - t1 (mod L), on the same Q-cycle.
```

For the **same plaintext letter**, a clean return therefore has a time difference divisible by that read site's cycle length. **Different letters carry unknown coordinate offsets**, so a ciphertext repeat can peak at a lag that is not a cycle length. Across reset bodies, both trajectories must be clean since reset, or their accumulated perturbations must be proved equivalent; an unqualified cross-body return equation is not valid. A noisy repeated label does not itself certify a clean card or equal plaintext.

Sixteen fresh English/Finnish physical-deck cases validate **{ca['characters']:,} characters and {ca['cycle_equations']:,} clean within/cross equations**. Marginal disturbance averaged across all cards is exactly twice the active-update frequency divided by 83; independence over steps is not assumed. Measured per-card-step rates range **{a['hazard_range'][0]:.4f}–{a['hazard_range'][1]:.4f}**. Mean clean-window survival is **{100*a['mean_clean_survival']['20']:.2f}% at 20 steps** and **{100*a['mean_clean_survival']['50']:.2f}% at 50 steps**. Thus 50-step paths are only slightly more often clean than disturbed. The cross-body requirement is stronger still. [Controls and derivation](../results/near_class_cycle_view_20261026/CONTROLS_A.json).

## Part A: frozen ciphertext-only screen

The [protocol](../results/near_class_cycle_view_20261026/PART_A_PROTOCOL.json) predates every power draw; [final source/binary and power freeze](../results/near_class_cycle_view_20261026/PART_A_FREEZE.json) predates the sole Eye score. All nine messages and their geometry were previously exposed. This is a reused-data diagnostic, with no withheld-message claim.

Use the historical 83-card, half-active, one-swap legal generator and frozen all-template character/.12 edited source on exact allowlisted English and Finnish public development corpora. All nine c1 body lengths are 98/102/117/101/136/123/118/119/113. c0 is omitted. Shared-opening positions are excluded from **both** components: the first included zero-based times are 24/24/24/5/9/5/20/20/20. Count each unordered same-label event pair once, separately within and across bodies, by absolute nonzero time difference.

For each `L=2..83`, the score is the combined repeat count at `L` and `2L`. The **one primary statistic** is the largest studentized excess across these 82 scores. Reference means/standard deviations are computed symmetrically from the observed packet plus its nulls; every null gets its own maximum under those same moments. The corrected upper add-one rank, with ties, is compared with the predeclared **.01** threshold. No separate uncorrected lag p-value is substituted.

Each null independently draws exact-uniform Euler suffix trails using Wilson rooted last-exit trees and shuffled exits. Prefixes through the first branch character, suffix endpoints, every directed bigram and therefore exact per-body frequencies/no-doubles/opening tree are preserved. Every draw checks its bigram counts. Four tiny Euler spaces have 10/6/6/1 trails; **48,000 draws** cover them with small total-variation error. All 128 power packets have **255/255 distinct surrogates** in the diversity assessment. Per-packet mean interior change ranges **92.75–95.73%**, far above a nearly unchanged surrogate. This conditions on local transitions; it does not preserve the alternatives' copied continuation text.

Thirty-two fresh cases per language/key-prior cell use 255 nulls each; 32 ordinary no-double/opening-tree null controls use the same detector. A single 83-cycle is sampled uniformly conditional on the unchanged read-bank legality, by uniformly ordering outsiders and assigning distinct gaps to read sites, then applying the same legal swap prior.

| Shuffle prior | Language | Detected at .01 | Power | Top lag is a planted read-cycle length |
| --- | --- | ---: | ---: | ---: |
{power_table}

There are **0/32** null flags. Pooled generic power has Wilson 95% interval **91.67–99.72%**. Only **1/64** generic plants are unflagged, a non-detection rate of **1.56%** with interval **0.28–8.33%**. An unflagged Eye packet is therefore unusual under this exact source/key law. This is **not a posterior probability of the model**, an unconditional language test, or a universal exclusion: the two books and tightly related edited-template source remain material assumptions. For one 83-cycle, **10/64** plants are unflagged, **15.63%** with interval **8.71–26.43%**; that designer choice is less strongly challenged. Top-cycle identification is substantially weaker than detection, especially for a single 83-cycle, because coordinate offsets/source correlations can produce the maximum. [Power](../results/near_class_cycle_view_20261026/POWER.json), [null controls](../results/near_class_cycle_view_20261026/NULL_CONTROLS.json), [intervals](../results/near_class_cycle_view_20261026/SUMMARY_A.json).

### The sole Eye result

The frozen source is scored once with **8,191 nulls**. The maximum is **2.995878** at 83; **1,437/8,191** null maxima are at least that large, giving **1,438/8,192 = {eye['p_corrected']:.9f}**. There is no significant lag. The following are descriptive rankings, not individually corrected discoveries.

| L | Within at L | Cross at L | All pairs at 2L | Combined | Pooled reference mean | Excess in standard deviations |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
{lag_table}

Lag 83 has only three within-body pairs and 23 cross-body pairs in the frozen prefix-excluded selection. Because it does not pass the test, it is not promoted as a recovered cycle or an attack foothold. Exact label/position carriers for the top three candidates are retained as descriptions in the [Eye receipt](../results/near_class_cycle_view_20261026/EYE_SCREEN.json); the complete selected within/cross spectrum is in [CSV](../results/near_class_cycle_view_20261026/EYE_SPECTRUM.csv). For completeness, [all-position within-body counts](../results/near_class_cycle_view_20261026/EYE_FULL_WITHIN.csv) are exported descriptively from the already saved packet, without another test, target-file read or null rescore. No target permutation, read bank, swap, plaintext, or original-key claim is fitted.

## Part B: the two supplied-plaintext rungs

The [original source/binary/budget freeze](../results/near_class_cycle_view_20261026/PART_B_PROTOCOL.json) precedes eight new full-size draws, four English and four Finnish. The supplied-component rung completes those eight. The initially paired nothing-supplied rung completes three UNKNOWN native searches, then its fourth coordinate initializer throws a NumPy integer/float casting exception; four cases remain unrun. These outcomes stay in the [interrupted-run receipt](../results/near_class_cycle_view_20261026/LADDER_UNKNOWN_INTERRUPTED.json) and are **not regraded**.

An empty weighted `bincount` can return integer zeros, so the first-read vote matrix is now explicitly converted to float64 before adding fractional votes. This is the only estimator change. The original frozen sources remain unchanged; the repaired module and runner have a [separate freeze](../results/near_class_cycle_view_20261026/PART_B_CORRECTION_PROTOCOL.json), followed by **eight entirely new cases**, four English and four Finnish. They are unpaired with the original supplied-component cases. The empty-vote mechanism and previously failed packet pass a disclosed development regression, earning no benchmark credit. The corrected rung uses the same 240-second budget, search settings, source/key law and success rule, inside the original overall awake cap. [Correction control](../results/near_class_cycle_view_20261026/CORRECTION_CONTROL.json).

The solver receives full plaintext and ciphertext, plus only the named supplied components. Each native output is hashed before its individual result is graded. The controller owns generated keys, and an independent seed/packet audit checks the original cohort before its second rung; this is **not all-case answer blindness**. It is a supervised known-text diagnostic, not technical isolation, an unknown-text gate, or evidence of plaintext guessing.

The native search starts every undetermined swap at identity. At the earliest chronological mismatch, it revisits every earlier undetermined-letter occurrence in that body and proposes the unique transposition of the predicted/actual cards' current **after-Q** positions. Every proposal replays all earlier outputs across all resets; earlier failures reject it. Equal-prefix plateaus are retained, and depth-first backtracking orders proposals by matching prefix. A million-state memory bound and native awake deadline remain; exhaustion is **UNKNOWN**.

Reported per-case times are native awake time plus coordinate-estimation awake time where applicable. Controller launch, polling, evaluation and closeout overhead are charged to the overall four-hour awake cap rather than hidden by a CPU-time budget.

For nothing supplied, weighted modular votes and complex phase synchronization estimate read-site coordinates/cycle lengths over 2..83, with alternating robust modes. Distinct reader coordinates cannot be adjacent under the frozen legality rule. Cards receive coordinate votes from their first read in each reset body, with more weight on early reads; remaining observations add weaker votes. Greedy disjoint cycles produce a complete legal initializer, with explicit legal completion of unused slots/reads. The discrepancy search can additionally repair up to eight Q row-image pairs and 30 read sites, still preserving earlier outputs. This is a bounded heuristic fit, not exact propagation. Budget includes coordinate estimation.

| Knowledge rung | Complete keys/exact texts | Per-case budget | Measured per-case range | Sum | Nodes | Best correct prefix |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
{rung_table}

The rows below align cases by language/index for space only; the two columns use different fresh cohorts.

| Supplied-rung case | S/read result and time | Corrected-rung case | Nothing-supplied result and total time | Initial Q/read agreement, diagnostic only |
| --- | --- | --- | --- | --- |
{case_table}

The other seven supplied-component cases and all eight nothing-supplied cases are UNKNOWN. The successful Finnish key uses 15 active swaps versus the plant's 14 and differs in three letter actions; it still reproduces every output and independently decodes the exact supplied text, so it counts under the owner equivalence rule. Initial estimated Q edges agree with the planted gauge on **{min(bb['initial_Q_correct'])}–{max(bb['initial_Q_correct'])}/83** positions; reads agree on **{min(bb['initial_reads_correct'])}–{max(bb['initial_reads_correct'])}** named letters. These are post-output diagnostics, not witness credit or claims of unique key identification. Coordinate estimation takes **{min(bb['coordinate_seconds']):.3f}–{max(bb['coordinate_seconds']):.3f}s**. Development changed the initialization twice before freezing; earlier copies and receipts remain ignored with hashes. A zero-eigenvector guard fixes a development NaN before the freeze. Four stronger no-swap coordinate controls give **{sum(r['exact_ciphertext_replay'] for r in no['rows'])}/4** exact initializer replays, further showing that approximate coordinates alone are not yet a decoder. [Supplied rung](../results/near_class_cycle_view_20261026/LADDER_SUPPLIED.json), [nothing-supplied rung](../results/near_class_cycle_view_20261026/LADDER_UNKNOWN.json), [summary](../results/near_class_cycle_view_20261026/SUMMARY_B.json).

### Why this discrepancy rule is not complete

Among 400 fresh tiny planted cases, **4 have no admitted root proposal despite a full legal witness**. An oracle restricted to adding true planted swaps can reach a witness in **359/400**, but this is not a solver success rate or a completeness result. The six-card counterexample is particularly direct:

```
S = [3,0,4,5,2,1]
reads = [4,1,3]
T_0 = identity; T_1 = identity; T_2 = swap(0,2)
```

On its three short reset messages, the identity simulation first fails after 13 chronological outputs, at body 1/time 4. The proposed pairs are `(letter0,1,3)`, `(letter1,1,3)`, and `(letter2,0,5)`; none is admitted. The actual pair `(letter2,0,2)` is missing. Even if the two inactive actions are explicitly supplied and **only T_2 is unknown**, native search stops at the root. The supplied full key verifies all 42 positions. Repeated uses of the same unknown action change multiple steps at once, so one isolated-occurrence explanation need not describe its global effect. This is an algorithmic gap, not evidence against the cipher. [Finite audit and full tiny witness](../results/near_class_cycle_view_20261026/FINITE_PROPOSALS.json), [one-unknown control](../results/near_class_cycle_view_20261026/ONE_UNKNOWN_COUNTEREXAMPLE.json).

Thirty-two original supplied-full-key controls pass, including eight full-size random-text cases, alongside ten successful initial single-release controls. All eight original and eight corrected-cohort benchmark keys independently pass native and Python physical-deck/decode checks. The current proposal family therefore has verified simulation and one full-size supplied-component recovery, but no reliable full-size recovery demonstration. All **128 power and 16 benchmark inputs** pass independent seed/packet regeneration. [Controls](../results/near_class_cycle_view_20261026/CONTROLS_B.json), [original witnesses](../results/near_class_cycle_view_20261026/FRESH_WITNESSES.json), [corrected-cohort witnesses](../results/near_class_cycle_view_20261026/CORRECTED_WITNESSES.json), [input replay](../results/near_class_cycle_view_20261026/INPUT_REGENERATION_FINAL.json).

## What this means for the eyes

The valid cycle identity provides noisy equations, not a new forcing rule. The real packet lacks the excess that almost every plant under the frozen generic law showed; this is a meaningful conditional failure of that law and a reason to avoid treating its earlier aggregate fit as cipher identification. It leaves other source laws, non-generic shuffles, and other cipher families open. A single 83-cycle has lower measured detection power and is not excluded. The present solver is blocked earlier still by globally repeated actions and imperfect coordinate fitting. **Partial opening/32/64/96 cribs and wrong-opening rejection are not run because the full-plaintext prerequisite fails.** No actual unknown-key run is authorized by these diagnostics; the owner gate stays unchanged.

Research-map build/tests, staged artifact-budget and document/link/syntax checks accompany closeout; compact receipts and the [ignored bulk manifest](../results/near_class_cycle_view_20261026/GENERATED_MANIFEST.json) preserve reproduction. The [reproduction guide](../results/near_class_cycle_view_20261026/REPRODUCE.md) records exact commands and input requirements. The retired suppression-counter direction is not reopened.

**NEXT:** {NEXT} New owner/orchestrator direction is required; it is not started here.
'''
    (f.ROOT/'notes/NEAR_CLASS_CYCLE_VIEW_20261026.md').write_text(report,encoding='utf8',newline='\n')
    daily='''On October 26 and 27, we tested whether repeated symbols reveal the lengths of cycles in a nearly shared shuffle.
The new screen usually detected the simulated English and Finnish examples, but the real messages had no repeat spacing that passed the corrected test.
The cycle equation held when cards were not swapped, while repeated letters exposed a gap in the proposed way of explaining mistakes.
One case with the shuffle and read positions supplied was recovered quickly, but the remaining cases stayed unresolved and no readable Eye text appeared.
The next proposed task is to handle every occurrence of a repeated letter when generating swap explanations.
'''
    ledger=f'''
## Near-class cycle view — October 26–27

Owner/orchestrator Tier 1; start October26 21:02:34UTC, four-hour measured awake cap including closeout. [Report](NEAR_CLASS_CYCLE_VIEW_20261026.md), [ciphertext-screen protocol](../results/near_class_cycle_view_20261026/PART_A_PROTOCOL.json), [solver protocol](../results/near_class_cycle_view_20261026/PART_B_PROTOCOL.json). A roughly17.15-hour wall-minus-awake gap crosses into October27; cause UNKNOWN, no power/event logs. One agent, no subagents. Historical pins and exact-plaintext gate unchanged; no Eye key fit, readable plaintext, new cipher SIGNAL or gate credit.

| Tier 1 hypothesis | Expected observation / test | Verdict / numerical line |
| --- | --- | --- |
| Clean card returns follow the common permutation's cycles. | Physical-deck replay with tracked disturbances; same-letter cycle multiples and clean cross-reset equations. | **CALIBRATION PASS:**16 fresh full-size cases /16,432characters /41,441equations; clean20/50-step windows77.31%/53.47%. Different readers carry offsets; cross-body paths must both be clean since reset. |
| Cycle-lag excess identifies the frozen near-class source/key law. | Max studentized repeat count at L and2L, L2..83; exact bigram/frequency/no-double/opening-tree Euler null; alpha.01,128plants. | **CALIBRATION PASS / LIMITED IDENTIFICATION:**generic31/32EN+32/32FI;83-cycle28/32EN+26/32FI. Top lag equals a true read-cycle length39/64generic,17/64single83;0/32null flags. |
| The eyes show a usable cycle-length candidate. | Freeze before the sole Eye statistic;8,191surrogates; all shared-opening endpoints excluded. | **NOTHING at the frozen threshold:**top83/49/16; corrected p=.175537109375. Generic-law non-detection1/64,95%interval.28–8.33%; conditional source/key evidence, not family exclusion. |
| Mismatch explanations recover unknown swaps quickly with S and reads supplied. | Eight fresh full-plaintext English/Finnish cases,120awake seconds each. | **UNCLEAR / NOT RELIABLE:**1/8, one Finnish case solves in.070s, seven hit time/memory caps; times{s['min_seconds']:.3f}–{s['max_seconds']:.3f}s. Four of400tiny plants have no admitted root proposal; one-active-letter counterexample proves the proposal family incomplete. |
| Robust cycle coordinates followed by discrepancy repairs recover an entirely unknown key. | Eight separately frozen fresh cases after a dtype-only correction;20s coordinate bound within240s total,<=8Q-pair and30read repairs. | **NOTHING for this solver:**0/8, times{u['min_seconds']:.3f}–{u['max_seconds']:.3f}s; initial Q{min(bb['initial_Q_correct'])}–{max(bb['initial_Q_correct'])}/83correct. All16original/corrected full-key witnesses pass. Original unknown rung:3UNKNOWN/1estimator error/4not run, preserved without regrading. |
| Partial cribs and wrong-opening rejection become practical. | Openings/32/64/96 only after reliable full-known-plaintext recovery. | **UNCLEAR / NOT REACHED:**prerequisite fails; no partial/wrong-crib run, actual key fit or recovery-gate credit. |

Numerical line: **128power packets;32null controls;one frozen Eye score;19fresh native full-plaintext search runs across16cases;1supplied-component equivalent key/exact text,0nothing-supplied successes.** The interrupted initializer error is retained separately. Four tiny exact Euler spaces /48,000draws,32original full-key controls,16fresh full-key witnesses,128+8+8input replays and unchanged original/repaired frozen pins. No private fixture/historical answer/game/saves/login/download/install/contact/external research post/other-process intervention/settings/power or event logs. All writes/temp/cache repository-local. **NEXT:** {NEXT} Requires new direction; do not start it here. Suppression counter stays retired.

## Previous daily summary: forward solver

'''
    p=f.ROOT/'notes/IDEAS.md';old=p.read_text(encoding='utf8');assert '## Near-class cycle view — October 26–27' not in old;p.write_text(daily+ledger+old,encoding='utf8',newline='\n')
    brief=f'''**Unsolved; no cycle-length candidate passes the frozen screen.** The [cycle-view report](notes/NEAR_CLASS_CYCLE_VIEW_20261026.md) finds top lags 83, 49 and 16 with corrected p = .17554. It detects 98.44% of generic-shuffle plants and 84.38% of plants using one 83-cycle, so this challenges the tested source/key law while leaving the broader cipher family open. The clean-card equation holds, but repeated letters make the proposed swap explanations incomplete even with one unknown active swap. With shuffle and reads supplied, recovery succeeds in 1 of 8 cases, a Finnish case taking .070 seconds; nothing supplied remains 0 of 8. Partial cribs are not reached. No readable Eye text, Eye key fit or exact-plaintext gate credit. Next proposed task: handle all repeated occurrences in each swap explanation, after new direction.'''
    p=f.ROOT/'README.md';text=p.read_text(encoding='utf8');head,rest=text.split('\n\n',1);prior,tail=rest.split('\n\n',1);p.write_text(head+'\n\n'+brief+'\n\n'+tail,encoding='utf8',newline='\n')
    record=f'''# Completed: near-class cycle view, October 26–27, 2026.

Owner/orchestrator Tier1; startOctober26 21:02:34UTC, four-hour measured awake cap.
Cycle equations pass16full-size cases/41,441clean comparisons, but different
readers add offsets and cross-body equations need both clean reset paths.
Frozen max-lag screen detects63/64generic-S and54/64single83-cycle plants;
top true cycle39/64and17/64;0/32null flags. Sole Eye score:top83/49/16,
corrected p=.175537109375; no lag foothold. Generic-law non-detection1/64,
95%interval.28–8.33%, conditional on the frozen books/source/key prior.
Supplied S/read full-plaintext rung1/8, oneFI equivalent key in.070s;
nothing-supplied0/8on a new frozen cohort after a dtype-only fix;
old unknown rung3UNKNOWN/1estimator error/4not-run preserved without regrading.
Respective120s/240s caps. Repeated-letter effects make the discrepancy proposal
incomplete:4/400tiny plants have no admitted root move; a six-card one-unknown
active-swap witness passes while search exhausts at root. Approximate cycle
coordinates plus bounded Q/read repairs do not give a decoder. No partial or
wrong-opening runs; no gate credit, actual key fit, readable text or SIGNAL.
About17.15hours wall-minus-awake gap crosses intoOctober27; causeUNKNOWN,
no power/event-log audit; same awake caps and frozen run continue. All writes,
temp/cache repository-local; historical sources/receipts and owner gate unchanged.
No private fixture/historical answer/game/saves/login/download/install/contact/
external research post/other-process intervention/settings/power or event logs.
Report: notes/NEAR_CLASS_CYCLE_VIEW_20261026.md; compact results under
results/near_class_cycle_view_20261026/. Finish checks/artifact budget/commit/push.
Single proposed NEXT: {NEXT}
Requires new direction; do not start it here. Suppression counter stays retired.

'''
    p=f.ROOT/'AGENTS.md';text=p.read_text(encoding='utf8');anchor='# Completed: near-class forward solver, October 26, 2026.';assert anchor in text;text=text.replace(anchor,record+anchor,1);p.write_text(text,encoding='utf8',newline='\n')
    f.put(f.OUT/'DOCUMENTATION.json',dict(report='notes/NEAR_CLASS_CYCLE_VIEW_20261026.md',daily_summary_sentences=5,clock=f.clock('Documentation checkpoint')))

def checks():
    f.clock('Before final compact checks');pins=f.read(f.OUT/'SCOPE.json')['historical_pins']+f.read(f.OUT/'PART_A_FREEZE.json')['pins']+f.read(f.OUT/'PART_B_PROTOCOL.json')['pins']
    pins+=f.read(f.OUT/'PART_B_CORRECTION_PROTOCOL.json')['pins']
    for x in pins:assert f.pin(f.ROOT/x['path'])==x,x['path']
    names=['scripts/near_class_cycle_view_20261026.py','scripts/near_class_cycle_recovery_20261026.py','scripts/near_class_cycle_coordinates_20261026.py','scripts/near_class_cycle_audit_20261026.py','scripts/near_class_cycle_closeout_20261026.py','scripts/near_class_cycle_coordinates_repaired_20261026.py','scripts/near_class_cycle_corrected_20261026.py']
    for p in names:ast.parse((f.ROOT/p).read_text(encoding='utf8'))
    links=0
    for rel in ['notes/NEAR_CLASS_CYCLE_VIEW_20261026.md','results/near_class_cycle_view_20261026/REPRODUCE.md']:
        p=f.ROOT/rel
        for target in re.findall(r'\]\(([^)]+)\)',p.read_text(encoding='utf8')):
            if target.startswith(('https:','http:','#')):continue
            dest=(p.parent/target.split('#')[0]).resolve();assert dest.exists(),(rel,target);links+=1
    baseline=f.read(f.OUT/'SCOPE.json')['baseline'];old=subprocess.check_output(['git','show',baseline+':AGENTS.md'],text=True);new=(f.ROOT/'AGENTS.md').read_text(encoding='utf8');boundary='# Completed: near-class forward solver, October 26, 2026.';oldgate=old.split(boundary)[0];assert new.startswith(oldgate),'Owner gate/prefix changed'
    for p in f.OUT.rglob('*.json'):
        if 'generated' not in p.parts:json.loads(p.read_bytes())
    blank_lines=0
    for p in f.OUT.rglob('*.jsonl'):
        if 'generated' not in p.parts:
            for line in p.read_text().splitlines():
                if line.strip():json.loads(line)
                else:blank_lines+=1
    daily=(f.ROOT/'notes/IDEAS.md').read_text(encoding='utf8').split('\n\n',1)[0];assert len(daily.splitlines())==5 and all(line.endswith('.') for line in daily.splitlines())
    f.put(f.OUT/'FINAL_CHECKS.json',dict(status='PASS',historical_and_frozen_pins=len(pins),python_AST=len(names),report_local_links=links,owner_gate_unchanged=True,daily_summary_five_sentences=True,retained_whitespace_only_journal_lines=blank_lines,clock=f.clock('Final compact checks checkpoint')))

if __name__=='__main__':globals()[sys.argv[1]]()
