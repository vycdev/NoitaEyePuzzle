"""Assemble the human report from compact checked receipts; no experimental reads."""
import sys
sys.dont_write_bytecode=True
import json
from pathlib import Path
import study as S

def main():
    d=json.loads((S.OUT/'VALIDATION.json').read_text());fold=json.loads((S.OUT/'LEDGER_FOLD.json').read_text())
    report='''# Isomorph-preservation theory plus ledger fold — October 29, 2026

**No readable Eye plaintext appeared or was sought.** A fixed relabelling survives a copied passage when the two complete state paths keep the same output symmetry. Common right actions on decks provide an exact sufficient condition; a recent-plaintext reader frame can recover it after a finite settling period. The selected saved comparison agrees **9/9 mechanisms**, with **8,166 conditional passage-length predictions correct to zero characters**, across **288 packets / 295,776 independently replayed characters**. This is informed synthetic validation with supplied keys, not blind prediction, a recovery method, an Eye measurement, or family exclusion.

Three qualifications change the motivating story. **WH8 actually passes all six structure floors** in step180; its paired capability test stops it. **The refrain uses unchanged fixed-action TC** and changes the source, so its failed structure floors do not refute encoder preservation. Face, age, clock or other-body dependence is not automatically fatal: the relevant question is whether that dependence respects the same state/output symmetry. Preservation by itself supplies no lower bound on any of the six structure frequencies.

## Authorization, clock, inputs and ordering

Owner/orchestrator step198, lane1, Tier1. Start **2026-10-29T16:41:44Z**, hard cap **12,600 measured-awake seconds**, deadline **20:11:44Z**. [START](../results/isomorph_preservation_theory_20261029/START.json) and [CLOCK](../results/isomorph_preservation_theory_20261029/CLOCK.jsonl) charge the greater of UTC elapsed and anchored monotonic elapsed on the owner-described never-sleeping Mac; no power/event logs were inspected. Stage1 theory checkpoint was16:46:28UTC; main stage2 comparison finished16:46:49UTC, supplementary verification16:50:56UTC; classification checkpoint16:54:05UTC; ledger snapshot16:54:20UTC and fold checkpoint16:56:23UTC. Closeout remains inside the same cap.

One serial worker, numerical pools1, Node single-thread/pool1; no subagents, detached helpers or other-process intervention. The requested below-normal priority was attempted, but the sandbox rejected `setpriority`; serial work continued without changing machine settings. All task/temp/cache/bulk writes stay in this clone. No new key/source plants, source downloads, installs, game/saves/login, private fixture, historical Eye answer, Eye array/cache/pair table/file/hash, external contact or research post was used. Git delivery is expressly authorized. AGENTS.md and its98%-plus-proven-equivalence gate are unchanged; this task earns no gate credit or actual-input run.

[INPUTS](../results/isomorph_preservation_theory_20261029/INPUTS.json) pins six exact original synthetic packet files in the named read-only clones. Every file matches its producer's original size/SHA manifest and the final recheck. [SELECTOR](../results/isomorph_preservation_theory_20261029/SELECTOR.json) chooses the first16 English and first16 Finnish originals by trial for each mechanism, without replacements; controls are not pooled. [PROTOCOL](../results/isomorph_preservation_theory_20261029/PROTOCOL.json) and the written theory were recorded before the new length comparison. The encoder classes were deliberately selected with historical outcomes known;9/9 is not a held-out population accuracy estimate. No files were read or written in another clone except the exact permitted read paths.

## Definitions and proofs

The following [theory sheet](../results/isomorph_preservation_theory_20261029/theory.md) was fixed before the saved-packet length census.

'''
    theory=(S.OUT/'theory.md').read_text().split('\n',1)[1].strip()
    report+=theory+'\n\n'
    report+='''A few useful consequences make the quantifiers concrete. Identical letter actions are **sufficient**, not necessary for a single realized word. A word can happen to avoid every conflicting arrow while its full banks have no common symmetry. Conversely, a scalar statistic such as register width, lease lifetime or number of repaired sites cannot alone determine survival: machines with the same phase-state size can have either a fixed output symmetry or a collision after three symbols. The finite-state transfer formula includes the actual key, starting states and source law. With unbounded clocks it is a transition operator or finite-horizon recursion, rather than a promised small finite matrix.

The finite-frame suffix guarantee above concerns a **persistent deck with physical previous-face swaps**, as in TS4: choose the new full map after the first aligned frame's guard, and induction then applies. A non-deck bank that merely **deletes the previous face from a raw ordering** additionally needs its two previous faces to obey the raw-bank map. Context synchronization alone does not prove that condition. CH8/CH9 are therefore classified conditionally below; no unconditional1/2-letter output-settling theorem is claimed for them.

For a live path, the exact next-step hazard is the source probability mass of letters whose next output arrow conflicts with the partial injection. If every live conditional hazard after the first symbol is at least epsilon, then survival at length r is at most(1−epsilon)^(r−1), and mean survival is at most1/epsilon. Without such a proved hazard bound, saying “clock dependence breaks it at rate1/83” is unjustified. For the independent no-double special case, the k-dependent hazard is exactly `1−((n−k)^2+k−1)/(n−1)^2`. At n=83 its mean survival is **8.90979823345 characters**, and survival through24 symbols is **0.001161281679**; these are model calculations, not estimates of the eyes.

## Saved validation and length predictions

For each saved key, a new forward simulator stores **label-to-site coordinates**, constructs the instantaneous all-letter bank, and advances from the supplied plaintext. It never imports a producer encoder or corpus. It forecasts each copied run's live partial injection and writes [PREDICTION_SEAL](../results/isomorph_preservation_theory_20261029/PREDICTION_SEAL.json) before the measurement stage. The separate measurement uses the stored ciphertext's pairwise equality kernel, rather than the prediction's dictionary code. Inputs already contain ciphertext and historical outcomes, so this is a seal/order check, **not technical blinding**.

Runs are every maximal exactly equal supplied-plaintext span of length>=24 between different bodies, at every offset, after each body's longest-prefix cut. They need not have recorded copy provenance; “copied” here means exact token equality. Overlapping runs, shared bodies, books and keys are dependent. Survival counts accepted symbols before the first inconsistent or noninjective arrow; reaching the end is **right censored**, not proof of infinite survival. The stated tolerance is **zero characters** for these exact conditional predictions; all8,166 starts and their suffix comparisons pass.

Six structure counts use the unchanged step172 counter on saved canonical hits; a selected32-packet cohort needs>=4 hits on **each** item. Order is passages/extras/max offsets/scope-8 closures/noncommuting/triangle agreements. This is six marginal frequency floors, not a requirement that four packets each pass every item. Independent step172 detector replay matches all **4,445 hits in288 packets** exactly.

| Mechanism | Predicted / measured six-floor decision | Six hit counts /32 | Equal-word guarantee |
|---|---|---|---|
'''
    for r in d['mechanisms']:
        order=('passages','extras','max_offsets','closures','noncommuting','triangle_agreements')
        pred='pass'if r['prediction']else 'fail';actual='pass'if r['structure_pass']else 'fail'
        guarantee='fixed map from start'if r['mechanism']in ('TC_BE3','Q4','QM8')else 'new fixed map after4shared letters'if r['mechanism']=='TS4'else 'no all-start fixed-map guarantee'
        report+='|'+r['mechanism']+'|'+pred+' / '+actual+'|'+'/'.join(str(r['structure_hits'][k])for k in order)+'|'+guarantee+'|\n'
    report+='''
| Mechanism | Equal runs | Mean available length | Mean survival from start | Full run survives | Declared settled suffix survives |
|---|---:|---:|---:|---:|---:|
'''
    for r in d['mechanisms']:
        report+=f"|{r['mechanism']}|{r['runs']}|{r['lengths']['mean']:.3f}|{r['survival']['mean']:.3f}|{r['retained']}/{r['runs']}|{r['suffix_retained']}/{r['runs']}"+(' after4'if r['mechanism']=='TS4'else ' after0')+'|\n'
    report+='''
All **2,638** tested equal runs in TC/Q4/QM8 retain their initial map. All **998 TS4 suffixes** retain a map after four shared letters, although only220 entire TS4 runs retain one map from their original start. The four-letter loss can turn a24-letter copy into a20-letter stable suffix, below the detector's24-letter floor. This explains why TS4 can preserve the mechanism while having fewer detected passages.

The full83-label map defined by the paired decks at the declared settled start predicts **every letter in every subsequent read bank** for all3,636 preserving runs. The receipt field `full_map_constant` means this all-letter-bank test; it does not assert that every hidden coordinate in every non-deck model was measured. None of the4,530 failing-class runs passes that same test. Nevertheless ER has39 and PQ has3 entire runs with a consistent **visited-label** map, illustrating that full-state covariance is stronger than an accidental finite-word isomorph.

The independent no-double model predicts right-censored means8.90954–8.90969 for these available run lengths. Observed SD/MW/CR/PQ means differ by **+0.04587,+0.08367,−0.05270,+0.08486** characters respectively, all within0.09 character (about1%). That agreement is descriptive and retrospective; no acceptance band was tuned or used to select mechanisms. **ER differs by+2.78814 characters** and is not explained by the independent-bank approximation. Its exact conditional transition replay still predicts every first conflict. Reconstructed clocks and finite-memory dependence must not be replaced by an iid assumption merely because a structure gate failed.

[CAPABILITY](../results/isomorph_preservation_theory_20261029/CAPABILITY.json) checks7,380 finite word pairs against the independent equality-kernel rule and511 common-action words. A clock-selected three-phase planted failure dies at its predicted second symbol. [SUPPLEMENT](../results/isomorph_preservation_theory_20261029/SUPPLEMENT.json) adds a stronger **no-double** four-phase fixture that dies at its predicted third symbol, plus15 exact enumerations of two independent no-double chains through length5 on alphabets2/3/4. These are deterministic capability fixtures, not new research encoder candidates. Supplementary detector/manifest checks were added after the main comparison and are labelled as such; they do not retroactively change the recorded protocol or predictions.

## Offsets, pairs and the same-offset chart census

Local copied passages do not imply one global map for a message pair. For a deck the map is `E_start D_start^-1`; unequal intervening plaintext can change the start decks and hence the next passage's map, even at the **same offset**. A finite reader frame can also change the map during its settling interval. Only a continuously shared input path with the compatibility premise keeps the original map.

For synchronized overlapping paths, consistent pair maps compose and triangle closures are exact on their common timed domain. Counts of closures still require enough source overlaps, and arbitrary pair maps from different start times need not compose as if they described the same state triple. Noncommutation between maps from different contexts is therefore compatible with perfect local preservation. A concrete opposite example is a static injective substitution on nine identical alternating two-letter bodies: true copied words preserve at arbitrary lengths, while prefix/literal filters leave **zero canonical passages and zero noncommuting arrows**. The supplement checks this no-double source. Thus the six-floor conjunction does not follow from preservation; this does not assert that accidental maps of every other substitution/source commute.

Step190's precise denominator is **327 conflict-positive packets among327 opportunity packets**, out of384 selected packets, not327/327 arbitrary saved packets. It certifies2,521 pair-specific map-group bounds. Seven conflicting window pairs have both aligned plaintext windows fully equal; all seven are TS4. Disjoint or partially overlapping windows with different state/frame premises do not contradict the theorem. These are reviewed published synthetic receipts from [SAME_OFFSET_CHART_CENSUS](SAME_OFFSET_CHART_CENSUS_20261029.md); this run does not reopen an Eye chart computation or infer a global chart count.

## Classification of the documented100–192 screens

'''
    classification=(S.OUT/'CLASSIFICATION.md').read_text().split('\n',1)[1].strip()
    report+=classification+'\n\n'
    report+='''## Ledger fold and corrections

The fixed stage4 snapshot contains30 eligible local pending handoffs. Exact blobs and final report paths were checked against the recorded origin/main commit. **19 new handoffs /30 research rows** were folded:173–186 and188–192. **11 handoffs** were already present under their exact content hashes and were not duplicated. All **30 accounted-for pending files were deleted** as requested; original notes and sealed receipts are unchanged and Git retains the deleted handoff history. Step187 and193 onward were excluded. Files arriving after the snapshot are not silently folded.

The fold explicitly withdraws158's “EMPTY implies family-wide” branch because its known-positive control also fails; labels175's historical count1 as CORNER+E8 and its **current TRIPLE+E8 onset as0/256**; and separates156/171's rate-based F/index-slope diagnostics from155's count fractions/midpoint slope. Step175's folded prose/row is corrected with the old rule named; the original note/receipts remain historical. Other incomplete stages, sequencing limitations and binding stops are retained.

[LEDGER_FOLD](../results/isomorph_preservation_theory_20261029/LEDGER_FOLD.json), [FOLD_SNAPSHOT](../results/isomorph_preservation_theory_20261029/FOLD_SNAPSHOT.json) and [FOLD_REPLAY](../results/isomorph_preservation_theory_20261029/FOLD_REPLAY.json) preserve per-step hashes, source commits, exact row counts and the no-change rerun. Four new Tier1 rows and a five-sentence non-specialist daily summary are at the top of IDEAS. Required map generation/tests and staged artifact-budget results are recorded in CHECKS.json at delivery. No Completed section was added to AGENTS.md.

## Reproduction and practical limits

Use Python3.12 from `/Users/vycdev/eyeloop/venv/bin/python`, disable bytecode and set numerical pools to1. From this repository, `study.py prepare`, `study.py capability`, `study.py predict`, `study.py measure`, then `audit.py` reproduce the saved-only comparison with the pinned original packet files. The exact paths and original manifests are in INPUTS/SUPPLEMENT. The script paths are under `results/isomorph_preservation_theory_20261029/`; use a separate copy of that task directory and a fresh ignored generated directory when replaying, so the retained prediction seal and historical receipts are not overwritten. `fold.py` verifies idempotence when its receipt exists; it never folds new arrivals. `render_report.py` assembles this note without reopening experimental packets.

The stdlib forward implementation is informed by the exact historical physical definitions; shared detector/counter definitions are pinned rather than claimed independently invented. Exact re-encoding, an independently coded kernel measurement, exhaustive small controls and original-manifest authentication make the conditional result reviewable, but do not turn it into unknown-key recovery or independent-population validation. Bulk forecasts, ciphertext and per-run rows are ignored and SHA/size-pinned in GENERATED_MANIFEST; compact receipts/code are committed. No new cipher SIGNAL or Tier2 promotion follows.

NEXT: Prove and check the exact fixed-relabelling condition on saved S01/S02 and CH8/CH9 traces, separating context synchronization from cyclic phase and previous-face exclusion, without new draws or Eye access.
'''
    (S.ROOT/'notes/ISOMORPH_PRESERVATION_THEORY_20261029.md').write_text(report)

if __name__=='__main__':main()
