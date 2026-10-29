"""Render compact receipts and the task-owned report; no research scoring."""
import hashlib, json
from pathlib import Path
OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[1]
def read(n):return json.loads((OUT/n).read_text())
def pin(p):return dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
def write(n,s):(OUT/n).write_text(s)
p=read('PROTOCOL.json');eye=read('EYE_CUTS.json');pilot=read('PILOT.json');validation=read('VALIDATION.json');cohorts=read('COHORTS.json')
sha=(OUT/'PROTOCOL.sha256').read_text().strip()
text=f'''# Corner localisation — October 29, 2026

No readable text appeared. The binding reading is **too weak to tell**: the full frozen LOCALISED rule falsely localised **8/16** unmodified, corner-selected pseudo-Eyes (allowed at most2/16), although the positive control identified the edited message or its exact opening cluster in **7/8** cases (required6/8). Consequently Stage3 was stopped: there are **no main Eye-to-cohort cut counts, triple counts, ranks, leading-cut confidence intervals, or GLOBAL/PARTIAL/LOCALISED conclusion**. Descriptive component concentration does not override this gate.

Owner/orchestrator step102, lane3, Tier1. Conservative UTC start **2026-10-29T12:05:50Z**; hard cap10,800 measured awake seconds, charging the greater of elapsed UTC and monotonic time plus setup on the owner-declared never-sleep Mac. [CLOCK.jsonl](../results/corner_localisation_20261029/CLOCK.jsonl) records before-stage checks and checkpoints. No subagents, new base plants, new encoders, downloads, installations or source arms. One Python controller and one awaited single-thread Node child at a time; numerical, UV and V8 pools set to1.

## Freeze and the authorized Eye check

[PROTOCOL.json](../results/corner_localisation_20261029/PROTOCOL.json) was written with its [SHA-256](../results/corner_localisation_20261029/PROTOCOL.sha256) before any new Eye computation: **{sha}**. It fixes the cuts, statistics, pair/message shares, source-family separation, pilot selection, positive-control edits and repair, tie rules, sample-size scaling and interpretation. Previously exposed totals and the E1/W1 return18 were acknowledged; no holdout claim.

The opening tree is imported from the pinned published PREFIX. Connect i and j exactly when their common-prefix length is the maximum available to both; connected components, including isolated vertices, give **{{E1,W1,E2}}, {{W2,W3}}, {{E3}}, {{E4,W4,E5}}**. Freeze nine leave-one-message-out cuts and four cluster cuts:13 nominal cuts,12 distinct, since the singleton E3 cluster duplicates L-E3. The original symmetric mask removes t<24,24,24,5,9,5,20,20,20, leaving876 c1 positions and retaining each first fork position. No cut recomputes the mask.

The unchanged lane2 card-v2 scorer/card (card SHA151a873abb487725e5c14b0fb7111d3be36359bb4823c98aa10bf64a5217faeb), step86 S2 implementation called by the named Python controller, and lane1 step93 C6 code are imported and hash-pinned. b is uniform83 Pearson on the retained labels; C6 is its signed pooled-minus-within cross term at the cut's retained N. The C6 import accepts empty arrays for deleted messages and preserves the nine-row convention. S2 filters the imported pair rows to surviving endpoints, retaining the32 positions strictly after first divergence and the nonempty-opening requirement.

One raw Eye read, after freeze, reproduced **b=110.9041095890411 exactly; C6=32.50913242009129 exactly against the unrounded step93 receipt (published32.5091324); S2=66/1,152**. The36 S2 pair counts sum exactly; C6 pair contributions sum within floating-point precision. Removing **only the E1/W1 pair**, rather than both messages, gives the required **48/1,120**. This audit passed before proceeding. All Eye computations were these frozen deterministic statistics and independent arithmetic checks on cached arrays; no fitting, decryption or plaintext search.

## Descriptive Eye components

Each pair's return count and signed C6 contribution is divided equally between its endpoints. Message shares sum to the packet totals; this avoids counting every return twice. Cluster shares sum their member shares and therefore include half of boundary-pair contributions. Internal-pair totals are reported separately in [EYE_CUTS.json](../results/corner_localisation_20261029/EYE_CUTS.json).

| Message | S2 share | C6 share |
| --- | ---: | ---: |
'''
for z in eye['messages']:text+=f"| {z['name']} | {z['S2']:g} | {z['C6']:.9f} |\n"
text+='''
| Opening cluster | S2 share (% of66) | C6 share (% of total) | Internal S2 |
| --- | ---: | ---: | ---: |
'''
for z in eye['clusters']:text+=f"| {'/'.join(z['names'])} | {z['S2_share']:g} ({100*z['S2_share']/66:.2f}%) | {z['C6_share']:.9f} ({100*z['C6_share']/eye['uncut']['C6']:.2f}%) | {z['internal_S2']} |\n"
text+='''
W1 has the largest per-message share of both S2 and C6, followed by E1. E1/W1/E2 has the largest cluster share of each. The largest individual S2 pair is E1/W1,18/66; next E4/E5,11/66. The largest C6 pair is W1/W3,6.273972603; next E1/W1,4.066210046. Thus covariance includes cross-cluster links. E3's net C6 contribution is negative. Signed shares are a decomposition, not independent evidence or a unique causal attribution.

| Removed messages | b_cut | C6_cut | S2 returns/opportunities | Retained N |
| --- | ---: | ---: | ---: | ---: |
'''
for c in p['cuts']:
    z=eye['cuts'][c['id']];label='none' if not c['remove'] else '/'.join(p['names'][i] for i in c['remove'])+(' (cluster)' if c['id'].startswith('LC-') else '')
    text+=f"| {label} | {z['b']:.9f} | {z['C6']:.9f} | {z['S2']}/{z['opportunities']} | {z['N']} |\n"
text+='''
Removing E1/W1/E2 drops b to75.749603803 and C6 to−1.578446910, leaving29/480 returns. This is permitted descriptive arithmetic. It does **not** establish that the remaining corner is ordinary under any cohort; the binding pilot blocks that interpretation.

## Saved packets and oracles

All consumed packet/scalar files authenticate against their own committed manifests,10 distinct files total. No fallback or new base packet was needed. Cross-clone access was read-only. The first4 packets of every cohort were rescored: **60/60 exact b/S2 and every available stored C6**, including both C3 cohorts. The card-v2 b import also exactly matches every cut on all3,840 saved packets. [ORACLES.json](../results/corner_localisation_20261029/ORACLES.json), [COHORTS.json](../results/corner_localisation_20261029/COHORTS.json).

| Source family | Cohorts | Plants/cohort | Total |
| --- | --- | ---: | ---: |
| step92 armA | m8,m16,m24,m32 | 256 | 1,024 |
| step94 armA | m12,m16,m20,N1,N2 | 256 | 1,280 |
| step98 fresh source, spec-fork rule | m8,m12,m16,m20 | 256 | 1,024 |
| step100 C3 | C3-12,C3-16 | 256 | 512 |

Both independent armA m16 cohorts stay separate. m24/m32 and N1/N2 are diagnostic and cannot supply the armA trigger. The fresh-source builder is not pooled with armA. All13 cut statistics were computed on all cohorts in Stage1; these packet-level values remain ignored bulk, without an Eye-to-cohort main comparison.

## Binding pilot and recorded implementation correction

Step94 m12/m16 share the frozen seed-selected128-reference/128-pseudo trial split. Among256 pseudo candidates, choose the16 largest uncut empirical b-rank minus S2-rank against their own-law reference, with fixed ties. Only uncut values select these candidates; no cut is used in selection. Other eligible armA and confirmation references use their full saved256 packets. Reference-size thresholds are: n256 trigger26, baseline maximum5, confirmation13, GLOBAL maximum8; n128 trigger13, baseline maximum2, confirmation7, GLOBAL maximum4. The same full existential LOCALISED rule, including confirmation in fresh/C3, is applied to every pseudo-Eye.

The initial pilot aborted at an opening-vector assertion before scoring any edited positive control. A freeze-loop variable accidentally replaced the diagnostic `prefix` vector with the cohort prefix string `s100-`; the independently frozen opening matrix, derived cuts and statistical definitions were correct. [CORRECTION.json](../results/corner_localisation_20261029/CORRECTION.json) and [correction.py](../results/corner_localisation_20261029/correction.py) repair only this in-memory assertion field by flattening the already-frozen matrix in i<j order. The original protocol/source remain byte-identical. False-positive calculations had run internally before the abort; no rule, threshold, seed, selection or intervention was changed. The replayed selection receipt is byte-identical to the retained pre-correction pin. The correction is not a new pilot or a regrade.

The8 ordinary pseudo-Eyes are selected near their reference marginal rank midpoints,4 per law, excluding the false-positive set. Each receives one seeded random target message and a shuffled sibling tail, truncated or cyclically padded to length. Fork positions remain intact; a double is repaired by incrementing the repeated label modulo83. These are the expressly requested edited controls, not new source/key plants. All opening relations, lengths and zero-double checks pass. Top cut maximizes the armA corner-frequency increase, then corner frequency, then frozen cut order; success requires the exact target singleton or its exact cluster.

| Pilot | Result | Required | Outcome |
| --- | ---: | ---: | --- |
| False LOCALISED among corner-selected pseudo-Eyes | 8/16 | ≤2/16 | FAIL |
| Edited target or exact cluster is top cut | 7/8 | ≥6/8 | PASS |

| Law/trial | Edited message ← sibling | Top cut | Named correctly | ΔC6 | ΔS2 |
| --- | --- | --- | --- | ---: | ---: |
'''
for z in pilot['positive']:text+=f"| {z['cohort']}/{z['trial']} | {z['target']} ← {z['donor']} | {z['top']['cut']} | {'yes' if z['success'] else 'no'} | {z['C6_change']:.6f} | {z['S2_change']:+d} |\n"
text+='''
All8 edits raised C6; six lowered S2 and two added one return. Seven top cuts name the right target/cluster, but only6/8 edited packets satisfy the full LOCALISED rule. The one naming failure selects the donor W1 instead of the edited E1 or their full cluster. Positive naming power therefore does not cure the failed false-positive control. [PILOT.json](../results/corner_localisation_20261029/PILOT.json) retains all16 false-positive decisions and all8 positive rankings; [PILOT_SELECTION.json](../results/corner_localisation_20261029/PILOT_SELECTION.json) seals the fixed selection.

**STOP: too weak to tell.** [MAIN.json](../results/corner_localisation_20261029/MAIN.json) explicitly records NOT RUN. Per-cut/per-cohort top3 corner counts, triple counts, Clopper–Pearson intervals, Eye ranks and cohort-median share comparisons are withheld under the binding stop, not zero or missing plants. Neither the global-mechanism interpretation nor the local-source interpretation wins this experiment. There is no cipher SIGNAL, Tier2 promotion or recovery-gate credit.

## Independent validation and preservation

Fresh independent Python code uses direct83-bin Pearson summation, direct pair comparisons for S2 and pooled-minus-within for C6. On16 seeded-random saved plants plus cached Eye arrays, **all14 definitions per packet** (uncut plus13 nominal cuts) pass: scalar maximum absolute difference **'''+f"{validation['max_absolute_difference']:.12g}"+'''**, below1e−9, with exact S2 returns/opportunities and retained lengths. All36 per-pair counts and C6 terms were checked independently too. [VALIDATION.json](../results/corner_localisation_20261029/VALIDATION.json), [independent.py](../results/corner_localisation_20261029/independent.py). Protocol, code and consumed input pins remain unchanged; the correction driver and selection pins also pass.

All writes, temporary files, caches and bulk outputs are task-local under this clone. The owner98%-plus-proven-equivalence recovery gate is preserved. No private fixture, historical plaintext answer, game, saves, login, external posting, contact, other-process intervention, power/settings change or event-log access occurred. No shared ledger, README, AGENTS, research map or other pending file was edited. Lane1 receives only [step102_IDEAS_ROWS.md](pending/step102_IDEAS_ROWS.md). Ignored bulk has a [size/SHA manifest](../results/corner_localisation_20261029/GENERATED_MANIFEST.json); [REPRODUCE.md](../results/corner_localisation_20261029/REPRODUCE.md) gives the exact commands and dependency conditions.

NEXT: Calibrate a cut-localisation rule on saved synthetic pseudo-Eyes that controls the full existential false-positive rate after selecting corner-like packets, before another Eye localisation comparison.
'''
(ROOT/'notes/CORNER_LOCALISATION_20261029.md').write_text(text)
summary='''The Eye totals reproduce exactly, and E1/W1/E2 carries the largest descriptive S2 and C6 shares. The binding pilot falsely localises8/16 controls despite7/8 positive naming successes, so the reading is too weak to tell and main Eye comparisons were stopped.

| ID | Tier | Idea/test | Result | Verdict | Receipt |
| --- | --- | --- | --- | --- | --- |
| 102a | 1 | Mechanically frozen message/cluster cuts and authorized total reconciliation | b110.9041095890411, C632.50913242009129, S266/1152; drop only E1/W1 pair48/1120; all pass | arithmetic PASS, no SIGNAL | [Eye cuts](../results/corner_localisation_20261029/EYE_CUTS.json) |
| 102b | 1 | Authenticate and rescore saved finite-m/fresh/C3 plants | 3,840 packets,15 separate cohorts,60/60 exact oracle checks; all cuts computed, no new base plants | PASS controls | [Oracles](../results/corner_localisation_20261029/ORACLES.json) |
| 102c | 1 | Does existential LOCALISED survive selection of corner-like pseudo-Eyes? | 8/16 false positives versus allowed≤2/16 | FAIL; too weak to tell | [Pilot](../results/corner_localisation_20261029/PILOT.json) |
| 102d | 1 | Shuffled sibling-tail positive controls name injected target/cluster | 7/8 naming successes versus required≥6/8; all8 C6 increases,6/8 full LOCALISED decisions | positive control PASS; does not override102c | [Pilot](../results/corner_localisation_20261029/PILOT.json) |
| 102e | 1 | Is Eye corner local or global? | E1/W1/E2 shares29.5/66 returns and20.342465753/32.509132420 C6; main counts/ranks withheld by binding stop | UNKNOWN, neither interpretation promoted | [Report](CORNER_LOCALISATION_20261029.md) |
| 102f | 1 | Fresh direct arithmetic and pin audit | 16 saved plants+cached Eye,14 definitions each, max error3.87245790989e-13; exact S2; frozen pins unchanged | PASS | [Validation](../results/corner_localisation_20261029/VALIDATION.json) |

Implementation correction: the frozen diagnostic prefix field was overwritten by a cohort string; derive it from the unchanged frozen opening matrix using a separately pinned driver. Original protocol/code, statistical definitions, seeds, selection and all existing scores remain unchanged; replayed selection is byte-identical.

NEXT: Calibrate the full cut-localisation rule on saved, corner-selected pseudo-Eyes to control existential false positives before another Eye comparison.
'''
(ROOT/'notes/pending/step102_IDEAS_ROWS.md').write_text(summary)
write('REPRODUCE.md','''# Step102 reproduction

Python: `/Users/vycdev/eyeloop/venv/bin/python` (Python3.12); Node and the existing scipy installation. No installs or network required. Set every OMP/BLAS/MKL/VECLIB/NUMEXPR/UV pool to1; the controller does this before imports. All writes are inside this task directory. Cross-clone paths are exact and read-only, listed in PROTOCOL.inputs/pins. Generated files authenticate via their original manifests. Saved main files are present: no regeneration fallback was used.

Exact executed stage commands, from repository root:

```sh
/Users/vycdev/eyeloop/venv/bin/python results/corner_localisation_20261029/run.py freeze
/Users/vycdev/eyeloop/venv/bin/python results/corner_localisation_20261029/run.py eye
/Users/vycdev/eyeloop/venv/bin/python results/corner_localisation_20261029/run.py cohorts
/Users/vycdev/eyeloop/venv/bin/python results/corner_localisation_20261029/run.py pilot
# The preceding original pilot aborts on the recorded prefix-field assertion.
/Users/vycdev/eyeloop/venv/bin/python results/corner_localisation_20261029/correction.py record
/Users/vycdev/eyeloop/venv/bin/python results/corner_localisation_20261029/correction.py pilot
/Users/vycdev/eyeloop/venv/bin/python results/corner_localisation_20261029/correction.py main
/Users/vycdev/eyeloop/venv/bin/python results/corner_localisation_20261029/correction.py validate
/Users/vycdev/eyeloop/venv/bin/python results/corner_localisation_20261029/deliver.py
```

These are write-once research commands, not an overwrite-in-place recipe. Preserve the delivered protocol, correction, receipts and bulk before any authorized fresh execution. The source's frozen START must not be extended to restart this bounded run. For a later synthetic replay, use a separately named output adapter and clock under new direction; use cached Eye arrays for arithmetic validation, without another raw Eye read. Original protocol SHA includes timestamps and paths; do not expect a fresh freeze to reproduce that SHA. The recorded bytes verify directly.

The correction only reconstructs the36-element prefix vector from the frozen opening matrix; no score/seed/rule changes. Expected outputs:15 cohorts×256=3,840 plants;60 exact saved-packet oracles; false positives8/16 and positive naming7/8; MAIN NOT RUN / too weak to tell;17 independently audited packets×14 definitions, exact S2 and max scalar error3.872457909892546e-13. All pseudo-Eye selection trials and positive targets/donors are committed in PILOT_SELECTION/PILOT. All original source and input hashes are in PROTOCOL; task-local ignored file hashes are in GENERATED_MANIFEST.

`deliver.py` merely renders reports/manifests from receipts and can be rerun without scoring. The independent validator imports no production statistic code. Closure/passages/readability detectors are never called. No readable Eye text can be produced by these cut statistics; no recovery-gate credit.
''')
bulk=[pin(q) for q in sorted((OUT/'generated').rglob('*')) if q.is_file()]
write('GENERATED_MANIFEST.json',json.dumps(dict(files=bulk,total_bytes=sum(q['bytes'] for q in bulk),ignored_bulk_only=True),indent=2)+'\n')
print(json.dumps(dict(report_bytes=len(text.encode()),bulk_files=len(bulk),bulk_bytes=sum(q['bytes'] for q in bulk))))
