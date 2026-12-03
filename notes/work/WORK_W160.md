# W160 — Trace which catalogue edges link E4 and W4 (Codex worker, GPT-6.2 Sol, 2026-12-03T19:37:12Z–2026-12-03T19:56:53Z UTC)

## Result

The January recipe reproduced all four published catalogue and equality-group counts. All three whole-core catalogues imply the 23 consecutive operation equalities behind the published E4/W4 fixed-top contradiction.
The exception means zero-based framed E4:68, or zero-based body E4:67. Removing it from all three covering instances disconnects W4:71 from E4:68, preserves the W4:71–E5:69 edge, and removes all detected fixed-top return conflicts in the tested graphs.
In both 100-length catalogues, removing only the two E4 instances that start at 68 leaves the path E4:68 → E5:69 → W4:71. Neither independent literal rule restores E4:68 after the full cut.
E4:68 is the unique single-cell repair of the return check in the 100-length catalogues. This concerns proposed operation equalities in a fixed-top model. Cipher feasibility and plaintext remain unresolved.

## Test as fixed before running

Protocol fixed 2026-12-03T19:38:33Z, before opening either derived Eye input. The first pass is an exact audit of declared equality relations. It fits no cipher key and makes no statistical or readability claim.

### Inputs and scope

Rebuild all nine framed panels in E1,W1,E2,W2,E3,W3,E4,W4,E5 order from the rows in `data/derived/messages.json`, using the paired-row triangles in [corpus.py](../../scripts/corpus.py). Compare every index, value, digit triple, triangle direction and row pair to `data/derived/trigrams.csv` and the JSON metadata. Use zero-based framed indices (CSV indices) as the graph coordinates, zero-based body index = framed index − 1. Index 0 is the frame. The constructive policy's corpus loader reads the full array and the policy indexes directly into it, so its E4:68 is framed 68, body 67. The earlier report uses one-based full and one-based body positions. Its 23-column recurrence starts at E4/W4 framed 68/71, with preceding 67/70 and last linked pair 90/93. Check the [atlas](../EYE_PASSAGE_CONTEXT_ATLAS_20261029.md) P09 and P12 registered spans and show the coordinates in both systems. Historical witness and answer files are outside the inputs.

### Catalogue menu

- January 50/5. Scan lengths 2 through 50, all legal starts including the terminal start, in increasing length, panel, start order. Canonicalize repeats by first occurrence, write singletons as dots, and keep every occurrence including identical and same-panel occurrences. With Extend on, group signatures by their outer-dot-trimmed core and instance count, taking the longest full signature with first scan-order tie winner. Then require at least two instances and five distinct repeated labels. Link only the trimmed core. There is no redundancy removal. Check all four historical totals independently: 18 patterns, 39 instances, 100 nontrivial whole-core components and 42 nontrivial repeat-anchor components before unlinking and without prefix edges. If any count differs, record a reconstruction discrepancy and leave conclusions about the reported January policy unresolved. Retain the pinned algorithm's results as such.
- September 100/3. Scan lengths 2 through 100. With Extend off, require both endpoints to repeat. Keep signatures with at least two instances and three distinct repeated labels, allowing identical sequences. Remove a shorter signature only if every one of its occurrences is contained in an occurrence of the same single longer eligible signature and the longer signature restricted at the corresponding offset canonically equals the shorter one. Compare against all eligible signatures before removal.
- Constructive 100/2. Reconstruct the constructive generator from the full arrays with shared sections retained, endpoint repeats required, the same single-longer-signature pruning rule, and minimum two instead of three repeated values. Apply the same rule with minimum three for the named site15 target, and check its catalogue equivalence to September 100/3. Thus there are three distinct catalogue recipes; use the two named 100/2 policy variants to test with and without the separate literal prefixes. The literal-sections variant uses a different extra-link recipe and is outside this first menu.

[F2159-9–12](../gather/GATHER_2159.md#information) and the [independent check](../check/CHECK_2159.md) give the dated settings, earlier group counts and exception. The pinned [January generator and core selector](https://github.com/tomster12/eye-inspector/blob/e67fbdd1f35ba47567a6cc3e915211016c5c8a55/index.js#L186-L274), [September redundancy check](https://github.com/tomster12/eye-inspector/blob/071bb6e0797aa5dd36626378bb9d638160fbeccb/index.js#L269-L346), [constructive loader and builder](https://github.com/Macuyiko/noita-eyes/blob/88180e43277bcae56584691d12b0cb4a3a121313/minimal_gak_repro/policy.py#L15-L20) [policy column rules](https://github.com/Macuyiko/noita-eyes/blob/88180e43277bcae56584691d12b0cb4a3a121313/minimal_gak_repro/policy.py#L215-L251), and [formal rule paragraphs](https://github.com/Macuyiko/noita-eyes/blob/88180e43277bcae56584691d12b0cb4a3a121313/some_witnesses/FORMAL.md#L129-L157) resolve recipe details. The targeted ledger and research-map search found the prior conditional E4/W4 contradiction and earlier scans of isomorph incidence. [W041](WORK_W041.md) compared a different scanner's occurrence bounds with a fixed set of anchors and identified the E4/E5/W4 overlap. This audit rebuilds the generation and pruning rules and compares equality components and provenance at the overlap.

### Graph menu and decision rule

Build 24 graphs, crossing the three catalogues with all-core versus repeat-anchor columns, E4:68 retained versus removed from every covering occurrence, and literal prefixes absent versus added. Each eligible aligned column is a clique among its occurrence cells, with one provenance item per signature, column and pair of starts. A repeated glyph does not link different offsets inside one occurrence. Unlink by deleting the exact cell from each eligible column before emitting edges, keeping edges between all surviving peers. Literal prefix edges compare each pair from framed index 1 and stop at its first mismatch. They are added after unlinking and may include the target only if they independently reach it. Compare components of exact cells, including singleton labels when needed, with canonical label the earliest cell in natural panel/index order.

Record edge and closure differences between all three pairs of catalogues under the eight matched graph settings, and between all-core and repeat-anchor linking within each catalogue under the four matched unlink/prefix settings. Order pairs lexicographically by their naturally ordered framed cells. For each comparison record the first changed connectivity relation and first changed direct edge, if any, with shortest paths or component endpoints. Also compare retain versus unlink and without versus with-prefix under matched settings. Give shortest before/after paths for every one of the 23 E4/W4 equalities, distinguish direct edges from links through another occurrence, and log changes involving E4:68 and its surviving peers. Run the fixed-top return check only when its whole aligned run of equality operations is present. A continuous linked suffix is checked against its own immediately preceding tops as a separate exact control, not treated as the original 23-operation premise.

Require 12 specified small graph controls before the Eye run, including a third-occurrence bypass surviving removal of one direct edge, a fully removed vertex, and a real prefix bypass control. Independently reconstruct catalogues from previous-occurrence gap signatures and verify components by closing column memberships without assuming the primary edge construction. Independently replay each published path at its exact cells, including column positions, ciphertext values, component labels and shortest distance, and verify disconnected queries across the same finite menu. For this deterministic audit a policy change counts only if it has a replayed edge or path difference. A replayed change in the known local fixed-top premise is a new, scoped Eye structural lead (SIGNAL). A change elsewhere alone documents a recipe difference, with no E4/W4 lead. If the January counts fail, any claim about that historical policy stays unresolved. If verification fails or the local connection remains ambiguous within the fixed menu, report UNCLEAR. If all relevant relations agree under the declared comparison, report NOTHING. No shuffled null is needed for equality of named finite graphs. The alternate-route and overlap controls test the inference instead.

The 12 graph controls cover internal dot coverage, no equality between distinct offsets with the same letter, an aligned-cell cut, an out-of-window no-op, surviving clique peers, a two-edge route through a third panel after dropping a direct provenance source, an all-occurrence cut across different column offsets, an adjacent-cell indexing guard, prefix restoration, prefix termination at the first mismatch, outer-dot trimming, and duplicate provenance preserving a direct relation. Controls use declared tiny pattern subsets so their expected graph is known in advance.

### Follow-up 1. Audit incomplete removals and the two framing choices

Fixed 2026-12-03T19:45:13Z after reading the primary receipt, before running the follow-up. For each of the three catalogues enumerate every subset of memberships of framed E4:68 in the linked core columns. Cross these with the two column scopes and the two prefix settings. Delete just the selected memberships and leave all other columns intact. An alternate route requires a missing direct edge, a positive independently measured distance of at least two, and exact intermediate cells and origins. Record the inclusion-minimal disconnecting subsets and distinguish them from subsets that erase only the direct edge. Verify the empty and full masks against the original graphs. Replay the same 23 queries for the erroneous body-index interpretation, framed E4:69, with both column scopes and both prefix settings on each catalogue. This diagnoses the different removal without using the outcome to choose a coordinate system. As the strongest recorded alternative to the prefix branch, implement the named constructive 100/2 literal-section variant with the actual all-core exception. Keep every same-index cross-panel run of equal cards of length at least two, and exclude isolated matches. Test this branch both with and without the exact exception. Report whether either optional literal rule reaches the target cell. Require independent incidence and shortened-window replay in all arms, and include small examples of an interrupted run and a surviving third occurrence.

### Follow-up 2. Localize the surviving fixed-top recurrence conflicts

Fixed with Follow-up 1 before running. For each of the 24 primary graphs and the two literal-section graphs, enumerate every unordered pair of aligned cell runs of consecutive implied equality of operations, at a constant offset between legs. Each maximal run includes the observed pair immediately preceding it when both exist. In a fixed-top model, each equal pair of operations applies the same position permutation to the two decks. The initial position-to-position correspondence therefore maps the entire observed card stream of the aligned run on one leg to its counterpart on the other. Two observations that are equal on exactly one leg certify a conflict. Compare the published preceding-common-card check with this broader exact return check, and count separately the runs and distinct observation pairs with a conflict. For the January-only per-pattern check, use all occurrence pairs and the trimmed core, the same-card predecessor and its first conflicting return, with no cross-pattern links. Compare resulting counts with the published three-pattern statement without changing the criterion.

Use an independent origin-to-cell component replay and verify maximal runs by direct offset sweeps through every unordered panel pairing, including positive-lag same-panel alignments. Independently validate the return rule by enumerating all observation pairs within each run. As an additional control, exhaust all pairs of length 1–5 no-double ternary strips and all equal-operation masks, once per length. Verify both reachability segmentation and the matched-position disagreement test. On the Eye graphs report scopes and link-removal comparisons, and provide full independently measured provenance paths for each printed certificate. A certificate survives after unlinking only if its same observation pair still has all intermediate operation links. This is an exact conditional contradiction screen. A zero count leaves satisfiability UNKNOWN.

### Follow-up 3. Test whether another single cell removes the same conflicts

Fixed 2026-12-03T19:49:24Z after reading the recurrence receipt, before running the cut search. On the six intact whole-core graphs for the three catalogues with and without prefixes, and the intact constructive literal-section graph, permit one arbitrary framed cell to be removed from every pattern column containing it. Extra literal edges continue to apply independently. Test all 1,036 possible cells against all of that graph's exact return certificates from Follow-up 2. A cell repairs the screen only if it destroys every certificate. Because the operation removes edges only, any certificate present after removal must already appear in the baseline.

For the first implementation, derive a necessary candidate list by choosing a shortest provenance path for each operation link in every certificate. A candidate must hit at least one chosen path in each certificate on an edge that can be removed by unlinking the cell. Rebuild and replay every candidate graph. Independently visit all 1,036 candidates by traversing the original column-incidence graph, skipping an omitted cell's pattern memberships on both entry and exit, while permitting its literal memberships. Compare the sets and retained certificate counts. Run the full recurrence screen again for every accepted cell. Use a five-cell paired control with four valid repairs and the same-shape control with an uninterrupted post-marker literal prefix protecting the conflict from any pattern unlink. This is a uniqueness test for a single-cell repair of the declared screen.

### Follow-up 4. Count the minimum extra dot-column assumptions behind each conflict

Fixed 2026-12-03T19:54:06Z after seeing the single-cell results, before running the premise audit. Start from the repeat-anchor graph for each of the same seven intact whole-core settings, retaining its optional literal rules. Allow a dot column inside a pattern core to be switched on as one assumption, equating all of its occurrence cells. For each of the already enumerated fixed-top return conflicts, find the minimum number of these columns needed to supply all intervening operation equalities. Dot columns are counted by signature and offset, including separate signatures with the same coverage. Decompose each witness by full-graph component, since a column cannot affect more than one component. Try subsets in increasing size inside each component, and require a positive connectivity certificate at the minimum. Independently search the reachable partitions with breadth-first search, re-derive dot memberships from the gap-signature incidence replay, and check the selected paths in the merged graph. Set a cap of 100,000 subset or partition states per component, with any cap reported as UNKNOWN for that minimum. Check tiny three-peer, two-edge relay, anchored-relay and impossible-demand examples before access. Report the lowest additional assumption count per graph and the count for the original 23-operation E4/W4 conflict.

## What was run

All scripts ran serially per command with Python 3.9.6. The receipt contains all 24 primary graph settings and 60 comparisons. The full Eye framing comparison checked all 1,036 triangles against both derived files. I read the selected route, edge and return certificates in the receipts.

| Run | UTC on December 3 | Wall time | Output |
| --- | --- | ---: | --- |
| `python3 -B scripts/work/W160/audit.py --controls-only` | 19:43:28 | Under 1 s | All 12 graph controls passed |
| `python3 -B scripts/work/W160/audit.py` | 19:43:44–19:43:47 | 3.00 s | [Primary receipt](../../results/work/W160/audit.json) |
| `python3 -B scripts/work/W160/followup.py --controls-only` | 19:47:31 | 3.30 s | Literal, partial-removal and exhaustive recurrence controls passed |
| `python3 -B scripts/work/W160/followup.py` | 19:47:38–19:47:55 | 17.26 s | [Follow-up receipt](../../results/work/W160/followup.json) |
| `python3 -B scripts/work/W160/one_cell.py --controls-only` | 19:50:02 | 0.24 s | Four planted repairs and zero prefix-protected repairs |
| `python3 -B scripts/work/W160/one_cell.py` | 19:50:06–19:50:31 | 25.04 s | [Single-cell repair receipt](../../results/work/W160/one_cell.json) |
| `python3 -B scripts/work/W160/premise_cost.py --controls-only` | 19:55:05 | 0.25 s | Four exact minimum controls passed |
| `python3 -B scripts/work/W160/premise_cost.py` | 19:55:16–19:55:22 | 5.96 s | [Dot-column premise receipt](../../results/work/W160/premise_cost.json) |

The first controls invocation encountered a Python-version mismatch in a strict zip check. The first corpus check confused the common opening glyph with the frame marker and stopped before the catalogue loop. The check was corrected to require nine distinct markers and common glyph 66 at framed index 1. One synthetic third strip accidentally shared a second two-cell literal run. Changing its synthetic cell restored the intended isolated-match control before the follow-up Eye run. All four final receipts reproduced byte for byte.

## Results

### Coordinate reconstruction

The nine zero-based frame cells hold 50, 80, 36, 76, 63, 34, 27, 77 and 33. Removing them leaves 1,027 body glyphs, each panel starting with card 66. The published one-based full positions 68/71 and 91/94 correspond to framed pairs 67/70 and 90/93, respectively. The 23 proposed equal operations lie between those observations, starting at framed E4:68/W4:71.

| Role | Framed E4 / W4 indices | Body E4 / W4 indices | Cards |
| --- | --- | --- | --- |
| Preceding top cards | 67 / 70 | 66 / 69 | 26 / 26 |
| First proposed equal operation | 68 / 71 | 67 / 70 | 79 / 63 |
| Final proposed equal operation | 90 / 93 | 89 / 92 | 26 / 21 |

P09 replayed as a 34-cell bijective relabelling from E4:68 to W4:71. P12 replayed as a 30-cell bijective relabelling from E4:68 to E5:69. Their common 30 cells also gave a direct W4:71 to E5:69 bijection. Each of those three window replays had zero literal aligned matches.

### Catalogue and relation counts

The table gives intact graphs without extra literal edges. Components count only size two or larger. All pattern column numbers refer to zero-based offsets in the full catalogue signature, including any extension flanks.

| Catalogue | Legal windows / endpoint-eligible | Eligible signatures before removal | Retained patterns / instances | Whole-core components / implied pairs | Anchor components / implied pairs |
| --- | ---: | ---: | ---: | ---: | ---: |
| January 50/5 | 39,739 / 39,739 | 18 | 18 / 39 | 100 / 250 | 42 / 112 |
| September 100/3 and constructive minimum three | 58,014 / 8,814 | 49 | 15 / 42 | 129 / 619 | 52 / 254 |
| Constructive 100/2 | 58,014 / 8,814 | 72 | 18 / 56 | 144 / 895 | 58 / 308 |

The 50/5 counts match the published 18, 39, 100 and 42 exactly. Comparing the same settings across catalogue pairs yields these first newly implied relations, in natural framed-cell order. The full receipt includes the first direct-edge differences, shortest paths, and all matched unlink and prefix settings.

| Earlier → later recipe | First new whole-core relation | Whole-core relations added | First new anchor relation | Anchor relations added |
| --- | --- | ---: | --- | ---: |
| January → September | E1:1 ↔ W1:1 | 369 | E1:1 ↔ W1:1 | 142 |
| January → constructive 100/2 | E1:1 ↔ W1:1 | 645 | E1:1 ↔ W1:1 | 196 |
| September → constructive 100/2 | W1:59 ↔ E4:15 | 276 | W2:18 ↔ E3:24 | 54 |

In each of the six comparisons shown, every earlier direct edge and implied relation survives in the later graph. The September-to-100/2 first new direct edge is E1:40 ↔ E3:101 in both scopes. Comparing whole-core to anchors within January first removes W1:32 ↔ E2:37. The same scope change in either 100-length catalogue first removes E1:2 ↔ W1:2.

### Shortest paths and the exception

The intact component label is E4:68 and its members are E4:68, W4:71, E5:69. The shortest E4-to-W4 path has one edge in all three catalogues and both scopes. January supplies three direct sources at signature column 0. Each 100-length catalogue supplies two direct sources at column 0 plus the separate E4/E5 source at column 9. All three catalogues include the three-occurrence signature `AB...C...C......D.A...E...EB.D` from starts E4:68, W4:71 and E5:69. This shared column directly links every pair until the exception is applied.

The exception removes exactly two graph edges and two implied pairs per primary setting. It leaves E4:68 a singleton with label E4:68. W4:71 and E5:69 remain a pair with label W4:71 and a one-edge path from column 0 of the same three-occurrence signature. E4:68 has no path to either peer. The extra literal prefixes leave those components intact. The constructive literal sections add 131 direct edges and 213 implied pairs elsewhere, with zero literal edges incident on E4:68.

The whole-core projection supplies all 23 aligned operation links before the exception and columns 1–22 after it. The predecessor of that surviving suffix is the pair of cards 79/63 and its return check has zero disagreements. The repeat-anchor projection supplies columns 0, 1, 2, 5, 9, 16, 18 and 22 before the exception and drops only column 0 after it. Thus the anchor projection lacks the original uninterrupted chain even before unlinking.

### Follow-up 1 results

All 96 membership-mask cases and 12 shifted-index cases passed the incidence replay. The full three-membership mask is the sole inclusion-minimal disconnecting mask in every scope and prefix setting. In both 100-length catalogues, omitting only the two memberships at E4 start 68 deletes the direct E4/W4 edge but leaves this shortest two-edge route.

| Edge | Signature source | Framed occurrence starts | Column | Cards |
| --- | --- | --- | ---: | --- |
| E4:68 ↔ E5:69 | `A.....A..B....C...C........B` | E4:59 / E5:60 | 9 | 79 / 9 |
| E5:69 ↔ W4:71 | `AB...C...C......D.A...E...EB.D` | E5:69 / W4:71 | 0 | 9 / 63 |

This distance-two path survives in both scopes with or without the prefixes. The corresponding January partial masks always have a direct edge while connected. The wrong-index removal at framed E4:69 cuts aligned column 1 and leaves the E4:68/W4:71/E5:69 triangle intact. It also interrupts the old 23-column chain, so observing that interruption alone cannot identify the intended coordinate.

### Follow-ups 2 and 3 results

If two aligned operations are equal, they apply the same position permutation to the two decks. The correspondence between cards at matching deck positions persists through the aligned run. For each of the 26 graphs, two independent implementations agreed on every maximal linked run and on each mismatched pair of observations. The tiny exhaustive check covered 84,258 equality masks on no-double ternary strips and 123,381 linked runs, with agreement against explicit card bijections.

The January per-pattern common-predecessor screen checked 25 occurrence pairs. The three pairs with a common preceding card all flagged, matching the reported count of three pattern occurrences. These map to one distinct first obstruction at E4/W4, through the three signatures that cover E4:68. Taking transitive closure and testing every observed return yields five distinct mismatch pairs across two maximal runs. Both 100-length recipes yield nine pairs across two runs. Prefix links and the constructive literal-section variant preserve the counts for their corresponding intact graphs. In every unlink graph, and every intact repeat-anchor graph, the count is zero.

In the 100-length catalogues, the shortest additional conflict uses 12 linked operations from framed E4:57–68 and E5:58–69 inclusive. The earlier observations E4:56/E5:57 are 79/19. The final observations E4:68/E5:69 are 79/9. This certificate depends on the later catalogues' overlapping E4/E5 windows and ends at E4:68. Its operation endpoints and the 23-operation E4/W4 certificate have one cell in common, E4:68. Each of these operation equalities has direct provenance, so a one-cell pattern unlink must touch an endpoint in both certificates to remove them.

The exhaustive cut check evaluated 1,036 cells for each of the seven intact whole-core settings. January admits 23 single-cell repairs, all E4 framed indices 68 through 90 inclusive. Every 100-length setting has just one repair, E4:68, even when literal prefixes or the constructive literal sections are added. Each accepted cut was rechecked with the full recurrence screen.

### Follow-up 4 results

Both methods found exact minima for all 55 return certificates across the seven intact settings. Each component needed at most three subset trials and eight partition states. There were no caps. The published E4/W4 conflict requires 15 additional dot columns beyond repeat-anchor links in every setting. This is also the least-restrictive January conflict by column count. The later E4/E5 conflict needs seven additional dot columns for its 12-operation chain, the smallest count in each 100-length setting. These minima count separately declared pattern columns. They measure which extra equality assumptions drive the conflicts.

## Limits

The equivalences are conditional plaintext-operation constraints inferred from named catalogue recipes. The proofs apply to fixed-top encoders with the same position permutation for an equal operation. A zero return-conflict count leaves feasibility UNKNOWN. The audit used no cipher-key fit or recovery gate, and its outputs consist of ciphertext glyphs, equality relations and conditional certificates. The historical witness artifacts stayed closed.

The three dated and named recipes, their two linking scopes, the recorded literal rules, all single-cell repairs and the minimum dot-column premises of the observed recurrence certificates were exhausted. That completes the in-scope comparisons before the nominal hour. Larger cipher hypotheses and arbitrary new catalogue or equality rules are separate questions.

## Next

A separate proof task could test whether nonconsecutive alignments of equal operation sequences add fixed-top constraints after the E4 unlink, with exhaustive tiny-deck controls. Estimated 60–90 minutes.

WORK_SUMMARY id=W160 verdict=SIGNAL readable=no gate=none eye_data=yes minutes=20
