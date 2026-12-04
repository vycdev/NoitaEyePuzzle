# W206 — Compare edited prose with a template-only generator (Codex worker, GPT-6.2 Sol, 2026-12-04 00:03:00–00:36:07 UTC)

## Result

The edited verse and glyph-shuffled controls shared the same openings, atlas cores, body lengths and exact per-body glyph counts.
The raw classifier made 11–15 correct decisions out of 24 per held-out language and arm, below the required 18.
Subtracting the supplied clock revealed short literal repeats in verse beyond what adjacent source transitions explained. Matching trigrams removed most of that separation.
The prose transfer passed the adjacent-transition comparison in Finnish and missed it in English.
Exact-space word shuffles moved too few ranks to qualify their result. The Eye feature vector stayed unopened. The source of the Eye passages remains unresolved.

## Test as fixed before running

Protocol fixed at 2026-12-04T00:04:49Z. Use the published body lengths 98, 102, 117, 101, 136, 123, 118, 119, 113 in E1,W1,E2,W2,E3,W3,E4,W4,E5 order. Body coordinates exclude the nine values[0] frame glyphs. Protect [0,24) and the union of both endpoints of all 18 rows of the published atlas. Copy the canonical glyphs at those sites exactly and leave every body at its original length. Verify canonical values against indexed triples in the two allowed derived files. Read glyphs outside the conditioning mask for feature scoring only after the calibration decision permits it. The opening tree, copy geometry and conditioned values carry no independent evidence for either arm.

The prior ledger and map search found I2261-1/-20 and the related-text models. The October 25 models compared opening-conditioned natural roots and stateful output summaries. W084 proposed independent nonlexical slots and a reusable tail bank, then checked late between-body isomorphs with an exact-histogram control. W206 fixes the actual opening and atlas core cells in both arms and tests new within-body short-range summaries with an order-preserving source arm. [Ideas](../IDEAS.md) · [Gather](../gather/GATHER_2261.md#ideas) · [W084](WORK_W084.md) · [Related-text models](../RELATED_TEXT_MODELS_20261025.md) · [Atlas](../EYE_PASSAGE_CONTEXT_ATLAS_20261029.md)

- Use the pinned local Gutenberg editions 5186 and 7000. Use only the 50 verse runes in each, removing headings, English rune titles and back matter. Normalize to NFC uppercase A–Z plus a single space between letter runs, adding Å/Ä/Ö in Finnish. Tile each rune from the beginning with disjoint 136-character blocks, leaving its incomplete terminal block unused. For each edition shuffle the tile inventory separately in runes I–XXV and XXVI–L. Use the first 216 from each shuffle, nine per packet in body order. Choose one uniform offset inside each tile for the exact body length. This gives 24 training and 24 held-out packets per edition with no source-window overlap or rune leakage between halves. Seeds use Python Random initialized by the string W206:base:<EN or FI>:<role>, with roles train/hold for tile/offset selection and independent per-packet streams for rank proposals and null shuffles.
- In each edited-order proposal, draw an independent uniform injective image of the 27/30 source symbols into 0–82 for each body. Choose 2 floor(0.08 u / 2) distinct unprotected indices uniformly, where u is that body's unprotected count, and swap the source symbols in successive pairs before encoding. A swap between equal symbols is retained as a proposal. Encode each unprotected source symbol at zero-based index i as (rank + i) mod 83, leave all source positions on their original clock and overwrite protected sites with canonical glyphs. Require no adjacent doubles in any body, including every protected boundary, and body-union support 0–82. Redraw ranks and swaps for that packet's fixed source windows until accepted.
- Freeze the accepted edited packet's unprotected glyph multiset separately for each body. Uniformly permute every unprotected cell of that body, including across separated free runs, and reject doubles over the complete body. Use the first valid draw per body. Independent rejection by body is exact for the product of uniform legal body shuffles. Protected choices and body histograms are identical, so full support transfers. Count parent proposals plus null rounds (one shuffle for each body still unresolved) against 1,024 attempts per packet. Record caps without replacements. All 48 complete matched pairs per edition are required.
- The 12-coordinate menu is seven counts of within-body glyph equality at lags 2 through 8 (both endpoints unprotected, fixed body clock) and five counts of within-body nonliteral relabelled repeat pairs at widths 6 through 10. For each width both windows must be wholly unprotected, nonoverlapping, have identical equality partitions with at least one repeated glyph, and carry different literal strings. Count each pair of start addresses once. Aggregate raw counts across the nine bodies. Record the observed min–max feature and distance ranges by edition and arm, with training and held-out intervals separately. Also record exposures and acceptance or failure rates.
- For each edition freeze two componentwise training medians and one componentwise pooled training MAD about the pooled median, floored at one raw count per coordinate. Distance is the sum of absolute coordinate deviations from the arm median divided by that scale. The arm is closer only on a strict distance win. Require at least 18/24 strict correct decisions in **each arm of each edition**. A tie is a failure for the relevant class. Any cap, unmatched marginal, failed independent replay or missed separation threshold leaves the Eye comparison UNCLEAR and blocks the canonical feature score. This is a structural calibration rather than a key-recovery gate.
- If calibrated, score the canonical vector only once and apply the two frozen fits. The primary directed comparison is the maximum over the two editions of (distance to template minus distance to edited). For the Eye null use 399 whole packets obtained by the same uniform no-double, body-histogram-preserving shuffle of the canonical unprotected cells, 1,024 rounds per packet and independent W206:base:eye-null:<0–398> streams. Protected material stays fixed. Use the inclusive upper tail with plus one and recompute the two-edition maximum on each null. A positive maximum with p ≤ .05 is an Eye order lead against this conditional shuffle, and a closer fit is an edited-model compatibility statement only with reference to the predeclared population ranges. A completed nonsignificant Eye result closes this comparison only. An incomplete null leaves the result UNCLEAR. No decryptions or language identification will be attempted.
- Independently replay the calibration-relevant features with direct pair counting and brute-force window comparison for one fixed packet per edition and arm. Independently validate the mask, exact parent encryption, no-double and full-support checks, and pair histograms for all accepted packets. Verify the decision and, if opened, replay the canonical vector from the independently parsed CSV. Own only this note and the W206 script, compact results and generated directories.

### Follow-up 1 — Separate source order from the encoding clock

Fixed at 2026-12-04T00:09:28Z after primary calibration. Keep the primary Eye comparison closed regardless of this follow-up. Use the next 216 tiles in each of the same four source shuffles (indices 216–431), selecting offsets and keys through new W206:clock streams. Keep the 24/24 split, 8% swap rule, fixed cells, body clock, admissibility and per-stage cap of 1,024. For each accepted parent generate one after-encoding shuffle as before and one stronger control by uniformly permuting the unprotected source ranks before re-applying the same clock to each body. Hold each source-rank multiset and the rank image fixed in that arm. Its ciphertext histogram is free to change. Reject doubles using the whole body including fixed boundaries, then reject incomplete packet-union support. The first valid product sample conditional on full support is the source-rank null. Count total attempted rounds per packet and any caps.

The menu crosses two controls (shuffle before/after encoding) with two representations (glyphs as observed / fixed inverse clock subtraction). Independently fit the same 12-coordinate rule for each of the four contrasts, per edition, with exact comparisons. Qualification in a cell requires 18/24 correct strict wins for both arms in both editions. Compare the raw and inverse-clock results against the before-encoding shuffle to test whether separation survives source-rank matching. Treat any advantage against the after-encoding shuffle alone as potentially due to mismatched inverse-clock histograms. Report distinct rank counts and finite source/cipher histogram differences. Verify all features independently and the match appropriate to each arm. No follow-up result authorizes target scoring.


### Follow-up 2 — Preserve adjacent source transitions

Fixed at 2026-12-04T00:11:39Z after the clock comparison. Its source-rank-matched contrast passed only after subtracting the clock. Test whether that separation requires any structure beyond adjacent source transitions. Use the next 288 tiles per split (indices 432–719), 32 training and 32 held-out packets per edition and W206:transitions streams. Keep the same edited parents and a 1,024-proposal cap to generate each parent. In every contiguous unprotected run, shuffle the ranks uniformly among strings with the same endpoints and directed adjacent-pair multiplicities. Sample an edge-labelled Euler trail by a uniform last-exit arborescence and random outgoing-edge orders. The endpoints and within-run transition counts preserve exactly the expanded no-double constraints for the same +i encoder. Reject entire packets missing any glyph and retry up to 1,024 proposals. Preserve the source-rank multiset in every run. Do not match the output glyph histogram in this arm.

Score the two fixed 12-coordinate menus (raw and inverse clock) separately with the same trained median/MAD distance. The distinction beyond adjacency qualifies only with at least 24/32 strict wins for each arm in both editions in the same representation. Require at least 28/32 held-out control packets per edition to change at least 112 of the 448 free ranks (25%) for a persuasive negative. A capped sample or immovable control is unpowered. Enumerate small rank-word fibers independently, count real fiber sizes by the directed Matrix Tree formula, and independently replay all feature vectors and every preserved edge count. Report raw/inverse differences and support rejections. This experiment uses synthetic order only and keeps primary Eye scoring closed.


### Follow-up 3 — Test short literal recurrence within the same transition fiber

Fixed at 2026-12-04T00:14:19Z after the adjacency contrast missed its threshold. The 12-coordinate distances pooled packets with different underlying sequence constraints. Compare each new source directly to its own matched fiber, with an explicit positive and a pseudo-parent false-positive control. Use tiles 720–1007 of the held-out rune shuffles, 32 new packets per edition and W206:literal streams. Retain the same 8% edit budget, parents, frame, lengths, fixed cells, acceptance and Euler sampler. Generate 200 independent legal Euler shuffles for each parent, using one as the pseudo-parent and the other 199 as the common reference. Each draw uses at most 1,024 support-rejection proposals. Keep the primary Eye readout closed.

The frozen statistic is the sum of within-body nonoverlapping exact repeat address pairs at widths 3, 4 and 5, with every site in both windows unprotected. Score raw glyphs and inverse-clock ranks separately. For the authentic and pseudo-parent streams use the inclusive upper rank against the 199 references, including one for the candidate. A packet hits at p ≤ .025, accounting for the two representations. A representation qualifies at ≥24/32 authentic hits and ≤2/32 pseudo-parent hits in both editions. Report the three separate width counts descriptively. A cap leaves its packet UNKNOWN and disables qualification. Independently validate the exact graph condition and scoring over all reference draws, and independently reconstruct all inclusive ranks. Keep the two-edition conclusion synthetic even if powered.


### Follow-up 4 — Test the original raw summaries against each packet's own glyph inventory

Fixed at 2026-12-04T00:17:11Z. A population-median classifier can miss a difference that appears only after conditioning on an individual packet's exact histogram. Keep the primary decision unchanged. Use tiles 1008–1295 of the held-out rune shuffles and W206:conditional streams to generate 32 fresh synthetic edited packets per edition. Match canonical protected cells, lengths and acceptance as before. For each packet draw 264 independent exact histogram- and no-double-matched raw shuffles. Use the first 64 as the independent fitting sample, the next as the pseudo-parent and the last 199 as the common reference. Each draw uses at most 1,024 rejection rounds. Preserve whole-packet support by matching each body histogram.

Retain the original 12 raw coordinates and compute two scores from the 64 fitting shuffles. Use summed absolute MAD-scaled deviations over all coordinates and summed signed excess over the five repeat-pair counts, with the same one-count scale floor. Test each candidate with its inclusive upper rank against the 199 independent reference samples. A hit is p ≤ .025, accounting for the two scores. Require ≥24/32 edited hits and ≤2/32 pseudo-parent hits in both editions in the same score. Any cap leaves the comparison unqualified. Replay the original 12 coordinates, physical constraints, per-body counts and ranks independently on the complete fitted and reference samples. Use synthetic data only. This asks what was lost by pooling exact-histogram comparisons and keeps the original Eye result unopened.


### Follow-up 5 — Condition on source trigrams as the stronger counter-hypothesis

Fixed at 2026-12-04T00:19:10Z after literal repeats passed on inverse-clock ranks against adjacent-transition controls. Draw 32 new edited packets per edition from held-out tiles 1296–1583 using W206:trigrams streams. In each unprotected run hold the first and last rank pair fixed, and uniformly permute the directed edges of its rank-pair graph. This preserves the rank multiset, adjacent-pair and trigram multisets in that run. Sample an edge-labelled Euler trail as before and reject full-support failures. Length-one runs are fixed. Use 1,024 attempts per draw. Enumerate and audit finite pair-graph fibers independently.

Test only inverse-clock ranks and score the sum of nonoverlapping exact repeat address pairs at widths 4–6. Hold one pseudo-parent and 199 independent reference samples to rank candidates with an inclusive tail. Use p ≤ .05 because there is one representation and one score. Require ≥24/32 edited hits and ≤3/32 synthetic null hits per edition. Require at least 28/32 pseudo-parents to change at least 112 free ranks for a substantive negative. Record exact product fiber sizes and movement regardless of separation. A capped draw is UNKNOWN, and poorly mobile fibers are limits rather than evidence for a language claim. Replay feasibility, the stronger matching constraints and any decisive scores independently. Synthetic only.


### Follow-up 6 — Quantify how the fixed clock changes the raw signatures

Fixed at 2026-12-04T00:21:48Z. Use only the 24 held-out edited/source-rank-shuffled pairs per edition from Follow-up 1. Treat each stored rank word as a fixed opaque source and redraw independent uniform rank images without altering its order. For lag 2–8, derive the exact unconditioned mean and covariance from injective rank assignments to the one or two compared ordered symbol pairs. Compare the scale of the expected paired lag-count shifts with the raw count variation. Exhaustively check the joint-event probabilities on a modulus-five toy alphabet. Then draw 1,024 rank counterfactuals per packet and arm conditional on no doubles and full support, sampling admissible bodies independently before packet-union rejection. Use W206:moments streams, a 1,024-draw cap per body and a 1,024-product cap per conditional draw. Compare the conditional mean shift to the unconditional result descriptively. A cap is an incomplete conditional expectation.

For each edited packet, count exact source-repeat address pairs at widths 3–10 under the same mask. Check the algebraic prediction that they become raw literal repeats exactly at separations divisible by 83. For widths 6–10 count how often the rank-equal repeated word still forms a nonliteral raw partition with a repeated glyph. All checks use fixed source labels and clock arithmetic. There is no new classifier, Eye metric or decision threshold.


### Follow-up 7 — Transfer the source-side contrast from verse to prose

Fixed at 2026-12-04T00:24:47Z. Follow-ups 3 and 5 indicate a separation from matched bigrams but little power after matching trigrams in each verse edition. Check whether both observations transfer to a single unrelated public prose work per language. Use the first 96 KiB of Gutenberg 1400 and 11940 plain text saved only within this item's generated directory. Start the source at the first narrative paragraphs identified by the anchors “My father['’]s family name being Pirrip” and “Jukolan talo, eteläisessä Hämeessä”, keeping the remaining excerpt and removing standalone chapter headings. Normalize and tile as in the main screen. Select 288 disjoint tiles in each edition and form 32 independently keyed edited packets with W206:prose streams. The previously pinned full-book paths are absent in this worktree. Record the exact new excerpt hashes. [English source](https://www.gutenberg.org/files/1400/1400-h/1400-h.htm) · [Finnish source](https://www.gutenberg.org/ebooks/11940)

At 2026-12-04T00:26:36Z, Gutenberg returned HTTP 503. The exact public-source files in the main repository cache matched both prior full-file hashes. The local excerpts use the first 98,304 verified bytes of each cache file. Tiles stay within individual prose chapters. [Prior source pins](../../results/near_class_replication_20261025/SOURCES.json)

Reuse the same inverse-clock literal-repeat detectors from the verse work. Against adjacency-matched controls count widths 3–5. Against trigram-matched controls count widths 4–6. Independently sample 200 controls for each family and packet, keeping one as the pseudo-parent and the other 199 as the common reference. Score both candidates by inclusive upper ranks. Accounting for the two fixed contrasts, use p ≤ .025. Require ≥24/32 edited hits and ≤2/32 pseudo-parent hits in both languages for transfer of a contrast. Record the ≥112 free-cell movement criterion from Follow-up 5. Caps disable the corresponding claim. Independently verify framing, source slices, masks, support, matching and all scores. Draw conclusions only about these two excerpts and the supplied clock.



### Follow-up 8 — Preserve word inventory and exact space positions

Fixed at 2026-12-04T00:31:36Z. The adjacency result may reflect the presence and repeated spelling of words rather than their order. Use the second 288 disjoint tiles in each of the two prose shuffles from Follow-up 7, making 32 fresh edited parents per edition with W206:words streams. Identify the planted space rank after the source edits. A movable word is a maximal non-space block with both bounding spaces in the same contiguous free run. Uniformly permute the intact movable words within each body and normalized word-length group. This holds every space, incomplete word, protected cell, word count, exact source-rank multiset and within-body adjacent rank count fixed. Reject incomplete glyph support after adding the clock. Cap each draw at 1,024 attempts.

Count nonoverlapping exact inverse-clock repeat pairs at widths 6–10 with both windows wholly free and each window crossing an internal space between non-space ranks. Use one pseudo-parent and 199 independent matched reference draws per packet. Require an inclusive upper rank of p ≤ .05, at least 24/32 authentic hits and at most 3/32 pseudo-parent hits in both languages. Regard a miss as a powered negative for this statistic only if at least 28/32 pseudo-parents per language change at least 112 free ranks. Report exact word arrangements before the support filter, actual movement, and any caps. Independently validate the word groups and replay all matched feature values and ranks. This is the closest test here of order among fixed word slots, and it remains synthetic.

### Sampler validation

Fixed at 2026-12-04T00:27:46Z. Enumerate the legal raw multiset words for a two-body toy with separated fixed cells. Independently enumerate all ternary words of lengths eight and nine by fixed endpoint and transition-count fibers. Exercise the largest open and closed fibers of each length and edge order where they have multiple strings. For each sampler collect 32,768 deterministic draws with independent W206:sampler streams. Require no escaped support, complete coverage of the enumerated sets and maximum frequency discrepancy below the union-bound Hoeffding radius at family error .001. The statistical check supplements the exact counting and replay. It does not choose an Eye statistic.

## What was run

Two loader checks stopped before generating any pairs or scoring any features. At 00:07:01 UTC the loaded schema confirmed the `messages` wrapper and the shared value 66 at index 1. The frame values at index 0 differ. The corrected loader retains the predeclared `values[1:]` framing and body mask.


| Run | Counts | Compute seconds | Receipts |
| --- | --- | ---: | --- |
| Frozen primary | 48 pairs per edition. 3,659 English and 3,099 Finnish parent proposals. 477 completed null rounds across the 96 pairs. | 9.2 + 13.6 replay | [calibration](../../results/work/W206/calibration.json) · [replay](../../results/work/W206/replay.json) |
| Follow-up 1 | 48 triplets per edition, with matched shuffles before and after the clock. 576 feature vectors independently replayed. | 16.2 + 36.1 replay | [clock](../../results/work/W206/clock.json) · [replay](../../results/work/W206/clock_replay.json) |
| Follow-up 2 | 64 pairs per edition. 512 feature vectors, 2,432 matched free runs and 1,251 actual small fiber counts replayed. | 14.9 + 25.2 replay | [transitions](../../results/work/W206/transitions.json) · [replay](../../results/work/W206/transitions_replay.json) |
| Follow-up 3 | 32 parents per edition, 12,800 matched control packets in all. | 61.9 + 53.8 replay | [literal](../../results/work/W206/literal.json) · [replay](../../results/work/W206/literal_replay.json) |
| Follow-up 4 | 32 parents per edition, 16,896 raw histogram-matched controls. Replayed all feature vectors and 152,064 body histograms. | 127.6 + 148.1 replay | [conditional](../../results/work/W206/conditional.json) · [replay](../../results/work/W206/conditional_replay.json) |
| Follow-up 5 | 32 parents per edition and 12,800 trigram-matched controls. Replayed 243,200 matched free-run fibers. | 79.9 + 38.3 replay | [trigrams](../../results/work/W206/trigrams.json) · [replay](../../results/work/W206/trigrams_replay.json) |
| Follow-up 6 | 48 held-out source-order pairs. 98,304 legal conditional draws from 1,522,057 body-image proposals. 288 physical score replays. | 187.4 | [moments](../../results/work/W206/moments.json) |
| Follow-up 7 | 32 parents per prose edition. 12,800 controls per matcher and 25,600 in all. | 108.5 + 68.1 replay | [prose](../../results/work/W206/prose.json) · [replay](../../results/work/W206/prose_replay.json) |
| Follow-up 8 | 32 parents per prose edition. 12,800 word-inventory- and space-matched controls. | 93.8 + 31.0 replay | [words](../../results/work/W206/words.json) · [replay](../../results/work/W206/words_replay.json) |
| Sampler validation | Nine finite support cells with 32,768 draws each. | 9 wall | [sampler replay](../../results/work/W206/sampler_replay.json) |

Run these commands from the repository root with the system Python. The receipt of each generation run records the size and SHA-256 of its compressed packet archive under `generated/work_W206/`.

```sh
python3 -B scripts/work/W206/screen.py calibrate
python3 -B scripts/work/W206/replay.py
python3 -B scripts/work/W206/clock_control.py run
python3 -B scripts/work/W206/clock_control.py replay
python3 -B scripts/work/W206/transitions.py run
python3 -B scripts/work/W206/transitions.py replay
python3 -B scripts/work/W206/literal.py run
python3 -B scripts/work/W206/literal.py replay
python3 -B scripts/work/W206/conditional.py run
python3 -B scripts/work/W206/conditional.py replay
python3 -B scripts/work/W206/trigrams.py run
python3 -B scripts/work/W206/trigrams.py replay
python3 -B scripts/work/W206/moments.py
python3 -B scripts/work/W206/prose.py run
python3 -B scripts/work/W206/prose.py replay
python3 -B scripts/work/W206/words.py run
python3 -B scripts/work/W206/words.py replay
python3 -B scripts/work/W206/sampler_replay.py
```

For prose regeneration, verify the full-book cached files against the earlier source pins. Copy their first 98,304 bytes to `pg1400_first98304.txt` and `pg11940_first98304.txt` under `generated/work_W206/`. Verify the excerpt digests in this work item's prose receipt. All other source windows came from the exact editions pinned in the scripts. The work ran with the Python standard library. [Full-book pins](../../results/near_class_replication_20261025/SOURCES.json) · [Excerpt pins](../../results/work/W206/prose.json)

## Results

### Frozen calibration and matched population ranges

The fixed mask covered 579 of 1,027 body sites. It left 49, 23, 33, 77, 84, 99, 43, 19 and 21 free sites in natural body order. All 96 pairs met the cap, with a largest edited-arm draw count of 291 and a largest template-round count of 19. Independent CSV framing and byte-level source replay verified all 192 feature vectors, 864 exact body-histogram matches, every encoded free cell and all decisions using exact rational distances. There were zero distance ties on the held-out primary set.

| Held-out feature | Exposures | EN edited | EN template | FI edited | FI template |
| --- | ---: | ---: | ---: | ---: | ---: |
| lag 2 | 411 | 1–11 | 2–8 | 1–8 | 2–8 |
| lag 3 | 393 | 1–10 | 1–9 | 1–9 | 1–7 |
| lag 4 | 377 | 0–9 | 1–12 | 0–10 | 0–10 |
| lag 5 | 362 | 1–8 | 2–13 | 0–9 | 1–10 |
| lag 6 | 347 | 1–9 | 1–8 | 1–11 | 0–6 |
| lag 7 | 332 | 0–8 | 0–8 | 0–7 | 1–10 |
| lag 8 | 317 | 1–8 | 1–7 | 0–7 | 1–7 |
| repeat 6 | 9634 | 0–44 | 0–28 | 2–68 | 1–24 |
| repeat 7 | 8903 | 0–38 | 4–35 | 1–75 | 2–30 |
| repeat 8 | 8223 | 0–39 | 4–35 | 2–86 | 1–35 |
| repeat 9 | 7591 | 2–44 | 4–32 | 3–92 | 0–36 |
| repeat 10 | 7008 | 4–52 | 4–29 | 3–85 | 0–40 |

Each row gives the observed range across 24 held-out packets in the stated edition and arm. Exposures count eligible lag endpoints or eligible pairs of complete, nonoverlapping windows before matching. The fixed training centers, scales, ranges and packet-level distances are in the calibration receipt. [Frozen ranges and fits](../../results/work/W206/calibration.json)

| 12-coordinate comparison | EN edited / control correct | FI edited / control correct | Both editions meet bar |
| --- | ---: | ---: | --- |
| Frozen raw primary vs raw histogram shuffle | 12 / 14 of 24 | 11 / 15 of 24 | Miss |
| Follow-up 1 raw vs source-rank shuffle | 12 / 16 of 24 | 15 / 8 of 24 | Miss |
| Follow-up 1 inverse clock vs source-rank shuffle | 21 / 21 of 24 | 21 / 20 of 24 | Pass |
| Follow-up 1 raw vs glyph shuffle | 14 / 10 of 24 | 16 / 19 of 24 | Miss |
| Follow-up 1 inverse clock vs glyph shuffle | 24 / 24 of 24 | 24 / 24 of 24 | Pass |
| Follow-up 2 raw vs adjacent-transition shuffle | 16 / 18 of 32 | 18 / 17 of 32 | Miss |
| Follow-up 2 inverse clock vs adjacent-transition shuffle | 21 / 27 of 32 | 27 / 21 of 32 | Miss |

The inverse-clock result against glyph shuffles included a source-rank histogram mismatch in all 864 body pairs. The inverse-clock result against source-rank shuffles held with those histograms exactly matched. Every adjacent-transition control in the held-out split changed at least 291 of 448 free ranks. The sample therefore had ample movement for the stated comparison.

The frozen primary missed the synthetic separation bar in all four held-out cells. No Eye distance, rank or empirical p-value was computed. The archived Eye inputs supplied protected cells and a JSON/CSV consistency check. There was no selected plaintext or key, and the owner recovery gate was unused.

### Conditional recurrence

A fixed edited source and its controls were compared within their own matched sets. Counts below are authentic hits and pseudo-parent hits out of 32 per edition. The verse follow-ups used disjoint slices within each Kalevala edition. The prose parents came from distinct books.

| Conditional test | EN authentic / pseudo | FI authentic / pseudo | Frozen bar |
| --- | ---: | ---: | --- |
| Verse, adjacent transitions matched, raw literal widths 3–5 | 1 / 0 | 0 / 1 | Miss |
| Verse, adjacent transitions matched, inverse literal widths 3–5 | 27 / 0 | 30 / 0 | Pass |
| Verse, exact raw glyph counts matched, 12-coordinate absolute deviation | 2 / 0 | 6 / 1 | Miss |
| Verse, exact raw glyph counts matched, signed relabelled-repeat excess | 2 / 0 | 5 / 2 | Miss |
| Verse, trigrams matched, inverse literal widths 4–6 | 5 / 3 | 8 / 1 | Miss |
| Prose, adjacent transitions matched, inverse literal widths 3–5 | 22 / 0 | 24 / 1 | Finnish only |
| Prose, trigrams matched, inverse literal widths 4–6 | 1 / 1 | 2 / 0 | Miss |
| Prose, word inventory and spaces matched, inverse literal widths 6–10 | 7 / 1 | 0 / 0 | Missed movement bar |

Both trigram controls preserved every free run's initial and final rank pair and exact counts of ranks, adjacent rank pairs and rank trigrams. All 32 pseudo-parents per language and corpus changed at least 112 free ranks. The verse trigram controls changed 134–241 sites in English and 157–250 in Finnish. The prose trigram controls changed 138–230 and 118–229. Remaining higher-order differences had weak detection at the frozen thresholds. Matching trigrams was enough to account for most of the inverse-clock separation measured here. These comparisons leave the source of the Eye passages unresolved.

The exact-space word control was substantially less mobile. Only 9/32 English and 2/32 Finnish pseudo-parents moved at least 112 free ranks. The observed movement ranges were 51–134 and 23–125, and the unconstrained word-fiber log₂ sizes ranged from 32.42–60.11 and 10.17–24.47. The cross-space repeat counts therefore leave evidence beyond the fixed word inventory UNCLEAR under this matcher. [Word-slot results](../../results/work/W206/words.json)

For the conditional sampler, an edge-labelled Euler trail determines the rooted tree of last exits. Wilson's directed arborescence law chooses trees with weights equal to the product of their edge transition probabilities. Uniform outgoing-edge choice makes that product constant across edge-labelled trees. The number of orders for the remaining exits is constant across trees. Erasing parallel edge identities gives each distinct rank string the same multiplicity. For the raw template every protected and unprotected histogram is retained, and for the source controls the no-double property follows from matching every run's internal adjacent rank transitions and the fixed endpoint joins. Packet support is checked by exact rejection. The independent enumeration checked 29,523 words in 5,916 adjacent-transition fibers and 29,520 in the trigram check. The separate frequency replay covered all 119 enumerated outcomes in its nine cells. The largest absolute frequency deviation was 0.00497 under a 0.01374 simultaneous bound. [Wilson's construction](https://doi.org/10.1145/237814.237880) · [Sampler replay](../../results/work/W206/sampler_replay.json)

### How the clock changes the raw signatures

For two free addresses separated by `d` between 2 and 8, raw glyph equality requires the first source rank minus the second to be `d mod 83`. Equal source symbols contribute probability zero. Unequal symbols contribute exactly 1/82 before conditioning, so changing one same-symbol comparison changes the mean by only 1/82. The two-event formula accounted for identical, reversed, shared-letter and disjoint equations and agreed with brute force for 2,304 pairs of equations under 120 toy injective maps.

Across the held-out paired source orders, the largest absolute unconditioned mean gap on any lag was 0.209 counts in English and 0.114 in Finnish. After imposing no doubles and full support, the largest estimated mean gaps were 0.189 and 0.128. The mean edited-arm count standard deviations across lags were 2.05–2.63 and 2.10–2.67 after conditioning. The scale difference is specific to the fixed clock and random rank banks.

A literal repeat of a source word becomes a constant glyph translation across its two addresses under the clock. Only separations divisible by 83 preserve literal equality. Among 2,574 source literal repeat pairs at widths 3–5 in the held-out edited packets, 10 remained glyph-literal. Among 315 source literal repeat pairs at widths 6–10, 30 yielded the raw primary's eligible nonliteral pattern with an internal repeat. All corresponding partition and clock relations replayed exactly. [Moment and inheritance checks](../../results/work/W206/moments.json)

## Limits

The primary negative is a calibration failure for this 12-coordinate implementation, these source cohorts and this clock. The exact histogram match holds between paired synthetic cases. The canonical unprotected histogram and score were reserved. Protected material fixes more than half of each packet, and the atlas conditions on windows selected from the observed corpus. The origin and language of those windows remain unresolved.

The source comparisons use two editions of one poem and one bounded prose excerpt per language. The supplied inverse clock is part of the positive synthetic finding. The prose English miss leaves bilingual transfer unresolved. All main and follow-up samples completed inside their caps. The remaining ways to widen this result would require changing the encoder, introducing a new independent source prior or authorizing a different Eye comparison. The closeout ends before the nominal hour because further shuffles of the declared families would primarily repeat the contrasts already replayed.

## Next

- On fresh sources, qualify a ciphertext-side structural statistic under an independently motivated encoder before reserving any new Eye comparison. About 70 minutes.
- Calibrate a word-order control on longer free runs where equal-length words can move often enough. About 60 minutes.

WORK_SUMMARY id=W206 verdict=UNCLEAR readable=no gate=none eye_data=yes minutes=33
