# W241 — Printed HYDRAULIC alphabet with Celestial Ruby phrases (Codex worker, GPT-6.2 Sol, 04:04:35–04:20:54 UTC)

## Result

The eight prescribed HYDRAULIC and Celestial Ruby settings yielded zero coherent Eye bodies. The eight settings using the inverse output lookup also yielded zero.
All 144 decoded bodies re-encrypted exactly. All 16 supplied-key controls recovered their complete planted text.
The best Eye language scores sat within all three matched controls. The atlas gave at most four aligned identical letters among 365 unique pairs.
With the literal phrases relaxed, the four tested 59-phase charts could satisfy at most four of the 18 atlas windows as exact copies at once.
The negative covers these literal settings and the stated copy and inventory assumptions. The Eye Messages remain unsolved.

## Test as fixed before running

Recorded at 2026-12-04T04:05:33Z, before opening the derived Eye rows or generating the controls.

- Use the W241 queue row, the source accounts F2257-4 and F2216-27/28, and the two exact W009 literals `ITISNEITHERWISENOR` and `ITISNEITHERRELIGIOUSNORWISETOJUDGETHATOFWHICHYOUKNOWNOTHING` (18 and 59 characters). F2257-4 supplies the printed primary example and F2216 supplies the provenance of the phrases. The 83-symbol combination is a new fixed adaptation.
- Let B be the W004 character order imported from `scripts/work/W060/solver.py`. Let H and R be stable deduplications of `HYDRAULIC` and `CELESTIALRUBY` respectively, each followed by characters of B that have not appeared. The primary pair is input H and output R. Also swap the two charts, independently reverse the key phrase, and cross both choices for each phrase. This gives eight settings. If I and O are the respective charts and G is the ascending array of the 83 body glyph values, form the output lookup `wire[j] = G[B.index(O[j])]`. The encrypted glyph for plaintext x at position t is `wire[(I.index(x) + I.index(key[t % len(key)])) % 83]`. Invert this exact rule. Carry no state or clock across panels. There are no fitted charts, keys or phases.
- Use `data/derived/trigrams.csv` in the canonical E1,W1,E2,W2,E3,W3,E4,W4,E5 order, dropping only raw index 0 from each panel as the queue preamble directs. Body cell 0 consumes key phase zero. Replay against `data/derived/messages.json`, reconstructing both triangle orientations and the original physical eye assignments independently. Restore the physically read raw index 0 as frame metadata during reconstruction.
- Run eight supplied-key plants, one per setting, with two distinct authored panels apiece in a single language (four EN and four FI overall). Each panel is longer than its key, and the first panel length is off the period so a carried clock fails at the second panel. Generate ciphertext from independent enumerated substitution rows, then require exact full plaintext recovery and ciphertext replay. Compare all eight settings' language scores on each plant as calibration. Check all 83 cells of every key-phase row by a separate inverse route.
- Train the two pinned models with `scripts/tier1_game_autokey_language_inspection.py` and the local PG7000 and PG5186 editions. Retain every original slot and use the scorer's floor and context reset on punctuation, digits and other out-of-language symbols. Average body scores with equal weight. For each packet take the maximum over eight settings and two fixed whole-packet languages. Run 99 null packets in packet-major then natural panel order using Python `random.Random(20261203241)`. Uniformly shuffle each interior and reject proposals with an adjacent double, holding both endpoint glyphs and the full histogram fixed per panel. Stop at 1,000 draws per panel, report any cap, and report the inclusive rank of the Eye maximum among 100 packet maxima. Use the score for diagnostics only.
- Compare all nine decoded 24-cell prefixes and the pairwise common-prefix lengths. Use P01–P18 coordinates from the published `notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md` table. Count exact aligned characters, aligned identical A–Z/ÅÄÖ letters, and within-window repeated-letter pairs retained in both decoded sides. Report both the table of overlapping windows and the deduplicated aligned-cell totals. These are descriptive diagnostics on published ciphertext-selected intervals. The atlas premise does not establish a plaintext copy.
- Read all 72 complete Eye bodies and the top-scoring null packet. SIGNAL requires one named setting with two coherent full bodies in English or Finnish, coherent continuation elsewhere and independent exact replay across all nine panels. An isolated word, a score rank or exact replay of a bijection is insufficient. Valid controls plus no setting meeting that rule yields NOTHING for the menu. A failed implementation control or capped trial is UNCLEAR. No fitted recovery gate is part of this item.
- Prior overlap checked in `notes/IDEAS.md` and `data/research-map.json`. [W009](WORK_W009.md) already tried these phrases and the treatise title with the single-chart reciprocal rule and a different shuffle. October 11 reciprocal-periodic crib work used different phases, short periods and derived keys. A58 was deferred before an Eye transform. The two fixed mixed charts and the 18/59-letter additive schedule distinguish W241 from those tests.

Owned paths are this note and `scripts/work/W241/`, `results/work/W241/` and `generated/work_W241/`. Inputs are the two derived Eye files, the two named Kalevala editions and their manifest, and the exact code, ledger and documentation paths cited here. The corpus module is a read-only reference/helper. Its normalizer rewrites derived files, so do not invoke its CLI.

Code pinned at 2026-12-04T04:07:55Z. `screen.py` SHA-256 `9d927991dc8fae3cc6a3036f23375efdf98c40423f9b03cc2793753cf08e5c65`. `replay.py` SHA-256 `2c5377f400d1fb8636be3f217f230c62dad51a81a2d0135e2994eb450cbc3c0d`.

### Follow-up 1 — Output lookup direction and structure-matched nulls

Fixed at 2026-12-04T04:09:00Z, after inspecting the primary menu and before computing the new settings or controls. The eight declared decodes were silent. A printed output list can be read across the row in either direction when paired with numeric glyph order. Test the other lookup convention once for each setting: `wire[j] = G[O.index(B[j])]`. The input chart, two phrases, swap/reversal choices, arithmetic and frame stay fixed. Verify the alternate lookup directly against the inverse of the original permutation, and verify all 16 setting tables have distinct phase-indexed inverse functions over the 1,027-cell packet frame. Run the same eight authored two-body control texts through newly encoded transposed ciphertexts, check all table cells and replay the nine physical panels independently. Read every new complete Eye body. Keep the primary results separate and apply the same literal readability rule.

Run two 99-packet control arms in packet order. The first uses `random.Random("20261203241:prefix24")` and the same rejection sampler with the first 24 body cells and the last body cell fixed and the exact per-panel histogram. The second uses `random.Random("20261203241:global-labels")`, applying a fresh uniformly shuffled copy of the sorted 83 glyph labels as one shared bijection for all nine panels in each packet. The second arm holds the entire nine-body equality structure, including the atlas patterns and literal cross-panel ties, with numeric labels anonymous. Report the inclusive upper-tail rank of the best language score over all 16 settings and both languages separately in each arm. On the relabelled packets also compare the largest number of aligned identical letters over all 16 settings on the same 365 unique atlas position pairs. Both comparisons are descriptive. Read all bodies of the language winner from each null arm.

Code pinned at 2026-12-04T04:09:50Z. `followup.py` SHA-256 `fed521cb6b9eda35c4da05767958462450570b1a43274578ea1c80e45fdca393`.

### Follow-up 2 — Necessary conditions with the phrase relaxed

Fixed at 2026-12-04T04:10:55Z. The named phrases and both directions gave no coherent text. To distinguish a wrong phrase from constraints on the 18- or 59-cell clock itself, allow any additive shift at each phase for the four previously tested wire charts. Run two necessary-condition measurements. Neither measurement chooses shifts, decodes the Eyes or searches for a new key.

- If atlas cells at clocks `x,y` really carried equal plaintext, their unpermuted output ranks must satisfy `rank(c[x]) - rank(c[y]) = shift[x % period] - shift[y % period] (mod 83)`. Check each of the 18 windows alone and the union of all distinct aligned cells. On each unordered phase pair, count the minimum discarded edges required for the demanded differences to agree. Check nonzero cycle sums using signed edge differences on a spanning forest. An exact contradictory edge or cycle rules out the stated full-copy premise for that chart and period. Also record chart-independent two-cell contradictions where a repeated phase equation forces a collision of distinct glyphs under any bijection. Do not assign absolute phase coordinates or infer equality from a surviving window. Earlier step 1057 found a different shared-translation obstruction via map noncommutation. This diagnostic gives period-specific witnesses and a discarded-edge lower bound at fixed coordinates, including when a single window suffices.
- An additive shift at a given phase translates the set of permitted plaintext ranks. For each phase, bound how many of the observed cells can land in the permitted set under any one shift, then sum the unavoidable out-of-set counts. Use uppercase A–Z/ÅÄÖ plus space and, separately, every W004 character accepted by the existing casefolding scorer. The bound permits a separate shift at every phase, with no prose syntax requirement. A positive count refutes an entirely in-set transcript under those chart and period assumptions. Compute the bound by scattering phase histogram weights across possible translations and independently by summing explicit intersections. The shared-key bound in `REPORT.md` used ordinary numeric coordinates. This check uses the four specific mixed wires and reports unavoidable cell counts for both periods.
- Before applying the certificates, check 240 tiny random phase graphs against complete shift enumeration over moduli 3, 5 and 7. Check 96 tiny weighted support problems against full joint shift enumeration. For each wire/period pair generate two fresh random starts and a 72-cell full-copy plant with a shared random phase table, plus a no-double histogram-preserving swap that edits the aligned right body, and a separate all-in-alphabet inventory plant. Check the exact-copy pass, the known edit's transcript disagreement, and the zero inventory bound. Report how many edited ciphertexts the conditions can reject. Use independent modular elimination for graph consistency and replay the contradictory cycle sums. This is a deterministic check of stated premises and does not confer recovery-gate credit.

Controls draw from `random.Random("20261203241:phase-conditions")` in the order tiny phase graphs, tiny weighted support problems, then eight full-size chart/period cases in inherited menu order with the reverse-phrase aliases removed. The retained alphabet plants use the smaller uppercase inventory, so both inventory bounds must be zero.

Code pinned at 2026-12-04T04:12:54Z. `conditions.py` SHA-256 `ea633941cc5c7f01c73895ca77caf640a12ebb5eebd2e849f87c5e1f0dc6ad5e`.

### Follow-up 3 — Joint capacity of the atlas-copy premise at period 59

Fixed at 2026-12-04T04:14:09Z. Follow-up 2 found that every atlas window is individually consistent for period 59 but the full union has a contradiction. Enumerate consistent subsets of the 18 windows for each of the four wire charts, retaining the exact maximum window count, the exact maximum number of distinct aligned cells covered by any consistent subset, all ties at both maxima, and pairwise conflicts. A subset survives only when all signed phase cycles close. Prune supersets only on certified inconsistency. Independently enumerate subset masks with pairwise modular-elimination filters and check surviving subsets again by modular elimination. Consistency concerns the equations alone and yields no implied plaintext or phase assignment.

Cross-check the subset search and both maxima on 48 tiny systems by directly enumerating all synthetic phase values. In four fresh 1,027-cell controls, use the same atlas geometry, assign the same plaintext rank to all linked positions, and add known affine-in-phase offsets before wiring. Require all 18 windows and 365 aligned pairs to survive, verified from the generated plaintext and by both checks. Apply four histogram-preserving, no-double swaps in atlas cells per control packet and report the resulting exact capacity without choosing a detection threshold. Draw the tiny systems, then the four clean/corrupt controls in inherited wire order from `random.Random("20261203241:atlas-subsets")`. Separately count pairwise window conflicts that hold for any additive shared clock and any bijective output naming using repeated absolute clock pairs. Report the resulting exact maximum clique in the pairwise compatibility graph strictly as an upper bound on the joint arbitrary-chart model.

Code pinned at 2026-12-04T04:16:03Z. `atlas_subsets.py` SHA-256 `a30650693c87059948d58edd5f2714cb6769e1725752071d316a9041215758b3`.

### Follow-up 4 — Literal key support with arbitrary output naming

Fixed at 2026-12-04T04:17:46Z. Reverse the relaxation from Follow-up 2. Keep the eight input-chart/phrase/direction settings and their exact shifts, and allow every bijective assignment of ciphertext glyphs to the 83 output ranks. Keep the body frame. For each of the 30- and 45-character inventories above, also test the same inventory plus the eleven ASCII marks `.,;:!?-'"()`. This tests whether omitting punctuation alone accounts for the strict-inventory obstruction. Glyph `g` assigned latent rank `r` incurs one violation per occurrence for which `(r - shift) mod 83` is outside the inventory. Build the loss counts from literal phase support and cross-check by directly testing each cell against all ranks.

Use three lower bounds for every bijection. The first charges the least frequent glyphs to the ranks unreachable by the literal key and the inventory. The second sums per-glyph minima followed by per-rank minima of the residual, and also checks the transposed order of subtraction. The third uses minima restricted to reachable ranks, then charges independent reachable-rank residual minima and the least distinct glyph penalties required by the unreachable ranks. Take the maximum of the bounds. A positive value certifies that a fully in-inventory decode is impossible with any fixed output naming under that literal setting. Compute no minimizing assignment or Eye plaintext. Verify the bounds against all output permutations in 96 synthetic problems of size 3, 5 or 7, and require zero for 32 fresh supplied-wire full-size plants, one per setting and inventory. Draw the tiny problems then the plants from `random.Random("20261203241:literal-support")`. This is a feasibility bound, so it has no statistical cutoff.

Code pinned at 2026-12-04T04:18:38Z. `literal_support.py` SHA-256 `dcf556f00a99ef461ef99a39eb9c04f5d9ae2c82067b3d9df177b1053abd5054`.

## What was run

One process at a time under Python 3.9.6. Run from the repository root with `python3 -B` followed by the script path. The primary invocation also set `PYTHONHASHSEED=0`.

| Script | UTC run on 2026-12-04 | Compute wall seconds | Receipt |
|---|---|---:|---|
| `scripts/work/W241/screen.py` | 04:08:04–04:08:11 | 6.758 | [Primary screen](../../results/work/W241/screen.json) |
| `scripts/work/W241/followup.py` | 04:10:02–04:10:21 | 17.719 | [Output lookup and matched nulls](../../results/work/W241/lookup_and_nulls.json) |
| `scripts/work/W241/conditions.py` | 04:13:02–04:13:05 | 2.878 | [Copy and inventory conditions](../../results/work/W241/phase_conditions.json) |
| `scripts/work/W241/atlas_subsets.py` | 04:16:13–04:16:35 | 21.848 | [Joint copy subsets](../../results/work/W241/atlas_subsets.json) |
| `scripts/work/W241/literal_support.py` | 04:18:48–04:18:52 | 3.838 | [Arbitrary output naming](../../results/work/W241/literal_support.json) |

The primary and transposed screens each produced 72 complete Eye bodies of lengths 98, 102, 117, 101, 136, 123, 118, 119 and 113. The eight-setting null menu ran on 99 packets, and the 16-setting menu ran on 99 packets in each of two additional arms, for 3,960 null setting-packets. Every score used both pinned languages. Each lookup direction recovered all 1,543 planted characters and ranked the supplied setting first in its own language in all eight plants. The independent substitution rows checked 25,564 phase-by-character cells per direction. The 16 Eye settings replayed 16,432 retained glyphs and reconstructed the physical rows with the omitted frame glyphs restored. A third check used the corpus geometry extractor and direct arithmetic on the saved transcripts. It matched the same 16,432 retained glyphs, verified all 18 original atlas equality patterns, and confirmed the input and code hashes recorded by the primary screen.

## Results

### Complete text and nulls

H is the HYDRAULIC chart and R is the CELESTIALRUBY chart. HR means H for plaintext and key indexing and R for emission. Values are equally weighted means of the nine body scores. Higher is better.

| Setting | Finnish | English | Floor slots / 1,027 |
|---|---:|---:|---:|
| 18 HR forward | −8.887347 | −8.945550 | 505 |
| 18 HR reverse | −8.665858 | −8.787158 | 477 |
| 18 RH forward | **−8.552591** | −8.803374 | 473 |
| 18 RH reverse | −8.574801 | −8.747134 | 463 |
| 59 HR forward | −8.689503 | −8.778687 | 477 |
| 59 HR reverse | −8.774734 | −8.921746 | 495 |
| 59 RH forward | −8.643214 | −8.805718 | 476 |
| 59 RH reverse | −8.691316 | −8.799308 | 478 |

I read all 144 complete Eye bodies and all nine bodies of the best language-scoring packet from each control arm. None gave a coherent Finnish or English body. The primary winner, the short forward literal with R as input and H as output, starts E1 with `@R.>ngXm2,`. The transposed long forward literal with the same chart roles scored −8.544554 and starts E1 with `@K.>ggXO2,`. The rest of both nine-body packets has the same mixture of scattered letters, punctuation and digits. See the full saved transcripts in the two screen receipts.

| Null | Settings × languages | Packet maxima at least the Eye maximum | Inclusive rank |
|---|---:|---:|---:|
| Fixed first and last glyphs, labelled histogram and no doubles | 8 × 2 | 29/99 | 0.30 |
| Fixed first 24 glyphs and last glyph, labelled histogram and no doubles | 16 × 2 | 80/99 | 0.81 |
| Same full equality structure under a global rank relabel | 16 × 2 | 67/99 | 0.68 |

The first shuffle arm accepted 891 panels in 3,356 proposals. The prefix-preserving arm accepted 891 in 2,547 proposals. The largest count for a panel was 30 in both arms. The independently calculated language scores agreed with the tabulated scorer on every Eye slot. Both language score comparisons and shape-preserving relabels were diagnostic.

### Prefixes and atlas

All settings preserve the 36 pairwise common-prefix lengths exactly because each reset phase uses the same bijection across panels. There are 18 pairs sharing 2 glyphs, 9 sharing 5, and 3 each sharing 9, 20 and 24. Across P01–P18, the 515 aligned-cell incidences cover 365 distinct pairs. The fixed menu yields 2–7 equal decoded characters and 0–4 equal decoded letters among the distinct pairs. The transposed menu yields 2–7 and 1–4, respectively. All 16 settings retain zero of the 78 within-window repeated-cipher-pair incidences as repeated letters on both sides. The highest aligned-letter count, four, is met or exceeded by 57/99 global relabel controls when each gets all 16 settings. Its inclusive tail rank is 0.58.

### Conditional limits with shifts relaxed

At period 18 all 18 atlas windows individually contradict an exact-copy premise for each fixed wire. Across the 365 distinct pairs the same-phase-pair counts force at least 202–206 discarded pairs, depending on the wire. At period 59 all 18 single windows pass the equality equations, but the union forces at least 55–56 discarded pairs. Both periods have a chart-independent two-cell contradiction across P01 and P07. E1[63] and E2[75] both have glyph 30, which forces the shifts at clocks 63 and 75 to agree if it is an exact copy. E3[63] and W4[75] have glyphs 58 and 66, which forces those same shifts to differ if that pair is an exact copy.

Every fixed period-59 wire yielded 122 contradictory window pairs and 61 compatible subsets including the empty subset. The four-window maxima are `P02/P12/P13/P14` and `P11/P12/P13/P14`. The unique-cell maximum comes from `P05/P11`, covering 58/365 distinct pairs. Using only direct conflicts at absolute clocks for an arbitrary common additive schedule and output chart finds two incompatible window pairs, P01/P07 and P11/P18. That graph gives the weaker upper bounds of 16 windows and 329 distinct pairs. The four clean copy controls reached 18/18 windows and 365/365 pairs. After four count-preserving swaps per packet the controls retained a maximum of 4–6 windows and 65–158 distinct pairs. The 240 tiny phase systems, 96 tiny inventory problems and 48 tiny subset problems all matched complete enumeration. All eight paired 72-cell plants passed before editing, and the consistency test detected five of their eight two-cell swaps. The eight separate inventory plants had a zero support bound as required.

Allowing a free shift per phase also forces at least 500–510 out-of-inventory cells at period 18 and 411–422 at period 59 for the 30-character uppercase plus space inventory. The corresponding bounds with the scorer's 45 supported characters are 327–341 and 231–239 of 1,027 cells. These depend on the fixed wire and impose no copy premise.

### Conditional limits with the output naming relaxed

With the exact key shifts and any bijective output naming, at least 262–285 of the 1,027 cells fall outside the 30-character inventory across the eight settings. The range is 124–145 for the scorer's 45 characters, 71–103 for the 41-character uppercase plus punctuation inventory, and 31–44 for the 56-character scorer plus punctuation inventory. All 32 supplied-wire controls permit zero violations. The bound was exact in 92 of 96 tiny exhaustive assignment checks and missed the exact minimum by one in the other four. These are lower bounds on character violations, with no readability threshold or selected assignment.

## Limits

The exact round trip follows from bijectivity and verifies the implementation and physical framing. The historical Friedman example and the Celestial Ruby wording supply the components of this experimental recipe. A connection between that recipe and the puzzle's authoring process remains unestablished. The Kalevala score has a floor penalty on punctuation and is a language proxy. Preserving endpoints or equality structure answers different conditional questions about the literal score. Atlas windows were selected on ciphertext equality patterns. Their treatment as exact plaintext copies is a premise in the certificates. The inventory bounds apply only to the explicitly defined character sets, and a wider plaintext inventory can evade them. No fitted Eye key, plaintext claim or recovery-gate result follows.

## Next

No further in-scope test remained after checking both lookup directions, two stronger nulls, and complementary constraints on the phase schedule and output naming. Further literal keys or a fitted chart would require a new candidate or recovery protocol. The five receipts total 1,223,838 bytes, with each below 1 MiB.

WORK_SUMMARY id=W241 verdict=NOTHING readable=no gate=none eye_data=yes minutes=16
