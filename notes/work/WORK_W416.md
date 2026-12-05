# W416 — Try the alternate snake verse against the fishing-net passage (Codex worker, GPT-6.2 Sol, 2026-12-05T11:14:27Z–2026-12-05T11:37:06Z UTC)

## Result

No Eye placement yielded a qualifying third-line prediction for both printed passages.
Removing the apostrophe forces a doubled glyph in the net passage. Preserving it fixes that problem, but neither first line fits anywhere under a stationary chart.
Separate periodic charts can fit both teaching legs in 969 settings. None fits both complete passages, even with separate alphabets on the two legs.
The result closes these wordings under the tested layouts and chart laws. Other source wordings and state rules remain open.

## Test as fixed before running

Fixed at 2026-12-05T11:15:54Z before scoring any Eye placement, calculating source forecast counts, or drawing controls.

Use the local Finnish Kalevala, runo XXVI lines 13154–13156 and XLVIII lines 21777–21779, as identified by F2253-22 in `notes/gather/GATHER_2253.md`. These lines begin `Sata silmeä maolla` and `satasilmä saa'akseni`, respectively. Keep NFC uppercase Finnish alphabet letters (A–Z, Å, Ä, Ö) and discard punctuation and whitespace. Encode a token as (letter, equals preceding retained letter on this printed line). Reset the repeat bit at the start of every line. Only lines 1 and 2 can teach the chart. The held-out lines are fixed by their print locations. The two exact source triples remain the only target.

Use the published P01–P18 core starts in `results/eye_passage_context_atlas_20261029/ATLAS.json`. Atlas coordinates are zero-based in the body after the initial carrier trigram is dropped, leaving the following 66. Rank values are the orthodox base-5 values 0–82. Read `data/derived/trigrams.csv` for the primary run and rebuild all values and triangle coordinates from `data/derived/messages.json` for replay. Use the natural panel order. On each leg independently choose either continuous lines or line 2 at the first native row-pair start strictly after line 1 starts and line 3 at the next start. An overlapping line, missing boundary, or overrun makes that row geometrically invalid. A line may cross a row-pair seam if it does not overlap another printed line. Include both roles of each atlas leg, for 18 × 2 × 4 = 144 declarations. Use the snake as the reference leg. Subtract the net-minus-snake shift modulo 83, forced by the first S, from all net ranks. This includes zero shifts without a second degree of freedom.

In fixed order (snake and then net, lines 1 and 2), bind tokens injectively to adjusted ranks. Reject any teacher collision in either direction. On both third lines count the tokens already taught, and predict their exact adjusted ranks using the frozen teacher chart. The third lines may add unused bindings only after scoring forecasts, and must remain jointly injective with no contradiction. A witness requires at least four correct taught positions on each third line and exact encoding of all six spans. Count the maximum number of physically disjoint witnesses, truncated at two, across the full menu. Disjoint means no shared used triangle in the same panel, including across layouts and leg assignments. A qualifying Eye result needs score two, at least 18/24 positive menu hits, at most 2/24 wrong-third menu hits, and inclusive whole-menu tail at most .05. Eye success also requires agreement with the independent replay. All other results fail the predeclared lead rule. If fewer than four positions per line are teachable, report the exact source ceiling.

Generate 24 positives with seed 41620261205, preserving the nine body lengths, native row starts, the geometry of the chosen atlas starts, the leading 66 and no adjacent repeated glyphs. Plant two disjoint placements when a disjoint pair exists, otherwise one and report the limitation. Cycle the eligible disjoint pairs, with a seeded shuffle, and choose a fresh shared injective chart and independently sampled second-leg shift for each planted witness. Constrain the random fill against repeats at the joins. A packet hits when every planted placement qualifies and the full-menu disjoint score is at least the number planted. Preserve the same teacher data and all placement lengths for 24 paired negative packets, testing independently permuted wrong third lines that force at least one changed taught token per leg. Count any hit anywhere in that packet's full 144-row menu as a negative hit. Positive controls match physical geometry, without imposing the Eye core glyph equality partitions on the planted text.

Run 399 whole-menu type permutations with seed 416225322. In each source line independently permute the distinct letters that occur there, replacing a letter type throughout that line. Keep initial S fixed in both first lines. Teacher sets of tagged types remain fixed because a permuted letter has the same repeat tag inventory within that line. On third lines restrict these permutations further to keep each tag's teacher exposure on both legs at every cell. Each shuffle keeps each line's normalized length, within-line token equality and adjacent repeat flags. Use the full 144-row menu per draw and (1 + number of null scores at least the Eye score) / 400. Identity draws and duplicate draws count. For paired wrong thirds use the same holdout restrictions, sampling until the necessary taught changes occur (cap 1,000 per leg and treat an unconstructible control as a calibration failure).

Independently identify the runo headings and printed starts, reconstruct the physical triangles and body row boundaries, and use pairwise equality comparisons in place of chart insertion. Compare geometry, forced offsets, all binding decisions and forecast counts on Eyes and controls, plus every null-menu score. Re-encode and verify any witness. No uncribbed inference or recovery-gate claim.

Targeted searches in `notes/IDEAS.md` and `data/research-map.json` found the metre/segmentation idea I2253-1, the gathering motif note, and earlier full-body one-character and variable-unit Kalevala comparisons. [W399](WORK_W399.md) screened a different snake head with an untagged chart and used no third-line holdout. Its primary screen already found a first-stem shift contradiction on the 68 eligible old placements. W416 tests the other attested wording, line-local doubled-letter tags, native row-pair placements and an independent printed third line. The run reuses W399's CSV/atlas conventions and chart mechanics, with exact source and framing checks specific to W416.

Owned paths are this note, `scripts/work/W416/`, `results/work/W416/` and `generated/work_W416/`. The only Eye inputs are the two named derived carriers and the named atlas. Prior-work reads are exact named files. `scripts/corpus.py` documents the derived data but writes outside those paths when run as a command, so the two-carrier check will be read-only.

The first attempt at 2026-12-05T11:17:51Z reached the planted-control constructor and exhausted its 1,000 redraws before writing any result. The source-only diagnostic explains it. Removing the apostrophe in `saa'akseni` gives `SAAAKSENI`, with consecutive identical `(A,1)` tokens. Every legal chart therefore has a consecutive equal-rank pair in net line 1. No no-double positive exists, at any geometry or shift. The original Eye menu, null and success rule are preserved. For matcher verification only, the recorded necessary relaxation is to allow a repeat exactly when two consecutive pinned tokens in the same planted line are identical. Use the same seeds, geometry, sample counts and 24 wrong thirds; label these positives geometry-matched calibration, with the original no-double positive arm infeasible.

### Follow-up 1 — Preserve the apostrophe as a repeat break and release the starts

Fixed at 2026-12-05T11:20:20Z after the primary replay and before scoring this variant.

Use the same six printed lines and let the one apostrophe in `saa'akseni` reset comparison with the preceding letter, without emitting a cell. It changes just the third A's tag from 1 to 0. Keep all other letter rules, including line resets. This is a fixed orthographic test, with no free state. First scan each book's first line, by itself, at all in-bounds starts in the nine body sequences. Require the exact within-line tagged-token equality partition even with completely arbitrary glyph naming and before any teacher or shift is inferred. Also count available starts that preserve all same-token equalities under a non-injective chart. Report the first failing positions and largest compatible prefix for each book. No first-line candidate in this entire superset would rule out every start and second/third-line layout under the frozen first-line law.

For the paired test allow each leg to begin independently anywhere in its registered core interval (left inclusive, right exclusive), and use the same two independent line layouts. The first line may end outside the core if there is body room. Keep both leg assignments, modulus 83 and the initial-S shift. Apply the entire primary teacher-and-continuation test. Use exact solo teacher compatibility as a lossless filter before trying joins; keep the logical and geometrically available menu sizes. The first-line census is a diagnostic on the larger superset and does not expand the set of allowable paired witnesses. Apply the same two disjoint witnesses and four forecasts per line.

Repeat 24 positive and 24 wrong-third calibrations with fresh seed 41620261206 on the original seed geometry pairs at the original anchors, using the apostrophe variant. Score them over the enlarged selector, require at least 18/24 positive hits and at most 2/24 wrong-third hits. Positives now must be exactly no-double, including the fill and all joins. For the second null, use 399 endpoint-fixed Euler trails per nine-body set (seed 416225323), with a separately shuffled multiset of outgoing edges for every vertex in each body and deterministic Hierholzer traversal. Verify every body length, first/last rank and directed transition multiplicity. Score the same enlarged menu for each whole surrogate, with the original atlas coordinates. This is a conditional transition-matched reference that need not preserve the atlas equality patterns or sample Euler trails uniformly. Report the inclusive tail and require at most .05 to call a lead, with no regrading of the primary test. Independently retag rendered lines, compare all first-line binding decisions, expanded geometries, control and surrogate carrier signatures, and every surviving join and score. There is no uncribbed inference.

### Follow-up 2 — Lower-bound the number of source changes needed

Fixed at 2026-12-05T11:22:59Z after the apostrophe replay and before calculating any edit bounds.

Use the apostrophe-aware source from Follow-up 1. For a single first line at every in-bounds Eye body start, and the two teaching lines at every geometrically possible core start and layout in Follow-up 1, form an incidence table. Its (source tag, physical rank) entry is the number of cells that would be kept by that binding. Maximize the number kept under an injective chart, allowing arbitrary names separately on each leg. Also calculate the relaxed maximum with no injectivity constraint, while still requiring one rank per token. For the paired atlas menu, sum the two optimistic independent losses at each geometrically available declaration. Compute teacher bounds without inspecting or predicting the third line. Report exact minimum and extrema over each frozen menu, the least-loss geometry, and the constraint gap. Do not select or report an edited text.

Keep lengths, printed boundaries and apostrophe position fixed. Changing one retained source character can alter its own token and at most the tag on its successor. An injective chart for an edited source would also be a candidate chart on all unaltered tagged cells. Therefore the minimum fixed-token mismatch count divided by two and rounded up is a lower bound on source-character substitutions. Apply the rounding per leg before combining leg lower bounds. The single-line bound grants arbitrary starts and arbitrary names, so it remains necessary for all original row-aware geometries. This is a finite combinatorial bound, with no tail probability or new statistical lead rule. Rebuild incidence weights from the physical carriers and independently solve the assignment on connected components of the positive-weight graph. Include deterministic toy controls checked by brute force, positive charts and one-cell mutated controls. Any disagreement leaves that bound UNKNOWN.

### Follow-up 3 — Test repeat tags under a reversible periodic chart

Fixed at 2026-12-05T11:25:24Z after the edit-bound replay and before scoring any phase chart.

Use the apostrophe-aware tags and the 2,955 physically available paired placements of Follow-up 1. This tests whether a one-letter tag can work once a small positional state is declared. Use an injective table separately in each phase, shared between both legs after the same constant rank shift forced by the first S; both legs start at phase zero. Examine three fixed clocks: the physical distance from first cell (including any native-layout gaps), the serial position in the concatenated printed lines (ignoring gaps), and the position within the printed line (reset to zero for each line). For each clock, take every integer period from one through one larger than the largest offset across the frozen geometry menu. Beyond that period no modulus wrap is possible and all larger periods are identical. No extra initial phases or periods selected from the Eye result.

A source-only sift keeps a placement/clock/period only when at least four third-line cells on each leg share both tagged token and phase with a teaching cell on either leg. Fit phase charts on the four teaching lines. Holdout cells must all be consistent and at least four on each leg must exactly equal the frozen chart's predictions. A successful declaration must have two physically disjoint witnesses at the same clock law and period. The statistic is the maximum disjoint score capped at two over the entire phase menu. Report separately the geometry, source, individual teacher, shared teacher and continuation stages. Use 399 fresh endpoint-fixed Euler twins (seed 416225324) and the same inclusive .05 threshold, alongside the prior source-shuffle and Euler results for the earlier declarations. Null and Eye selectors use identical settings.

For controls, use seed 41620261208 and 24 positive packets, balanced with eight per clock where available. Select two disjoint placements at the same supported clock and period using seeded traversal, drawing legal phase charts and shifts, and keep lengths, row pair geometry, opening 66 and no doubles. Exclude source-forced doubles from the plant design only. In each paired negative, corrupt the first previously taught holdout rank on both legs of both planted witnesses, keeping no doubles and all teacher data. A positive hits only if both plants are recovered at the supplied placements, period and clock. A negative hits if there is any qualifying witness anywhere in the whole menu. Require 18/24 positives and at most 2/24 negatives, together with the disjoint Eye and null rules. Independently rebuild the source sieve and role/clock geometry, verify long-period aliases via clock differences, and reproduce teacher and continuation decisions, planted round trips and null scores. Freeze a 15-minute compute ceiling per implementation. Any unresolved settings are UNKNOWN. No additional spelling, chart or period parameters may be fitted after this search.

### Follow-up 4 — Separate a failed shared shift from failed individual continuations

Fixed at 2026-12-05T11:30:37Z after the main phase run and before reading any negative-packet witness or testing free phase shifts.

The phase screen found 969 Eye settings with two separate teacher fits and no shared-chart teacher fit. On exactly those settings, first require two complete independently named phase charts on all six printed lines. Then allow a distinct rank shift modulo 83 for each phase, still requiring a shared injective chart within that phase. Determine every legal displacement from the four teaching lines alone. A token already seen on its own leg can be forecast locally; a token only seen on the opposite leg counts only when the displacement of its phase is forced by the teachers. Require at least four exact forecasts per third line and an exactly re-encodable completion. Keep the same disjoint score by clock and period. The source sift and independent-teacher test from Follow-up 3 are necessary conditions for this larger scope. If it yields zero, no additional null is needed for the exact zero census. A survivor will be registered as compatibility only until a future frozen replication rule runs a fresh whole menu. There is no new statistical claim from this diagnostic.

Calibrate the shift calculation on all 48 supplied phase-chart positives from Follow-up 3 and exhaustively brute-force small phase translation examples with modulus 3 and 5, plus seeded witness-derived cases that have varying rather than common displacements across phases. Independently solve the rank-shift step by subtracting all token-forced candidate offsets and all forbidden offsets for unequal tokens, and check the same chart re-encodes any survivor. For the five prior negative packets with a hit, audit whether their original witness settings survived, whether a hit used a different period, clock or geometry, whether the held-out spans physically intersected any modified rank, and whether one or two disjoint witnesses survived. This trace only explains the existing calibration and does not change it.

### Follow-up 5 — Let each native row pair use its own chart

Fixed at 2026-12-05T11:32:59Z after the transport diagnostic and before scoring native-state charts. This tests the one physical state the three modular clocks do not express. Group cells either by physical row-pair number alone or by the pair and native up/down orientation. Allow arbitrary chart names independently on both legs and in every group. Check both the strict and apostrophe-aware printed sources and every first-line start in every Eye body, then all six lines on the 2,955 expanded paired geometries. Check both injective and many-to-one binding, preserving the deterministic token-to-rank requirement in either case. For any independently compatible full placement, count teacher-only forecast opportunities from the groups used on its own leg. Also give the optimistic upper bound when opposite same-relative-row teachers can contribute, aligning the first row and optionally the first triangle orientation. These checks are necessary conditions for a shared native-state model. Compatibility or forecast capacity alone earns no lead. This is a finite geometry bound with no p-value.

Calibrate grouping and the local consistency checks with 24 paired geometry-matched controls per native-state law, retaining physical row pairs, orientations and no doubles and planted independently from the apostrophe-aware source (seed 41620261210). Prefer geometries where the rows physically separate at least one repeated token. Verify all charts and test a change to one rank at a repeated token in each packet, preserving no doubles. Rebuild physical row assignments and local binding decisions independently with first-occurrence partitions and forward-only equality checks.

## What was run

Python 3.9.6 and its standard library from the repository root. Run the modules as `python3 -B -m scripts.work.W416.<module>`. The compiler command in `scripts/corpus.py` was not run because it writes the derived inputs. The independent physical audit rebuilt all 1,036 triangles from the ragged native rows, verified every digit, coordinate, shape and value against the saved trigrams, and left 1,027 body cells. Modulus 83 and the carrier/body indexing convention were common to every run.

| Test | Main module and runtime | Replay module and runtime | Compact receipts |
| --- | --- | --- | --- |
| Frozen primary | `screen`, 0.928 s | `replay`, 1.368 s | [Primary](../../results/work/W416/PRIMARY.json) · [Replay](../../results/work/W416/REPLAY.json) |
| Apostrophe-aware and released starts | `release`, 3.042 s | `release_replay`, 7.247 s | [Apostrophe](../../results/work/W416/APOSTROPHE.json) · [Replay](../../results/work/W416/APOSTROPHE_REPLAY.json) |
| Edit bound | `edit_bound`, 1.038 s | `edit_replay`, 1.582 s | [Bound](../../results/work/W416/EDIT_BOUND.json) · [Replay](../../results/work/W416/EDIT_REPLAY.json) |
| Periodic phase charts | `phase`, 132.206 s | `phase_replay`, 352.415 s | [Phase](../../results/work/W416/PHASE.json) · [Replay](../../results/work/W416/PHASE_REPLAY.json) |
| Varying phase shifts | `transport`, 7.706 s | Difference domains and equality-partition checks in `transport` | [Transport](../../results/work/W416/TRANSPORT.json) |
| Native row state | `native`, 30.323 s | Independent coordinates and local partitions in `native` | [Native](../../results/work/W416/NATIVE.json) |

Each generating module records the byte lengths and SHA-256 digests of its own regenerable controls and null packets. The replays read those generated packets. The untracked bulk packets were removed after their hashes and replay results were verified. Run the corresponding generating module before its replay to reconstruct them. The scripts do not move, edit or hash private fixtures or historical answers. No recovery gate or uncribbed inference was run.

## Results

The printed source lines, with punctuation omitted here as in the main normalization, are:

| Runo | First teaching line | Second teaching line | Holdout |
| --- | --- | --- | --- |
| XXVI | SATASILMEÄMAOLLA | TUHATKIELTÄKÄÄRMEHELLÄ | SILMÄTSEULANSUURUHISET |
| XLVIII | SATASILMÄSAAAKSENI | KALANKURJANTAPPAJAKSI | KATALANKAOTTAJAKSI |

The snake third line has 21 of 22 and the net third line 17 of 18 source-side forecast opportunities. The two untaught tokens are the repeated U in the snake holdout and the repeated T in the net holdout. The problem is compatibility, not the four-cell requirement. In the strict net teacher, its first line has identical tagged tokens at zero-based positions 11 and 12 (the second and third A's in `SAAAKSENI`). A deterministic chart of that token alone demands an equal adjacent rank pair, regardless of chart injectivity, the constant shift, or row layout. The physical replay found zero equal-adjacent pairs in the nine Eye bodies.

### Frozen test and apostrophe rescue

| Quantity | Frozen primary | Follow-up 1 with apostrophe break |
| --- | ---: | ---: |
| Paired menu before body/row limits | 144 | 119,000 |
| Physically available paired placements | 16 | 2,955 |
| Shared teacher fits | 0 | 0 |
| Third-line witnesses | 0 | 0 |
| Positive geometry packets | 24/24 with the forced adjacent pair | 24/24 strictly no-double |
| Wrong-third packets scoring any witness | 0/24 | 0/24 |
| Whole-menu null scores of zero | 399/399 type permutations | 399/399 Euler twins |
| Inclusive tail | 400/400 | 400/400 |

The 16 primary available placements come from P03 and P18 with both role assignments and all four layout combinations. All fail at the fourth snake cell because the A at position 2 requires the same rank as the A at position 4 (one-based). Their unshifted snake rank pairs are 21/0 and 40/78 at P03, then 27/17 and 12/5 at P18. No net-leg choice or shift can repair that same-leg conflict. The 24 reference plants contain 48 intentional doubles, one per supplied two-leg witness, and no incidental doubles. The primary replay checked 64,512 declaration records and verified every selected plant chart exactly. All 399 shuffled sources were distinct and kept both the structural obstruction and the teacher opportunities. Their unit tail therefore offers no discrimination beyond the exact obstruction.

With the apostrophe kept as a reset, all 48 planted witnesses are no-double and re-encode. Neither individual first line fits anywhere in the Eyes, even allowing a non-injective chart. There are 0/892 full snake fits and 0/874 full net fits, and the maximum compatible prefix is four cells for each. Both heads begin `SATAS`, which requires the second and fourth ranks to agree and the first and fifth ranks to agree. Of the 991 physical five-cell windows, 5 satisfy the middle equality and 26 satisfy the endpoint equality. None satisfy both. This certificate needs no atlas coordinates, numerical rank order, injectivity, seam choice or cross-leg shift. All 399 transition-matched substitutes were distinct and replayed the exact endpoints, histograms and directed transition counts. Neither test yielded any Eye output to read. [Primary replay](../../results/work/W416/REPLAY.json) · [Apostrophe replay](../../results/work/W416/APOSTROPHE_REPLAY.json)

### Edit bound

| Scope | Injective tagged mismatches, min–max | Non-injective tagged mismatches, min–max |
| --- | ---: | ---: |
| Snake first line, any Eye start | 4–8 | 4–6 |
| Net first line, any Eye start | 5–10 | 5–7 |
| Snake two teaching lines, core starts | 21–24 | 21–23 |
| Net two teaching lines, core starts | 20–25 | 20–23 |
| Two legs jointly, allowing separate charts | 42–48 | 42–46 |

For the first line alone these minima require at least two retained-character substitutions on the snake leg or three on the net leg. For both teaching lines in a paired placement, the least optimistic rounded lower bound is 21 substitutions across the two legs. The tied-bound example in the receipt is P18 reversed, E5 body start 32 and W4 body start 41, with both layouts contiguous. It loses at least 22 and 20 tagged cells respectively under independent injective charts. This is a lower bound, with no claimed edited reading. The replay solved 1,766 first-line windows, 260 teacher geometries and 2,955 paired geometries. It also checked 256 exhaustive small assignments and 96 planted or single-mutated assignments. [Edit bound](../../results/work/W416/EDIT_BOUND.json) · [Replay](../../results/work/W416/EDIT_REPLAY.json)

### Periodic charts

| Clock | Highest period needed | Geometry/period settings with four source forecasts per leg | Settings with two independent teaching fits | Shared teacher fits |
| --- | ---: | ---: | ---: | ---: |
| Physical offset | 71 | 57,817 | 916 | 0 |
| Printed offset | 60 | 56,145 | 53 | 0 |
| Printed line reset | 22 | 65,010 | 0 | 0 |

The periodic census covered 452,115 logical settings. The source sift retained 178,972, including 969 with two independent teaching fits on the Eyes. None shared a teacher chart at the forced constant shift. All 24 supplied phase plants passed. Five of 24 corrupted packets scored a witness, including four with two disjoint witnesses, exceeding the frozen maximum of two packets. All 35 corrupted-packet hits used a planted geometry but changed the period or clock. Each used both altered cells as untaught holdout cells, so those cells no longer constrained its forecasts. All 399 Euler nulls scored zero, with inclusive tail 400/400. The exact zero on the Eyes and the control failure apply to this selector as declared. [Phase census](../../results/work/W416/PHASE.json) · [Negative-witness audit](../../results/work/W416/TRANSPORT.json)

Separate rank shifts per phase permit shared teachers in 949 of the 969 settings. None of the 969 has compatible complete independent legs, so even unrestricted relative glyph names inside each tested phase cannot rescue the two continuations. All 48 supplied phase witnesses still re-encoded with varying shifts permitted, and 39 had at least four teacher-identified forecasts per leg under the weaker transport assumption. Two independent shift calculations agreed on 1,130 exhaustive tiny domains and 128 seeded varying-shift controls. [Transport](../../results/work/W416/TRANSPORT.json)

### Native row state

With an arbitrary chart per physical row pair, or per row pair and up/down orientation, neither printed first line fits at any of the 892 snake or 874 net starts under either apostrophe treatment. Even when different tagged tokens could share ranks inside a group, all four version-by-state combinations still had zero full first-line or paired teacher fits. The maximum compatible first-line prefix in the loosest grouping was 11 for the snake and 17 of 18 for the strict net. All 48 no-double geometry controls fit, and changing one previously repeated token's rank broke each control. [Native chart census](../../results/work/W416/NATIVE.json)

## Limits

The deterministic contradictions apply to the specified printed wording and a chart that uses just the immediate-repeat tag, with either stated apostrophe treatment. The edit argument fixes line lengths and printing boundaries and grants independent arbitrary glyph names, so its lower bound also holds when one fixed relative shift is required. It does not bound the number of insertions, deletions or layout changes that a different source would need. The randomization tails are descriptive for these conditional menus. They do not measure the probability of a Kalevala origin or rule out other ciphers or spellings. The periodic scope uses synchronous phase zero, the three defined clocks and the four-forecast criterion. More general state transitions, dropped source material and other cryptographic families remain UNKNOWN.

## Next

A separately attested wording that changes the five-cell recurrence would permit a new source test with the same holdout design. About 30 minutes once such a wording is identified.

This item finished below its target duration because every exact test and replay completed, including the independent-chart envelope and the native-state controls. Further parameter changes within those envelopes cannot produce a full fit. A different wording or state law would constitute a new hypothesis.

WORK_SUMMARY id=W416 verdict=NOTHING readable=no gate=none eye_data=yes minutes=23
