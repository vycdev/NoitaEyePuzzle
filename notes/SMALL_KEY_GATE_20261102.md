# B2 repaired readability gate — step902, lane3

**READABILITY_FAILS**. Neither alphabet passes the mandatory out-of-sample source/readability test, so the run stops before solver pricing, pilot or gate. No recovered passage, readable unknown message or Eye trial appeared. All tested text is synthetic Gibbs output or public-book diagnostics. No family weights move.

Start:2026-11-02T12:39:24Z. UTC elapsed is charged in full as awake on this never-sleeping Mac. Four-hour awake cap; at most two numerical workers; this run uses one Gibbs worker and one short diagnostic worker at most. Numerical machine time is conservatively charged in MACHINE.jsonl, including book download/model construction; source compilation is separately overcharged. No helper remains running.

## Pins and floor diagnosis

PINS.json confirms committed byte matches for898 encoder, native solver, independent checker, preparation/scoring/source code and881 source-plan dependencies. They remain untouched. The REAL builders are unchanged871 functions used by881: SB3L/I_ARC atA27 and FSL/K0P atA30. The copied898 NONE_0 plan preserves the same opening tree and passage edges, with no late anchors. All plan hashes are in PLANS.json.

Planner diagnosis(b) is **literally refuted**: prepare898.py sets seq from plant book1661/10481 before its calibration closure. Its calibration20–45%, held-out45–85%, pilot0–20% and gate85–100% intervals all share the plant book. It did not calibrate on T, but it did lack disjoint C/H/P books. NONE is correctly diagnosed as legal B2 ciphertext of759 Gibbs plaintext; a 4gram-only score accepts its source by design. Its capped searches remain unresolved, and898 natural plants lacked shared openings.

The two old Finnish failures were rescored report-only. Holding898's LM fixed and recalibrating its floor on384 fresh out-of-sample C REAL records gives floor−2415.003939963.
The pilot_4_PLANT truth scores-1893.484720524, margin+521.519219439; it passes this diagnostic floor. This does not regrade898.
The gate_2_PLANT truth scores-1870.789181167, margin+544.214758796; it passes this diagnostic floor. This does not regrade898.

## Frozen readability and source qualification

Eighteen Gutenberg books form disjoint per-alphabet sets T2/C3/H2/P2, excluding all four759 source books1400/1342/11940/13920. BOOKS.json pins raw and normalized bytes and download URLs. Each language model and lexicon uses only T. Calibration uses128 REAL draws from each C book (384 per alphabet). The four-gram floor is the minimum C packet score; the OOV ceiling is the maximum C count of characters in complete words absent from the T lexicon. Complete words require two observed spaces in a body; boundary fragments are excluded. No weights, floor or selection rule moved after H. READABILITY.md and READABILITY_FREEZE.json precede H generation.

**These REAL sources are not verbatim natural prose.** The inherited881 SB3L/FSL source fills equality classes with the unchanged75932-sweep4gram Gibbs sampler, trained on the selected C/H book. NONE uses the T model and its original no-late-anchor plan. Keeping this construction unchanged exposes the relevant failure: a lexical envelope loose enough for calibration REAL Gibbs also accepts NONE Gibbs. A claim of natural-prose false rejection from these REAL draws would be invalid. Verbatim H-book windows are reported separately and never replace the mandatory REAL rows.

|A|4gram floor|OOV ceiling|REAL rejected/512|REAL rejection rate|NONE accepted/512|NONE acceptance rate|Pass|
|---:|---:|---:|---:|---:|---:|---:|---|
|27|-2210.955000|654|3|0.5859%|512|100.0000%|no|
|30|-2370.555367|756|1|0.1953%|512|100.0000%|no|

Pass requires<=5 REAL rejections and<=1 NONE acceptance out of512, separately per alphabet. This is a conditional empirical test; overlapping source-book information and synthetic constraints preclude independent-population error bounds.

|A|Verbatim H accepted/512 (descriptive)|REAL OOV range|NONE OOV range|
|---:|---:|---|---|
|27|512|[286, 661]|[284, 625]|
|30|512|[412, 738]|[424, 746]|

The OOV count is a sound prefix bound because an observed closing space irrevocably completes a token and future input cannot subtract its charge. The unchanged4gram bound is sound because every future log probability is nonpositive. Neither bound was inserted into a solver: stage2 is not reached. A word-coverage statistic is not a semantic-readability certificate; here it fails even the stipulated lexical-null test.

## Stop, cost and independent verification

Eye-framed per-plant/NONE/759/uniform search costs and pilot ranks are **unmeasured**. Reporting898's unshared-opening forecasts as these costs would be invalid. No current pilot or gate inputs/answers were generated. COST.json and PILOT.json record this prerequisite stop; GATE_PROTOCOL.md is an explicit non-protocol stop receipt, and GATE.json is absent. This is READABILITY_FAILS, not GATE_READY, GATE_FAILED, NULL_UNRESOLVED or an unfinished stage. The time and implementation were sufficient to complete the required stage1 test.

The separately written checker imports no production source, score, encoder or solver. It independently recounts3,840 complete packets:768 C,1,024 REAL H,1,024 NONE,1,024 verbatim diagnostics; rebuilds both floor/ceiling pairs and both labels; checks every required source equality, fork inequality and no24 condition; and verifies dependency, book, plan and model/lexicon pins. No recovered keys exist, so recovered-key re-encryption count is0; pilot/gate row counts are0. All serialized counts agree. RECHECK.json records the result.

Conservatively charged numerical machine use at report creation:421.757seconds (7.029minutes), below both the10-minute stage1 and60-minute overall limits. CLOCK.jsonl records stage checks and checkpoints. Bulk public text, model tables, plans and packets remain ignored in generated/ with a SHA-256/size manifest. REPRODUCE.md gives commands and seeds.

Owned writes: results/small_key_gate_20261102/, this report and notes/pending/step902_IDEAS_ROWS.md only. Shared ledger/map/README/AGENTS files and other task directories are untouched. An initial filename-only discovery over results exceeded the exact-path discovery rule; PINS.json records it. No private fixture or raw Eye content was read or hashed; later reads were restricted to named dependencies, derived public site receipts, and prior synthetic898 answers. No other clone writes, login, game/save access, installation, outside post/contact, unrelated-process action, or power/system/event-log access occurred.

NEXT: Build a word-level natural-text filler for the pinned REAL equality plans, then run a fresh disjoint-book readability test before another B2 gate.
