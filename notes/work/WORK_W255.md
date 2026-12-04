# W255 — Try the Alchemist’s pitches as a five-cell block cipher (Codex worker, GPT-6.2 Sol, 2026-12-04T05:25:19Z–2026-12-04T05:43:58Z UTC)

## Result

The Alchemist's two pitch rows yielded zero readable Finnish or English bodies across 44 literal settings and 396 full Eye outputs.
Every Eye output and all 30,888 matched control outputs re-encrypted exactly, including their raw frames.
Even with independent routes for every block, each original mask schedule forced characters outside the 66-rank prose subset in at least eight panels.
A common mask clock with varying polarity met that subset constraint at period two after indicator 66. This only bounds which characters are possible.
The literal menus tested here close. Other charts and mask laws remain open.

## Test as fixed before running

Recorded after setup on 2026-12-04T05:26:37Z, before opening either Eye data file or generating plants or shuffles. Only W255's work note, scripts, compact receipts and ignored generated output are owned by this worker. The Eye input allowlist is `data/derived/messages.json` and `data/derived/trigrams.csv`. Reuse the read-only corpus geometry helper and the existing constrained shuffle. [Data conventions](../../data/README.md) · [Queue](IDEA_QUEUE.md#-w255--try-the-alchemists-pitches-as-a-five-cell-block-cipher)

Use the natural order E1,W1,E2,W2,E3,W3,E4,W4,E5 and drop CSV index 0 as the raw frame. The first canonical cell is 66. Test it as encrypted body cell 0 and as an untouched indicator before the encrypted payload. Reinsert the raw frame and, when applicable, the indicator for forward replay. Use the ascending chart of all 83 canonical glyphs and W004's plaintext chart of A–Z, Å, Ä, Ö, space, then unused printable ASCII in code-point order through 83 entries. Keep every output character verbatim. Recover numeric glyphs from the CSV value field for decoding and rebuild the reference from JSON physical rows for replay, checking each CSV digit triplet and geometry record. [W004](WORK_W004.md#test-as-fixed-before-running)

The two pitch rows, with C=0, are A=(7,3,7,4,9) and B=(4,0,11,8,5). Alternate rows per five-cell block and reset at every payload. Start A on all panels or A on East and B on West. Before reordering, add either the pitch or its negative modulo 83 at each plaintext index. Emit in increasing `(pitch, original index)` order, sorting only positions present in a ragged final block. In particular A's first G emits before its second G whenever both are present. Two signs, two starts by side and two frames give eight primary settings. Compare eight mask-only cells with identity order and four route-only cells with zero shift, since the sign duplicates the route-only outputs. The complete comparison menu has 20 settings. [F2213-38](../gather/GATHER_2213.md#information) · [Source check](../check/CHECK_2213.md) · [Ragged-block motivation](../check/CHECK_2147.md)

Run 12 authored bilingual nine-body plants, one in each of the eight primary cells and the four route-only cells. Cycle six English and six Finnish passages by plant index; alternate languages by body and flip in successive pairs of plants. Payload length for zero-based body i and plant j is `100 + 10*(i mod 5) + ((3*i+j) mod 10)`. Require tail lengths 0–4 for both melody parities, both tied G positions covered, and exact recovery and full forward replay under the supplied setting. Independently validate the route at every width 1–5 by pairwise index rank, use one hand-computed mixed full/ragged vector, and exercise the complete 83-rank chart at every setting on a sparse synthetic glyph chart. These supplied-key controls give no gate credit.

Generate 39 prefix-24 matched packets. Independently permute each body's cells from index 24 onward, holding the first 24, length, complete histogram, no-doubles and raw frame fixed. Start Python `Random(20261203255)` and draw one 64-bit seed per packet attempt in order using `constrained_shuffle`. Redraw on a double at the frozen-prefix boundary, with up to 100 attempts per packet and the helper's 10,000 attempts per body. Generate a second 39 packets with the next 39 seed draws. In each body shuffle only indices in `[24, n-5)` within canonical index modulo 10, with independent bodywise rejection up to 10,000 attempts for a double anywhere. This preserves the prefix, both framings' ragged tails, length, histogram and no-doubles, and preserves each decoded body histogram under every comparison setting. Verify these properties and forward replay all null outputs by the same independent encoder.

Read all 180 Eye bodies in full. For each of the 20 cells and each null arm, read the two full control bodies with the longest run from A–Z, Å, Ä, Ö, space and `.,!?'"-:;()`, and any additional control body with a run of at least 45. Break ties by replicate then natural body order. Run lengths and counts are descriptive, with no p-value. A lead needs coherent English or Finnish in two complete bodies, plus a coherent full sentence or intelligible multi-clause continuation in at least one other body and exact independent replay of all nine panels under one setting. Isolated words do not count. A qualifying comparison cell would be a lead for its own literal rule. Stop widening if credible readable text appears. Zero qualifying outputs and passed checks gives NOTHING for the declared menu. Failed or capped controls leave the relevant comparison UNCLEAR. No chart, mask, route or language parameter is fitted on the Eyes.

Targeted searches of `notes/IDEAS.md` and `data/research-map.json` found A02's musical-motif and A10's interval screens, and the directional stream entry for earlier columnar packing. W037 used the same notes in a cumulative ten-note additive feedback clock with a lag-one predecessor. W255 uses neither feedback nor cumulative pitch and prescribes two local ragged permutations. W004 fixes the chart and indicator precedent. None of those ran this exact menu. [Ideas ledger](../IDEAS.md) · [Research map](../../data/research-map.json) · [W037](WORK_W037.md)

## What was run

Reconstructed all 1,036 raw trigrams from the JSON physical rows, checked the CSV digits and values, and used the sorted 0–82 chart for the 1,027 body glyphs. The canonical lengths in natural order were 98, 102, 117, 101, 136, 123, 118, 119 and 113. Each began with 66. The nine raw frames were 50, 80, 36, 76, 63, 34, 27, 77 and 33. The initial plant run at 05:29:03Z stopped before Eye access because one authored Finnish passage was one cell shorter than a requested slice. I lengthened that passage before retrying. The requested lengths and decision rule stayed fixed. All times in this note are UTC.

Run the entry points from the repository root with `python3 -B` followed by the script path. All runs used one Python process. The literal files include run settings, input and output digests, seeds and all picks for full control inspection.

| Arm | Run span (UTC) | Script seconds | Eye evaluation | Script and receipt |
|---|---|---:|---|---|
| Initial menu | 05:29:15–05:29:27 | 11.920 | 20 literal settings | [screen.py](../../scripts/work/W255/screen.py) · [Receipt](../../results/work/W255/literal.json) |
| Shift after the route | 05:32:24–05:32:30 | 5.650 | 8 literal settings | [post_route.py](../../scripts/work/W255/post_route.py) · [Receipt](../../results/work/W255/post_route.json) |
| Arbitrary block routes | 05:34:13–05:34:44 | 30.860 | 10 scopes, each with two character subsets | [coverage.py](../../scripts/work/W255/coverage.py) · [Receipt](../../results/work/W255/coverage.json) |
| Shared mask clock | 05:37:20–05:37:46 | 25.712 | 4 scopes, 511 nonempty body subsets each | [shared_clock.py](../../scripts/work/W255/shared_clock.py) · [Receipt](../../results/work/W255/shared_clock.json) |
| Repeating shared mask clock | 05:39:31–05:39:56 | 24.295 | 4 scopes, 27 or 28 periods, two polarity arms | [repeating_clock.py](../../scripts/work/W255/repeating_clock.py) · [Receipt](../../results/work/W255/repeating_clock.json) |
| Opposite melody polarities | 05:41:33–05:41:46 | 12.196 | 16 literal settings | [opposite_polarity.py](../../scripts/work/W255/opposite_polarity.py) · [Receipt](../../results/work/W255/opposite_polarity.json) |

The numeric decoder reversed the stable sort on the ciphertext blocks. The forward replay scattered plaintext cells using their direct ranks, including both G slots and all ragged widths. The post-route and opposite-polarity scripts independently reconstructed the two semitone rows from the sourced note names. [Direct-rank replay](../../scripts/work/W255/replay.py) · [Queue entry](IDEA_QUEUE.md#w255--try-the-alchemists-pitches-as-a-five-cell-block-cipher)

### Follow-up 1 — Apply shifts after the route

Fixed 2026-12-04T05:31:00Z before decoding this order. The primary menu gave no sustained text. The direct competing convention treats each printed note as a shift at its numbered emission slot. Keep exactly the same eight sign, panel schedule and frame choices, but reorder the plaintext first and then apply the pitch indexed by ciphertext position within the block. The two operations differ when the sorted order moves unequal pitches. Use the same literal success rule and the same two 39-packet null cohorts, reconstructed from the original seed and checked against the first receipt. Use all nine bodies in each of eight bilingual supplied-key packets, the 83-rank sparse-chart fixture for each setting, and one independently hand-computed full-plus-ragged vector. Reconstruct the pitches and ranks in a separate forward scatter encoder and replay every complete Eye and null body. Read all 72 Eye outputs and choose control bodies with the original run-length rule. Zero qualifying output closes this additional eight-setting convention. The two single-operation comparisons are identical under both operation orders and are not rerun as new cells.

### Follow-up 2 — Bound prose coverage with arbitrary block routes

Fixed at the same time, before computing the bound on Eye data. Allow any permutation within each block, chosen separately for each block, and allow either order of the mask and route. The ciphertext block's glyphs must still pair one-to-one with the multiset of pitches at its present slots. For each of the eight primary schedules and two explicit chart subsets, count the minimum number of glyph/pitch pairs yielding a rank outside the subset. The first subset has the 30 W004 letters and space slots plus the 11 inspection punctuation marks. The second adds digits 0–9 and all W004 lowercase letters a–o, for 66 ranks. At a block of length k, connect each ciphertext slot to each present pitch slot if subtracting that signed pitch yields an in-subset rank. By Hall's theorem, the minimum number of out-of-subset slots is the largest positive deficit |S|−|N(S)| over subsets of ciphertext slots, using zero if there is no deficit. Treat duplicate G pitches as distinct slots. Sum the deficits over each complete panel, including ragged tails. Also calculate the longest interval that can be wholly in the subset using just the block deficits. Every such interval intersects a block of width k and deficit d in at most k−d cells.

As a stronger relaxation, keep the same two frames but allow either of the two pitches rows and either sign independently in every block. Minimize the deficit over the four local possibilities before summing. The two operation orders have the same relaxation. A positive deficit in a panel refutes fully subset-encoded text in that panel for the relevant scope. If every shared setting forces a deficit in all but at most one panel, the corresponding wholly subset-encoded two-body reading is impossible. Zero deficit only passes this character-set condition. Report the exact deficit, normalized by payload length only for description, and the interval bound separately. This is a fixed necessary condition with no route recovery or selected plaintext. It has no p-value and gives no gate credit.

Check 240 seeded tiny supports with complete permutation count minimization, a Hall bottleneck where all ciphertext slots admit a pitch individually, and twelve full arbitrary-route supplied-mask packets using the frozen prose passages. Use eight fixed-mask packets and four with independent per-block masks, exercising both chart subsets and ragged tails. For the 66-rank set, require zero deficit on true in-subset plants. For the 41-rank set, require zero for the upper-case plants and a bound no greater than the true out-of-subset count on mixed plants. Require independent replay of the matching cardinality for every tested block and of the interval bound on all Eye panels. Add the original prefix-24 and clock-matched packets for descriptive comparison, with the same menus and no significance rule, after exact regeneration of their draws. Synthetic random seeds are 20261203255 × 65536 + 1 for the tiny checks and +2 for the full packets.

## Results

### Initial menu and operation order

I read all 396 Eye bodies verbatim and none contained a coherent complete body or sustained passage. I read all 176 control bodies selected by the frozen run-length rule. None contained a sustained passage, and no control reached the extra-inspection threshold of 45. The 44 settings produced 44 distinct nine-body Eye outputs. The two decoy families and both literal follow-ups produced the same readability decision.

The 36 supplied-key bilingual literal packets recovered 324/324 bodies across the three literal runs. Both hand-computed full-plus-ragged vectors and all 44 whole-chart tests passed. Direct-rank forward replay reproduced 396/396 Eye bodies and 30,888/30,888 shuffled bodies, or 45,584 and 3,555,552 glyphs with raw frames included.

The 39 prefix-24 shuffles consumed 43 packet draws, changed 783–803 cells per packet and used at most 16 shuffle tries for any accepted body. The second arm used 39 draws, changed 650–695 cells per packet and used at most 25 tries for any accepted body. Both arms preserved the frozen prefix, lengths, raw frames, full histograms and within-body no-doubles. The second arm also preserved every decoded body histogram in each literal cell, with the last five ciphertext cells fixed. Its run-length results therefore change through ordering alone.

| Literal family | Settings | A–Z, Å, Ä, Ö or space per Eye packet | Longest eligible Eye run | Longest prefix-24 control run | Longest clock-matched control run |
|---|---:|---:|---:|---:|---:|
| Mask before pitch sort | 8 | 367–384 | 11 | 16 | 16 |
| Mask only | 8 | 358–380 | 14 | 19 | 19 |
| Route only | 4 | 376 | 9 | 13 | 13 |
| Mask after pitch sort | 8 | 358–380 | 15 | 18 | 17 |
| Opposite polarities | 16 | 355–390 | 11 | 18 | 16 |

### Arbitrary block routes

The 240 tiny permutation oracles included 95 positive deficits. All agreed with the Hall test and with the independent matching-size replay. The hand-built two-glyph bottleneck had one unavoidable out-of-subset rank even though each glyph alone had an eligible pitch. All 108 panels from the twelve full plants passed as specified. The run independently replayed matching size on 217,406 uncached graphs and checked the interval bound on all 180 Eye panel-by-scope cases from each input view.

| Encryption sign | Schedule | Frame | Forced outside 41-rank subset | Forced outside 66-rank subset | Wholly 66-rank bodies possible |
|---|---|---|---:|---:|---:|
| + | Common A first | Cell 0 | 261 | 33 | 0 |
| + | Common A first | Indicator | 252 | 22 | 0 |
| + | West B first | Cell 0 | 255 | 28 | 1 |
| + | West B first | Indicator | 254 | 25 | 0 |
| − | Common A first | Cell 0 | 297 | 29 | 0 |
| − | Common A first | Indicator | 281 | 24 | 0 |
| − | West B first | Cell 0 | 294 | 21 | 1 |
| − | West B first | Indicator | 286 | 22 | 1 |
| Varying per block | Both rows free | Cell 0 | 136 | 0 | 9 |
| Varying per block | Both rows free | Indicator | 132 | 0 | 9 |

The fixed schedules force 19–45 out-of-subset cells per panel for the 41-rank chart and bound the longest wholly in-subset interval to at most 23 cells. The free row-and-sign relaxation still forces 10–21 cells per panel outside that chart, and bounds the longest wholly in-subset interval to at most 42 cells. The wider chart loses this condition under independently varying per-block masks. These are exact character-count bounds under the stated chart assumptions.

### Follow-up 3 — Share a freely changing clock across panels

Fixed 2026-12-04T05:36:05Z after Follow-up 2 found zero forced out-of-chart cells for the 66-rank subset when every panel could choose each mask separately. Keep the two original frames, 66-rank subset and arbitrary per-block routes. At each synchronized block index allow any one of the four signed melody rows, changing freely between block indices. Compare all panels sharing that mask with East and West sharing the sign but taking opposite melody rows at each index. This gives four scope cells. Constrain only panels present at a clock, truncating each pitch row to the active panel's actual block width.

For each fixed frame and cross-panel law, record the sum over block indices of the minimum total forced out-of-chart cells over the four local masks. Count the compatible subsets of each size among all 511 nonempty subsets of the nine panels. A subset passes exactly when the active panels share at least one zero-deficit mask at every block index. Replay the 511 incidence results by propagating the maximal panel sets that the mask supports can serve through successive clocks. Report the first all-nine obstruction and the number of compatible pairs and largest compatible subset. Two or more compatible panels pass this relaxation alone. Fewer than two means the shared-clock model cannot provide two wholly 66-rank bodies under the tested frame and cross-panel law. Produce no chosen clock or plaintext.

Qualify with a tiny three-panel set whose pairs all pass and whose triple fails, and eight synthetic bilingual nine-body packets using a known shared mask clock. Cover the two laws, frames, both operation orders and ragged tails. Use seed 20261203255 × 65536 + 3. As a sensitivity check, generate the same draws with each panel's shared clock index shifted by its panel index and report the exact finite outcomes without a threshold. Use both original 39-packet null cohorts for descriptive ranges of the four menu cells. Check the first independently masked 66-rank failure, if any, in the two published null cohorts by enumerating every local permutation for all four masks. No significance claim or fitted recovery is involved.

### Results of the shared clock screen

The common freely changing clock met the 66-rank constraint in all nine Eye bodies under both framings. It therefore met the condition for all 511 nonempty body subsets. The opposed clock forced at least eight outside cells with the cell-0 frame and three with the indicator frame. The first opposed-clock obstructions occur at zero-based block indices 0 and 1, respectively. With opposed masks, 27 and 36 of the 36 pairs remained compatible, and the largest compatible subsets had six and seven bodies, respectively.

All eight known synchronized synthetic packets passed all nine. All eight separately displaced variants also passed, so this relaxed condition did not distinguish those plant controls. Both null arms overlapped the Eye results in largest compatible subset and total deficit. One clock-matched null, draw 25, supplied a local counterexample to universal 66-rank coverage. At W4 canonical cell 45 the block of ranks (66, 67, 53, 17, 54) needs one outside character under each of the four masks, confirmed by direct enumeration of the local routes.

### Follow-up 4 — Require a repeating shared mask clock

Fixed 2026-12-04T05:38:19Z after both freely changing common-mask cells admitted all nine panels in the 66-rank relaxation. Keep Follow-up 3's fixed subset, masks, frames, cross-panel laws and arbitrary block routes. Require a periodic mask sequence starting at block zero. Test every period from 1 through the largest number of blocks in the frame and count exact support for all nine bodies and for every pair of bodies. For a period p, intersect the acceptable masks at all block indices congruent modulo p in the relevant panels. A period passes if every residue class allows at least one mask. Use both free polarity and one common polarity across all residue classes. Count the number of pairs passing and report the first passing period where one exists. If no period in the finite scan passes, report incompatibility with the declared prose subset in that scope. A pass establishes character-set compatibility alone. Use both original null cohorts over the entire period menu for descriptive ranges with no significance claim. Do not select or emit a mask schedule or plaintext.

Replay the mask intersections by independently accumulating forbidden residue classes for each mask and checking class counts. Compare both procedures with exhaustive schedule enumeration on 64 synthetic support arrays of lengths 1–8 and periods 1–4 where supported, seed 20261203255 × 65536 + 4. Also verify the supplied period on each of the eight primary bilingual plants, with the original reset and polarity. Remainder classes with no active panels impose no constraint.

### Results of the repeating clock screen

Both period algorithms agreed with exhaustive enumeration on 208 toy period cases, and all eight literal plants admitted their supplied period two with fixed polarity. On the Eyes, the common cell-0 framing first admitted all nine at period four with two allowable mask sequences. The common indicator framing first admitted all nine at period two with one allowable sequence. Each requires varying polarity. No fixed-polarity period through 28 blocks for cell 0 or 27 for the indicator admitted all nine. Neither opposed scope admitted all nine even with free polarity. At period two, the free-polarity ordinary frame and indicator frame admitted 35 and 36 pairs under the common law and 16 and 16 under the opposed law. The shortest compatible pair periods were one in all four scopes.

Under the common law, a first all-nine period of four or less at cell 0 occurred in 5/39 prefix-24 and 21/39 clock-matched nulls. A first all-nine period of two or less after the indicator occurred in 5/39 and 6/39, respectively. These are descriptive counts from the full scan. Compatibility provided neither a selected clock nor decoded text.

### Follow-up 5 — Give the two printed melodies opposite polarities

Fixed 2026-12-04T05:40:34Z after the repeating-clock certificate retained a common indicator period of two with varying polarity, without choosing its masks. As a literal two-melody trial, keep alternating the two printed rows in their original schedules and try both opposite-sign assignments, (+A, −B) and (−A, +B). Use both of the original frames, both cross-panel schedules and both mask/route operation orders. This gives 16 fixed settings. The route still sorts the unsigned pitches with ties by original index. Run every setting on all nine panels, without using any compatibility result to choose a sign, frame, route or schedule. Use one supplied bilingual nine-body packet and one sparse whole-chart test per setting, plus both original null cohorts. Forward replay all outputs by independent direct index ranks and note-name pitch reconstruction. Read all 144 Eye bodies and use the original selection rule for null inspection. Apply the original readability rule. Zero qualifying outputs closes this literal opposite-polarity extension.

### Results of the opposite-polarity screen

All 144 supplied bilingual bodies and 16 sparse whole-chart controls passed. I read all 144 additional Eye bodies and all 64 selected null bodies in full. None yielded sustained readable text. All 144 Eye bodies and 11,232 null bodies re-encrypted to their original frames and glyphs. This closes the literal two-row extension with one fixed sign per melody and either operation order.

## Limits

The literal negative covers the W004 83-character chart, the two frame conventions, unsigned stable pitch sort, identity-route and zero-mask comparisons, the two cross-panel starts, two operation orders and the tested polarities. The route and clock certificates additionally depend on the explicitly restricted plaintext character sets. A rank-subset fit makes no claim about English, Finnish or the printed melodies' purpose. Exact re-encryption establishes implementation and framing consistency for these reversible rules. No result established a recovery gate or cipher signal.

One setup filename lookup for `AGENTS.md` included `results/work/`, exceeding the exact-path discovery rule. It opened no result file. Subsequent result reads used only the exact W255 receipt paths. All six receipts total 930,526 bytes, with the largest 736,758 bytes. The local generated directory ignores all bulk strings. No files were staged, committed or pushed.

## Next

Close this item. Both composition orders and each fixed polarity assignment to the two alternating rows have been read in full. The same-chart arbitrary-route and shared-clock relaxations identify where extra freedom restores character-set compatibility. Another literal trial needs an independent source for a new chart or mask schedule. A source-supplied known-output replay would cost about 30 minutes once such a source is available.

WORK_SUMMARY id=W255 verdict=NOTHING readable=no gate=none eye_data=yes minutes=19
