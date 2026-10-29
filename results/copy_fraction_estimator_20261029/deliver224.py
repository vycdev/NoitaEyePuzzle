"""Render the frozen step224 outcome. No new draws and no Eye computation."""
from common import *
import collections

NEXT='Calibrate copy-graph rank on independent-source packets with a frozen copy topology, then test transfer to the five historical source arms.'

def table(headers,rows):
    return '\n'.join(['|'+'|'.join(headers)+'|','|'+'|'.join(['---']*len(headers))+'|']+['|'+'|'.join(map(str,r))+'|' for r in rows])

def deliver():
    clock('stage5_before_conditional_implications_and_delivery')
    verify('PILOT_FREEZE.json')
    p=read('PILOT.json');v=read('VALIDATION_PILOT.json');pre=read('VALIDATION_PRECHECK.json')
    assert p['status']=='CAPABILITY_STOP' and not p['capability_pass']
    assert v['status']==pre['status']=='PASS'
    assert read('STOP.json')['Eye_evaluations']==0
    io=read('PILOT_IO.json')['read_exact']
    assert not any('/scratch/' in f or f.endswith('/data/derived/messages.json') or 'EYE_INPUT' in f or 'EYE_REPEAT_MAP' in f or f.endswith('/MAPS.json') for f in io)
    for f in io:pin(f)  # Same exact guard as precheck and the frozen input allowlist.
    bits=[]
    for k in range(6):
        K=(k*1027+5)//10
        bits.append(dict(c=k/10,copied_tokens=K,conditional_bits=2.48*K))
    save('IMPLICATIONS.json',dict(status='CONDITIONAL_ONLY',Eye_fraction=None,Eye_interval=None,Eye_bits=None,bits_per_copied_class_token=2.48,source='step212 heldout KN A6; EN2.483781/FI2.536476 bits/class, rounded2.48 frozen bookkeeping',hypothetical_conversion=bits,scoreboard_recommendation=dict(TC_before=33,TC_after=33,source_before=30,source_after=30,shift=0,applied=False),BE3_consistency='Not assessed for Eye copied fraction; existing121 compatibility is neither upgraded nor refuted by failed estimator capability',readable_text=False,next_task=NEXT))
    rows=[]
    for c in range(6):
        cells=[next(q for q in p['cells'] if q['id']==id_ and q['c']==c/10) for id_ in ('TC','O3','Q4')]
        rows.append([f'{c/10:.1f}',*[f"{q['within_07']}/16 ({100*q['accuracy']:.2f}%)" for q in cells],*[f"{q['MAE']:.4f}" for q in cells]])
    accuracy=table(['c','TC within .07','O3 within .07','Q4 within .07','TC MAE','O3 MAE','Q4 MAE'],rows)
    confusion=table(['Mechanism / true c','pred0','pred.1','pred.2','pred.3','pred.4','pred.5'],[[f"{q['id']} / {q['c']:.1f}",*q['confusion']] for q in p['cells']])
    bias=table(['Alternative / c','mean alt−TC','max absolute paired difference','simultaneous95% conditional bound'],[[f"{q['id']} / {q['c']:.1f}",f"{q['mean_paired_difference']:+.5f}",f"{q['max_abs']:.5f}",'['+', '.join(f'{x:+.5f}' for x in q['conditional_simultaneous95_Hoeffding'])+']'] for q in p['mechanism_bias']])
    diag=table(['Mechanism','mean T1 at c0/.1/.2/.3/.4/.5','T3 at c0→c.5'],[[id_,' / '.join(f"{q['T1_mean']:.3f}" for q in p['diagnostics'] if q['id']==id_),f"{next(q for q in p['diagnostics'] if q['id']==id_ and q['c']==0)['T3_mean']:.4f} → {next(q for q in p['diagnostics'] if q['id']==id_ and q['c']==.5)['T3_mean']:.4f}"] for id_ in ('TC','O3','Q4')])
    arm=table(['Source arm','TC packets within .07 / n','TC MAE','TC mean signed error'],[[q['arm'],f"{q['within_07']}/{q['n']}",f"{q['MAE']:.4f}",f"{q['bias']:+.4f}"] for q in p['by_arm'] if q['id']=='TC'])
    bit_table=table(['Hypothetical c','recorded copy tokens','conditional bits saved'],[[f"{q['c']:.1f}",q['copied_tokens'],f"{q['conditional_bits']:.2f}"] for q in bits])
    note=f'''# Copy-fraction estimator: binding capability failure — 29 October 2026

**No readable Eye text appeared or was sought. The frozen estimator failed, so the Eye counts were not evaluated: no Eye copy-fraction estimate, interval or inferred bits is reported.** At planted c=.2/.3/.4 the primary TC-m16-L3 estimator recovered c within±.07 in **8/16,11/16,15/16** held-out packets; the rule required≥13/16 in **each** cell. These are source-calibration failures, not family exclusions or recovery-gate results.

Step224, lane4, owner/orchestrator Tier1. Conservative start **2026-10-29T17:37:28Z**, deadline **21:07:28Z**, cap12,600 measured-awake seconds. [START](../results/copy_fraction_estimator_20261029/START.json) and [CLOCK](../results/copy_fraction_estimator_20261029/CLOCK.jsonl) record the start, checks before stages and checkpoints after them. The greater of UTC elapsed and anchored monotonic elapsed is charged by Python on the owner-described non-sleeping Mac; Node also checks UTC during serial packet batches. Theory sealed17:43:03UTC; source/support precheck17:46:46UTC; independent precheck validation17:48:40UTC; pilot code/allocation frozen17:49:57UTC;576 packets complete17:50:00UTC; independent validation17:50:20UTC. [THEORY_SEAL](../results/copy_fraction_estimator_20261029/THEORY_SEAL.json) and [PILOT_FREEZE](../results/copy_fraction_estimator_20261029/PILOT_FREEZE.json) preserve the exact ordering and code hashes.

One serial worker, Node single-threaded/V8 pool1, numerical pools1, no subagents. The attempt to use nice+10 was denied by the sandbox; the serial process continued at inherited priority. All writes/temp/cache/bulk remain in this clone's task directory. No Eye arrays, caches, positions, file hashes, key fits or recovered language were used. Stage4 is **NOT_RUN because the binding capability rule forbids it**, not because of missing implementation or data. No data blocker remains; all allowed inputs were available. No results of steps187,197,208,214 or223 were read or written. No scratch traversal/private fixture, historical Eye answer, game/save/login, download/install, contact/external research post, other-process intervention, settings or power/event-log access occurred.

## Frozen statistics and what they identify

The full derivation is [theory.md](../results/copy_fraction_estimator_20261029/theory.md), frozen before any new draws. Let R be positions in the canonical passage graph, J its nontrivial equivalence classes and P its passages. Four candidates were fixed; only the first was fitted:

1. **T1=(R−J)/1027**, the merged-position fraction. For disjoint copies with one exemplar, every copied token contributes one graph rank; ideal T1≈c. Reusing the same exemplar q times gives R=(q+1)L,J=L, hence R−J=qL. The first-order prediction is an intercept plus detectable-copy fraction×c, with overlap/saturation and terminal short-block losses.
2. **T2=P/R**, zero if R=0. Under two-occurrence disjoint copies it scales approximately as1/(2 mean copy length), a length/multiplicity diagnostic rather than a c identifier.
3. **T3=S32/1152**. A background return rate plus aligned copied opportunities×discrepancy reader-survival probability. It depends strongly on mechanism and placement, not just c.
4. **T4=late17–64 returns / all1–64 returns**, zero if no returns. A ratio of affine copy/background terms in the first-order model; the direction depends on their lag shapes, span lengths and censoring.

All four are functions of the permitted published count definitions. No exact return/passage spatial overlap is determined by those marginals; this task did not invent a co-location statistic from unavailable positions. Theory198 proves fixed-relabelling survival along a common plaintext word;213 explains returns as finite transported-reader constraints on a generally unequal state pair. Neither theorem makes return frequency a universal copy counter. T1/T2 are only comparatively stable across mechanisms when the copies pass the detector's length/repetition/literal-equality filters. The GO decision was the positive first-order T1 response, expressly not a theorem of monotonicity under overwriting.

## Generator, explicit estimand and source-support check

The authenticated saved121 TB3 library has256 original plans, SHA-256 `5b09b19d5a186161110146529c8820e58c90ce779bd105424292aacb67ac74a3`. Its32 selected arm-A plans replay exactly, including BE(3) edits. The same saved adapter is applied to historical arms A–E: A is the motif-rich edited template; B drops motifs; C redraws natural child suffixes; D uses30% substitutions plus motifs; E has only mandatory fork differences. B uses the historical12% substitutions. BE(3) edits and descendant overwrite/opening conditioning remain unchanged. Nine original public books authenticate against producer pins before use. [INPUTS](../results/copy_fraction_estimator_20261029/INPUTS.json), [SELECTION](../results/copy_fraction_estimator_20261029/SELECTION.json), and [ACCESS](../results/copy_fraction_estimator_20261029/ACCESS.json) state exact provenance and read/write allowlists.

**c is operational provenance**, the fraction of all1,027 body tokens written by the new earlier-passage copy operator. Mandatory openings and background latent sharing are not charged to this dial. At c=0,.1,.2,.3,.4,.5 the exact distinct destination quotas are0,103,205,308,411,514. A nominal length is drawn uniformly from24/32/40; only the final block is truncated to meet the quota. Destinations are disjoint, after protected opening/fork positions, and copy from an already finalized earlier body. Packing and source conditioning use no ciphertext statistic. Actual mean copy lengths and terminal truncation histograms are retained in [COMPOSITION](../results/copy_fraction_estimator_20261029/COMPOSITION.json). Provenance is acyclic, every copied token is audited, and every level has constructive support under every scored hard constraint. Zero passages/classes/returns are legal; no mandatory-motif or Eye-floor likelihood is imposed.

This is an explicit, reproducible intervention over A–E, **not an estimator of all semantic repetition or the unknown historical act of copying**. A/E already share much source text at c0; the experiment keeps this nuisance visible. Defining c0 to mean independent natural suffixes for every arm would silently remove that confound and answer a narrower question. Even a successful intervention estimator would need a source-transfer argument before becoming a total Eye-copy estimator.

TC-m16-L3, O3 and Q4 share initial deck, readers,41/42 partition and plaintext within each group. Fresh key/copy/selection streams use namespace224000000; historical source replay keeps historical salts. O3 uses the saved affine41/PGL42 law and cross mean.854198803; Q4 uses four nonreader FIFO sites. All are fixed physical letter actions with universally inactive previous-face guards, emit then pull update and per-body reset.

[PRECHECK](../results/copy_fraction_estimator_20261029/PRECHECK.json) has180 complete controls:2 languages×5 source arms×6 c levels×3 mechanisms. Independent validation checks184,860 physical characters,180 BFS graphs and regex return recounts, six full canonical detector comparisons, and46,230 copied destination tokens. All pass. A transcribed35-entry prefix constant in the independent auditor was corrected to a36-pair construction directly from the supplied groups before pilot freeze; the generator was already correct. A syntax bracket was also fixed before generation. No scientific statistic or selection rule was changed after draws.

## Binding pilot and confusion table

32 source/key groups,16 English/16 Finnish, no source replacement. Arms are fixed cyclically A–E. The first16 groups train, the last16 test; each half is8 English/8 Finnish, and neither keys nor source trials cross the split. All c/mechanism comparisons remain grouped. The allocation has seven A/seven B/six C/six D/six E groups overall; tiny arm/language strata limit transfer claims. This is an empirical-library, supplied-source calibration; it is not technically blinded language recovery.

Fit a separate isotonic least-squares curve per mechanism to the integer rank R−J and target c. Pool equal x values before PAVA; merge only strict decreases; use exact rational means and linear interpolation, with endpoint clamping. All tolerance/tie decisions are exact. No candidate selection, multi-feature rescue or retuning followed the results. The primary rule was≥13/16 within±.07 at each of c=.2/.3/.4. Secondary mechanism columns below use their own identically frozen fitting procedure.

{accuracy}

**CAPABILITY_STOP:** TC fails c.2 and c.3. Even the c.5 endpoint is strongly compressed by the pooled calibration. The full confusion table uses nearest grid value, exact ties to the lower grid point. It is descriptive; rounding is not used for the ±.07 gate.

{confusion}

The predicted mean T1 rise does occur, but its conditional distributions overlap too much for accurate packet estimates:

{diag}

For TC at c0 the rank range is0..748; at c.5 it is393..721. Background repetition and copy provenance therefore overlap heavily. For TC source arm E, all18 held-out c/packet combinations round to c.4. These are post-pilot descriptions of the sealed outputs, not a rescue fit. The return-rate contrast is also instructive: adding shifted copies can destroy aligned latent-template agreement, so TC and Q4 returns fall as the operational copy quota rises. R3 return survival alone does not supply c.

{arm}

## Mechanism bias and its finite precision

Apply the **same TC training curve** to each matched held-out mechanism, then take alternative prediction minus TC prediction at equal c. This isolates transfer bias from the separate own-mechanism fits above. O3's observed means range approximately−.0076 to+.0098; Q4 ranges−.0358 to+.0643, with+.0437 at c.2 and+.0643 at c.3. Finite-key uncertainty is large.

{bias}

The simultaneous95% conditional independent-key Hoeffding half-width is **.43925**, using difference range[−.5,.5],16 paired keys and12 mean comparisons. These conservative bounds cannot establish transfer bias below.07. They concern expected behavior averaged over the selected fixed source plans under the stated independent key prior; they do not bound unknown natural-source bias. Shared c values within a group do not create96 independent keys. HELDOUT.csv encodes c as integer tenths. Every exact rational prediction and heldout row is preserved in [HELDOUT.csv](../results/copy_fraction_estimator_20261029/HELDOUT.csv); complete diagnostics are in [PILOT](../results/copy_fraction_estimator_20261029/PILOT.json).

## Stage4 stop and conditional bits/weights

**Eye c_hat: NOT COMPUTED. Eye interval: NOT COMPUTED. Eye-derived plaintext bits: NOT COMPUTED.** The aggregate Eye vector was never passed to a feature calculation or model. No Stage4 estimator seal or Eye evaluation was made. The prospective synthetic interval rule and all branches—including outside calibrated range—were rehearsed without Eye inputs, but a rehearsal supplies no capability credit. [STOP](../results/copy_fraction_estimator_20261029/STOP.json) records the binding decision.

Under212's heldout interpolated Kneser-Ney A6 class model, use the frozen approximation **2.48 bits per copied class token**, conditional on a known exemplar and known copy locations. The hypothetical conversion is:

{bit_table}

This is conditional bookkeeping, before charging locations, lengths, exemplars, key/model uncertainty and source dependence. The actual212 values were2.483781 English and2.536476 Finnish bits/class; neither is established for an unknown EN27/FI30 named Eye plaintext. No numerical Eye saving or recovery-length claim follows.

Consistency with121's BE(3) **copy amount is unassessed** because no calibrated Eye estimate exists. The A-arm replay confirms the intended generator, while failure on the broad A–E mixture does not refute121's synthetic compatibility. Recommend **zero scoreboard shift: retain TC33 and source-law30**, pending a validated total-repetition estimator or source/mechanism likelihood. No weights were applied, no cipher SIGNAL/Tier2 promotion or98%-plus-proven-equivalence recovery-gate credit is claimed.

## Verification, artifacts and delivery

All576 pilot packets pass independent physical replay over591,552 characters,576 BFS graph comparisons,576 regex lag recounts, nine independent complete canonical detector comparisons, all36 openings, exact K/nonoverlapping earlier-source witnesses and zero doubles. The precheck and pilot together verify776,412 physical characters. [VALIDATION_PILOT](../results/copy_fraction_estimator_20261029/VALIDATION_PILOT.json) and [VALIDATION_PRECHECK](../results/copy_fraction_estimator_20261029/VALIDATION_PRECHECK.json) provide compact receipts. No extra draw or alternative estimator was run after capability failure.

The exact replay commands, dependencies and retained bulk manifest are in [REPRODUCE](../results/copy_fraction_estimator_20261029/REPRODUCE.md) and [GENERATED_MANIFEST](../results/copy_fraction_estimator_20261029/GENERATED_MANIFEST.json). Only this report, this task's result directory and notes/pending/step224_IDEAS_ROWS.md are owned changes. Shared README/AGENTS/IDEAS/maps/scripts and other pending handoffs remain untouched; no map build was run. [CHECKS](../results/copy_fraction_estimator_20261029/CHECKS.json) records artifact validation. Historical sources/receipts and the owner's recovery gate remain unchanged.

NEXT: {NEXT}
'''
    (ROOT/'notes/COPY_FRACTION_ESTIMATOR_20261029.md').write_text(note)
    pending=f'''A frozen copy estimator tracked increasing repetition on average but could not reliably recover the amount copied in individual synthetic packets. No readable Eye text appeared, and the failed pilot prevented an Eye estimate or a change to the two leading family weights.

| Tier | Hypothesis | Expected observation | Test | Result | Numerical evidence |
|---|---|---|---|---|---|
| 1 | Canonical repeat-map rank estimates an explicit earlier-passage copy fraction over source arms A–E. | Isotonic heldout error≤.07 in≥80% at each c.2/.3/.4. | Frozen scalar (R−J)/1027;32 grouped packets per6 c×3 mechanisms;16 groups train/16 test. | NOTHING for frozen estimator capability; no family exclusion. | TC8/16,11/16,15/16 at c.2/.3/.4, each requires13/16;576 pilot packets. Eye estimate/interval NOT_RUN. |
| 1 | The copy estimator transfers with small mechanism bias. | Matched O3/Q4 predictions stay close to TC at equal c. | Same TC curve on paired heldout keys;12 conditional mean-bias bounds. | UNCLEAR at this sample size. | O3 mean−.0076..+.0098;Q4−.0358..+.0643;simultaneous95% Hoeffding half-width.43925. |
| 1 | The copied fraction supports a plaintext-bits and scoreboard update. | Validated Eye estimate supplies a source-qualified information reduction. | Binding gate before any published Eye-count calculation. | UNCLEAR; no Eye bits or weight update. | Conditional A6 bookkeeping2.48bits/copied class token; c.3 would mean308tokens/763.84bits before location/model costs. Recommend shift0: TC33/source30. |

Report: [COPY_FRACTION_ESTIMATOR_20261029.md](../COPY_FRACTION_ESTIMATOR_20261029.md). Compact receipts: results/copy_fraction_estimator_20261029/. 180 prechecks plus576 pilot packets pass776,412 independently replayed characters,756 BFS/return audits and15 full detector comparisons; all copies/no-doubles/openings pass. No Eye arrays/count evaluation, fitted key, prohibited step187/197/208/214/223 result, private fixture or shared-ledger/map edit.

NEXT: {NEXT}
'''
    (ROOT/'notes/pending/step224_IDEAS_ROWS.md').write_text(pending)
    files=[]
    for path in sorted(GEN.rglob('*')):
        if path.is_file():files.append(pin(path))
    save('GENERATED_MANIFEST.json',dict(files=files,regeneration='See REPRODUCE.md; never overwrite retained production packets',source_library='Original121 TB3 library is an external read-only dependency, pinned in INPUTS.json'))
    clock('stage5_conditional_implications_and_report_checkpoint_COMPLETE')

if __name__=='__main__':deliver()
