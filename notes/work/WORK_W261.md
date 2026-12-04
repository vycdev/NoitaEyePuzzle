# W261 — Try tied column orders keyed by the Abandoned Hut note (Codex worker, GPT-6.2 Sol, 2026-12-04 05:50:55–06:15:21 UTC)

## Result

Neither Abandoned Hut key yielded readable English or Finnish under tied interleaving, ordinary column order or row order.
All 20 settings replayed all nine panels exactly, both with 66 encrypted and with 66 restored as an exterior indicator.
Even the best shared 30-character bijective alphabet would leave 499 cells outside its repertoire in either frame.
The results close the literal note-key menus under the tested framing and rank rules. Other glyph-to-text encodings remain open.

## Test as fixed before running

Recorded at 2026-12-04T05:51:59Z before either derived file was opened and before generating any plants or nulls.

- Use the exact phrases `LOCKEDMYRESEARCH` and `REALUNDERSTANDING` in their order of appearance in the Abandoned Hut note. Each is a separate supplied key for all nine panels, at widths 16 and 17 respectively. F2216-30 documents the wording. I2147-3 proposes shared incomplete rectangular readout with shifted-suffix constraints. The targeted ledger and map searches found no earlier test of this tied-key menu. W042 used the quote as a fixed substitution crib, W004 tested an additive clock with its 83-character alphabet, W159 used distinct-column orders and fixed tags, and W191 exhausted separate supplied-width order pairs under W167's fixed occurrence chart. The W261 queue's description of W191 refers to independently chosen orders for the two passes, shared across panels. The map's ADFGX direction-stream entry uses a different representation. [F2216-30](../gather/GATHER_2216.md#information) · [Ideas ledger](../IDEAS.md) · [Research map](../../data/research-map.json) · [W042](WORK_W042.md) · [W004](WORK_W004.md) · [W159](WORK_W159.md) · [W191](WORK_W191.md)
- Read only `data/derived/trigrams.csv` and `data/derived/messages.json` for Eye data, in order E1,W1,E2,W2,E3,W3,E4,W4,E5. Use canonical forward trigrams. Keep raw index 0 as an exterior frame to restore untouched after each re-encryption. Canonical body cell 0 is value 66, used as ordinary encrypted material. Rank the pooled 83 glyphs in increasing numeric order. The direct chart assigns ranks to A–Z, Å, Ä, Ö, space and the first 53 unused printable ASCII characters in code-point order. The other chart starts with the stable deduplication of the current supplied key, followed by the remaining direct-chart characters in their original order. Use this same chart throughout a setting, including the second pass. Keep every literal character.
- For each pass, encryption writes left-filled, unpadded rows at the current key length. Read equal-letter groups in alphabetical order and visit the extant cells of each group by increasing row and then increasing physical column. Use forward spelling for one pass, and forward spelling then its character reversal for two passes. Decrypt the passes in reverse composition order. The distinct-column control breaks ties by physical column index and reads each resulting column from top to bottom. Test one and two passes there as well. The row-read identity control has one setting per key and chart since any number of identity passes gives the same output. There are eight tied settings, eight distinct settings and four identity settings in the registered menu of 20.
- Before Eye access, qualify 12 nine-body packets of authored English and Finnish. Eight use each tied setting once. Four use the distinct settings in key and pass order, with charts direct/mixed for widths 16 and mixed/direct for width 17. The source texts use complete sentences and include spaces, punctuation and Finnish letters. Fix the two language versions and 18 distinct panel source paragraphs in the script. Repeat each scheduled panel paragraph if needed and append an entire grammatical sentence whose length gives the target residue. Target residue is the running body number modulo the active width, with body number starting at zero separately for each width and advancing in packet and natural panel order. Rotate the exterior frame values independently of the payload. Every true-setting inverse must recover all 108 texts exactly and independently restore all nine framed streams in its packet. Evaluate wrong settings as descriptive controls, treating any equal output as an alias, with no rescue selection. Check both route constructions for lengths 0 through twice the width plus one for both keys, passes and route types, compare with hand-worked tied/ragged examples, and require a bijection for every route used.
- Draw 39 matched nine-body packets from `Random(20261203261)` using one 64-bit draw per packet, then `Random(packet_seed)` across panels in natural order. Hold the frame and canonical body cells [0,24) fixed. Shuffle the remaining body multiset independently by panel, accepting the first draw with no adjacent equal glyphs anywhere in the body, including across the splice. Allow 10,000 draws per panel, with no fallback. Record seeds, draw order and attempts. Run all 20 settings on the Eyes and all 39 nulls. For each setting, read the full null packet with the greatest fraction of A–Z/ÅÄÖ/space across its nine decoded bodies. Break ties by seed draw order. This fraction is a descriptive selector, with no threshold or p-value.
- Use an indexed CSV-value reader for the trial, with the physical JSON row reconstruction and CSV digit check from W159 as an independent framing reader. For every Eye and null candidate, independently apply the forward route to real grid cells, independently reverse both rank charts, and restore the frame to reproduce all nine packets. Compare the numeric coordinate permutation with the physical route, including the location of ragged cells and the group order. Verify the input framing and plant coverage before interpreting any Eye candidate. One Python process at a time with a 120-second runner cap for the registered run.
- Read all 180 Eye bodies and each selected null packet in full with original spaces, punctuation and invalid prose characters left in place. SIGNAL requires two fully coherent English or Finnish bodies and at least one full coherent sentence or multi-clause continuation in a third, all from a single setting with exact independent re-encryption of all nine panels. Label the setting as tied or control. A credible readable lead stops widening. Zero qualifying settings after complete replay and successful controls gives NOTHING for this menu. A failed implementation control, mismatch or cap leaves the affected conclusion UNKNOWN. This supplied-key trial grants no fitted recovery-gate credit.

The plant-only preflight at 2026-12-04T05:54:48Z found that the initial set of intact Finnish ending sentences did not cover width-16 remainder 7 for one panel. I added grammatical time phrases to both languages and repeated the preflight at 2026-12-04T05:54:59Z. It passed. The amendment preceded Eye access and preserved the required residues, route menu and decision rule.

## What was run

All stages used Python 3.9.6 on PATH with one runner process at a time and 120-second per-run caps. The program opens only the two named derived files for Eye data. Those files agreed on all 1,036 trigrams and 3,108 physical eyes. The exterior raw frames were `[50,80,36,76,63,34,27,77,33]`. Canonical body lengths were `[98,102,117,101,136,123,118,119,113]`, and their pooled chart was exactly 0–82. Both body frames and every certificate are reproducible with the commands below. [Trial](../../scripts/work/W261/trial.py) · [Independent physical route](../../scripts/work/W261/replay.py)

| Stage | UTC start on 2026-12-04 | Runner seconds | Work completed |
|---|---|---:|---|
| Plant preflight after fixture correction | 05:54:59 | 0.988 | 12 bilingual packets, all 33 width/remainder combinations |
| Registered literal menu | 05:55:12 | 3.959 | 20 Eye settings and 39 prefix-24 matched packets |
| Follow-up 4, indicator frame | 05:58:51 | 6.629 | Same 20 settings and 39 regenerated payload-prefix packets |
| Follow-ups 1 and 2, certificates | 06:00:06 | 1.564 | Inventory bounds and opening witnesses in both frames |
| Follow-up 3, exact-length diagnostic | 06:02:35 | 1.640 | 36 prose/word-shuffle cells, 10 matched and 26 capped |
| Follow-up 5, variable-length controls | 06:04:47 | 8.172 | 36 prose/word-shuffle/letter-shuffle cells, 26 complete |
| Follow-up 6, exact excerpt replay | 06:12:11 | 83.774 | 324 route and source cells, 5,091,336 excerpt placements |

```sh
python3 -B scripts/work/W261/trial.py --plants-only
python3 -B scripts/work/W261/trial.py
python3 -B scripts/work/W261/indicator.py
python3 -B scripts/work/W261/certificates.py
python3 -B scripts/work/W261/no_double_prose.py
python3 -B scripts/work/W261/variable_controls.py
python3 -B scripts/work/W261/no_double_excerpts.py
```

Seven compact receipts total 297,637 bytes. The largest is 112,801 bytes. Their digests pin the inputs, settings, seeds, runners and ignored output files as applicable. The full Eye, synthetic and null strings are under `generated/work_W261/`. [Plant preflight](../../results/work/W261/plants.json) · [Canonical receipts and output digest](../../results/work/W261/screen.json) · [Indicator receipts and output digest](../../results/work/W261/indicator.json)

### Follow-up 6 — Can ordinary bounded excerpts satisfy the no-double constraint?

Fixed at 2026-12-04T06:06:54Z. The exact-length authored source controls capped often. Check a second, independent source with many more available lengths. Use only the local manifest-pinned English and Finnish Gutenberg Kalevala editions, runes I–XLIX. Slice between the actual first and fiftieth headings, drop all rune headings and the English title line after each heading, and never cross a rune boundary. Normalize Unicode NFC, uppercase and join runs of A–Z/ÅÄÖ with one intervening space. Enumerate every substring at each of the nine registered body lengths in each frame, requiring a word boundary at both ends. Retain every placement with equal weighting, including coincident texts. Use all nine distinct numeric routes in both frames with both languages, for 324 language/route/length cells. Alphabet choices preserve equality and have no effect on this measurement. No Eye values enter the test.

Precompute bitsets of corpus positions where symbols a fixed distance apart are equal. Transform each adjacent output position pair to the two source coordinates and mark every excerpt placement that would produce a double. Independently count the eligible excerpts with direct character comparisons along the literal physical route, checking the complete counts in every cell. Also count placements that survive space-to-space edges alone. Qualify against all ternary tapes of lengths 0–6, every placement with the window width 1–5, on tied, distinct and identity routes for a toy repeated-letter key. A zero exact count excludes only an unmodified whole-word excerpt of the stated length from that particular normalized edition and route. Other cells retain source support.

Use 1,024 seeded placements per language/frame/length with replacement. For each draw, score its ordinary text, one within-window histogram shuffle, and one letter-only histogram shuffle with spaces fixed. Do not condition the nulls to have no doubles. Reuse each sample and its two shuffles across the nine routes, using separate RNG packet seeds drawn in language, frame and panel order from `Random(20261503261)`. Report descriptive rates and exact counts with no inference about the Eye cipher from the selected editions. Cap at 120 seconds.

The initial serial direct-comparison runner exhausted its 120-second cap and returned no counts. At 2026-12-04T06:11:07Z I fixed an exact implementation replay. Keep the same inputs, cells, seeds, controls and 120-second limit. Compare the direct physical routes using raw character byte lanes to perform the literal comparisons in parallel. Independently compare explicit per-placement physical routes on the first and last eligible start of every rune and cell, alongside the exhaustive tiny check. Require the byte-lane and original per-symbol counters to agree exactly in every cell. The first attempt remains capped. Its runner SHA-256 was `8f62c6263ea1c2c68398a0c0e02694146b481618ab140212e7cd4fc4f276d744`.

## Follow-up protocols

### Follow-up 1 — Character inventories under any within-body route

Fixed at 2026-12-04T05:57:40Z, after reading the registered outputs and before running the follow-up. Score the same nine bodies with either the canonical frame or with leading 66 treated as a second exterior marker. For the literal charts, count cells within three nested repertoires: A–Z/ÅÄÖ/space; those characters plus the nine conventional punctuation symbols period, comma, exclamation mark, question mark, double quote, apostrophe, hyphen, colon and semicolon; and those 39 symbols plus lowercase a–o, the lowercase characters W004 includes. Verify the counts by membership both on raw-glyph histograms and on literal decoded strings where available. Confirm that all 39 registered nulls tie on the selector by histogram preservation and that mixing a key cannot change membership in these repertoires.

As a route-independent bound, use any shared bijection and alphabet budgets of 30, 39, 54 and 68. The last budget includes the full lowercase alphabet and lowercase Finnish letters as well as the same punctuation. For each panel, every pooled pair of panels and the aggregate, subtract the sum of the largest allowed number of glyph counts from the total. This is the exact minimum number of cells outside an alphabet of that size under any such bijection and any within-body permutation. Report the bound without selecting a glyph assignment. Independently count the height layers of each histogram and verify the largest-count formula by exhaustive subsets on all five-label histograms with counts 0–3. Also test zero outside cells on a plant with a smaller legal repertoire and a support-increasing corruption. A positive bound rules out literal text entirely within the declared repertoire at these sites, even with arbitrary rank names. A zero bound leaves the language question open. No probabilistic claim or additional Eye fit. Cap at 120 seconds.

### Follow-up 2 — Shared openings and a third route implementation

Fixed at 2026-12-04T05:57:40Z. Ask whether any registered route can preserve a literal common plaintext prefix of the observed ciphertext opening lengths across all nine bodies (2), E1/W1/E2 (24), and E4/W4/E5 (20). Also test the indicator frame with thresholds 1, 23 and 19. These are conditional source constraints, with no search over starts or group membership. Factor out alphabet choice because a shared bijection preserves equalities. There are nine routes per frame, four tied, four distinct and one row-read identity.

Use the original numeric inversion and a separate per-source-cell destination formula. For each pass, sum the extant heights of all columns with an earlier key letter. For tied columns, add the row number times the tie-group size and the ordinal of the physical column within its group. For distinct columns, add the heights of preceding tied columns and the row number. Compose the resulting destinations in encryption order. Cross-check all routes with the independent physical grids and retain each first incompatible plaintext coordinate, both glyphs and both ciphertext coordinates. Test whether any mismatch within the required span can be witnessed using only the first 24 payload cells in both panels. Compare results with all 39 prefix-24 matched nulls per frame as descriptive counts. A route fails one stated opening requirement at its first differing coordinate. A surviving route is compatible with that requirement and earns no lead by itself. Use a fresh shared 24-symbol synthetic prefix under each route and frame and independent single-cell faults at each group's last required prefix cell. Require all positives and faults to agree under each implementation. Cap at 120 seconds.

### Follow-up 3 — Bilingual prose and matched scrambled words with no doubles

Fixed at 2026-12-04T05:57:40Z. The original plant controls exercised every remainder but did not match the Eye no-double property. Make four new supplied-key nine-body packets at exactly the Eye lengths without reading Eye values, under tied key/pass/chart combinations 16/1/direct, 16/2/mixed, 17/1/mixed and 17/2/direct. Alternate English and Finnish by packet and panel index. Use two complete sentences from the fixed grammatical phrase lists in the runner. Draw a first sentence uniformly from those admitting a second sentence at the exact body length, then draw a second sentence uniformly from its compatible length bucket. Seed each packet from successive 64-bit draws from `Random(20261303261)`. Discard any proposal with adjacent ciphertext doubles. Use the first eligible proposal for which the matched scrambled-word control can also be generated.

For that paired control, permute whole alphabetic words within equal-length buckets, keeping punctuation and space sites, word multiset, and character histogram. Require a change at half or more of the word occurrences and reject ciphertext with adjacent doubles. For each positive proposal allow 512 shuffle attempts and at most 4,096 positive proposals per panel. Record attempts and caps. The frame is a synthetic exterior value, with no Eye glyph inventory or prefix planting. Require all true-text and negative round trips, then read all positives and negatives against the main readability rule. Compare each true packet with its same-key, same-chart, same-pass distinct-column control. No Eye fitting or statistical claim. Cap at 120 seconds.

The launch at 2026-12-04T06:01:14Z reached the 4,096-proposal cap on the first width-16 body. At 2026-12-04T06:02:04Z I fixed a diagnostic replay. Track separately the count of no-double positives, how many of those could move at least half the words with the length constraint alone, and the number of failed word shuffles. Retain the original first-body cap. Continue the other panels after per-panel caps using the same packet stream, with no changes to the grammar, caps or grading, and retain every capped body in the receipt. The replay is a diagnosis of the strict control, with partial packets unqualified.

### Follow-up 4 — W004 indicator framing

Fixed at 2026-12-04T05:57:40Z. W004 independently motivates leaving the body-leading 66 outside the cipher. Remove raw indices 0 and 1 and keep them in that order as exterior metadata. Use the original pooled chart, both keys, the same pass, chart and control menu, and the same readability requirement. Keep both restored frame glyphs in the independent replay. Use the same seed sequence for 39 nulls, holding [0,24) of the shortened payload fixed and preserving each remaining histogram and no-doubles. Re-run the 12 original full-size synthetic packets with a fixed exterior 66 inserted between their frame and encrypted body, then qualify every positive and all replays before interpreting the Eyes. Selected nulls use the same repertoire-fraction selector and seed-order tie break. Read all complete Eye and selected null candidates. A readable setting with exact nine-panel replay is SIGNAL in the indicator frame. Zero closes this additional literal menu, and a cap or mismatch stays UNKNOWN. Cap at 120 seconds.

## Results

### Registered literal menu and Follow-up 4

The numeric and physical routes agreed on all 775 registered length/route cases, including 350 small cases and five hand-worked examples. The 12 nine-body plants recovered 108/108 exact texts and 16,120/16,120 characters. Width-16 residues appeared three or four times each, as did width-17 residues. Other settings did not recover any plant body exactly across the 2,052 wrong-setting checks. The plants' body lengths ranged from 129 to 171, with 4–22 adjacent repeats in their ciphertext bodies. The indicator runner rechecked all 108 native outputs and replayed all 2,160 plant-setting bodies with both exterior glyphs restored.

| Frame | Eye settings | Readable Eye settings | Eye body replays | Matched-null body replays | Selected null bodies read |
|---|---:|---:|---:|---:|---:|
| Raw index 0 exterior | 20 | 0 | 180/180 | 7,020/7,020 | 180 |
| Raw indices 0 and 1 exterior | 20 | 0 | 180/180 | 7,020/7,020 | 180 |

I read all 360 Eye and 360 selected null bodies verbatim. None contained a complete coherent body or a sustained English or Finnish passage. Each frame had 19 distinct nine-body Eye outputs because both identity/direct controls produce the same packet. The canonical shuffles changed 783–800 payload cells per packet and used at most 11 draws per body. The indicator-frame shuffles changed 776–792 and used at most 15 draws. The null selector tied all 39 packets at 376 A–Z/ÅÄÖ/space cells in every setting. This statistic is invariant under the routes because each shuffle preserves counts. It selected draw 1 in both frames, at packet seed `10962349199301727258`. The indicator run counts those same 376 cells over 1,018 payload cells, versus 1,027 in the canonical run. [Canonical outputs and selector](../../results/work/W261/screen.json) · [Indicator outputs and selector](../../results/work/W261/indicator.json)

### Follow-up 1 results

All literal charts gave the same membership counts in each frame. The first repertoire accounted for 376 cells, ordinary punctuation raised the count to 494, and allowing all available lowercase letters raised it to 662. Both frames still used 83 different glyphs. A route can change their order only. The table gives lower bounds on cells that must fall outside a stipulated repertoire even if the common bijective chart is completely free.

| Repertoire size | Minimum outside cells among all nine, canonical / indicator | Minimum outside cells in any pair, canonical / indicator |
|---:|---:|---:|
| 30 | 499 / 499 | 68 / 68 |
| 39 | 386 / 386 | 50 / 50 |
| 54 | 223 / 223 | 20 / 20 |
| 68 | 95 / 95 | 2 / 2 |

For each fixed size, the best possible coverage is the sum of the largest counts up to that size. The histogram-layer calculation and 6,144 tiny exhaustive subset checks agree. The smallest 68-slot pair shortfall is already two cells for E1/W1 in either frame. The literal repertoire checks agreed in all 43,200 panel/setting/packet/repertoire comparisons. This certificate applies even if the order is chosen arbitrarily within each body and still uses one shared bijection. [Count certificates and all pair bounds](../../results/work/W261/certificates.json)

### Follow-up 2 results

All eight transposing routes in each frame broke all three stipulated common openings. The all-nine requirement failed immediately at source cell 0 under every route. For example, the canonical one-pass tied `LOCKEDMYRESEARCH` route maps the first plaintext character to body positions 54 in E1 and 58 in W1, which contain glyphs 43 and 64 respectively. Both triple requirements also had mismatches sourced entirely within their frozen payload prefixes in 13 of the 16 route/frame cases. The literal row-read identity retained all declared prefixes in both frames, as did all 39 conditional controls for that identity. Zero null packets matched any declared prefix under a transposing route. A third route formula independently checked 18,405 source-coordinate placements and all 108 positive or single-fault group cases. These checks condition on the openings being shared in plaintext. [Opening witnesses](../../results/work/W261/certificates.json)

### Follow-up 3 results

Ten of 36 exact-length panels yielded matched coherent prose and word-shuffled controls. The other 26 cells remained capped. In 22 capped cells, the source proposals never passed the no-double check, and in four they passed but no eligible word shuffle was found. I read all ten positives, all ten word shuffles and all ten distinct-column outputs. The positives recovered exactly, with no clean body in either control arm. This strict companion did not produce any complete nine-body packets. [Exact-length results and cap diagnostics](../../results/work/W261/no_double_prose.json)

### Follow-up 5 results

Twenty-six panels at lengths 89–135 passed exact replay for the coherent plant, word shuffle and letter shuffle. All three arms retained every per-panel character count, space and punctuation position and ciphertext alphabetic mask, and all ciphertexts had zero adjacent doubles. Nine cells capped trying to form a source/word pair, and one additional cell capped on the letter-only shuffle. `REALUNDERSTANDING` with two tied passes and the direct chart produced the sole complete nine-body packet. I read all 26 outputs in each arm, including the complete packet. The positives contained coherent text, while neither shuffle arm yielded a coherent body. Isolated words and some grammatical fragments survived the whole-word shuffles. These controls demonstrate discrimination for the completed synthetic examples. [Variable-length controls](../../results/work/W261/variable_controls.json)

### Follow-up 6 results

The optimized exact replay completed in 83.774 seconds. The two counters agreed in all 324 cells, backed by 57,681 tiny placement checks and 31,752 direct rune-boundary checks. The table counts every eligible excerpt placement separately for each tied route. The spaces-only column includes all excerpts that avoid space-to-space doubles, even if they have other repeated neighbors.

| Edition and frame | Tied placements | No space-to-space doubles | No doubles | Empty route/length cells |
|---|---:|---:|---:|---:|
| English, canonical | 820,692 | 19,198 | 132 | 5/36 |
| English, indicator | 819,680 | 19,931 | 153 | 5/36 |
| Finnish, canonical | 309,112 | 51,746 | 94 | 10/36 |
| Finnish, indicator | 313,332 | 53,385 | 97 | 9/36 |

For canonical E3 at length 136, all four tied routes had zero eligible no-double outputs in either edition from 23,005 English and 8,650 Finnish placements. With the indicator exterior and E3 at length 135, three of 8,891 Finnish placements survived under two tied `REALUNDERSTANDING` passes. Those passes admitted at least one Finnish placement at every panel length. The other tied routes had zero at E3 in the indicator frame. Across 147,456 paired tied-route draws per arm, 29 unshuffled excerpts, 32 all-position shuffles and 36 fixed-space shuffles encoded without doubles. These are descriptive controls from two particular verse editions. [Source manifest](../../data/reference_texts/kalevala_manifest.json) · [Exhaustive count and paired controls](../../results/work/W261/no_double_excerpts.json)

### Follow-up 5 — Complete no-double controls at variable ragged lengths

Fixed at 2026-12-04T06:03:34Z after Follow-up 3. Its strict exact-length control supplied ten pairs and no full packets. Keep the four tied settings, bilingual prose grammar, punctuation and spaces, and same-length word-shuffle rule. To separate source-length restriction from readability calibration, draw a fresh length uniformly from 88 through 140 for each proposed source and qualify four new nine-body packets. Use successive 64-bit draws from `Random(20261403261)`, one RNG per packet, and for each proposed length use the first- and second-sentence sampling rule from Follow-up 3. Allow 16,384 source proposals per panel and 512 word-shuffle attempts per no-double source. Take the first fully matched pair. Report any cap for that panel without replacing it.

Add a second negative for every retained pair by shuffling all literal alphabetic cells, leaving spaces and punctuation in their exact places. Require at least half the alphabetic cells to change and no doubles after encoding, within 512 attempts. Use the next draws from the same packet RNG. Independently re-encode and verify that the two negatives match the positive in the complete ciphertext histogram, no-double property, location of alphabetic cells, and exact A–Z/ÅÄÖ/space count. Read every retained positive and both negatives. Both complete negative arms must fail the fixed packet readability rule for this companion control to pass. This adds a conditioning check without changing the registered Eye menu or source-length cap result. Use no Eye values. Cap at 120 seconds in one process.

## Limits

The readability verdict covers the two supplied spellings, the forward-only or forward-then-reversed route, the registered tie handling, the two literal charts and the two framing conventions. The inventory certificate assumes a bijection on whole glyphs, a fixed repertoire size and length-preserving permutations confined to each body. Homophones, fractionation and rules that insert or remove symbols remain open. The opening certificate assumes the three declared source prefixes are exact common plaintext and kept in the same initial positions. The excerpt certificate is limited to unmodified normalized whole-word spans from the two fixed Kalevala editions. Readability was assessed by inspection of literal output. The strict synthetic no-double controls remain partial at the registered caps. There was no fitted recovery or gate run.

## Next

None within the supplied-key menu. This item finished before the hour target because additional row or column arrangements preserve the same character-count obstruction. A broader cipher test would need independent evidence for a glyph-to-text encoding that changes character multiplicities.

WORK_SUMMARY id=W261 verdict=NOTHING readable=no gate=none eye_data=yes minutes=24
