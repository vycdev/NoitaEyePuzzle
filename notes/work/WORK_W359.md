# W359 — Check whether native row boundaries restart three-class deals (Codex worker, GPT-6.2 Sol, 2026-12-05T03:24:36Z–2026-12-05T04:21:10Z UTC)

## Result

Checked proofs exclude all six common-phase native-row deals, with free or carried missing-class states.
A continuing raw clock, common right-edge tails and separate East and West phases also fail.
Independent row phases give a binary witness with free row states and require at least two departures from a common phase. The selected membership has no complete three-class lift across its compatible phases.
Dropping the first two scored rows of every panel leaves two phases with exact full three-class histories for the later rows.
The unrestricted per-panel settings, the carried independent-row setting and the plaintext remain unresolved.

## Test as fixed before running

Registered 2026-12-05T03:25:47Z before loading Eye values or generating controls. The targeted ledger and map search found I2139-3 and related three-class work. W203 checked uninterrupted body tapes, W274 left an arbitrary one-cut branch UNKNOWN, and W334 verified fixed-membership complementary projections on synthetic data. None tests this combination of physically restarted triplet grouping and row-edge carry. W203 is the decided continuous-tape reference. [I2139-3](../IDEAS.md#L44768), [W203](WORK_W203.md), [W274](WORK_W274.md), [W334](WORK_W334.md)

- Use only the named prior notes and source, the derived JSON and CSV, and W359-owned artifacts. Process E1,W1,E2,W2,E3,W3,E4,W4,E5. Define each row start by its first raw trigram, even on the first row containing external 66. In common phase 0, 1 or 2, start at row start plus phase, advance by three and score only complete triplets entirely in the row and entirely at body positions 24 or later. Raw index 0 is external. Ignore partial row heads and tails without state transitions. The 24-cell trim discards whole triplets and preserves local phase. Keep one shared binary glyph membership with glyph 64 inside it. Impose no size, histogram or naming constraint.
- In the free-row arm, each nonempty scored row has its own unconstrained entrance and exit. In the carried arm, concatenate the complete triplets in each body and identify the exit and entrance across consecutive nonempty rows, skipping empty rows. Body boundaries always reset. For each triplet constrain its class count to 1 + entering bit − outgoing bit. Use W203 exact signed cardinalities of widths one and two within each state's uninterrupted tape. Use deterministic Glucose42 proof search and W203's bounded-deletion MiniSat22 RUP replay. Rebuild the boundaries from physical JSON rows and CSV independently of the primary JSON trigram ledger. Independently validate the formula from all literal local truth tables and replay every model by counts and prefix bands, or verify its proof against the independently rebuilt formula. Report one result per phase and arm.
- Budget 420 aggregate CPU seconds per Eye branch, including construction, search, independent audit, proof replay and any complementary call. Stop the initial search at 260 branch CPU seconds or earlier. Charge the remainder to verification or the complement. Missing, invalid or late certificates stay UNKNOWN. First run the three free-row branches and then the three carried branches, allowing at most two heavy child processes. Each branch gets its own query and budget, even where free-row infeasibility implies carried infeasibility. No phase can be excluded by solver status alone.
- For any verified binary projection, freeze the selected membership and run one W334-style exact complementary split at the same phase and row convention. The other two classes share the same row boundaries and carry. Require all three classes nonempty and one-hot entering and outgoing states. Independently replay the full color counts and state tapes if found, or check a RUP contradiction scoped to that frozen membership. A projection is structural compatibility only. An incompatible or capped split leaves the existence of another compatible membership unresolved. A full witness is structural feasibility. Six checked primary contradictions give SIGNAL against these six native-row laws. If only some contradict, report the exact scope and leave the joint family UNCLEAR. The necessity proof uses whichever legal class contains glyph 64, so it holds for every legal full chart in the registered framing.
- Qualify all six settings on 12 genuine native-row restart plants, 12 carry plants, and 12 distinct-triplet negatives before any Eye solve. Use a fixed balanced 28/28/27 random three-class chart with class 0 anchored at 64 on each plant, native row geometry, and four seeds per generating phase in each positive arm. Full inventory is glyphs 0 through 82, with raw leading 66 and no adjacent repeats. Generate scored class triplets from literal full one-hot states and fill other cells with no adjacent repeats. Require a forced generating-chart discontinuity on each restart plant. For each negative, place four cyclic four-label stencils in the first four qualifying native rows that can supply 14 cells starting at a retained phase-zero position. The sets are {64,a,b,c}, {64,d,e,f}, {64,g,h,i}, {a,b,d,g}, with ten distinct labels including 64. Each phase sees four distinct-glyph triplets per stencil, using each label three times. Any four uninterrupted triplets have projected total 3 through 5, so precisely one label from each set must be in class 0. The first three sets exclude every label of the fourth. Use independently drawn unused-label fillers with no equality within distance two on negatives, and require the unordered scored triplets distinct within each phase. Fixed seeds are 359000–359011 for restart, 359100–359111 for carry, and 359200–359211 for negative. Bound construction to 1,024 attempts per packet and control queries to 8 CPU seconds each including replay. Require verified SAT at the generating arm/phase of all 24 plants, also at the free-row phase of all carry plants, and checked UNSAT in all 72 negative queries. Any cap elsewhere is recorded.
- Exhaust all short bicolor membership and state choices on words over three labels with no adjacent repeats at one to three complete triplets and all interior row splits. Also exercise phase/trim, repeated glyphs, empty rows and complement on small fixtures. Compare against literal transition enumeration, checked CNFs and the independently derived prefix-band condition. Require exact agreement on qualified settings before Eye decisions. This is a finite necessary-law test with planted and obstruction controls. It makes no frequency or p-value claim and requests no plaintext or key recovery.

Framing correction at 2026-12-05T03:45:00Z before any Eye solve. The first audit incorrectly expected the shared 66 at raw index 0. Both physical files instead give a panel-specific indicator at raw index 0 and 66 at raw index 1. The audit now checks both coordinates. W203's 24-cell trim after raw index 0 remains the registered rule. Every first native row ends at raw index 25, so the alternative trim of 24 cells after 66 selects exactly the same complete triplets in all three phases. The audit checks this equality explicitly. The synthetic packets retain their specified external 66.

### Follow-up 0 — Qualify the generating control that exceeded the short allowance

Registered 2026-12-05T03:43:25Z after the main synthetic run and before the first Eye decision or scoring replay. All negative queries and original generating settings passed. The added free-row setting timed out on carry plant 359101, which gives the registered short calibration 11/12 in this cell. Preserve the UNKNOWN and the failed strict short receipt. For the pre-Eye continuation, require the exact 359101 free-row phase-1 formula to return a checked witness at a 60-CPU-second allowance, with 45 seconds for search. Also draw six fresh carry plants at seeds 359500–359505, two per phase, and require checked witnesses in both their free-row and carried generating settings at the same allowance. Every fresh plant uses the original generator and witness audit. Proceed to the six original Eye settings only if this separate timing qualification passes with 13/13 witnesses. The Eye budgets, framing, solver and decision rule are those registered in the main test.

### Follow-up 1 — Vary the phase at physical boundaries

Registered 2026-12-05T03:32:06Z after the tiny qualification passed, while the full-size controls were running and before any Eye decision. If the main qualification passes, keep the same trim, native row starts, glyph-64 anchor and two carry conventions. Allow an independent phase per body, then an independent phase per nonempty native row. A row is in this menu if any phase has a retained triplet. Carry traverses an empty selected row unchanged. Use four guarded exact count formulas, each with a fresh solver and 360 aggregate CPU seconds including replay. The first 240 CPU seconds are available to the projection search. For each SAT projection, freeze the selected phases and membership and try one exact complementary split within the remaining branch budget. Record the full phase-vector menu size and the chosen phase vector for each checked witness. Require the same physical replay, exact count validation and RUP grade as the main branches. A cap is UNKNOWN. A verified row-phase witness can show how the common-phase prediction fails to extend to independently shifted rows.

Qualify the selector and empty-row carry against literal state reachability for all anchored memberships and phase vectors on 32 seeded tiny two-panel packets at seed 359301. Include the two carry conventions, both phase scopes, and nominal-phase deviation caps 0, 1 and 2. Compare the guarded solver's feasibility with exhaustive enumeration. On the first synthetic control of each main role, require the known generating phase vector and membership to satisfy their legal gated arms and check that all phase choices still expose the four negative stencils. The synthetic chart is supplied for this mixed-selector diagnostic. No calibration claim is made for unsupplied charts under a gated menu.

### Follow-up 2 — Bound the number of phase departures

Also registered 2026-12-05T03:32:06Z before Eye decisions. For each carry convention with a checked independently phased row witness, test the exact row-phase projection with at most 1, 2, 4 and 8 rows departing from one common nominal phase, chosen from 0, 1 and 2. Drop caps at or above the observed witness's departure count because that witness already supplies their SAT direction. Test in increasing order and stop that arm at the first new verified SAT. Use at most 240 aggregate CPU seconds per budget, with 170 for search and the remainder for replay. No complementary query is needed for these projected bounds. Infer a lower bound only from a checked contradiction and an upper bound only from a physically replayed witness. Claim an exact minimum only when the bounds meet. The common-phase primary decisions furnish the zero-departure endpoint.

Registered 2026-12-05T03:34:16Z before Eye decisions. For every verified row-scope witness, hold membership fixed and use a separate two-state reachability calculation to count distinct legal phase vectors and find the minimum departures from each nominal phase. Propagate sets of reachable states so that a vector with two histories counts once. Reset the set at the appropriate native or body boundary. Replay the best vector by literal counts before using its departure count as an upper bound. Cross-check this counting route against the tiny exhaustive phase vectors. A fixed-membership minimum can improve the upper bound on the global minimum. Its lower bound remains local to that membership.

### Follow-up 3 — Shuffle order while retaining each row's scored glyph counts

Registered 2026-12-05T03:34:16Z before any Eye decision. Draw one companion for each of the 24 fresh main positives at seeds 359400–359423. Within each native row permute only positions scored by all three phases, preserving that row's scored glyph multiset at each phase, the entire trim and marker, and the no-double rule at the row edges. Give each row up to 1,024 seeded attempts. Reject malformed or identical packets. Independently recount per-phase row histograms and compare literal generating-chart reachability. Run all six main branches on each companion with 10 CPU seconds per query, seven for search, and W203 proof replay in the remainder. Require at least 18/24 checked contradictions in the generating arm and phase to call the unsupplied solver sensitive to this matched perturbation. Record every cap and all-six outcomes. The threshold measures finite sensitivity on the registered plants.

### Follow-up 4 — Try two deterministic physical origins

Registered 2026-12-05T03:46:44Z after all six common-local-phase contradictions and before scoring either new origin. First let a common phase follow the raw column-independent panel clock, keeping only triplets whose first raw index is congruent to that phase modulo three. Drop triplets crossing a native boundary and test both carry conventions on the retained triplets. This keeps the clock running through row edges but leaves the crossing triplets unobserved by the count law. Second select a common right-edge tail of 0, 1 or 2 glyphs for each row and work backward in complete triplets from that tail. Forward replay starts each row at phase (width − tail) mod 3 and retains the original trim. Test all 12 origin/offset/carry combinations, each with 120 aggregate CPU seconds, including up to 90 search seconds, physical replay, certification and one fixed-membership complement if appropriate. Close an origin only on six checked contradictions. Use 12 fresh supplied-chart plants covering each combination at seeds 359600–359602, 359610–359612, 359700–359702 and 359710–359712. Independently enumerate the clock predicates and replay the generating state histories. Verify that the existing four-stencil negatives still give contradictions under each geometry's selected row phases.

### Follow-up 5 — Give East and West separate common phases

Registered 2026-12-05T03:52:41Z after the free-row per-panel phase cap and before these side-specific queries. Each side picks one local phase, returning to 0, 1 or 2 at all of its native rows. Test all six off-diagonal phase pairs under each carry convention. The three diagonal pairs for each convention already have primary certificates. This is a fixed subgroup of the independently phased panel menu. Use 80 aggregate CPU seconds per new query with 60 for search, and the same exact proof, physical witness and conditional complement rules. Qualify on the pairs East 0 and West 1, and East 2 and West 0, for both carry arms using supplied generating charts and seeds 359800–359803 ordered by arm then pair. Require all 18 checked contradictions, including the primary diagonals, to exclude the side-specific menu.

### Follow-up 6 — Independently verify the sealed per-panel carry proof

Registered 2026-12-05T03:59:55Z after the original carried per-panel proof replay capped. Freeze the existing formula SHA-256 `0d34587727f3e750672d6394d78b5c96ea7703853e9a41a00b473deb65a63206` and compressed proof SHA-256 `464572b7cc0708be80b4a4c8a2a15e844399882b504d4372114152fbf744e2f0`. Use a native two-watched-literal RUP implementation based on W251, with explicit learned-clause deletions and retained base clauses. Rebuild the base from physical JSON rows and CSV, verify its equality with the sealed formula, and check the same proof bytes to the empty clause. Qualify on the six original Eye proofs and require the exact verified addition counts. Require rejection of a premature empty clause and a truncated valid proof, and check a tiny valid proof with a learned-clause deletion. Allow 480 aggregate CPU seconds for the separate candidate audit, including geometry, proof decompression and native replay. A pass closes only the carried independent-panel projection in this follow-up. The original 360-second receipt remains UNKNOWN. A second cap or invalid proof leaves the broader carried family open.

### Follow-up 7 — Give the surviving fixed membership every compatible row phase

Registered 2026-12-05T04:02:34Z after the first free-row projected membership had a verified phase vector and its one exact complementary query failed. For each verified unrestricted row-phase projection, hold that exact class-0 membership fixed, keep its row carry convention, and let the full three-class check choose a phase for each native row. Include every phase with a locally legal binary count profile and keep one-hot states and one shared split of the remaining labels. In the carried arm also identify states across neighboring selected rows. The eligible full phase vectors are a subset of the separately counted binary-compatible vectors. Require complete literal physical replay for a full witness or a checked RUP contradiction for this fixed membership and phase scope. Use 240 aggregate CPU seconds per arm, with 170 for search. Compare the formulation against exact literal phase and one-hot state enumeration on 24 small seeded inputs with four labels and all anchored full colorings, at seed 359900. The result changes the lift scope for the chosen membership. The existence of other class-0 memberships remains a separate question.

### Follow-up 8 — Remove early scored native rows

Registered 2026-12-05T04:04:08Z before scoring the later rows in isolation. Keep common local phase and free row states, and omit the first one or two entire scored rows of every panel, at raw cutoffs 52 and 78. Test all three phases at each cutoff with 120 aggregate CPU seconds per branch, including 80 for search and the usual proof or witness audit. Independently compare direct cutoffs to deleting the scored tapes by physical row ordinal. Use the first three restart plants at their generating phases as supplied-membership controls at both cutoffs. A checked contradiction in free rows also excludes linked carry on those same retained triplets. For each surviving projection try one exact complementary split if it fits within the branch budget. This locates how far into the panels the original common-phase comparison retains force.

Registered 2026-12-05T04:13:44Z after the late menu produced full witnesses. Take every selected late witness at its saved membership, chart and phase. Replay the full witnesses from the physical rows by class profiles and literal missing-class transitions. Also run each fixed complete chart on the earlier rows it omitted, allowing free row starts, and report how many omitted rows have no legal history. Replay each selected binary witness by its literal transition table. This audit introduces no new chart, phase or score selection.

### Follow-up 9 — Audit the strongest sealed sparse-budget proof

Registered 2026-12-05T04:05:16Z after the one-departure search saved a proof that exceeded its replay allowance, while higher departure budgets were still running. Once the scheduled sparse menu finishes, select at most one proof. Use the largest capped budget with sealed proof bytes that can improve the existing certified lower bound. Before replay, record its formula digest and proof digest in a compact selection receipt. Use the already qualified native RUP checker and reconstruct the guarded cardinality formula independently, at the same row departure cap. Allow 480 aggregate CPU seconds including physical framing and decompression. Leave the original search and replay grades in place. A checked proof raises the separate lower bound. Its scope is the projected count law with free row states.

## What was run

- Python 3.12.15 and PySAT 1.9.dev17 from the existing `~/eyeloop/venv`. All commands ran from the repository root with `TMPDIR=$PWD/generated/work_W359` and `python -B`. [Runner](../../scripts/work/W359/run.py) runs `qualify tiny`, `qualify full`, `framing`, then `eye free|carry 0|1|2`. [Timing qualification](../../scripts/work/W359/timing_qualification.py) runs without arguments between the main qualification and framing.
- Glucose42 supplied proofs. The independent physical reader reconstructed every triangle from the saved rows and checked the CSV. The independent formula builder derived the cardinality clauses from the recorded triplets. MiniSat22 replayed each retained RUP addition against that base through the empty clause. [Physical readers](../../scripts/work/W359/framing.py), [Decision and replay](../../scripts/work/W359/decision.py)
- The tiny qualification took 9.135 wall seconds. The 216 main control queries took 796.339 wall seconds, with 676.804 measured query CPU seconds. The extended timing qualification took 33.629 wall seconds. All six primary Eye calls used 23.039 aggregate CPU seconds, including proof replay.
- [Phase selector](../../scripts/work/W359/phase_options.py) runs `qualify` and `eye free|carry panel|row`, with `--limit` for the sparse departure budgets. [Fixed-membership census](../../scripts/work/W359/phase_window.py) supplies the separate two-state calculation. [Matched shuffle](../../scripts/work/W359/histogram.py) runs `restart` and `carry`. [Physical alternatives](../../scripts/work/W359/alignments.py) runs `qualify`, `eye clock|tail free|carry 0|1|2` and `side free|carry EAST_PHASE WEST_PHASE`.
- The late-row runner uses `alignments.py late-qualify` then `late PHASE CUTOFF`. [Late replay](../../scripts/work/W359/late_replay.py) audits the selected outputs. [All-phase lift](../../scripts/work/W359/flexible_lift.py) runs `qualify` then `free`. [Native proof replay](../../scripts/work/W359/replay_panel.py) runs `qualify`, `candidate`, `seal-sparse` and `sparse`. The checker was compiled with the existing Apple clang and `-std=c++17 -O3 -Wall -Wextra`.
- The artifact audit checked 350 proof-file digests and kept 61 compact receipts totaling 335,829 bytes. The largest receipt is 116,914 bytes. Generated files remain under the W359 ignore rule. [Artifact manifest](../../results/work/W359/manifest.json)

## Results

### Common local phase

| Row convention | Phase | Triplets | Tapes | Variables | Clauses | Checked RUP additions | Branch CPU seconds |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Free | 0 | 248 | 34 | 365 | 24,463 | 18,408 | 5.179 |
| Free | 1 | 245 | 34 | 362 | 24,168 | 15,318 | 4.301 |
| Free | 2 | 241 | 34 | 358 | 23,712 | 12,339 | 3.641 |
| Carry | 0 | 248 | 9 | 340 | 26,852 | 14,556 | 4.315 |
| Carry | 1 | 245 | 9 | 337 | 26,571 | 13,440 | 3.939 |
| Carry | 2 | 241 | 9 | 333 | 26,095 | 5,041 | 1.665 |

All six queries were UNSAT. The two readers agreed on 1,036 raw trigrams and 43 native rows. Nine first rows contain zero complete scored triplets. The registered trim and the trim measured from the shared 66 exposed identical raw start lists in all phases. The earlier W203 constraints cover uninterrupted tapes with 267, 264 and 262 triplets. [Framing](../../results/work/W359/framing.json), [Free 0](../../results/work/W359/eye_free_0.json), [Free 1](../../results/work/W359/eye_free_1.json), [Free 2](../../results/work/W359/eye_free_2.json), [Carry 0](../../results/work/W359/eye_carry_0.json), [Carry 1](../../results/work/W359/eye_carry_1.json), [Carry 2](../../results/work/W359/eye_carry_2.json)

No common-phase query reached the complementary check because every binary projection was refuted. A legal three-class chart must put 64 in one of its classes. That class would obey the tested count equation in each row, so the binary contradictions apply without a class-balance assumption.

### Qualification

| Packet role | Packets | SAT across six settings | Checked UNSAT | UNKNOWN |
| --- | ---: | ---: | ---: | ---: |
| Genuine row restart | 12 | 12 | 44 | 16 |
| Literal carry | 12 | 23 | 28 | 21 |
| Distinct-triplet obstruction | 12 | 0 | 72 | 0 |

All 24 generating settings produced checked witnesses. The extra free-row settings on carry plants were 11 SAT and one UNKNOWN in the eight-second calibration. The extended run checked the timed-out formula in 5.858 CPU seconds and all 12 generating queries from six fresh carry plants. The tiny checks compared 6,552 binary formulas, 26,208 membership cases, 3,672 full-coloring cases and 6,528 framing cases. [Main controls](../../results/work/W359/controls.json), [Timing continuation](../../results/work/W359/timing_qualification.json), [Tiny checks](../../results/work/W359/tiny.json)

### Row-histogram-matched control

The permutation changed 613 to 637 cells per packet and left the scored glyph histograms identical for every row and phase. All 24 shuffled packets broke the generating chart in its generating setting. With membership unsupplied, 19/24 generating settings were certified UNSAT and five capped, passing the 18/24 sensitivity rule. The restart set contributed nine rejections and the carry set ten. Across all six settings there were 113 checked contradictions, 31 caps and zero SAT outcomes. The two jobs used 943.746 combined CPU seconds. These are control sensitivity counts for the frozen generator. [Restart companions](../../results/work/W359/histogram_restart.json), [Carry companions](../../results/work/W359/histogram_carry.json)

### Deterministic physical origins and side-specific phases

| Phase layout | New settings | Checked contradictions | Triplets per query | Aggregate CPU seconds |
| --- | ---: | ---: | ---: | ---: |
| Continuing raw clock | 6 | 6 | 243–246 | 23.816 |
| Common right-edge tail | 6 | 6 | 241–248 | 26.178 |
| Different phases for East and West | 12 | 12 | 243–247 | 42.135 |

Including the six main diagonals, all 18 side-specific settings are excluded. The alternate geometry qualification matched 13,056 boundary checks, 12 origin plants, four side-phase plants and 288 negative stencil checks. The first qualification attempt stopped on a Python name collision. The corrected run completed qualification before any alternative Eye branch was launched. [Alignment qualification](../../results/work/W359/alignment_qualification.json), [Artifact manifest](../../results/work/W359/manifest.json)

### Independent phases and complementary classes

The per-panel menu has 19,683 phase vectors in each row carry convention. Free rows reached the search cap at 240.151 branch CPU seconds. Carried rows generated a proof after 232.024 solver CPU seconds, and the original branch reached its replay cap at 358.789 branch CPU seconds. [Free-panel receipt](../../results/work/W359/phase_free_panel.json), [Carried-panel receipt](../../results/work/W359/phase_carry_panel.json)

Independent row phases allow 16,677,181,699,666,569 phase vectors per carry convention. The carried branch reached its search cap at 244.110 branch CPU seconds. In the free-row branch the returned 33-glyph membership passed literal replay. Its original vector needed 22 departures from the closest common phase. The independent census found 1,327,104 compatible phase vectors for that same membership and replayed one with 13 departures. The vector tried first failed the exact three-class split, and the subsequent all-phase split refuted every complementary assignment at this fixed membership across the compatible vectors. The phase selector passed 20,752 tiny phase-vector checks and 768 fixed-membership histogram checks. The flexible lift passed 50,220 phase-vector and 1,296 anchored coloring checks. [Free-row projection](../../results/work/W359/phase_free_row.json), [Carried-row cap](../../results/work/W359/phase_carry_row.json), [All-phase lift](../../results/work/W359/flexible_lift_free.json)

### Later native rows

| First eligible raw index | Phase | Triplets | Binary projection | Split at selected membership |
| ---: | ---: | ---: | --- | --- |
| 52 | 0 | 176 | SAT | Checked UNSAT |
| 52 | 1 | 173 | SAT | Checked UNSAT |
| 52 | 2 | 169 | SAT | Checked UNSAT |
| 78 | 0 | 104 | SAT | SAT |
| 78 | 1 | 101 | SAT | Checked UNSAT |
| 78 | 2 | 97 | SAT | SAT |

Both full witnesses use 16 late rows. The independent replay verified all 104 and 97 triplets by the literal missing-class rule. When each complete chart was applied to the preceding 18 scored native rows, every one of those rows failed even with a free state at its entrance. These witnesses show three-class compatibility of the late scope and pinpoint why those same charts cannot explain the earlier rows. All six selected binary tapes also replayed exactly. [Late physical replay](../../results/work/W359/late_independent_replay.json)

### Proof replay beyond the original caps

The native checker reproduced all six primary addition counts, rejected the premature empty clause and truncated proof, and accepted the tiny proof with a learned-clause deletion. The separate carried per-panel replay hit its 480-CPU-second allowance before the closing clause. The integer OS cutoff recorded 480.626 aggregate CPU seconds on that run. The decision remains UNKNOWN. [Checker qualification](../../results/work/W359/native_rup_qualification.json), [Per-panel audit](../../results/work/W359/native_rup_carry_panel.json)

| Maximum departed rows | Phase vectors | Original decision | Branch CPU seconds |
| ---: | ---: | --- | ---: |
| 1 | 207 | UNKNOWN, replay cap | 238.554 |
| 2 | 6,939 | UNKNOWN, search cap | 170.185 |
| 4 | 2,376,603 | UNKNOWN, search cap | 170.156 |
| 8 | 16,297,047,963 | UNKNOWN, search cap | 171.079 |

Only the one-departure call retained a proof candidate. The separate native replay verified 889,371 additions through the empty clause in 441.028 CPU seconds, including its independent base reconstruction. The free-row projection therefore needs at least two departures from every common phase. The replayed 13-departure witness gives the upper bound. The exact minimum lies in 2–13. [Proof selection](../../results/work/W359/native_sparse_selection.json), [Checked sparse proof](../../results/work/W359/native_rup_sparse.json)

## Limits

The primary exclusion applies to native row pairs, the fixed trim, complete triplets, one shared anonymous class chart and the six stated phase and carry settings. Every proof uses the necessary projection of the class containing 64. The deterministic follow-ups use their own declared geometry and menu. The tests leave other grouping rules, hidden changes at row edges and other cipher families open.

The unrestricted free-row phase projection proves existence of one binary membership. Its all-phase split proof applies to that membership only. The late full witnesses apply to the scored tails with free row states. Other memberships and exact full compatibility at raw cutoff 52 remain unresolved. The matched shuffle measures sensitivity within a finite planted cohort. All capped branches retain their UNKNOWN grades in their original budgets.

The selected outputs were binary count paths and three-class histories, all audited where reported as witnesses. The work produced no plaintext or key recovery candidate and used no owner recovery-gate credit.

## Next

Qualify an exact one-hot feasibility check for common-phase native-row trims on fresh synthetic packets before testing whether any full chart survives the raw-52 cutoff. Estimated 60–90 minutes.

WORK_SUMMARY id=W359 verdict=SIGNAL readable=no gate=none eye_data=yes minutes=57
