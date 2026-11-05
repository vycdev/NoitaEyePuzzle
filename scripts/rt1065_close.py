"""Final owned receipts/report; requires the full robustness worker to finish."""
from rt1065_budget import *

def close():
    clock('stage4_close_start');b=budget(extra_seconds=180)
    robust=read(R/'ROBUSTNESS1065.json');shifts=read(R/'SHIFTS1065.json');relative=read(R/'RELATIVE_SHIFTS1065.json');audit=read(R/'ROBUSTNESS_RECOUNT1065.json')
    assert robust['cases']==171 and shifts['cases']==108 and relative['cases']==72
    counts=robust['counts'];verdicts=read(R/'REFUTATIONS1065.json');assert all(r['verdict']=='AGREES' for r in verdicts.values())
    gate=read(R/'v3/GATE1065.json');eye=read(R/'v3/EYE1065.json');assert gate['passed'] and eye['legal_keys']==0
    rate=read(R/'DETECTOR_RATE1065.json');matched=read(R/'MATCHED_NULL_RATE1065.json');controls=read(R/'INVARIANT_CONTROLS1065.json');recount=read(R/'RECOUNT1065.json')
    write(R/'VERDICT1065.json',dict(primary='SCREEN_UNSOUND',screen_sound=False,screen_unsound=True,screen_fragile=counts.get('SINGLE_FRAGILE',0)>0,agrees=12,disagrees=0,fragility_counts=counts,models=robust['models'],detector_plant_windows=rate['plants'],matched_source_histogram_null_windows=dict(detected=matched['detected'],false=matched['false'],packets=8,packets_with_false=matched['packets_with_false']),gate_successes=4,gate_exact=4,eye_legal_keys=0,eye_nominal_domain=2**24,interpretation='All12 algebra refutations agree conditionally on true equal-source/context copies. The raw detector pipeline falsely refutes known true machines. Fragility includes capped UNKNOWN proof losses, not assertions of group realisability. SD_TRIPLE is now independently closed only as the exact paid finite recipe by its gated complete Eye census.'))
    sources=[]
    for p in [R/'SOURCES1065.json',R/'PILOT_SOURCE_FREEZE1065.json',R/'v2/PILOT_SOURCE_FREEZE1065.json',R/'v3/PILOT_SOURCE_FREEZE1065.json',R/'v3/GATE_SOURCE_FREEZE1065.json']:
        sources.extend(read(p)['books'])
    assert len({s['book'] for s in sources})==12 and len({s['normalized']['sha256'] for s in sources})==12
    write(R/'SOURCE_USAGE1065.json',dict(reserved_ids=list(range(63000,63016)),used_ids=sorted(s['book'] for s in sources),unused_still_reserved=list(range(63012,63016)),books=sources,all_normalized_hashes_distinct=True,initial_audit=pin(R/'RESERVATIONS1065.json'),gate_prior_delta=pin(R/'v3/GATE_SOURCE_DELTA1065.json')))
    files=[pin(p) for p in sorted(G.rglob('*')) if p.is_file()]
    write(R/'GENERATED_MANIFEST1065.json',dict(files=files,total_files=len(files),total_bytes=sum(f['bytes'] for f in files),scope='Only this task ignored generated directory. Reproduction code is scripts/rt1065_*. Never replay the consumed Eye call; start a new protocol and output directory for any new research.'))
    reservations=read(R/'RESERVATIONS1065.json');clockrows=[json.loads(s) for s in (R/'CLOCK1065.jsonl').read_text().splitlines()]
    boundary=next(r for r in clockrows if r['stage']=='stage2_removals_shifts_checkpoint');stage2_minutes=boundary['charged_seconds']/60
    def brief(xs):return (f'{len(xs)}; see receipt' if len(xs)>12 else ', '.join('/'.join(map(str,x)) for x in xs)) or 'none'
    table=[]
    for m in ['AQ82','AT82','ABIT82','AQ41','DTRI','S3C7C41','W13C5','SD_TRIT','FOLDMOB','RAILRING','SD_TRIPLE','WALL9']:
        z=robust['models'][m];table.append(f"|{m}|AGREES|{z['classification']}|{z['refuted_single']}/18|{z['refuted_pair']}/153|{brief(z['critical_singles'])}|{brief(z['critical_pairs'])}|")
    price=read(R/'PAIR_PRICES1065.json');price_lines=' '.join(f"{p['machine']}: {p['seconds']:.3f}s for {p['sample_keys']:,} synthetic reference keys, projected {p['projected_reference_whole_seconds']/60:.2f} minutes over {p['nominal_domain']:,}." for p in price['rows'])
    raw=read(R/'REBUILD1065.json');missing=', '.join(map(str,reservations['missing_step_metadata']))
    note=f'''# Copy-relabelling screen red-team — step1065, lane2

Only synthetic plaintext was recovered. **No readable Eye text appeared. SCREEN_UNSOUND** applies to unconditional use of the frozen detector output as genuine source copies. All **12/12** conditional algebra refutations **AGREE**; none DISAGREES. The exhaustive SD_TRIPLE Eye census, separately qualified by a fresh exact owner gate, returns **0 legal keys / {2**24:,} paid keys**. Its four Eye-parent nulls also return0.

Start **2026-11-05T10:40:05Z**. The research/delivery accounting in [BUDGET1065](../results/redteam_invariant_1065_20261105/BUDGET1065.json) conservatively charges wall/awake time, complete secondary-worker envelopes and additional overhead. Numerical workers never exceed2 and library/search pools are1. Every own numerical helper has returned before final delivery. Stage0 completes at2.506 minutes; the independent rebuild at5.365 and the six detector controls at20.088, with powered negatives at22.996. The full removal/shift stage completes at **{stage2_minutes:.3f} wall minutes**; its95-minute milestone is {'met' if stage2_minutes<=95 else 'missed'}. Intermediate raw CLOCK `charged_seconds` is its wall component; the final budget additionally charges secondary work. No power/event logs were read.

## Prospective pins, reservation and exact input

[PINS1065](../results/redteam_invariant_1065_20261105/PINS1065.json), [FREEZE1065](../results/redteam_invariant_1065_20261105/FREEZE1065.json) and RESERVATIONS1065 were pushed before any plant. The corrected1035 filter audits **{reservations['audit_records']} permitted committed metadata records / {reservations['unique_blobs']} unique blobs**, including `used_ids` and `books` fields. Direct metadata is missing for **{missing}**; inherited unions are conservative, not proof of complete direct coverage. Running1063/1064 contribute pushed reservation metadata only. No protected alias is followed. IDs63000–63015 are reserved;12 books are used and63012–63015 remain reserved. Public source bytes and raw/normalized hashes are bound in SOURCE_USAGE1065; final-gate hashes are disjoint from the prior audit and every earlier own cohort.

The public packet is independently rebuilt from the authenticated `data/derived/messages.json`, dropping the prescribed leading glyph in each body. Canonical933 framing is **92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f**, nine lengths98/102/117/101/136/123/118/119/113, total1027, all83 labels, zero adjacent doubles. All later checks use the owned Stage1 cache. The freeze is prospective for computation and controls; historical reports already disclosed the coordinates and selected obstructions.

The required rebase incorporates an upstream edit to `notes/TIED_FAITHFUL_20261105.md`. PIN_UPSTREAM_DELTA1065 authenticates the original pinned Git blob. This task never edits that note. All frozen machine code, detector, framing and invariant-receipt pins remain unchanged.

## Independent rebuild and complete robustness menu

The new screen imports no1057/1058/1061 scientific implementation. Its separate detector agrees byte-for-byte with frozen core751 and historical MAPS1058. It reproduces18 partial bijections, **81+1+1** arrow components, fixed points and closed/open paths, **69** coordinate closures, **12** merged coordinate windows /7 closures and all **three inconsistent arrow unions**. Those unions are never promoted to permutations. All-pair noncommutation is **128/182**; the named-extra historical convention is119/173. A posthoc deterministic provenance audit finds the inconsistent-overlap graph is exactly three disjoint cliques on maps8/9,10/11/12/13 and14/15/16 (K2+K4+K3):10 conflicting pairs. Two genuine same-offset copies with overlapping physical clocks must have the same full relative sigma. Thus at most one whole-window copy/context premise in each clique can hold: **at least6 of18 premises must fail**, with24 minimum deletion covers. This is independently certified by the clique sizes, not a selected probability or an identified plaintext. Removing only one or two windows cannot repair the joint all-copy premise, irrespective of the particular group.

The affine checker composes independently rebuilt partial maps and inverses and requires two fixed points plus a moved point. Affine81 and projective82 count only points forced into the active orbit by moved arrows. D83 additionally admits the affine subgroup obstruction; D82 uses its at-most-two active fixed-point bound when the original map0 path witness disappears. Orbit proofs use independent graph components. Equal-block constraints identify transported unordered-pair equivalences, then require an exact transitive size3/9 partition under arbitrary labelling. The implementation enumerates every legal inactive-label choice. CP-SAT uses one search worker and30 seconds **per inactive-label instance**; thus a removal with multiple instances can exceed30 seconds. The initial freeze's abbreviated30s/case wording is not a claim of a30-second aggregate removal cap. UNKNOWN is preserved. Independent Glucose, candidate-block and exact-cover diagnostics are separately retained, without regrading capped results into exclusions.

Every18 single removal and153 pair removal is recomputed for every refutation: **2,052** model/removal checks. [ROBUSTNESS1065](../results/redteam_invariant_1065_20261105/ROBUSTNESS1065.json) and its independent recount retain critical passages and witnesses.

|Machine|Full18|Bounded robustness|Single removals still refute|Pair removals still refute|Critical singles, zero-based|Critical pairs|
|---|---|---|---:|---:|---|---|
'''+ '\n'.join(table)+f'''

**Counts: {counts.get('ROBUST',0)} ROBUST / {counts.get('PAIR_FRAGILE',0)} PAIR_FRAGILE / {counts.get('SINGLE_FRAGILE',0)} SINGLE_FRAGILE.** These labels describe the bounded refutation screen. In particular SD_TRIPLE's single-removal losses are solver UNKNOWN, not demonstrated partitions. A separate CNF refutes the removal0 case; unresolved10/17 remain honestly UNKNOWN. Any actual SAT partition witnesses are checked directly and retained in ROBUSTNESS_RECOUNT1065. A failed orbit obstruction only removes that obstruction; it does not exhibit a paid cipher key.

Passage0 is E1[52:77]→E2[64:89]; passage10 is E4[56:89]→E5[57:90]; passage17 is W4[33:66]→E5[32:65], all zero-based half-open. Removing0 and17 reduces the largest component to78 and removes W13C5's maximum-orbit contradiction.

The original108 shift/trim/extend cases are retained in SHIFTS1065, with counts **{shifts['status_counts']}**. Their listed `not_refuted` entries remain bounded UNKNOWN where applicable. An additive72 source-only/target-only ±1 translations are all **NOT_A_PARTIAL_BIJECTION**, with exact conflicting arrows. An invalid translated isomorph contradicts that translated-copy premise; it does not independently exclude an unknown-source cipher.

## Detector controls expose the copy-premise failure

Six fresh detector-read machines comprise affineZ83, D83, a triple-preserving machine and three S83-generating systems. Every genuine-copy window has a literal full relative-state completion in its true group. Yet the raw all-window pipeline falsely refutes **AFFINE83**, **DIHEDRAL83** and **BLOCK3**. Their detector totals/false whole-copy windows are23/17,34/29 and27/19. UNSOUND_WITNESSES1065 replays the obstructing words and identifies the false source passages used. This is an input-premise failure, not disagreement with the conditional group theorems.

The three initially random S83 controls have0/3 wrong-group refutation power; this result is preserved. Three additive deterministic S83 fixtures, frozen before their outputs, expose two-fixed/moved obstructions through the same detector and give3/3 expected affine/dihedral rejections. They are artificial power controls, not probability estimates. A further universally no-double D83 control passes its checked obstruction, also preserved. Fourteen tiny partition cases agree with complete enumeration: triples on9 points and nines on18 points.

On **8 fresh joined-prose Eye-geometry plants**, four RAIL3 and four SD_SWAP, the frozen detector emits **156 windows:47 true /109 false as whole-span copies =69.8718% false**, with a false window in8/8 packets. **96/109** false windows contain a true equal-source run of at least24 characters: compatible boundary extension is a major failure mode. RAIL3 generates **A83**, correcting the task's S83 shorthand; SD_SWAP generatesS83. Frozen code is unchanged and only used read-only as a plant generator.

The primary source-histogram-matched eight nulls retain exact per-body plaintext unigrams, full opening forks, the same machine/key and no-double rule, while shuffling post-opening text. They yield **1 detected window,1 false**, in1/8 packets. The initial uniform-source no-copy eight nulls yield2 windows, both false, in2/8 packets; those receipts are not replaced. These are small conditional calibration samples with overlapping windows, not independent Bernoulli trials or posterior probabilities that any particular Eye passage is false. The synthetic source imposes the1054 opening/copy geometry with disclosed joins; it does not reproduce the literal18 Eye coordinates or condition the49-cell rejoin mask.

The safe adapter `scripts/rt1065_safe_screen.py` returns **CONDITIONAL_ONLY** when no independent source-copy proof is supplied and never excludes a complete unknown-source machine from raw detector matches. All12 named1058/1061 invariant verdicts remain valid with their stated copy premise; any unconditional use must be withdrawn. The1054 QROW/TRIROW and1061 RAIL3/SD_SWAP **finite exhaustive Eye emptiness results are unaffected**. The1057 noncommuting count also remains correct. No verdict is invented for protected or unreviewed runs.

## Exact finite decoder, failed pilots preserved, fresh gate and one Eye census

SD_TRIPLE is conservatively admitted for the requested decode attempt because the bounded screen loses single-removal certificates. Its frozen nominal key domain is the first **2^24=16,777,216** factoradic wreath resets, with fixed numeric readers0..24/81/82, emit-before-action, source rank mod4 choosing first-triple cycle/swap or whole-block cycle/swap, and a reset on every body. There is no free output naming, text score, crib or supplied key component. The intransitive recipe does not universally guarantee no doubles; the synthetic source is not silently conditioned on that statistic. The exact recipe's empty Eye census is independent of this source-prior weakness.

Three solver versions each receive12 fresh complete reduced key-and-text comparisons, three fault classes (wrong move/emission order, missing body reset, ignored last observed label), and4 full-size supplied-key controls. The first explicit enumeration prices45.679s; the second27.325s. Their separate fresh four-plant pilots each retain3 successes and one90-second cap, hence **FAIL** under their frozen4/4 pilot rule. All eight outputs are sealed before evaluation and both cap cases stay UNKNOWN. Neither earns owner-gate or Eye credit; answers and sources are not reused for the successful cohort.

The final exact solver uses **disjoint domains of paid within-triple reset digits**. All first2^24 full-size ranks have identity block permutation because2^24<6^27. An observed card identifies its initial triple; at most three source readers remain, and their permutation domains are intersected. Branches for distinct source readers are disjoint by permutation injectivity. Complete leaves partition the compatible key set; a bounded base6 digit DP counts every remaining rank below2^24 and selects the smallest. Thus `visits` denotes the nominal domain covered, not a16-million-iteration loop. There is no heuristic search exclusion. Fresh reduced exhaustive controls include non-power-of-six rank bounds. A full-size synthetic cross-check also matches the separate explicit16,777,216-key enumerator exactly on its key count, selected key and full text. The final random-source price is0.291s; the hardest fresh successful pilot is18.818s, all under the same90-second cap.

The third pilot uses fresh PG63010/63011 and seeds1065380000..3; the sole fresh owner gate uses untouched PG63004..63007 and1065480000..3. **Pilot4/4 exact, gate4/4 exact, one legal key and one plaintext class each;0/4 pilot and0/4 gate null emissions.** Every gate recovers1027/1027 characters and independently re-encrypts all9 bodies. The equivalence class is trivial, so exact recovery is required and obtained. No residual is excused. Nulls are frozen fresh common label permutations preserving all ciphertext equality/isomorph structure, without an exact per-label histogram or exchangeability claim. Same-executor procedural sealing is declared, not independent-human or OS-enforced blindness.

The passing gate is pushed before actual-parent nulls. Seeds1065900000..3 produce four Eye-parent isomorph nulls, all **0 legal keys**, and their output seal is pushed before the parent. The single authorized parent call returns **0 legal keys /0 texts**, exact census over all16,777,216 paid keys, in{eye['call']['seconds']:.6f}s. No Eye input source is reopened, no second Eye decoder is run, and the authorization is consumed. This excludes **only this finite SD_TRIPLE recipe**, not S3wrS27, arbitrary labelling or other ciphers. There is no readable Eye passage, cipher SIGNAL or Tier2 promotion.

PAIR_FRAGILE machines receive price only. {price_lines} These are synthetic literal-deck prefix-decode reference samples, not runtime upper bounds or optimized minimum costs. No pair-fragile pilot, owner gate or Eye run is performed. No long-job request is submitted or needed for the successful single-fragile run.

## Recount, delivery and limits

RECOUNT1065 independently re-encrypts **{recount['emitted_witness_pairs_reencrypted']} emitted key/text witness pairs / {recount['characters_reencrypted']:,} characters**, including explicitly tagged mutants, and authenticates every completed solver call and both capped pilots. The final full-domain cross-check adds one further synthetic witness to the earlier checkpoint. The robustness recount covers all2,052 removal/model checks, replays scalar word/path/orbit certificates and validates every emitted positive partition. Solver UNSAT receipts are not claimed as externally checked DRAT proofs.

The early control helper performed unnecessary negative searches on known positive maps; its two observed false positives are retained and the same cohort is replayed using explicit completion witnesses. Initial native prechecks also correct an owned binary/directory name collision before solver output. Early Git advertised its default12 compression threads; later Git explicitly uses one. The budget charges extra overhead and makes no claim that early Git obeyed the thread setting. These operational corrections alter no frozen model, success criterion or consumed Eye run.

All new paths are owned step1065 paths. No shared IDEAS/README/AGENTS/research-map file or other pending file is edited; no research-map build is run. No protected fixture/hash/search, broad scratch traversal, historical Eye answer, running1063/1064 output, game/save/Steam/login, global/package installation, contact/external research post, unrelated-process intervention, system/power setting or power/event-log access occurs. Only public Gutenberg sources are fetched. Git push is the requested repository delivery. Bulk/temp/compiler/cache outputs stay in the owned ignored generated tree and are bound by GENERATED_MANIFEST1065. Closeout runs AST/native syntax, whitespace, independent receipts and the staged artifact-budget check.

NEXT: Extend the exact paid-reset-domain solver to WALL9, with fresh full controls, a new owner gate and one Eye census, without assuming detected passages are plaintext copies.
'''
    (ROOT/'notes/REDTEAM_INVARIANT_20261105.md').write_text(note)
    summary=f'''The independent rebuild agrees with all12 conditional group refutations, but true-machine detector controls expose unsafe unconditional copy assumptions;{counts.get('ROBUST',0)} refutations are robust to one/two removals,{counts.get('PAIR_FRAGILE',0)} pair fragile and{counts.get('SINGLE_FRAGILE',0)} single fragile within the capped screen. A new exact SD_TRIPLE solver passes its fresh owner gate4/4 exactly and exhausts the single Eye run with0/16,777,216 keys and no readable Eye text.

|Date/step|Tier|Hypothesis and expected result|Test and key numbers|Verdict|
|---|---|---|---|---|
|2026-11-05/1065|1|Raw copy-isomorphs safely support unconditional group exclusions; true machines should pass.|12/12 conditional proofs agree; overlap cliques force at least6 failed whole-window copy/context premises; true affine/dihedral/block controls falsely rejected;109/156 plant windows false, matched null1/1 false across1/8 packets.|NOTHING for unconditional rule; SCREEN_UNSOUND;0 cipher SIGNAL.|
|2026-11-05/1065|1|One/two bad passages may remove old refutations.|18 singles+153 pairs×12;{counts}; capped proof losses stay UNKNOWN, not keys or exclusions.|UNCLEAR for group realisability; critical passages in linked report.|
|2026-11-05/1065|1|Frozen finite SD_TRIPLE reset recipe may decode Eyes despite copy-screen fragility.|Fresh pilot4/4 exact and owner gate4/4 exact; all8 gate/pilot nulls empty; Eye0/16,777,216 and4/4 Eye-parent nulls empty.|NOTHING for this exact finite recipe; no readable Eye text.|
|2026-11-05/1065|1|Pair-fragile recipes warrant a measured price only.|{price_lines}|UNCLEAR; no fitted Eye run or gate credit.|

Report: [REDTEAM_INVARIANT_20261105.md](../REDTEAM_INVARIANT_20261105.md). Compact receipts: results/redteam_invariant_1065_20261105/. No shared ledger/map/README/AGENTS edits.

NEXT: Extend the exact paid-reset-domain solver to WALL9, with fresh full controls, a new owner gate and one Eye census, without assuming detected passages are plaintext copies.
'''
    (ROOT/'notes/pending/step1065_IDEAS_ROWS.md').write_text(summary)
    clock('stage4_report_manifest_checkpoint',models=counts,generated_files=len(files),budget_minutes=b['total_charged_minutes'])
if __name__=='__main__':close()
