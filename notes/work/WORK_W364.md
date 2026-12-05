# W364 — Test the release notes’ seven-by-nine redaction grid as a repeated word (Codex worker, GPT-6.2 Sol, 2026-12-05T04:05:56Z–2026-12-05T04:21:33Z UTC)

## Result

The exact release-note grid failed in all nine Eye panels. None of the 63 words had the equality pattern of REDACTED.
All six corrected chart settings predicted zero columns. All 24 exact control packets passed, and all 24 same-count wrong-word packets failed.
No panel supplied seven compatible copies after allowing displaced words, an arbitrary shared slot clock, transposed storage or word-specific rank scales.
In the two rectangular layouts, every panel needed at least nine cell changes even under the relaxed edit model. The printed grid supplies no usable crib in the tested models. The plaintext and cipher remain unknown.

## Test as fixed before running

Protocol recorded at 2026-12-05T04:07:25Z before reading either derived Eye input or drawing any controls.

F2213-4 confirms the published Epilogue `SECRETS` block has seven rows of nine bracketed REDACTED tokens. The test treats the brackets as formatting, with rounds as rows and canonical panels as columns. This is a fixed crib compatibility test. It emits contradiction pairs and forecasts, with no free plaintext or fitted decoder for the remaining message bodies. [Gather note](../gather/GATHER_2213.md#information) · [Checker](../check/CHECK_2213.md#information-items)

Targeted searches of [IDEAS.md](../IDEAS.md) and [research-map.json](../../data/research-map.json), plus the cited work reports, found no earlier test of this exact grid. I2266-2 duplicates a generic repeated-placeholder proposal. W054 rejected an anchored full-suffix period menu starting at body cell 24, including block size eight with unlabeled per-block fingerprints. W364 checks the seven source-defined words just after 66, the exact ties of REDACTED, and transport from fixed training words. W004 supplies the sorted rank chart and framing. The slopes 1 and 9 are the queue's round corrections, separate from W004's literal keyword schedule. [Placeholder audit](../check/CHECK_2266.md) · [W054](WORK_W054.md) · [W004](WORK_W004.md)

- **Inputs and framing.** Only `data/derived/trigrams.csv` and `data/derived/messages.json` supply Eye values. Drop raw index 0 as in the queue preamble, verify body cell 0 is 66, and take cells [1,57) in E1,W1,E2,W2,E3,W3,E4,W4,E5 order. Thus word round r occupies body cells [1+8r,9+8r), and raw indices [2+8r,10+8r). Use the ascending chart of all 83 labels in the canonical bodies. For slopes 0, 1, 9 (in that order), subtract slope × r modulo 83, restarting at r=0 in each panel. Use a single fixed REDACTED spelling, with E at zero-based slots 1 and 6, D at slots 2 and 7, and all other letters distinct.
- **Six-setting menu.** For each slope, test common then panel-local scope. Train both directions of the injective chart using rounds 0 and 1 of E1, W1 and E2 in the common arm. Then forecast rounds 2–6 of those panels and all seven words of the six untouched panels. Common training failure gives zero predicted columns for that setting. In the local arm each panel trains on its own first two words and forecasts its last five. A local training failure disqualifies that panel only. Count a column only when its assigned training has succeeded and every forecast word satisfies both chart directions. Within each phase scan panels in canonical order, then by round, then by slot. Report the first rejecting coordinate for both phases and each affected column, with the earlier coordinate that proves the conflict. Evaluate all six settings, including on every null. The packet score is the largest number of fully predicted columns across settings.
- **Paired control packets.** Use `random.Random(20261203364)` for the plants. For each of the six settings in menu order, draw four pairs. Each exact plant has the prescribed REDACTED grid, body lengths and marker. Its paired wrong word is a unique random permutation of the exact letter multiset, with a different positional equality partition, no adjacent double, and different first and final letters. Repeat that word at the exact same geometry and under the same chart(s) and slope as the plant. Draw each six-rank injective chart uniformly, rejecting chart draws that give a raw double in either packet, including the marker join. Draw a random no-double tail per panel, shared by the pair and with valid joins in both. Caps are 10,000 attempts per wrong-word or chart draw. The same geometry, ranks, tails and letter multiset mean the paired glyph histograms agree. Grade positives and wrong words at their true generating setting and report off-setting calls separately. A packet call is at least six fully predicted columns at the tested setting.
- **Eye nulls.** Restart the seed for the 399 null packets. Draw one 64-bit child seed per packet in order. With each child draw uniform suffix shuffles in panel order, retaining the leading 66 and rejecting internal adjacent doubles or a double against 66. Shuffle the entire portion after 66, including cells beyond the tested grid, preserving each panel's suffix histogram. Cap at 10,000 draws per panel, and record accepted attempts. The published opening tree can change under this null. Compute the inclusive complete-menu upper tail as (1 + number of null packet scores at least the Eye score) / 400.
- **Replay.** Reconstruct the physical trigrams independently from the JSON rows and compare with stored values and the CSV transcription. Replay all 63 Eye words and their corrected equality relations under the same six settings using direct pair comparisons, with training compatibility checked by chart-free equality and each forecast compared with the first training word. Record within-word equality mismatches even when training precludes a forecast. Check the first conflict coordinate as well as fully predicted columns. Forced substitutions and collisions on exact plants exercise both repeated letters, both chart directions, and a final forecast failure.
- **Decision.** Qualification requires at least 18/24 exact-plant calls and at most 2/24 wrong-word calls at true settings. A replay failure, cap, or failed qualification yields UNCLEAR. With qualified controls, SIGNAL requires at least six fully predicted Eye columns in one setting and a complete-menu tail ≤ .05. Six columns without that tail is UNCLEAR. Fewer than six yields NOTHING for the fixed grid and corrections. A repeated placeholder match would supply compatibility with a given word, without a readable passage or any recovery-gate credit.

### Follow-up — Allow displaced words and unknown changes within a word

Protocol recorded at 2026-12-05T04:11:44Z, after the fixed grid scored zero and before scanning any additional placement or clock. A round-only translation cannot change equality within a word. The main result therefore motivates separating placement from within-word arithmetic, with no cross-word chart fitting.

- **Geometry.** Examine all 955 forward eight-cell windows starting after 66 in the same nine bodies. In each panel, count the maximum number of qualifying disjoint eight-cell words for each arm, allowing arbitrary gaps and independent starts in the panels. Report the maximum contiguous eight-cell-step run as a diagnostic and report whether each panel can supply seven words. A bracket or separator outside the eight letters is covered by the gap relaxation.
- **Three arms.** A allows a different bijective chart per word, with the exact REDACTED equality partition. B also permits a different affine rank correction `a*j` in each word at slot j. With residue pairs `d=(rank[6]-rank[1], rank[7]-rank[2]) mod 83`, B requires the two residues to agree and checks the exact partition after removing the unique slope `a=50*d[0] mod 83`. This is a local equality condition and emits no chart or output text. C permits any eight slot offsets, constant across the selected words of a panel, with independent charts for each word. Group windows by the complete residue pair d and select nonoverlapping words from a single group. Equal pairs suffice for up to seven words. Assign the two repeat offsets to differ by d. Each choice of a new letter's offset must avoid at most five earlier classes times seven words, fewer than the 83 possible offsets. Cap all reported maxima at seven, including for the contiguous diagnostic. Among equal count witnesses, keep the first in scan order.
- **Controls.** Use 12 fresh paired packets per arm from `random.Random(20261203364 + 100)` in A/B/C order. Use random valid starts, new charts for every word, and no-double filler. A uses raw template equality, B has seven distinct slopes per panel, and C uses panel-local shared arbitrary eight-slot offsets with unequal E and D residues. Cap any generation rejection at 10,000 attempts. Match each positive with a same-histogram negative by swapping its final D slot with the first legal option among slots 0,3,4,5 of the last word in each panel. The legal swap must change slot 7 and preserve no doubles. Require at least 10/12 positive calls and at most 1/12 negative calls per arm at the known geometry, using six columns as in the main test. B and C must reject each other's planted geometry. Replay all Eye words by direct pair tests for A and full enumeration of all 83 slopes for B. Independently audit disjoint maxima by interval dynamic programming and verify C's selected witnesses by constructing compatible offsets and checking every equality and inequality. Compare the full menu via the independent scan on every Eye and plant packet.
- **Nulls.** Reuse the 399 frozen marker-preserving no-double histogram packets for this new menu. Add 399 prefix-conditioned directed-bigram packets, with child seeds from a fresh `random.Random(20261203364 + 200)`. Use W306's shuffled outgoing edges and Euler trail on each body starting at body cell 23, in canonical order, retaining the whole first 24 cells, endpoints, directed bigram counts, histogram and no doubles, with no retry for an unchanged trail. This generator's tail is a reference comparison because the sampler can weight trails differently.
- **Decision.** The packet score is the largest number of panels supplying seven words in any one of the three arms, after all starts and gaps. Compare inclusive tails over the entire menu for both nulls. Fewer than six panels, with qualified controls and replay, closes this relaxed seven-copy grid. Require six panels and both tails ≤ .05 to flag a follow-up lead. A larger score without both tails, any cap, or failed qualification is UNCLEAR. Report isolated candidate words as diagnostics and give `7 − maximum` as a lower bound on the number of substituted cells needed in each panel for seven nonoverlapping copies in that arm. Those edits would have to affect distinct otherwise-incompatible words. No insertion or deletion model is inferred.

### Follow-up — Test the transposed layout and count how many cells would need to change

Protocol recorded at 2026-12-05T04:15:07Z, after the placement test scored zero, before examining any transposed arrangement or cell-edit distances. This checks an alternative way to serialize each panel's seven-by-eight letter array, and measures the margin of failure under a fixed slot clock.

- **Geometry and statistic.** At every fitting 56-cell slab start after 66 (523 starts across panels), form a seven-row, eight-slot array in two ways. Round-major reads word r at offsets `8*r+j`. Slot-major reads it at `7*j+r`. The latter stores all seven instances of one letter position before moving to the next position. Use the arbitrary shared slot offsets and word-local bijections of arm C. For each layout and start, compute the exact substitution distance in the relaxed model that permits any replacement rank, including one that could introduce a raw double. If the maximum frequency of an E residue among the seven words is mE and the D maximum is mD, the distance is `14−mE−mD`. The two ties use disjoint cells, each mismatched residue can be corrected with one replacement, and matching residues suffice by the previous offset argument. The same count is a lower bound if raw edited outputs must continue to have no doubles. Compute the minimum over slab starts per panel and keep the first minimum's coordinates, with no replacement values or charts emitted. The packet score is the smaller of the layouts' sixth-lowest panel minima, so at least six panels must be close under one common layout. Report both layout scores and all nine panel minima.
- **Controls and replay.** Use `random.Random(20261203364 + 300)` for three nine-panel synthetic pairs at edit doses 0,1,2,3 in that order under each layout. Each has random legal starts, panel-local common eight-slot offsets, fresh word charts and no doubles, as in arm C. Apply the dose to each panel of the pair at distinct rounds, alternating E and D and changing only the second cell of the repeat while retaining no doubles and ensuring the new rank differs. The unedited residue is in the majority for each repeat tie. Cap carrier generation at 10,000 attempts. Require zero distance for every unedited planted slab and the exact injected dose for each altered slab at the known geometry. Compare every Eye slab under both layouts with a second implementation that counts agreements among the seven pairs directly, recomputes minima, and checks endpoint coordinates against reconstructed physical JSON trigrams.
- **Null and decision.** Use the exact same 399 no-double histogram packets and 399 prefix-conditioned directed-bigram packets as the placement test. Compute the inclusive lower tail of the whole score under each generator. A credible near-fit requires at most two substitutions in each of at least six panels under one layout and both inclusive tails ≤ .05, with all controls and replay passing. If that cutoff is missed, report the exact and two-edit scopes separately from descriptive distance tails. A failed control, cap, or near-fit without both tails yields UNCLEAR.

### Follow-up — Give every word an independent invertible rank scale

Protocol recorded at 2026-12-05T04:17:14Z after the two-edit layout test missed its cutoff, before checking proportional residues. This retains the fixed REDACTED repeat positions and the shared slot offsets, and permits each word's whole rank chart to be rescaled by a different nonzero multiplier mod 83 as well as translated.

- **Invariant and geometry.** Write the observed pair of repeat-slot differences as `(e,d)`. The shared slot clock requires all selected pairs in a panel to be nonzero multiples of one common vector, or all to be zero. A whole-word translation cancels from each difference. For sufficiency, rescale nonzero pairs to their common representative and apply the constructive seven-word slot-offset argument above. Use all 955 forward contiguous words with arbitrary gaps in round-major order, and all 523 contiguous 56-cell slabs in slot-major order. Select seven disjoint intervals with one proportionality class for the former, or require all seven words in one class in the latter. Report the maximum capped at seven and each layout's count of qualifying panels. The packet score is the larger count. These are compatibility certificates with the fixed repeat pairs and no outputs decoded.
- **Plants and replay.** Use 12 fresh paired packets per layout drawn from `random.Random(20261203364 + 400)` in layout order. Draw arbitrary panel-local slot offsets with nonzero E residue, a fresh injective chart per word, and seven distinct nonzero rank scales per panel. Choose a legal random grid start, fill the rest with no doubles, and use at most 10,000 attempts per carrier. For each same-histogram negative, swap the last D slot with the first legal option among slots 0,3,4,5 of the last word, preserving no doubles and changing its D residue. Grade six qualifying columns at the true anchors with at least 10/12 positive and at most 1/12 negative calls per layout. Report off-anchor calls separately. Independently compare proportionality by cross-products and explicit zero-vector handling on every Eye word or slab and plant anchor. Use interval dynamic programming to verify gapped maxima. Certify the selected common-class witnesses by rescaling their differences and constructing shared slot offsets, checking every pair equality.
- **Null and decision.** Use the same frozen 399 no-double histogram packets and 399 prefix-conditioned Euler packets. Compare the inclusive upper tails of the maximum across the two layouts. Six qualifying panels under either layout and both tails ≤ .05 are required for a follow-up lead. With qualified controls, fewer than six closes this relaxed seven-copy layout. A larger score without both tails, any cap, or failed qualification yields UNCLEAR.

## What was run

Python 3.9.6 ran one CPU-heavy process at a time. The commands below run from the repository root in order. The wall intervals start and end at whole UTC seconds as recorded by `date -u`.

| Run | Command | UTC interval on 2026-12-05 | Scope |
| --- | --- | --- | --- |
| Fixed grid | `python3 -B scripts/work/W364/screen.py` | 04:09:30–04:09:34 | 48 paired-control packets, one Eye packet, 399 shuffles and six settings per packet. Four forced edits also passed. |
| Placement | `python3 -B scripts/work/W364/placement.py` | 04:13:35–04:14:40 | 36 pairs, one Eye packet, two 399-packet nulls and three arms. The script spent 53.87 seconds on the paired controls and their exhaustive slope replay, and 11.15 seconds on the Eyes and nulls. |
| Layout distance | `python3 -B scripts/work/W364/layout_distance.py` | 04:16:06–04:16:22 | 24 pairs at doses 0–3, one Eye packet and both matched null streams. The two traversals gave 1,046 Eye slabs. |
| Word-specific scales | `python3 -B scripts/work/W364/rank_scale.py` | 04:18:21–04:18:33 | 24 pairs, one Eye packet and both matched null streams. The two menu settings covered 955 candidate words and 523 transposed slabs. |

Both derived sources agreed in all 1,027 canonical body cells. The ascending 83-label chart was exactly 0–82. Physical replay rebuilt the JSON triangles from rendered rows, checked their digits, directions and coordinates, then matched the resulting values to the CSV. The independent replay evaluated every fixed word, all six chart settings on every main packet, and the reported forecast and failure coordinates. Input digests, seeds and draw counts are in the receipts. [Independent physical and equality replay](../../scripts/work/W364/replay.py) · [Fixed grid receipt](../../results/work/W364/screen.json) · [Placement receipt](../../results/work/W364/placement.json) · [Layout distance receipt](../../results/work/W364/layout_distance.json) · [Rank scale receipt](../../results/work/W364/rank_scale.json)

The fixed main synthetic checks also ran on their own before opening either Eye file. The later finite orbit audit enumerated all 6,889 residue pairs, yielding 84 nonzero classes of 82 pairs and one zero class. Exhaustive scalar multiplication reproduced every class, and cross-products distinguished all 3,570 pairs of class representatives. No control exceeded its cap. The four receipts total 581,235 bytes. The final receipt audit independently recomputed the inclusive tails and checked the shared null seed order.

## Results

### Fixed grid

| Round correction subtracted mod 83 | Common columns fully predicted | Local columns fully predicted | First conflict in both chart scopes |
| --- | ---: | ---: | --- |
| 0 | 0/9 | 0/9 | E1 round 0, slot 6, body cell 7, raw index 8 |
| r | 0/9 | 0/9 | E1 round 0, slot 6, body cell 7, raw index 8 |
| 9r | 0/9 | 0/9 | E1 round 0, slot 6, body cell 7, raw index 8 |

E1’s first word has ranks `5 48 62 13 75 29 24 61`. Its two E slots have ranks 48 and 24 at body cells 2 and 7. Its two D slots have ranks 62 and 61 at body cells 3 and 8. The same first E conflict occurs in every local training column at those body coordinates. Round 0 has correction zero under every declared setting, and no training fit reached the forecast phase on the Eyes. Across all 63 fixed words, the first conflict was a split equal-letter pair in 56 words and a collision between distinct letters in seven.

All 24 exact packets predicted nine columns in their intended setting. The 12 common-chart positives also passed the same slope's local-chart arm. All 24 unequal-partition wrong words gave zero columns in every setting. The forced checks caught an E split in training, a D split in training, a distinct-letter collision, and an untouched-panel D split in the final forecast word. The 3,591 null suffixes used 13,805 draws, at most 35 per suffix. Every null packet scored zero, giving the inclusive complete-menu tail 400/400 = 1.000.

### Displaced or separated words

The table gives the largest number of disjoint compatible words per panel in each arm. The contiguous maxima were zero for A, at most one for B, and at most two for C.

| Panel | A, exact within-word pattern | B, independent linear slot correction | C, arbitrary shared slot offsets |
| --- | ---: | ---: | ---: |
| E1 | 0 | 0 | 2 |
| W1 | 0 | 0 | 1 |
| E2 | 0 | 0 | 1 |
| W2 | 0 | 1 | 1 |
| E3 | 0 | 0 | 2 |
| W3 | 0 | 2 | 2 |
| E4 | 0 | 3 | 1 |
| W4 | 0 | 1 | 2 |
| E5 | 0 | 2 | 1 |

Across all 955 windows, arm A found zero at any start. The strongest arm B panel, E4, had three compatible words starting at body cells 12, 50 and 90. No arm reached seven in any panel. Turning seven disjoint candidate windows into seven compatible copies would require edits in at least seven, four and five words, respectively, in the best panel for each arm.

Each arm called 12/12 positive and 0/12 damaged packets at their known starts. The B and C planted geometries rejected each other. In the full search, one damaged B packet still admitted six panels through alternative windows. That is a limitation of treating a one-word disruption as a whole-packet negative after allowing realignment. All 399 histogram and 399 prefix-conditioned Euler null packets scored zero, for inclusive tails of 400/400 under both generators. The histogram packets changed 983–1,010 body cells. The prefix-conditioned packets changed 713–776 while retaining the first 24 cells, histogram, exact directed bigram counts and endpoints of each body.

### Transposed layout and edit distance

| Panel | Round-major minimum edits | Slot-major minimum edits |
| --- | ---: | ---: |
| E1 | 9 | 11 |
| W1 | 10 | 10 |
| E2 | 12 | 10 |
| W2 | 10 | 10 |
| E3 | 10 | 10 |
| W3 | 10 | 10 |
| E4 | 10 | 9 |
| W4 | 9 | 11 |
| E5 | 11 | 9 |

The sixth-lowest panel minimum was 10 in both layouts. The relaxed distance stayed at least nine everywhere, so imposing no doubles after editing cannot bring any panel within two edits. All 216 control panel pairs replayed at the exact injected doses, with their unedited members scoring zero. The inclusive complete-menu lower tails were 380/400 = .950 under the histogram generator and 378/400 = .945 under the prefix-conditioned Euler generator.

### Independent word scales

The best disjoint round-major supports were 4, 4, 3, 4, 4, 5, 5, 4 and 3 in canonical order. In the slot-major layout the best proportionality class in any slab contained two words in every panel. Neither layout gave a seven-copy column. Each layout called 12/12 exact and 0/12 wrong packets at the true anchors. Four damaged round-major packets still called positive when the search could use other windows, demonstrating the same realignment limitation. Eight histogram and two prefix-conditioned null packets contained one qualifying round-major column, and all others contained none. The inclusive upper tail at the Eye score of zero was 400/400 under each generator.

I inspected the raw rank witnesses, held-out conflict receipts, control results and null scores. The tested outputs are equality certificates for a supplied crib. No readable text appeared and no recovery gate was run.

## Limits

The fixed result applies to the nine canonical panels, the seven eight-cell words immediately after 66, the sorted ranks and the three declared round translations. The follow-ups cover forward displaced and separated words, the two rectangular storage orders, and the specified local rank arithmetic. A fixed per-word bijection by itself preserves equality, so it cannot restore the missing exact pattern even at a different start. The visit order within the canonical trigrams and the REDACTED letter positions were fixed throughout.

The no-double histogram null can erase shared openings. The prefix-conditioned Euler null retains the known openings and exact directed bigrams. Its randomized outgoing-edge ordering can erase longer copied spans and supplies a reference distribution. Synthetic positives establish that the screens recognize their legal carriers. Exact distances use unrestricted replacement ranks, and provide lower bounds when repaired ciphertext must stay free of adjacent doubles. Sparse or intermittent placeholders, other words, nonlinear or state-dependent emissions, and the underlying plaintext remain unknown.

## Next

No further W364 run is warranted from the printed grid alone. The fixed pattern, unknown alignment, intervening gaps, the other rectangular storage order, small transcription errors and invertible rank rescaling all received direct checks. Independent offsets at every slot of every word would make any ciphertext window compatible with the crib, so they supply no further testable grid prediction. A distinct encoding or ordering would need independent evidence to fix a new prediction. This is why the work ended before the hour target.

WORK_SUMMARY id=W364 verdict=NOTHING readable=no gate=none eye_data=yes minutes=15
