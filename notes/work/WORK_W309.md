# W309 — Compare stem and ending group inventories at physical row boundaries (Codex worker, GPT-6.2 Sol, 2026-12-04T22:09:24Z–2026-12-04T22:27:26Z UTC)

## Result

Eight held-out rows survived the registered masks, four short of the required twelve.
No ending qualified in training. All 6,144 legal direction assignments scored zero.
Even permitting two freely placed disjoint blocks per physical row gave at most eleven held-out rows.
The direction test passed all 24 wide positives and all 24 unfamiliar atomic-code controls. It detects ordered endpoint roles under that calibration. The physical-row stem-and-affix comparison remains underpowered.

## Test as fixed before running

Registered 2026-12-04T22:11:43Z. I2260-12 proposes separate stem and affix codes, and I2264-14 proposes the corresponding order constraint. Their checkers distinguish these from previously proposed single-slot line-edge and terminal-class tests. A targeted ledger and research-map search found those motivations and earlier physical-row work, including W073's literal row reset and W086's uniform-pupil terminal class. Neither uses held-out transfer of the same two-glyph ending across new initials. The atlas supplies a fixed exclusion mask, with no passage or boundary selection for this test.

- **Inputs and cuts.** Use `data/derived/trigrams.csv`, `data/derived/messages.json`, and the 18 half-open core pairs in the passage table of `notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md`. The two checker notes are the motivation. Use archived physical row pairs, ordered canonically E1,W1,E2,W2,E3,W3,E4,W4,E5 and then by physical row number. Remove raw index 0 only, retain the leading 66 as body cell 0, and mask body cells [0,24) and the union of all atlas cores. Measure only a row's genuine first and last two glyphs in canonical order, with no orientation pooling or clipping. Exclude the first physical row whose head includes raw cell 0, any row with a masked endpoint glyph, and any row with fewer than eight unmasked canonical cells. An internal masked cell need not disqualify an otherwise eligible row.
- **Selector and statistic.** Train on E1,W1,E2,E3,E4. Group by literal ordered final pair, retain candidates that occurred after at least two distinct initial pairs, rank by training row frequency, break ties by earliest training row, and take at most four. For each frozen ending count distinct held-out initial pairs absent from its own training partner set, once per pair over W2,W3,W4,E5. Sum those counts as F. In the same held-out rows reverse the roles of the endpoint blocks, keeping within-block order and the same learned ending names and partner sets, and sum the corresponding counts as R. Use D = F − R. Also report raw forward and reverse row exposures and the number T of distinct forward transferred endings. This is one confirmatory statistic and selector, with a ceiling of four selected endings.
- **Primary null and decision.** Draw 399 independent uniformly sampled direction assignments, separately within each panel, exchanging eligible rows' first and last two-glyph blocks as intact units. Keep the union of groups, all row cuts, interior glyphs, ineligible rows, and masks fixed. Reject any assignment introducing an adjacent equal glyph in a canonical panel, including at a seam with another row. Enumerating legal bit patterns per panel before sampling implements this conditioning exactly. Rerun training selection in every draw and use the inclusive upper tail p = (1 + number of null D ≥ observed D)/400. One call requires at least 12 eligible held-out rows across at least three panels, T ≥ 3, D > 0 and p ≤ .05. Eye SIGNAL additionally requires at least 18/24 positive and at most 2/24 negative control calls. An impossible geometric floor ends the primary opportunity regardless of numeric tail. Report exact panel and row ceilings, and distinguish low calibration power from a meaningful negative.
- **Synthetic qualification.** Generate 24 paired nine-panel packets with the physical widths and the same canonical truncation. For the qualification profile expose every intact row of at least eight cells. Also test the identical physical cuts with the Eye masks as a footprint diagnostic, using a paired packet built on that eligible subset. Both use four affixes, eight stems and a frozen type schedule. Each ending has two alternating training stem types where the geometry permits it. The atomic-code arm emits one fixed whole-row codeword per scheduled type and width. Its held-out type schedule applies the same alternating stem-to-ending assignments as training. The compositional arm uses the exact same schedule and row interiors and cyclically permutes heads within consecutive batches of up to four held-out rows per panel. This gives novel composition whenever two or more differently indexed endings occur in a batch. Keep row widths, head and tail pools, each panel's directional group counts, total glyph multiplicities, and scheduled type frequencies identical across each pair. The two arms use identical selectors, null menus and thresholds. Controls are a reused atomic vocabulary with recurring tokens, with a mechanism-identifiability challenge below.
- **Replay.** Reconstruct trigrams by assigning individual physical pupils to triangles by row parity and column residue, compare every CSV field and coordinate, and independently compute eligibility from a body-index mask. Recount candidates, F, R and T and check legal exchanges against complete panel adjacency. Replay all Eye draws and the full-size synthetic qualification counts from their seeds. No plaintext or key is generated.

### Follow-up A — Bound opportunity at native and near-edge positions

Compute literal recurrence ceilings for the native placement under all four masks (both, opening only, atlas only, neither), keeping every other geometric rule. Then test the 16 common head and tail inward offsets (0–3 cells per side) with both masks, retaining at least eight unmasked cells in the span between and including the tested groups. Raw index 0 remains excluded. These give 19 settings including the registered native setting once. For each report the exact geometric floor, all qualifying training endings before truncation, and a selector-independent ceiling on distinct transferable endings, with witnesses if attainable. Also compute a mask-free native bound with all 126 choices of four held-out panels. These are deterministic incidence bounds with no p-value or additional lead claim. Independently enumerate the literal endpoint triples (panel, head, tail) and witness pairs for every nonzero ceiling. This measures whether the registered split or small boundary errors could explain a lack of support.

### Follow-up B — Hold the directional inventories fixed

With the main selector and training frozen, independently permute whole final groups over the eligible held-out rows of each panel. Keep that panel's initial and final group multiplicities, head positions and all nonfinal glyphs fixed. Enumerate legal assignments and sample 399 across panels. Discard doubles using the same full-body restriction. Compare the same D by the inclusive upper tail and report case calls under the same row, direction, and distinct-ending bars. Run this on the Eye framing and the full-exposure qualification packets. This is a separate control for partner recombination conditional on first- and last-position frequencies, with no additional SIGNAL opportunity.

### Follow-up C — Test what the controls can identify

Compile each full-exposure compositional plant into a whole-row atomic lookup table keyed by anonymous row types. Check equality of every emitted glyph, eligibility, observed statistic and null distribution using the same seeds. An atomic codebook can assign one entry to every distinct whole row, so exact equality would show that a directional result alone cannot distinguish composition from unconstrained whole-row lookup. The paired reused-code calibration remains a test against its specified restricted null.

### Follow-up D — Exhaust the range of inward placements

Fixed 2026-12-04T22:16:24Z after the primary result and before examining deeper placements. For the opening-plus-atlas and opening-only masks separately, exhaust every common pair of nonnegative inward offsets whose sum leaves at least eight cells in the widest physical row. Use the same literal blocks and eight-unmasked-cell span. Compute exact exposure, distinct training qualifiers, selector results, and the maximum number of distinct endings that any selector could transfer for the fixed split and for all 126 choices of four held-out panels. A transferable ending needs two training rows plus one held-out row with three distinct initials for that ending. Report where the geometric and three-ending bars can both be met, with complete witnesses. Compare upper bounds against an independent triple-of-rows enumeration. These are deterministic feasibility ceilings over the entire menu and have no p-value.

Also give each row independently chosen inward offsets bounded by r on each side, for every integer r from zero through the maximum tested depth. For the fixed split and each mask, form candidate triples of rows witnessing an ending with distinct initials. Report the first r, if any, supporting each of one through four distinct endings simultaneously on disjoint rows, and separately the first r with 12 eligible held-out rows in at least three panels. A witness must show its chosen blocks and cut coordinates. Independent row-wise placement is a permissive bound on a material weakening of W309. It cannot provide a lead because it chooses offsets using both splits.

Registered 2026-12-04T22:18:48Z before the deeper run. As an interpretable fixed rule, also use the outermost available tested blocks in each row, minimizing total inward shift and breaking ties toward the smaller head shift. This rule sees only the mask and cuts. Report its geometry and literal support. Independently check the stronger necessary condition of at least eight unmasked cells anywhere in a row before considering whether either block can be placed.

### Follow-up E — Calculate the exact partner null and challenge the reuse assumption

Fixed 2026-12-04T22:16:24Z after the sampled null and before exact or new-control results. Within the Follow-up B legal support, calculate the complete probability mass of D for each wide plant and reused-code control and for the Eye framing. Combine panel-specific motif sets by union so repeated novelty pairs are counted once. Check the calculation by direct enumeration of complete conditional assignments for two positives and two negatives. Report how many exact calls meet the existing bars, with no change to the primary calibration.

For a new adversarial control, use one independently drawn, uniformly legal assignment of the same finals to the same heads in each held-out panel of each of the 24 wide controls. Compile the resulting rows into a whole-row codebook. Training, physical widths, per-panel endpoint histograms and glyph counts stay as in the paired controls. This permits previously unseen whole-row types. Run both nulls and record the call counts. Three or more direction-exchange calls would show that the original 2/24 allowance depends on the restricted reuse construction. Neither new control can promote an Eye result.

### Follow-up F — Check the physical triangle order

Fixed 2026-12-04T22:16:24Z before any orientation-tagged scoring. The main literal statistic keeps the internal order of each two-glyph block. In a separate replay include each block's up/down order as part of its identity. Calculate the direction null both by carrying the original order tags intact with the exchanged blocks and by allowing exchanges only between blocks of the same up/down order. The latter preserves the order of the physical sites as well. Require exact agreement on eligibility and check whether either reading affects the Eye conclusion or the calibration against the original thresholds.

### Follow-up G — Bound any two disjoint edge blocks

Fixed 2026-12-04T22:22:40Z before this bound. Retain the native physical rows and literal two-glyph blocks, but drop the eight-cell rule entirely. Geometric eligibility requires two disjoint contiguous unmasked two-glyph blocks, with any intervening gap and either block anywhere inside its row. Enumerate all row placements and independently check the row floor by comparing the earliest and latest possible unmasked block starts. Also ignore the head altogether and inventory every available tail at each common inward depth, under each of the opening-plus-atlas and opening-only masks. An ending that occurs in fewer than three physical rows at a fixed depth cannot meet the registered two-training-row and one-held-out-row rule under any split or head placement. Count an exact literal pair in its glyph order and report the maximum row multiplicity and any triply supported pair. This relaxes the framing to give a deterministic necessary-condition certificate. It adds no hypothesis test or lead opportunity.

## What was run

Commands below are relative to the repository root, with the Python on PATH and bytecode writes disabled. The seeded draws use Python's `random.Random`. The two archived Eye files and the atlas note were the only measurement inputs. Corpus normalization would write outside the task's paths. The replayer reconstructed the archived corpus directly.

| Command after `python3 -B` | Coverage | Runtime |
| --- | --- | ---: |
| `scripts/work/W309/run.py` | Registered Eye and margin draws, 19 placement settings, 126 native splits, 24 paired cases on each of two footprints, 24 atomic aliases | 6.88 s |
| `scripts/work/W309/replay.py` | Geometry, independent counts and null draws, both complete Eye orbits, all qualifiers and aliases | 4.63 s |
| `scripts/work/W309/deeper.py` | 190 placements × 126 splits × 2 masks, 19 adaptive radii per mask, independent geometry and certificate checks | 6.03 s |
| `scripts/work/W309/margins.py` | Exact fixed-margin tails and 24 further matched atomic codebooks | 28.23 s |
| `scripts/work/W309/orientation.py` | Two triangle-order treatments, 399 draws per treatment and case, both complete Eye orbits | 5.19 s |
| `scripts/work/W309/frontier.py` | Complete placement ceiling for two disjoint blocks, 25 fixed tail depths per mask | <1 s |
| `scripts/work/W309/check_followups.py` | Frozen source hashes, geometric witnesses, 24 atomic direction traces and 1,990,656 exact margin assignments | 6.19 s |

The supplied work start was 2026-12-04T22:09:24Z. The registered run opened its Eye input at 2026-12-04T22:14:37Z, to the nearest second, and completed at 2026-12-04T22:14:44Z. The initial local probe exposed that the Python on PATH lacks `itertools.pairwise`. The adjacency walk was made compatible before the corpus read. The first deeper replay exposed an out-of-range independent slice on short rows. Both deeper implementations completed after the replay added an explicit span length check.

## Results

### Registered comparison

| Panel | Split | Physical row pairs | Eligible native rows |
| --- | --- | ---: | ---: |
| E1 | Train | 4 | 2 |
| W1 | Train | 4 | 0 |
| E2 | Train | 5 | 1 |
| E3 | Train | 6 | 2 |
| E4 | Train | 5 | 1 |
| W2 | Held out | 4 | 3 |
| W3 | Held out | 5 | 4 |
| W4 | Held out | 5 | 0 |
| E5 | Held out | 5 | 1 |

The eight held-out rows span three panels and the row minimum is twelve. Counting eight physical cells instead of eight unmasked cells retains exactly the same rows. The six training endings are distinct. All twelve groups across the two training roles are also distinct, so direction exchanges cannot create a qualifying ending. The observed selector was empty, with F = R = D = T = 0. The inclusive tail was 400/400. Each of the 6,144 legal direction assignments and 72 legal fixed-margin Eye assignments independently returned the same zero tuple. [Eye row and score receipt](../../results/work/W309/eye.json) · [Independent replay](../../results/work/W309/replay.json)

The geometry replayer assigned all 3,108 physical pupils to their triangles and compared directions, coordinates, base-five digits and values for all 1,036 raw trigrams with the archives. The nine canonical removals leave 1,027 cells in 43 physical pairs. It also checked the coordinates and traces of the 96 synthetic direction tests and 48 synthetic fixed-margin tests in the registered run. The two scoring implementations share the seeded packet generator.

### Controls and mechanism

| Profile | Held-out rows | Positive direction calls | Reused-code direction calls | Positive exact fixed-margin calls | Reused-code exact fixed-margin calls |
| --- | ---: | ---: | ---: | ---: | ---: |
| Wide exposure | 15 in four panels | 24/24 | 0/24 | 7/24 | 0/24 |
| Registered mask footprint | 8 in three panels | 0/24 | 0/24 | — | — |

The wide positives transfer all four endings, with 9–15 distinct new initial-ending pairs and no reversed pairs. Each masked positive transfers just two endings. Both the row floor and the three-ending floor block every masked positive, even though its direction tail lies between .0025 and .0125. The wide paired controls meet the registered 18/24 and 2/24 bars. The sampled margin null calls 8/24 wide positives. Exact enumeration of 82,944 assignments per wide packet changes one call, giving 7/24. Direct enumeration agrees with the panel motif computation on five full distributions. [Paired cases](../../results/work/W309/controls.json) · [Exact margin tails](../../results/work/W309/margins.json)

Each of the 24 compositional wide packets emits the identical 1,027 glyphs when compiled into a dictionary of complete row codes. Both null traces also agree for each alias. The separately randomized atomic controls use 9–15 previously unseen whole-row codes among 15 held-out rows. All 24 pass the direction exchange comparison, with p from .0025 to .005. Zero pass the exact fixed-margin comparison. The independent replayer checked all 24 atomic direction traces and enumerated the complete corresponding margin distributions. This contrast locates the direction test's apparent discrimination in the assumed reuse of whole-row codes and in the different endpoint inventories. [Atomic challenge and exact tails](../../results/work/W309/margins.json) · [Challenge replay](../../results/work/W309/followup_replay.json)

Tagging the blocks with their actual up/down order preserves the result. Tag-carrying swaps and same-order-only swaps both score zero over their respective complete Eye orbits of 6,144 and 3,072. Both readings give 24/24 wide positive calls, 0/24 wide reused-code calls and 0/24 for either masked arm. [Triangle-order audit](../../results/work/W309/orientation.json)

### How far can the physical framing move?

- Removing the atlas mask at the native endpoints raises the fixed holdout to 15 rows across four panels. The training ending list remains empty. All 126 panel splits at the unmasked native endpoints have zero qualifying ending transfers. The 16 near-edge placements, with inward changes up to three cells per end, also give zero transfers. [Initial opportunity bounds](../../results/work/W309/opportunity.json)
- All 47,880 placement–split combinations at common inward offsets through depth 18 have zero transferable endings, even before the four-ending selection limit. With both masks no combination reaches the geometric floor. With the opening mask alone 19,623 combinations reach the floor. In the fixed split with both masks, every common shift has at most eight rows. [Full common-offset test](../../results/work/W309/deeper.json)
- With independent offsets on every row and the eight-unmasked-cell minimum, the both-mask ceiling is ten held-out rows, distributed 3/4/2/1 across W2/W3/W4/E5. Choosing the first usable near-edge groups using only mask geometry reaches that ceiling and yields zero transfers. The opening-only adaptive placement first admits one transferable ending at radius nine. Two ending candidates eventually exist, and their witness triples cannot be placed on disjoint rows. [Adaptive row witnesses](../../results/work/W309/deeper.json)
- With arbitrarily placed disjoint two-glyph blocks and no minimum span beyond those blocks, the both-mask ceiling rises to eleven, distributed 3/4/2/2. Every common tail depth from zero through 24 gives maximum literal ending multiplicity of at most two under either mask. Any ending would need at least three rows under any split and head placement to be transferred. [Relaxed geometry and recurrence bound](../../results/work/W309/frontier.json)

The experiment produced ciphertext group counts and no candidate plaintext. It used no fitted recovery method or planted recovery gate.

## Limits

The registered comparison is unpowered because the masks leave too few physical rows. The deterministic bounds establish the absence of the specified recurring literal two-glyph endings at these physical cuts, including the tested common depths. The operational training split withheld endpoint observations from its selector. The archived mask catalogue already used all nine panels.

The synthetic positives illustrate a deliberately strong four-ending pattern. The reused-code controls fix the head-to-ending pairing for each scheduled type. The unfamiliar-code controls and exact dictionary aliases show that a directional signal can arise under whole-row lookup. The fixed-margin test has limited power against these plants. Different segmentation, group width, or panel-dependent enciphering may change the opportunities.

## Next

None within W309. The masked holdout cannot reach twelve rows even with maximally permissive disjoint-block placement. A different segmentation or group definition would be a different test.

WORK_SUMMARY id=W309 verdict=UNCLEAR readable=no gate=none eye_data=yes minutes=18
