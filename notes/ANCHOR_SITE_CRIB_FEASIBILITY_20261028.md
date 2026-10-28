# Anchor-site crib feasibility — October 28, 2026

**Recognizable synthetic English and Finnish continuations were recovered with long correct cribs.** With 64 or 96 known characters in **every** body, all eight fresh plants exceed the owner's 98% threshold and every selected key exactly re-encrypts all nine ciphertexts. Shared openings alone and 32 characters per body recover **0/8**. A practical opening-guess attack and an owner recovery gate are **not ready**. No Eye input was read, hashed or fitted.

## Scope, housekeeping and clock

Owner/orchestrator Tier1; conservative start **2026-10-28 17:03:25 UTC**, maximum **14,400 measured elapsed awake seconds including closeout**. The Mac never sleeps; `time.monotonic` and C++ steady clock replace the historical Windows helpers, with UTC checkpoints before and after stages. See [scope](../results/anchor_site_crib_feasibility_20261028/SCOPE.json), [clock journal](../results/anchor_site_crib_feasibility_20261028/CLOCK.jsonl) and [closeout](../results/anchor_site_crib_feasibility_20261028/CLOSEOUT.json). The pre-publication checkpoint is 2026-10-28T17:52:12.703719+00:00 at 2927.692 elapsed seconds; commit/push remain inside the same cap.

Housekeeping was integrated by 17:04:24 UTC, 59.5 seconds after the recorded start: both `anchor_IDEAS_ROWS.md` and `anchorlit_IDEAS_ROWS.md` were folded into [IDEAS](IDEAS.md) and deleted. No other pending idea rows remained. The ledger records the October 28 move to the owner's Mac mini and keeps interrupted family discrimination round 2 **queued**. No new Completed section was added to AGENTS.md.

One executor, no subagents. At most four native workers overlapped one single-worker CP-SAT process: **five computational workers**, below the six-worker limit. Native workers request background QoS and run through `nice`; CP-SAT uses one search worker. Controllers wait on their own children and clean them up. No installation or download was needed.

All named research outputs and bulk files are repository-local. [Environment corrections](../results/anchor_site_crib_feasibility_20261028/ENVIRONMENT_CORRECTION.json) disable Python bytecode writes after three task cache files initially appeared under ignored `scripts/__pycache__`; those three files were removed. Initial compiler invocations inherited the platform temporary directory, so ephemeral compiler intermediates may have used it; [reproduction support](../results/anchor_site_crib_feasibility_20261028/REPLAY_SUPPORT.json) pins future compiler temporaries to task `generated/tmp`. No outside retained research output is known, and no broad temp or process audit was performed. An optional own-process `os.nice` call was sandbox-rejected before a model run and removed. Frozen source bytes were preserved; these environment/output-directory corrections change no model, seed, solver, score, budget or selected answer.

## Model, sources and solver

The model is the fixed `cycle83_anchor_site` law from the [anchor recovery study](ANCHOR_SITE_RECOVERY_20261027.md): emit at reader `r[a]`, advance every card one ring position, then swap `r[a]+1` with destination `z[a]`. Readers are distinct, with no adjacent ring sites. Each destination lies outside the read bank and differs from its own `r[a]+1`; destinations may coincide. The same initial deck and key reset before each body. The nine lengths are 98/102/117/101/136/123/118/119/113, totalling **1,027**; c0 is omitted. No framing choice was fitted.

Eight fresh keys and source draws, alternating **4 EN / 4 FI**, follow the unchanged all-template, nominal .12 character-edit source with the exact 36-pair opening tree. Plants use public Gutenberg 1400/11940. They reuse only **four English and one Finnish natural opening roots**, so eight keys are not eight independent books. The source contains deliberate spelling errors and template splices; accuracy measures recovery of those exact edited planted characters. Two separate development plants were used before the new cohort. [Source receipts](../results/anchor_site_crib_feasibility_20261028/SOURCES.json) verify normalized corpus hashes against historical metadata; actual corpus-file hashes were recorded after use, not claimed as a pre-generation byte freeze.

The [partial protocol](../results/anchor_site_crib_feasibility_20261028/PARTIAL_PROTOCOL.json) and native executable were frozen before fresh generation. Each of the four levels uses the same eight plants, with **180 seconds per case**. All 32 selected output hashes were [sealed](../results/anchor_site_crib_feasibility_20261028/FRESH_AUDIT_SEAL.json) before the automated evaluator read answers. Solver packets contain ciphertexts and supplied prefixes; answers are in a separate sibling directory, without OS permission isolation. This is Tier1 answer-sealed calibration, not a formal blinded owner gate.

The prefix solver fits reader/destination coordinates using repeat-gap starts and exact initial-slot/card consistency. Unknown suffix letters are latent choices constrained by read-bank membership and the evolving deck. For fixed banks, an exact depth-first completion branches over unassigned initial card positions; assigned cards determine their letters or contradict coverage. Only complete legal trajectories are scored with the frozen fourgram table, `log(count+.05)` from each plant-source corpus's first 200,000 characters. Exact destination alternatives and unanchored-name exchanges can improve that score. Incomplete search trajectories may skip a missing action for diagnostic coverage; they are never decrypted passages, scored recovery, contradiction certificates or gate successes.

A separate exact CP-SAT model represents every unknown suffix letter with an alphabet variable and selects its reader/destination using element constraints. In coordinates with clock advance removed, `x_t=(r[a_t]-t) mod83` and `y_t=(z[a_t]-t-1) mod83`. The emitted card must occupy `x_t` and moves to `y_t`; every other tracked card moves from `y_t` to `x_t` if hit, otherwise stays. A common bijective initial deck and legal bank constrain all nine resets. Two full-size supplied-key latent-suffix controls and two deliberate reset-contradiction controls [pass](../results/anchor_site_crib_feasibility_20261028/EXACT_CONTROLS.json). The separately frozen, post-primary diagnostic with nothing supplied beyond shared openings is **0/8 solutions at 60 seconds**, all UNKNOWN; its models have 78,445–84,637 variables. It is not a regrade of the primary solver or fresh gate credit. [Exact results](../results/anchor_site_crib_feasibility_20261028/FULL_EXACT.json).

## Partial-plaintext results

Opening lengths are 24/24/24/5/9/5/20/20/20. Repeated shared paths mean 151 supplied characters provide only **42 distinct prefix events**.

| Supplied text | Known characters / distinct prefix events | Legal full decode | ≥98% plus equivalence | Exact plaintext | Character accuracy | Selected time per case |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Shared openings | 151 / 42 | 0/8 | 0/8 | 0/8 | UNKNOWN | 180s cap |
| 32 per body | 288 / 179 | 0/8 | 0/8 | 0/8 | UNKNOWN | 180s cap |
| 64 per body | 576 / 467 | 8/8 | **8/8** | 2/8 | **99.5983%** pooled; 99.1237–100% per case | 2.905–99.384s; median8.543s |
| 96 per body | 864 / 755 | 8/8 | **8/8** | 4/8 | **99.9026%** pooled; 99.6105–100% per case | 3.558–41.799s; median7.537s |

Both long levels pass **4/4 EN and 4/4 FI** under the 98% comparison. Exact recovery is EN2/4, FI0/4 at64, and EN3/4, FI1/4 at96. Correct characters, case0..7, are:

- 64: **1027,1018,1026,1020,1027,1023,1023,1019**.
- 96: **1027,1025,1026,1026,1027,1023,1027,1027**.

All **16,432 selected characters** are independently decoded and re-encrypted with an explicit rotating-deck Python implementation. Each selected key is legal and agrees with every supplied character. The planted legal key independently re-encrypts the same ciphertexts, which certifies each complete alternative, including every remaining difference, inside the model's ciphertext-equivalence class. [Audit](../results/anchor_site_crib_feasibility_20261028/FRESH_AUDIT.json), [normalized complete keys](../results/anchor_site_crib_feasibility_20261028/SELECTED_KEYS.json). The threshold is at least **1007/1027**, not rounded 98%.

Every opening-only run reaches complete **prefix** consistency but no suffix completion. Three 32-character runs reach complete prefix consistency; none extends completely. Their best diagnostic coverage is not character accuracy. Timeouts fail recovery and remain UNKNOWN for feasibility/model exclusion.

Representative complete EN/FI outputs, 18 bodies/2,054 characters, were read in full: recognizable source passages remain despite the declared random character noise. [Inspection receipt](../results/anchor_site_crib_feasibility_20261028/INSPECTION.json). These are synthetic continuations, not puzzle plaintext.

## How much key information and how many survivors?

Normalize the global ring rotation with `phi(card0)=0`. At64, selected keys match **664/664 initial-deck entries, 215/228 named readers and 206/228 destinations** of the plants. At96 these are **664/664, 223/228 and 215/228**. These are post-answer component-agreement measurements, **not proofs that those entries are forced**. For each selected pair of banks the exact completion exhausts its remaining initial-card choices and finds one complete deck; every case uses all83 ciphertext labels. It does not enumerate all possible banks.

**Global exact key/plaintext counts and globally forced entries remain UNKNOWN after the gauge.** Without normalization no absolute coordinate is fixed, because all83 common rotations are equivalent. The following are certified lower bounds, not survivor totals or uniqueness claims:

| Crib level | Range of per-case key lower bounds | Range of per-case plaintext lower bounds |
| --- | ---: | ---: |
| Openings | 3,628,800–4,533,271,142,400 | 3,628,800–87,178,291,200 |
| 32 | 8–2,075,673,600 | 6–39,916,800 |
| 64 | 1–1,248 | 1–30 |
| 96 | 1–312 | 1–27 |

For `U` names absent from the crib and `u` of them used in a full planted text, permuting those names gives **U! distinct legal keys and U!/(U−u)! distinct named plaintexts**, with every crib unchanged. If `v` letters are unused in the complete plaintext, their destinations independently have `(82−A)^v` legal choices. This multiplies the key lower bound; it gives no extra plaintexts. These are post-answer planted-witness identifiability diagnostics, not recovered solutions from short cribs. They are combined conservatively with a finite exact neighborhood search.

That search checks **43,716 full keys** across eight plants: all single-destination moves, single-read moves, destination exchanges and deck transpositions in the declared neighborhood. It finds 1–134 distinct compatible keys and 1–30 plaintexts per case before long-crib filtering; the detailed receipt reports each level separately. Up to one reader and five destinations are proved nonfixed by these local witnesses; naming permutations can expose further joint ambiguity. A lower bound of one proves no uniqueness. Saved alternative keys are independently replayed by Python. [Identifiability](../results/anchor_site_crib_feasibility_20261028/IDENTIFIABILITY.json), [per-case summary](../results/anchor_site_crib_feasibility_20261028/SUMMARY.json).

For scale, an unconditioned upper bound on normalized ring keys is the exact total legal keyspace `83/(83−A) × choose(83−A,A) × A! × (82−A)^A × 82!`. Crib/ciphertext-compatible keys form a subset. No exhaustive global count or uniqueness test was completed.

## Wrong natural cribs

Wrong cribs are unedited natural windows from different public books, EN5186/FI7000, with the **same exact opening tree**. They are not manufactured reset conflicts or arbitrary letter renamings. The candidate corpus has17 EN/1 FI complete roots. Eight seeded guesses are paired to the eight fresh ciphertexts and tested at all four lengths. [Inputs](../results/anchor_site_crib_feasibility_20261028/WRONG_INPUTS.json), [protocol](../results/anchor_site_crib_feasibility_20261028/WRONG_PROTOCOL.json).

| Wrong crib level | Direct exact contradiction | Direct feasible prefix | Direct UNKNOWN | Certified rejection including a shorter prefix |
| --- | ---: | ---: | ---: | ---: |
| Openings | **3/8** | **3/8** | 2/8 | 3/8 |
| 32 | **7/8** | 0/8 | 1/8 | 7/8 |
| 64 | 0/8 | 0/8 | 8/8 | **7/8** |
| 96 | 1/8 | 0/8 | 7/8 | **7/8** |

Exact prefix calls have nominal30s caps. Opening contradictions take **8.678–23.307s**; its three feasible false prefixes take9.055–26.197s. The 32-character contradictions take13.995–25.710s. Larger direct formulations often time out during presolve; raw UNKNOWN outcomes stay preserved. The seven shorter-prefix contradiction certificates also logically reject every longer crib containing that prefix; this is restriction inheritance, not regrading a timed-out call. The three feasible wrong prefixes independently re-encrypt every supplied position under legal keys. They are **silent prefix accepts**, not full-ciphertext acceptances. [Exact receipt](../results/anchor_site_crib_feasibility_20261028/WRONG_EXACT.json), [witnesses](../results/anchor_site_crib_feasibility_20261028/WRONG_PREFIX_WITNESSES.json).

Under the **same full180s pipeline as the true opening rung**, wrong openings give **0/8 full accepts, 8/8 UNKNOWN**, with no complete readable output. The heuristic does not certify contradictions. Zero accepted wrong full outputs alongside zero recovered true opening texts is not useful end-to-end discrimination. [Full wrong-crib runs](../results/anchor_site_crib_feasibility_20261028/WRONG_FULL.json).

## Cost model and gate decision

At measured background priority:

- Exact opening-prefix feasibility averages **19.380s/guess**, or **0.0516 guesses/worker/second**. This does not extend a guess.
- Unresolved full opening attempts cost **180s/guess**, or **0.00556 guesses/worker/second**; four saturated workers give about**0.0222/s**. Checking100,000 such guesses takes **208.3 worker-days**, or **52.1 days with four workers**, before any successful attack is demonstrated.
- The first successful tested crib length is **64 per body**, requiring576 correct characters. Lengths33–63 are untested;64 is not a proven necessary bound. Correct64 guesses solve in2.905–99.384s, but there is no tested natural-text candidate generator that supplies the edited nine-body cribs.
- Observed wrong-opening **prefix** compatibility is at least3/8 and at most5/8 while two calls remain unresolved: **37.5–62.5%** on these draws. At32,0/8 are accepted and1/8 remains unresolved. Observed full false acceptance is0/8, with8/8 unresolved. A population expected false-accept rate and expected successful Eye-attack cost are **not identified** by this small source-conditioned screen.

**No gate is ready, drafted, frozen or run.** The correct-opening recovery prerequisite fails0/4 per language, and the longer correct-crib successes do not validate guessing those cribs. No matched recovery-null suite or end-to-end candidate-selection/readability rule has been validated. Consequently the task's conditional gate-drafting stage is not triggered. The active owner rule remains **≥98% plus certified ciphertext equivalence, exact all-message re-encryption and clean matched nulls**, with exact recovery still required for a proved unique plaintext. These results give **zero gate credit, zero Eye-run authorization and no cipher SIGNAL/Tier2 promotion**. [Readiness decision](../results/anchor_site_crib_feasibility_20261028/GATE_READINESS.json).

## Preservation and delivery

Compact code, protocols, key certificates and receipts are retained; source text, answer packets, full candidate texts, native binaries and caches remain ignored under task `generated/`, with a size/hash manifest and [exact reproduction commands](../results/anchor_site_crib_feasibility_20261028/REPRODUCE.md). Historical sources/receipts and AGENTS.md are preserved. No private fixture or historical Eye answer was accessed; no game, saves, login, contact, external research post, unrelated-process action, persistent setting or power/event log was used. The retired suppression-counter task stays retired.

The original checkout's Git index is read-only in this sandbox; publication status and the isolated-checkout fallback are recorded in the delivery receipt. Map checks and the artifact-budget check are required before publication. The clock and closeout receipts include remaining delivery work under the same four-hour cap.

NEXT: Derive and test compact repeat-card constraints for unknown suffix letters on fresh anchor_site plants.
