# W319 — Try a two-way reflector keyed by Buried Eye portal wording (Codex worker, GPT-6.2 Sol, 2026-12-04T23:21:00Z–2026-12-04T23:44:20Z UTC)

## Result

The eight fixed portal reflector settings and four same-chart controls yielded no coherent Eye body.
All 16 bilingual plant packets recovered exactly. Every Eye and null output reproduced its physical glyphs.
Even arbitrary reciprocal charts under the two declared clocks force at least four characters outside the widest tested palette.
When each row ordinal gets its own arbitrary map, the exact 30-character minimum is 260 exceptions with East/West routing and 340 with parity routing.
The two sampled Kalevala editions failed the row-equality check. Other plaintext representations and substitutions that vary inside a row remain open.

## Test as fixed before running

Fixed 2026-12-04T23:22:33Z before opening either derived Eye input or generating any plant or null. Use the documented terms `TELEPORTATIUM` and `BURIEDEYE`, in that order. The checker supports the Buried Eye's Teleportatium portal and pillar segment. The chart rule and the two traversal directions are hypotheses of this trial. [Gathered fact F2213-35](../gather/GATHER_2213.md#information) · [Checker](../check/CHECK_2213.md) · [Queue](IDEA_QUEUE.md#w319--try-a-two-way-reflector-keyed-by-buried-eye-portal-wording)

Use [messages.json](../../data/derived/messages.json) and [trigrams.csv](../../data/derived/trigrams.csv) in E1,W1,E2,W2,E3,W3,E4,W4,E5 order. Drop only raw index 0 from plaintext coverage and preserve it in physical replay. Retain the leading body 66 as an enciphered cell. Read native upper/lower row pairs in canonical order, including ragged final pairs. Map observed trigram values to ranks by sorting the full body inventory once. The plaintext palette in rank order is W004's A–Z, Å, Ä, Ö, space, then unused printable ASCII in code-point order through 83 entries. [W004](WORK_W004.md#test-as-fixed-before-running)

Build arrays `A` and `B` by converting the two keywords to W004 ranks, keeping each rank's first occurrence, then appending unused ranks in ascending order. Interpret array entries as forward chart images, so `A(x)` is the entry at index `x`. The base forward permutations of ranks are `F = B⁻¹ R A` and `G = A⁻¹ R B`, with `R(x) = −x mod 83`. At each row use `T_s F T_−s` or `T_s G T_−s` as the forward map, where `T_s(x) = x+s mod 83`. Cross `s =` zero-based native row-pair ordinal and `s =` the first retained body index in the row pair with East/West and even/odd assignment. In the first assignment East uses `F` and West `G`, and in the second even row pairs use `F` and odd `G`, unless the assignment is reversed. Order settings by clock (ordinal, first index), assignment (East/West, row parity), then reversal (no, yes). This gives eight fixed settings. The same-chart control uses each of `A/A` and `B/B` with both clocks, yielding four distinct controls because the two orientations coincide in an involution.

Qualify on 16 supplied-setting bilingual packets with an English East body and a Finnish West body. The first eight cycle once through the eight settings on a shared two-body shape. The next eight cycle through again with shape groups increasing from two to nine row pairs and both kinds of ragged final row (an up-only unit or a partial row pair with fewer complete units than earlier rows). Use fixed authored sentences, append the entire 83-rank palette in the extra packets, and use an ascending noncontiguous synthetic trigram inventory and out-of-body raw markers. Require exact recovery of both full strings and exact physical replay, and check that no other menu or control declaration decodes both planted bodies exactly. Derive inverse endpoint tables independently by matching reflected chart wires, compare every rank in both traversals, and verify all native digit coordinates and replay all raw digits per decoded body. Verify physical decoding via both `scripts/corpus.py`'s in-memory row-pair reconstruction and W222's independent upper-row anchor route. Use the exact derived files as inputs and preserve the repository's existing generated files.

Use `Random(20261203319)` to draw successive 64-bit packet seeds, with at most 100 packet attempts per null and the existing 10,000 attempts per tail. Draw 39 nulls using the existing constrained shuffle on `[24,end)` in each body, preserving raw frames, row geometry, body histogram, prefix `[0,24)` including 66, and no adjacent doubles. Reject a packet with any boundary double. Run and physically re-encrypt all 12 declarations on every null and Eye body. Count the number of characters in the first 30 palette entries across all nine bodies. For each declaration read the null with the highest count across its 39 packets, breaking ties in draw order. Read every Eye inverse and each selected null in full. These descriptive controls select what to read and supply no p-value. [Constrained shuffle](../../scripts/latin_homophonic_search.py) · [Independent physical reconstruction](../../scripts/work/W222/replay.py)

Require two fully coherent Finnish or English bodies and at least one coherent sentence or sustained multi-clause passage in a third, all from the same setting, with nine exact physical replays. If credible readable text appears in either arm, stop widening and verify it immediately. With all required checks complete, a clean miss closes the eight literal settings. The same-chart controls have their own closed scope. A failed implementation control or capped run leaves the affected scope UNKNOWN. This supplied-chart trial does not use the recovery gate.

Targeted searches of [IDEAS.md](../IDEAS.md) and [research-map.json](../../data/research-map.json) found earlier Bellaso reflection within tableau rows, Enigma rotor conjugation, and a fixed-point-free 83-site involution check (1145-ENIGMA83). These use other keys or reflector constraints. W222 tested local pin-driven position swaps under a progressive chart and used the same frame and row geometry. W319 composes two supplied portal charts into mutually inverse rank substitutions and uses a single translation per native row pair. No exact duplicate appeared in those checks. [W222](WORK_W222.md)

## Follow-up 1 — Bound exceptions with arbitrary reciprocal endpoint charts

Fixed 2026-12-04T23:25:34Z after reading the primary outputs and before computing any bounds. Keep the two W319 row clocks, both routing rules and body-leading 66, but allow an arbitrary common permutation `F` and its inverse. Each reversal is equivalent to replacing arbitrary `F` with its inverse, yielding four family declarations. Apply these to four nested W004 character sets: first 30; then additionally `"'(),-.:;!?`; then additionally `0123456789`; then additionally `abcdefghijklmno`. The sets have sizes 30, 41, 51 and 66. These are explicit restrictions on plaintext representation.

For the first bound, partition cells by the same clock value modulo 83 and traversal direction. Even if each resulting group is allowed a separate unrelated permutation, at most `K` distinct ciphertext ranks can decode to a `K`-entry set. Therefore the sum of the counts outside the top `K` ranks in the groups bounds the number of exceptions. For the second bound, make a matrix `C[x,y]` of the total exception cost charged to using the hypothetical edge `F(x)=y`. For a normalized forward ciphertext `y`, charge against `x+s` outside the palette. For a normalized reverse ciphertext `x`, charge against `y+s` outside the palette. Independently reconstruct the matrix by iterating over possible plaintext ranks and derive the independent-group count directly from physical rows. Compute the two feasible dual bounds by subtracting row minima then residual column minima, and by reversing this order. Check every dual inequality. Report the largest certified bound. A positive value excludes zero exceptions in the corresponding finite palette under this model, and a zero leaves compatibility UNKNOWN. Never choose a key, run a matching algorithm or emit a candidate plaintext from this test.

Use 16 supplied reciprocal controls on the Eye geometry, one per declaration and palette, sampling 1,027 allowed ranks and a uniform permutation with `Random(20261203320)`. Require zero certified exceptions and zero cost for the planted permutation. Independently enumerate all permutations on 96 size-five packets with six row groups, fixed seeds from `Random(20261203323)`, and mixed planted and generic ranks. Check bounds against the true minimum. Compute the same four-declaration, four-palette analysis on the 39 original prefix/histogram nulls, then 39 new per-body permutations of glyph labels within exact full-body count buckets, fixing all labels present in that body's first 24 cells. Visit bodies in natural order, counts ascending, and glyphs ascending before each shuffle using `Random(20261203321)`. This second null preserves every within-body equality, length, histogram and adjacent inequality. Ranges are descriptive and the conclusion uses the exact bound only. A 600-second cap covers the complete run. The separate group bound and reciprocal-edge certificate differ from W222's arbitrary local-swaps clock, which has no paired inverse reader.

## Follow-up 2 — Check registered copies against reciprocal row traversal

Fixed 2026-12-04T23:28:58Z after Follow-up 1 and before computing any copy compatibility results. Use the 18 half-open body-position alignments in the atlas. Grade each window separately, P01–P05, P06–P18 and the union, with exact duplicate comparisons removed within each scope. Use both full intervals and intervals trimmed by four cells at each end. Assume only for this check that each aligned comparison is exact plaintext equality. The observed ciphertext isomorphs alone do not establish this premise. [Atlas passage table](../EYE_PASSAGE_CONTEXT_ATLAS_20261029.md#passage-table)

In the fixed-clock arm, keep both W319 clocks and both assignments, replacing the supplied chart composition with one arbitrary permutation `F` and its inverse. For a ciphertext rank `c` and row phase `s`, write its unknown plaintext rank as `s + U(c−s)`, with `U = F⁻¹` on outbound rows and `U = F` on return rows. Regard each evaluated `U(r)` as a graph node, tagged by which permutation supplies it. Every copy comparison gives a difference edge between two nodes with difference fixed by the phases. Contradict the conjunction only on a nonzero cycle sum or two distinct inputs of the same permutation forced to the same output. Use BFS with signed path witnesses and verify complete decisions independently with a weighted union-find. Rebuild witness equations from physical rows and replay each signed coefficient, including each zero-residual tie. A surviving graph leaves feasibility UNKNOWN. Do not assign graph origins or any unknown chart entries.

In the more permissive arm, allow a separate arbitrary reciprocal permutation pair for each native row ordinal, common to all bodies within that ordinal. Use same-ordinal alignments only and the two direction assignments without distinguishable reversals. In the same direction, a copy must have the same raw glyph. In opposing directions it must give a partial injective map from the East glyph to the West glyph because the map is the square of a permutation (up to inversion). A repeated source with different target, or the reverse, contradicts that condition. Check by independent duplicate-pair comparison and replay every rejecting witness. A survivor does not certify a permutation square. For each pooled scope, additionally report the number of greedy witnesses disjoint in physical trigram cells. These are lower bounds on the number of comparisons that must be dropped, with the original coordinates and copy premise held fixed.

Use 24 full-size supplied-copy packets, six per fixed declaration, with `Random(20261203324)` and fresh reciprocal permutations. Draw a common synthetic plaintext rank for each equivalence component formed by the atlas comparisons and disallow adjacent output doubles. For another eight packets, four per routing, use fresh independently drawn reciprocal permutations at each row ordinal, with the same source constraints and `Random(20261203325)`. Require the true declared scope to pass and verify that the synthetic source really copies every atlas position. Qualify the graph and its witness replay against independent permutation enumeration on 96 size-five packets, alternating true copies and generic ciphertext, with `Random(20261203326)`. Compare both arms and both views over the same 39 prefix-24 histogram controls and 39 prefix-24 equality-preserving label controls from Follow-up 1. These comparisons are descriptive. A contradiction applies only when the nominated copies are exact. A 600-second cap covers the run.

## Follow-up 3 — Test the row-equality restriction on Finnish and English reference text

Fixed 2026-12-04T23:32:46Z after Follow-up 2 and before opening these reference editions for this item. A constant bijection throughout one native row pair preserves every equality and inequality within that row. This is independent of both charts, the phase, and the route. Compare the nine body stencils with contiguous source windows in the two pinned Gutenberg Kalevala editions. Reuse W222's 50-rune extraction and its NFC/uppercase A–Z/ÅÄÖ letters-only and letters-plus-space normalizations. Replace each maximal nonletter span with one space in the latter scheme and trim rune edges. Never cross rune boundaries. Use the same raw-marker removal and 66 retention as in the main trial. [Reference editions](../../data/reference_texts/README.md) · [Normalization already used by W222](../../scripts/work/W222/source_doubles.py)

For every start in each of the four edition/normalization cells and nine body lengths, count opportunities with no double inside any native row and those matching every row's complete equality pattern. Also count each individual row pattern at that row's physical offset among possible full-body starts. Use bitsets indexed by text position for equality at every required lag, and independently compare every Eye row's exact candidate start set using predecessor distances and a rolling all-distinct check. Independently recount every no-double start through first-double positions. A body with zero compatible starts excludes that exact contiguous source and normalization for that body under any constant within-row substitution. A nonzero count means there are compatible row equality patterns only. No chart is inferred, and do not emit source strings or start locations from this check.

Use `Random(20261203327)` for 96 tiny exhaustive checks of both routes and 16 planted full-size windows enciphered by independent arbitrary row permutations. For each full-size plant, add a same-position negative by changing one glyph to match an originally different in-row neighbor and require exact rejection at the planted start. Run the row-pattern counts for the same 39 prefix-24 histogram controls, which preserve the body and shape but may break equality patterns. Assert invariance on the 39 equality-preserving label controls from Follow-up 1. Treat the controls as descriptive. Cap this follow-up at 600 seconds.

## Follow-up 4 — Isolate a consequence unique to reciprocity

Fixed 2026-12-04T23:35:40Z after Follow-up 2 and before extracting the opposite-direction partial maps. In the exact-copy conditional test, use only opposite-side aligned comparisons at the same native ordinal. Keep the 18 atlas windows and three pooled scopes, and both full and trim-four views. Allow a completely different pair of inverses for each ordinal. Orient each arrow East glyph to West glyph. For a common plaintext rank the arrows must be part of a square permutation `Q`: if `c_E=F(p)` and `c_W=F⁻¹(p)`, then `Q(c_E)=c_W` with `Q=F⁻²`. Compare with the weaker model of two unrelated directional permutations, under which only partial injectivity is required. Deduplicate identical arrows. A map conflict also rejects the weaker model. A square obstruction on an injective arrow set would specifically use reciprocity. Qualify against the same 39 histogram shuffles and 39 equality-preserving label controls for descriptive comparison. No result is a plaintext recovery or evidence that the atlas actually aligns copies.

For an injective partial map, decompose its graph into closed cycles and open paths, including an isolated vertex as a one-vertex path. Any completion partitions the paths into cycles whose lengths are sums of their vertex counts. A permutation is a square precisely when it has an even number of cycles of every even length. Use one new cycle of each even length with an odd number of already closed cycles. Enumerate which path multisets can provide these sums, keeping only component sizes. For any residual paths with at least one odd length, form odd cycles by joining all when the total is odd, or by putting one odd path apart when the total is even. When residual paths are all even, their sizes must partition into two equal sums so they can close as two cycles of the same length. Empty residuals pass. This decision assigns no chart entries. Cap the total follow-up at 600 seconds. A capped scope is UNKNOWN.

Also verify the certificate that at most 41 prescribed distinct arrows on 83 vertices always admit a square completion if injective. For a partial map with `m` arrows and `v` vertices in closed cycles, at least `83−2m+v` vertices have no incoming or outgoing arrow. Use these singletons to supply each unpaired even closed cycle length, whose sum is at most `v`. At `m≤41` at least one singleton remains, so the residual paths can close in odd cycles. The bound is sharp if a fixed loop and 41 isolated two-vertex paths prescribe 42 arrows: the paths sum to 82 but their even lengths cannot partition into two copies of total 41. Removing an arrow from one path permits completion. Verify all injective partial maps for sizes one through six by enumerating every square and every restriction. On size 83, replay the sharp case and its repair, a missing even-length partner and its repair, and competing deficits that are individually possible but jointly impossible. Also check 32 seeded random restrictions of actual squares using `Random(20261203328)`. Independently reconstruct the graph for every Eye row group from the physical stencil and verify each decision. Keep only the sizes and arrow witnesses.

## Follow-up 5 — Compute the exact repertoire cost with the clock removed

Fixed 2026-12-04T23:37:51Z after Follow-up 4 and before computing the unrestricted-row repertoire costs. Keep the four nested palettes, the W004 rank identification and native row ordinal in every body. Give every ordinal an independent arbitrary reciprocal permutation, so the two W319 row clocks and any phase common to an ordinal are absorbed into these permutations. In East/West routing, outbound ciphertext ranks permitted by a plaintext palette `P` are `F(P)` and return ciphertext ranks permitted by `P` are `F⁻¹(P)`. The two sets have cardinality `K=|P|` and each contains exactly `q` ranks from `P`, where `q=|P∩F(P)|=|P∩F⁻¹(P)|`. Conversely any two such sets with the same `q` can be realized by a bijection: split each side into its two palette classes and check that all four source and target block sizes agree. For each ordinal and each feasible `q`, the maximum count within palette is the sum of the top `q` inside-`P` frequencies and top `K−q` outside-`P` frequencies in each direction. Maximize the count over this finite range, discarding the maximizing `q` and all potential rank sets. This gives the exact exception count. The comparison model allows unrelated maps for the two directions and retains the top `K` frequencies independently. Under row parity only one direction is called per ordinal, so the exact count uses its top `K` pooled frequencies. A gap over the unrelated control uses reciprocity; a positive exact count rules out a completely in-palette text in this scope. Do not choose chart entries or emit text.

Rebuild Eye counts from physical rows and independently enumerate permitted palette subset pairs on 96 size-five packets using `Random(20261203329)`. Check both against complete permutation enumeration and use 16 full-size supplied arbitrary-row positive packets with `Random(20261203330)`. Replay the four palettes and both routing rules on the same 39 histogram shuffles and 39 equality-preserving label controls from Follow-up 1. Treat the null ranges as descriptive. Allow 300 seconds.

## Follow-up 6 — Replay the retained transcripts and certificates standalone

Fixed 2026-12-04T23:39:38Z after Follow-up 5. Consume the main outputs and receipts without importing the trial, physical reconstruction or copy solvers. Determine each physical eye's triangle and pupil slot from its own row and column, compare the rebuilt canonical trigrams with the two derived inputs, and re-encrypt every stored Eye and null string by matching the entry and exit wires directly. Regenerate the null packets from each recorded seed, replay every rejected packet boundary and accepted tail attempt count, and verify all palette-based null selections and readable-audit files. Reconstruct the coefficients of every stored Eye copy witness and verify the stated disjoint cell counts. Corrupt a single known transcript character and one copy certificate coefficient on temporary in-memory copies and require the audit to reject the changes. A disagreement invalidates the affected output until resolved. This audit introduces no new cipher setting or verdict rule.

## What was run

Run from the repository root with Python 3.9.6 using `python3 -B` and the script path in the table. The receipts preserve the input pins, null seeds, exact menus, counts and regeneration paths. The actual-input trials were fixed literal substitutions. The follow-ups used necessary conditions or exact compatibility counts with no inference of an unknown Eye table.

| Stage | Script | Measured seconds | Receipt |
|---|---|---:|---|
| Literal menu, supplied-key qualification and matched shuffles | [trial.py](../../scripts/work/W319/trial.py) · [endpoint_replay.py](../../scripts/work/W319/endpoint_replay.py) | 15.254 | [Trial](../../results/work/W319/trial.json) |
| Fixed-clock palette certificates | [profiles.py](../../scripts/work/W319/profiles.py) | 32.740 | [Profiles](../../results/work/W319/profiles.json) |
| Conditional exact-copy checks | [copies.py](../../scripts/work/W319/copies.py) | 14.809 | [Copy checks](../../results/work/W319/copies.json) |
| Reference text row patterns | [source_shapes.py](../../scripts/work/W319/source_shapes.py) | 289.512 | [Source census](../../results/work/W319/source_shapes.json) |
| Partial permutation-square completion | [square.py](../../scripts/work/W319/square.py) | 2.771 | [Square checks](../../results/work/W319/square.json) |
| Independent row palette minima | [row_profiles.py](../../scripts/work/W319/row_profiles.py) | 2.164 | [Row profiles](../../results/work/W319/row_profiles.json) |
| Standalone transcript and certificate replay | [audit.py](../../scripts/work/W319/audit.py) | 5.130 | [Audit](../../results/work/W319/audit.json) |

The literal run was 2026-12-04T23:24:23Z–2026-12-04T23:24:39Z. The two-chart tables agreed at all 83 ranks in each direction and remained exact inverses under every translation. The body chart was exactly 0–82. After dropping the nine raw markers, all nine retained starts were 66. The bodies had 98–136 trigrams and 43 native row pairs between them. The 16 supplied-setting packets recovered 32 bodies and 5,920 characters exactly. Each packet's supplied setting was the only declaration to recover both languages together. The 39 matched shuffle packets took 41 seed draws and changed 784–802 cells each. The equality-preserving nulls used in follow-ups changed 494–542 glyphs per packet.

The source census first stopped in the synthetic checks because Python 3.9 lacks `int.bit_count`. The compatible population count preserved the frozen test and the retry completed all four source cells. The first standalone audit stopped on a missing `null_prefix` field in the trial receipt. The receipt and generator now state the frozen prefix explicitly, and the complete audit succeeded. Decoded transcripts reside under the ignored `generated/work_W319/scratch/` directory, with sizes and hashes in the trial receipt. The seven compact receipts total 868,475 bytes. The largest is 517,822 bytes.

## Results

### Literal trial

I read all 108 complete Eye outputs and all 108 bodies from the 12 selected null decodes. None contained a coherent complete body or a sustained sentence or passage. The longest Eye run in the ordinary 30-character palette was seven characters. For the selected nulls this ranged from five to nine. The count was descriptive. Each of the 108 Eye and 4,212 null declaration–body results replayed exactly, including all raw frames.

| Clock | Assignment | Eye 30-palette count out of 1,027 | Range across 39 matched nulls | Null draw read in full |
|---|---|---:|---:|---:|
| Ordinal | East/West | 375 | 364–386 | 15 |
| Ordinal | East/West reversed | 371 | 359–385 | 21 |
| Ordinal | Row parity | 372 | 364–386 | 15 |
| Ordinal | Row parity reversed | 374 | 359–385 | 9 |
| First index | East/West | 359 | 354–412 | 2 |
| First index | East/West reversed | 350 | 351–413 | 2 |
| First index | Row parity | 357 | 354–413 | 2 |
| First index | Row parity reversed | 352 | 354–412 | 2 |
| Ordinal | Teleportatium at both ends | 371 | 362–387 | 15 |
| First index | Teleportatium at both ends | 352 | 349–411 | 2 |
| Ordinal | Buried Eye at both ends | 375 | 362–384 | 4 |
| First index | Buried Eye at both ends | 357 | 360–415 | 11 |

### Follow-up 1 results

Each value is a certified lower bound on outside-palette cells over all reciprocal permutations. Reversing the direction assignment exchanges the names of the arbitrary permutation and its inverse. All 16 full-size permitted-palette controls gave zero in their planted scopes. Tiny enumeration confirmed every bound across 288 palette cases, with 243 tight bounds. The two Eye matrix constructions and all stored per-entry dual inequalities agreed.

| Clock | Routing | 30 characters | 41 characters | 51 characters | 66 characters |
|---|---|---:|---:|---:|---:|
| Ordinal | East/West | 256 | 137 | 58 | 16 |
| Ordinal | Parity | 340 | 204 | 115 | 25 |
| First index | East/West | 327 | 162 | 80 | 4 |
| First index | Parity | 350 | 204 | 115 | 25 |

In the 66-character palette, matched-histogram control ranges were 5–25, 26–42, 0–16 and 26–42 in table order. The equality-preserving control ranges were 1–27, 27–39, 0–15 and 27–39. Positive bounds are exact incompatibility certificates for a completely in-palette text, with the null ranges showing that such bounds can also arise from the matched controls. [Full tables and dual certificates](../../results/work/W319/profiles.json)

### Follow-up 2 results

All four fixed-clock and both independent-row scopes contradict the pooled exact-copy premise in both views. The pooled full and trimmed comparisons numbered 365 and 269 after deduplication. Greedy disjoint counts bound how many individual comparisons must be dropped if the surviving comparisons are all assumed exact.

| Scope | Full windows contradicted /18 | Full disjoint pooled proofs | Trim-four windows contradicted /18 | Trim-four disjoint pooled proofs |
|---|---:|---:|---:|---:|
| Ordinal East/West | 18 | 85 | 11 | 63 |
| Ordinal parity | 17 | 142 | 17 | 110 |
| First index East/West | 16 | 87 | 10 | 64 |
| First index parity | 18 | 143 | 18 | 111 |
| Independent rows East/West | 7 | 67 | 7 | 50 |
| Independent rows parity | 17 | 135 | 17 | 104 |

All 32 full-size supplied-copy packets passed their true scopes in both views. Tiny enumeration found 47 impossible cases, with 46 independently certified by the graph test. All 39 histogram shuffles and 39 equality-preserving label controls also contradicted each pooled scope in both views. This is a property of the nominated exact-copy model and supplies no special corroboration for the portal mechanism. [Witnesses and matched controls](../../results/work/W319/copies.json)

### Follow-up 3 results

Each corpus/normalization and every body had possible starts with no within-row doubles. The complete within-row equality and inequality pattern was more restrictive. No first native row matched at any eligible source start in either edition under either normalization, so every full-body pattern also failed. All 39 matched histogram packets likewise yielded zero exact whole-body matches. Equality-preserving controls retained the same pattern for every native row. The independent predecessor replay agreed with every Eye row's start set. All 96 tiny checks, 16 full-size positives and their 16 single-replacement negatives passed.

| Edition and normalization | Contiguous starts pooled over nine lengths | Starts with no within-row double | Exact whole-body pattern starts |
|---|---:|---:|---:|
| English, letters | 5,201,374 | 148,548 | 0 |
| English, letters and spaces | 6,369,331 | 782,629 | 0 |
| Finnish, letters | 4,005,823 | 7,406 | 0 |
| Finnish, letters and spaces | 4,619,074 | 32,167 | 0 |

These are overlapping windows, counted descriptively. Several short final rows had matches even though the full paths were empty. [Counts by body, row and null packet](../../results/work/W319/source_shapes.json)

### Follow-up 4 results

The full and trimmed views left 24 and 19 injective opposite-direction row groups across the individual and pooled scopes. All admit square completion. Their largest arrow sets had 21 and 18 distinct arrows, below the sharp 41-arrow guarantee. The pooled views each had three row groups with map conflicts. For example, the full view's row ordinal 1 requires `49→19` at E2:35/W1:30 and `49→74` at E5:36/W4:37. Such a conflict already rejects two unrelated directional permutations under the exact-copy premise. The Eye scopes and both null cohorts had zero square-only rejections.

The size-based decision matched exhaustive enumeration on all 15,125 injective partial maps for sizes one through six. It agreed with all six constructed size-83 cases and 32 supplied-square restrictions. The 42-arrow sharp example and its 41-arrow repair both passed their expected outcomes. [Square completion checks](../../results/work/W319/square.json)

### Follow-up 5 results

These are exact minima over an independent arbitrary map for each row ordinal. With two unrelated maps, one per East/West direction, the exact minima are the corresponding frequency bounds. Adding the inverse requirement forces four additional exceptions for the 30-entry palette and one for the 51-entry palette. With the broadest tested profile, the East/West minimum is zero in this free-row scope. The four-character fixed-clock certificate uses the first-index clock with one common base permutation. Parity routing with one map per row still forces 25 exceptions. All 16 full-size plants and 96 tiny exact checks passed.

| Palette size | East/West inverse relation | East/West unrelated maps | Row parity |
|---:|---:|---:|---:|
| 30 | 260 | 256 | 340 |
| 41 | 137 | 137 | 204 |
| 51 | 59 | 58 | 115 |
| 66 | 0 | 0 | 25 |

The reciprocal East/West 30-character minimum was 253–282 over histogram controls and 249–287 over equality-preserving controls. The reported counts use the same fixed plaintext and ciphertext rank identification throughout. [Per-row minima and both matched control menus](../../results/work/W319/row_profiles.json)

### Follow-up 6 results

The standalone pass assigned pupils to trigrams from their physical coordinates and reproduced all 1,036 input trigrams. It independently regenerated all matched shuffle attempts, checked each of the 12 null selections, and replayed all 1,491,840 physical digits of the 4,320 decoded bodies. It also checked 209 individual copy witnesses and 2,272 cell-disjoint witnesses, with disjointness tested within each scope. It rejected both seeded corruptions. [Standalone audit](../../results/work/W319/audit.json)

## Limits

The literal miss closes the eight supplied-chart declarations with their specified framing, chart interpretation and row clocks, plus the four explicit same-chart controls. Exact replay checks implementation and framing. The readability rule grades decryption. The arbitrary-chart palette results require the specified character repertoire, the ranked identification and the declared sharing of maps across rows and bodies. The conditional copy results require exact aligned plaintext equality at the atlas positions. The source census covers contiguous windows in two named editions with two normalizations. The Eye language, source, other uses of glyph 66 and encoders with an update inside a native row remain open. The recovery gate was unused.

This item reached the limits of the fixed menu and its row-constant extensions before the hourly target. Further repetitions of the literal menu, larger null cohorts or looser portal spellings would leave the demonstrated compatibility conditions unchanged. A substantive continuation needs a sourced rule for a within-row update or a different source representation.

## Next

If a source supplies a specific within-row update tied to the portal, qualify it on supplied-key packets that cross native joins, then register one bounded literal trial. Estimated cost 60–90 minutes.

WORK_SUMMARY id=W319 verdict=NOTHING readable=no gate=none eye_data=yes minutes=23
