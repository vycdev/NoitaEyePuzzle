# Ciphertext-only N9 v4 — step 349

**V4 exact controls: PASS. N7 class matches: 8/8. N9 dev gate: PASS (7/8 at 98%). Fresh rung: PASS.** No readable text appeared; every source is anonymous synthetic symbols. No Eye input read, hash, fit or run; zero owner recovery-gate credit.

Owner/orchestrator Tier 1, lane 5. Conservative UTC start **2026-10-29T22:46:15Z** (October 30 local time). Four-hour measured monotonic awake cap; documentation checkpoint **2026-10-30T01:07:53.258358+00:00**, **8498.251s**. One computational worker, numerical thread pools 1. Task/temp/compiler/cache/bulk writes remain within the new task directory. [Clock](../results/ciphertext_only_n9_v4_20261030/CLOCK.jsonl).

## Repair and exactness

V4 retains the endpoint-rejection union for the chosen branching variable and initializes the later child-conflict union with it. The independent-child backjump exit also retains endpoint and previous-child reasons. In that exit, the independent child reason covers every unvisited value. No surviving action weights are renormalized; the TC base prior, aggregated ordered recipes, full no-double action normalizers, source likelihood, nine resets, global letter alignment, legal positive-source centre rule and null rule remain unchanged.

Inductive justification: a failed physical read cites every previously used action in that body plus the fixed base. An endpoint rejection has the same dependency scope for its fixed candidate value. Eliminating an action variable requires the union of reasons over every excluded value, then removal of that variable. V3 omitted the prefiltered-value union. V4 retains it; a child reason independent of the action variable can cover all remaining values at once. Successful branches return no nogood. This argument assumes the fixed legal action domains and full reset model implemented here; the finite controls below are independent regression evidence, not a universal automated proof.

The historical failing 316100002 base (S[0]/S[1] swapped, body order 1) now returns **4 classes/13 leaves**, exactly v2. Final comparisons: **96/96 planned**, **192/192 fresh** (32 N7 +32 N9 cases, three orders each), plus that dedicated historical replay. The **192** small comparisons also match v2. Classes, leaf counts and summed class masses agree with **exact Fraction equality**, with no floating tolerance. Test-only integer leaf multiplicities are multiplied by independently reconstructed rational effective-action masses and exact legal normalizers. [Controls](../results/ciphertext_only_n9_v4_20261030/CONDITIONAL_ACTION_CHECK.json).

Every returned small-case nogood is checked by independent full-reset brute force with only its cited assignments fixed: **578 unique nogoods**, **10423 complete assignments**, 64 N4/N5 supplied/perturbed cases over three body orders. All 16 supplied-key, corruption, wrong-key and distinct-legal-key controls pass. [Nogood assertions](../results/ciphertext_only_n9_v4_20261030/NOGOOD_ASSERTIONS.json), [physical controls](../results/ciphertext_only_n9_v4_20261030/CONTROLS.json).

The first prefreeze version already passed all requested controls. Before freezing, the independent-child exit was made explicitly cumulative too; all exact comparisons, physical controls and eight timed N7 validations were rerun on the final binary. The initial N7 outputs are retained separately and earn no extra validation count. Restoring only the historical rejection-loss bug produces a constructive brute-force counterexample to its nogood. [Causal trace](../results/ciphertext_only_n9_v4_20261030/V3_CAUSAL_TRACE.json).

N7 validation: **8/8** selected classes match 270; all coefficient posteriors match the complete 197 oracle exactly (TV 0), and selected legal keys independently re-encrypt. These eight 60-second runs were completed inside Stage 1 to preserve Stage 2's 70-minute budget. The other 56 N7 oracle packets were not accessed. [N7 validation](../results/ciphertext_only_n9_v4_20261030/VALIDATION.json).

## Eight-seed miss study

The full 32-run schedule was fixed before its first run, with 289 budgets 120 native/210 whole-case seconds per seed. The 316 classifier is preserved; the added STABLE-INFORMATION override requires at least 7/8 individual selections to share the pooled non-98% ball and the bootstrap 2.5% lower bound of selected-minus-planted ball mass to be positive. Exact-class absence retains DISCOVERY priority. NOISE remains a diagnostic of unstable selection/reversal, not proof that additional sampling would recover the plant.

Seed bootstrap uses the identical whole-seed resampling law, compressed from 16,777,216 ordered 8-seed draws to 6,435 count vectors with exact integer multinomial multiplicities. A 256-draw explicit 4-seed control verifies the compressed quantiles. Ball selection itself remains exact Fraction arithmetic; bootstrap calculations are Float64 diagnostics. N9 posterior masses remain estimates over discovered bases, never a complete posterior.

| Packet | Eight seed distances | Pooled ball selected/planted | Planted discovered prior mass / posterior | Delta bootstrap 95% | Label |
|---:|---|---|---:|---|---|
| 289100001 | 9/18/18/18/18/18/9/18 | 0.5169675462786447 / 0.4111038108360881 | 6.44212749e-05 / 0.09110325369001195 | [0.060154165664534076, 0.14903024424889144] | NOISE |
| 289100003 | 156/147/156/147/156/147/147/156 | 0.30203468233661224 / 0.2576583650249783 | 4.00450151e-05 / 0.0557752121189696 | [0.03389698984271999, 0.05569629033421447] | NOISE |
| 289100005 | 9/18/9/18/18/18/18/18 | 0.956657885753734 / 0.3967821263682903 | 2.63634107e-05 / 0.021014669624645727 | [0.5242976853440144, 0.5982848032509958] | NOISE |
| 289100007 | none/none/none/none/none/none/none/none | None / None | 0 / None | None | DISCOVERY |

Stage 2: **32/32 runs**, **3965.262s**. Per-seed centre hashes, draw counts, raw planted-class discovered mass and full class-mass receipt hashes are in [Stage 2](../results/ciphertext_only_n9_v4_20261030/STAGE2.json). Each seed centre's pooled ball mass and full-text export hash are in [seed centres](../results/ciphertext_only_n9_v4_20261030/SEED_CENTRES.json). A zero discovered mass means absent from the sampled catalogue, not a proven zero posterior.

**289100007: no complete class in any of eight seeds.** Planted-class discovered mass is 0; normalized posterior and ball masses are undefined. The planted class was not found.

**3/3 NOISE-labelled packets still miss 98% after pooling.** Their sampled selected-ball estimates continue to exceed the planted-centred ball estimates, with positive displayed bootstrap lower bounds. Agreement with the final pooled ball is only 289100001: 3/8, 289100003: 2/8, 289100005: 4/8. Thus none satisfies the added 7/8 stability rule. These outcomes do not establish that noise is the cause, and they do not establish an information limit.

| Packet | Total sampled bases | Seed draw range | Endpoint tests |
|---:|---:|---|---:|
| 289100001 | 147,954 | 13,913–22,494 | 1,300,873,752 |
| 289100003 | 159,359 | 13,583–27,783 | 1,086,867,439 |
| 289100005 | 156,272 | 12,928–26,363 | 1,086,775,032 |
| 289100007 | 3,031,722 | 239,065–706,153 | 14,389,507,256 |

The repeated most-constrained-variable endpoint scans are charged to the same native-time cap. Equal per-seed wall budgets therefore do not imply equal base-draw counts versus v2. The finite N9 catalogue and eight-seed bootstrap remain approximate; a NOISE label alone still does not establish that noise causes the accuracy miss.

| Packet | V4 eight-seed draws | Historical v2 four-seed draws | Draw ratio |
|---:|---:|---:|---:|
| 289100001 | 147,954 | 60,360 | 2.451192842942346 |
| 289100003 | 159,359 | 85,576 | 1.8621926708422922 |
| 289100005 | 156,272 | 99,924 | 1.5639085705135902 |
| 289100007 | 3,031,722 | 3,658,984 | 0.8285693514921082 |

This historical comparison has different seeds and machine load; it is not a matched speed benchmark. It makes clear whether the added seeds actually increased sampled-base work. [Throughput receipts](../results/ciphertext_only_n9_v4_20261030/THROUGHPUT_COMPARISON.json).

## Frozen development and rung

Code, budgets and selection were sealed before generating 349200000–007. The explicit requested stopping rule uses at least 2 and at most 4 independent 60-second seeds; after each pooled update, stop when bootstrap probability of the selected ball is at least 0.8. Step 316 had prepared fixed 4 seeds and reported stability; the min2/max4 sequential interpretation is disclosed in the pre-generation protocol. No 1-seed stopping occurs. Failure to reach 0.8 at 4 seeds returns the exact pooled maximum at budget exhaustion. [Freeze](../results/ciphertext_only_n9_v4_20261030/V4_FREEZE.json), [dev protocol](../results/ciphertext_only_n9_v4_20261030/DEVELOPMENT_PROTOCOL.json).

| Packet | Seeds | Distance | Accuracy | Re-encrypt/equivalent | Miss |
|---:|---:|---:|---:|---|---|
| 349200000 | 2 | 9 | 98.109244% | True/True | — |
| 349200001 | 2 | 9 | 98.109244% | True/True | — |
| 349200002 | 2 | 9 | 98.109244% | True/True | — |
| 349200003 | 2 | 0 | 100.000000% | True/True | — |
| 349200004 | 2 | 24 | 94.957983% | True/True | UNRESOLVED |
| 349200005 | 2 | 0 | 100.000000% | True/True | — |
| 349200006 | 4 | 0 | 100.000000% | True/True | — |
| 349200007 | 2 | 9 | 98.109244% | True/True | — |

**Development PASS: 7/8 at 98%**; miss counts **{'DISCOVERY': 0, 'INFORMATION': 0, 'NOISE': 0, 'STABLE-INFORMATION': 0, 'UNRESOLVED': 1}**. Stage 3 took **1191.146s**. All outputs were closed and hashed before answer comparison; every selected output has a full legal physical re-encryption and a two-witness residual-equivalence certificate. [Development](../results/ciphertext_only_n9_v4_20261030/DEVELOPMENT.json).

**Fresh rung PASS: 3/4 plants at 98%, 0/4 nulls accepted.** All eight outputs were sealed before answer reveal. Nulls use 270's unchanged construction preserving the first seven cells and preventing adjacent doubles. Bounded null rejection is not a complete N9 key census. Stage 4 took **1696.150s**.

| Plant | Distance | Accuracy | Re-encrypt/equivalent |
|---:|---:|---:|---|
| 349300000 | None | 0.000000% | False/False |
| 349300001 | 0 | 100.000000% | True/True |
| 349300002 | 9 | 98.109244% | True/True |
| 349300003 | 0 | 100.000000% | True/True |

| Null | Accepted | Pipeline completed | Seconds |
|---:|---|---|---:|
| 349300004 | False | True | 240.488 |
| 349300005 | False | True | 240.442 |
| 349300006 | False | True | 240.470 |
| 349300007 | False | True | 240.354 |

## Scope and closeout

Final audit replays **100 planted inputs**, **75 selected witnesses** and **11 equivalence certificates**, with frozen pins and input/output seals preserved. Bulk native catalogues, exact leaf terms, compiler products, full class rows, answers and certificates remain ignored with sizes/hashes. [Audit](../results/ciphertext_only_n9_v4_20261030/AUDIT.json), [manifest](../results/ciphertext_only_n9_v4_20261030/GENERATED_MANIFEST.json), [reproduce](../results/ciphertext_only_n9_v4_20261030/REPRODUCE.md).

No Eye/private fixture/historical Eye answer, game, saves, login, external posting/contact, installation, other-process intervention, power/event logs or persistent settings were accessed. Only this task directory, its report and step349 pending rows were written. Shared ledgers, maps, README and AGENTS remain untouched. No cipher SIGNAL, Tier 2 promotion, actual-input authorization or owner recovery-gate credit follows.

NEXT: Test the frozen v4 solver on fresh N11 synthetic packets with the same physical and null controls.
