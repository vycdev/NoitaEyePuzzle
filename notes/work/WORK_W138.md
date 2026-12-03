# W138 — Try a Bellaso clock that holds after a decoded divider (Codex worker, GPT-6.2 Sol, 2026-12-03T16:58:50Z–2026-12-03T17:37:48Z UTC)

## Result

All six literal Bellaso settings re-encrypted exactly. None produced a complete coherent body or sustained English or Finnish passage.
Every registered atlas window contradicts an exact copy under each literal setting. With an arbitrary shared chart, the joint upper bound is two exact windows out of 18, even with independent body starts.
The fixed word-divider assumption also fails on the tested Kalevala excerpts and prose chapters. With any number of fixed space glyphs, five Eye bodies still have no exact spacing match in those pools.
The result closes the declared decoder menu. The atlas bounds depend on aligned plaintext equality, and the source checks cover the specified excerpts and normalization only.

## Test as fixed before running

Fixed at 2026-12-03T17:00:56Z before opening either derived Eye input. The six settings literalize the hold in F2143-8 with a 41+41+1 table. The historical example supplies the pause idea. The 83-slot construction, designated divider, and two keywords are the queue's adaptation. The targeted ledger and map check found the 958-BE reciprocal persistent-deck search, W039's previous-word boundary feedback, W004's skipped keyword clock, and W126's reciprocal rows driven by three literal phrases. W126 also measured bank-based copy obstructions. W138 uses a reflection across the banks and an observable divider to control the row. No prior result surfaced for this exact menu. [Source note](../gather/GATHER_2143.md#information) · [Ledger](../IDEAS.md) · [Map](../../data/research-map.json) · [958-BE](../MARATHON64_20261103.md) · [W039](WORK_W039.md) · [W126](WORK_W126.md)

Use only the two canonical Eye inputs, the 18 atlas passage rows, and the W004 alphabet and chart conventions. Follow E1,W1,E2,W2,E3,W3,E4,W4,E5. Drop just raw index 0 and process shared body-leading 66 at row zero. Use the original W004 order A–Z, Å, Ä, Ö, U+0020, then unused printable ASCII, truncated to 83. For plaintext remove U+0020 from its original rank and append it at rank 82. In display slots put the original W004 ranks for IOVE or MAGNUMOPUS in first-use order, then unused original ranks in increasing order. These chart entries refer to glyph ranks in the sorted union of canonical body values. Only the display is keyed. A plaintext symbol uses its rank after moving the space. [W004](WORK_W004.md) · [Atlas](../EYE_PASSAGE_CONTEXT_ATLAS_20261029.md) · [CSV](../../data/derived/trigrams.csv) · [JSON](../../data/derived/messages.json)

Pair slots i and 41+((q−i) mod 41) for i in 0–40 and fix slot 82. Read the glyph's display slot, apply the reciprocal row, and emit the resulting plaintext rank. Every ordinary symbol advances q by one modulo 41. At the divider compare hold (leave q), advance (+1), and reset (set q=0). Set q=0 at each body start. Run IOVE then MAGNUMOPUS, each in hold, advance, reset order. Preserve all decoded characters and all body positions.

Before opening the Eye files, use a supplied-setting nine-body known-answer packet per setting on a nonidentity, increasing synthetic 83-glyph list containing 66. Include full rank coverage, ordinary wrap, starts at row zero, leading and repeated spaces, and transitions at q=40. Include a same-source paired span with shifted state and a space-disagreement variant. Encode it from explicit swapped-pair tables and plaintext-defined row schedules, recover the original text, and replay every glyph with the frames restored. Audit all 3,403 row entries for each display chart. For the Eyes, read numeric CSV values in the main route, verify its full structure independently from physical JSON rows, re-encrypt each complete output using explicit reciprocal wiring and restore the dropped glyph to reconstruct every physical eye.

Use random.Random(20261203138), first 39 accepted prefix shuffles, then 39 accepted run rotations. Consume successive 64-bit candidate seeds from this master draw stream. Prefix shuffles retain canonical body cells [0,24), per-body glyph multisets and no adjacent doubles. Reuse constrained_shuffle on the nine suffixes with the candidate seed and reject a boundary double. The sampler has a 10,000-try limit per suffix. Run rotations leave every divider cell fixed, including in the prefix, and cyclically rotate each maximal ordinary run independently with equal probability among cut offsets preserving no doubles. Both charts have the same divider. Calculate legal cuts on the original run and rotate forward by the selected offset. Keep the nine lengths and original frames. Reject the unchanged parent and duplicates within either arm. Allow up to 1,000 candidate seeds per accepted packet and record all draws. Verify every null independently for the matching conditions and exact re-encryption. Run the entire six-setting menu on all 78 packets.

For all 18 fixed atlas pairs in all six settings, log the actual pre-cell phase path Delta=q_target−q_source modulo 41, including divider status and the immediately post-window phase. Advance gives constant Delta, hold gives a step when just one cell is a divider, and reset applies the individual reset at each divider. A full fixed-source copy requires decoded symbols equal at each aligned cell. In ordinary display coordinates the banks must agree and the second local coordinate must equal the first plus Delta modulo 41. Both corresponding divider slots must be 82. Record all mismatch counts and the first exact witness per incompatible window, including positions, glyphs, rows, expected target glyph, and actual glyph. Verify independently with the composed explicit rows. The atlas windows were selected from the observed ciphertext and can overlap. Use them as registered conditional checks, with no search for new windows or independence claim.

Read all 54 full Eye bodies verbatim. Define allowed characters as A–Z, Å, Ä, Ö, U+0020 and the punctuation set period, comma, exclamation mark, question mark, semicolon, colon, straight apostrophe, straight double quote and hyphen. Per setting and null family, read all nine bodies in the null packet with the highest allowed fraction across all cells, ties by earliest accepted draw. Report Eye values and the range of the controls descriptively. A readable setting requires two complete coherent bodies of sustained English or Finnish and a coherent full sentence or connected multi-clause continuation in a third body, under one setting with exact independent replay of all panels. Stop widening if credible text appears and verify it directly. With completed controls and no credible text, close the six literal settings as NOTHING. Incomplete mandatory controls or a credible but incomplete reading yield UNCLEAR. The character fraction and the atlas diagnostics are separate from the readability decision. No unknown-key fit or owner recovery gate is part of the trial.

## What was run

Use Python 3.9.6 with `python3 -B <script>` from the repository root, in the order below. The base trial ran at 2026-12-03T17:02:59Z–17:03:01Z. The receipts give UTC start and end times, input hashes, seeds, choices and complete per-setting counts. At most two CPU-heavy processes ran concurrently.

| Run | Script | Elapsed seconds | Receipt |
| --- | --- | ---: | --- |
| Literal menu | [run.py](../../scripts/work/W138/run.py) and [replay.py](../../scripts/work/W138/replay.py) | 1.55 | [Receipt](../../results/work/W138/receipt.json) |
| A · Individual copies | [copy_projection.py](../../scripts/work/W138/copy_projection.py) | 21.66 | [Projection](../../results/work/W138/copy_projection.json) |
| B · One visible space | [space_distance.py](../../scripts/work/W138/space_distance.py) | 284.69 | [Distances](../../results/work/W138/space_distance.json) |
| C · Joint copies | [joint_copies.py](../../scripts/work/W138/joint_copies.py) | 51.16 | [Subsets](../../results/work/W138/joint_copies.json) |
| D · Visible space class | [visible_class.py](../../scripts/work/W138/visible_class.py) | 26.08 | [Class census](../../results/work/W138/visible_class.json) |
| E · Pair repairs | [repair_bound.py](../../scripts/work/W138/repair_bound.py) | 58.09 | [Repair bounds](../../results/work/W138/repair_bound.json) |
| F · Prose sources | [prose_controls.py](../../scripts/work/W138/prose_controls.py) | 50.57 | [Prose receipts](../../results/work/W138/prose_controls.json) |
| G · Three-observation repairs | [triple_certificates.py](../../scripts/work/W138/triple_certificates.py) | 162.57 | [Triple certificates](../../results/work/W138/triple_certificates.json) |
| H · Tiny chart audit | [tiny_charts.py](../../scripts/work/W138/tiny_charts.py) | 9.00 | [Tiny chart census](../../results/work/W138/tiny_charts.json) |
| I · Capped component | [resolve_component.py](../../scripts/work/W138/resolve_component.py) | 1.00 | [Exact cover](../../results/work/W138/capped_component.json) |
| Closeout | [audit.py](../../scripts/work/W138/audit.py) | 1.38 for the literal regeneration | [Audit](../../results/work/W138/audit.json) |

The independent Eye replay reused W126's physical-row reader and rebuilt all 18,648 eye orientations across the six settings. It covered all 6,162 decoded Eye glyphs, all 54 omitted frames, and 484,848 framed null glyphs. The corpus input lengths were 98, 102, 117, 101, 136, 123, 118, 119 and 113. The raw frames were 50, 80, 36, 76, 63, 34, 27, 77 and 33. Both charts used glyph inventory 0–82 and divider glyph 82. The independently checked front ranks were 8, 14, 21, 4 for IOVE and 12, 0, 6, 13, 20, 14, 15, 18 for MAGNUMOPUS. All six nine-body known-answer packets passed. A regeneration from the frozen literal settings reproduced the copy paths and transcripts byte for byte.

Five of 44 prefix-shuffle draws failed the boundary check. The 39 accepted draws changed 783–799 glyphs per packet. The 39 run rotations came from 39 draws and changed 887–1,012 glyphs per packet. The replay verified every retained packet against its arm's matching rules. Regenerable bulk transcripts and the bounded public prose input bytes are in the ignored `generated/work_W138/scratch/` directory. The audit pins their hashes and sizes. [Physical replay](../../scripts/work/W126/physical.py) · [Bulk manifest](../../results/work/W138/audit.json)

Follow-up B initially stopped at an unavailable NumPy import before opening either Eye file. The completed scan used standard-library packed integer arithmetic with the same test and independent parity check. An import path in E initially resolved W126's similarly named module. Independent replay then found a missing pair-contradiction subcase in E's first implementation. Two affine offsets on the same pair can be equal only at zero, which would collide distinct labels. The completed E rerun includes that case. The primary Gutenberg endpoints returned HTTP 503. Follow-up F used the same Gutenberg releases via XMission's public mirror and verified the chapter boundaries and byte hashes. [English source](https://mirrors.xmission.com/gutenberg/1/2/120/120-0.txt) · [Finnish source](https://mirrors.xmission.com/gutenberg/1/1/9/4/11940/11940-0.txt)

## Results

### Literal settings

I read every one of the 54 complete Eye bodies at its emitted spacing and punctuation. I also read all nine bodies in each of the 12 selected null packets, one per setting and null family. None contained a coherent complete body or sustained Finnish or English passage. All settings produced seven spaces across the 1,027 cells, with zero spaces in E2, W3, E4 and E5.

Allowed-character numerators below all have denominator 1,027. The null draw is the one read in full. Copy matches use all 515 registered aligned occurrences, including overlaps.

| Chart | Clock | Eye allowed | Prefix range and draw | Rotation range and draw | Matching copy cells | Full passes |
| --- | --- | ---: | --- | --- | ---: | ---: |
| IOVE | Hold | 500 | 478–515, 6 | 471–512, 9 | 7 | 0/18 |
| IOVE | Advance | 509 | 477–520, 16 | 464–518, 9 | 8 | 0/18 |
| IOVE | Reset | 504 | 482–517, 16 | 468–511, 25 | 8 | 0/18 |
| MAGNUMOPUS | Hold | 492 | 463–513, 16 | 471–519, 9 | 9 | 0/18 |
| MAGNUMOPUS | Advance | 490 | 467–511, 6 | 463–518, 9 | 11 | 0/18 |
| MAGNUMOPUS | Reset | 495 | 466–508, 9 | 460–522, 25 | 9 | 0/18 |

Each first contradiction includes the original cells, glyphs, rows, slots and expected target glyph. For example, P01 under IOVE hold uses rows 10 and 23 at E1 cell 52 and E2 cell 64. Source glyph 24 requires target glyph 37 if both encode the same plaintext symbol. The actual target is 61. Direct decoding gives `b` and `D`. The two charts share each clock's phase path because they leave the same display glyph at the divider. In the table, `d × n` means n consecutive entries at difference d. Each path includes the state immediately after the final aligned cell. [Paths and all 108 witnesses](../../results/work/W138/copy_paths.json)

| Window | Hold | Advance | Reset |
| --- | --- | --- | --- |
| P01 | 13 × 26 | 12 × 26 | 38 × 26 |
| P02 | 16 × 24 → 17 × 2 | 16 × 26 | 16 × 24 → 19 × 2 |
| P03 | 5 × 29 | 5 × 29 | 5 × 29 |
| P04 | 10 × 26 → 11 × 2 | 10 × 28 | 10 × 26 → 13 × 2 |
| P05 | 40 × 26 | 40 × 26 | 40 × 26 |
| P06 | 9 × 29 | 9 × 29 | 9 × 29 |
| P07 | 11 × 29 | 12 × 29 | 25 × 29 |
| P08 | 10 × 29 | 10 × 29 | 10 × 29 |
| P09 | 2 × 35 | 3 × 35 | 16 × 35 |
| P10 | 2 × 22 → 1 × 5 | 3 × 27 | 16 × 22 → 20 × 5 |
| P11 | 1 × 34 | 1 × 34 | 1 × 34 |
| P12 | 1 × 31 | 1 × 31 | 1 × 31 |
| P13 | 1 × 29 | 1 × 29 | 1 × 29 |
| P14 | 1 × 29 | 1 × 29 | 1 × 29 |
| P15 | 40 × 34 | 39 × 34 | 26 × 34 |
| P16 | 40 × 29 | 39 × 29 | 26 × 29 |
| P17 | 40 × 29 | 39 × 29 | 26 × 29 |
| P18 | 0 × 34 | 40 × 34 | 27 × 34 |

### Follow-up A · Copy constraints without a keyword chart

Fixed at 2026-12-03T17:05:02Z, after reading the literal outputs and before running this extension. Test all 18 registered windows, all 83 possible visible divider glyphs and all three clock updates. Compare two source assumptions, an exact aligned copy and an aligned copy with at most one substitution between a divider and an ordinary symbol. One such substitution can be omitted from the equality equations, but must be consumed by the two clocks. Other ordinary aligned cells must agree. More divider disagreements fail this extension. Keep canonical body positions and full preceding context. Compare row-zero starts to independently arbitrary starts in each pair of bodies. Report only necessary compatibility, counts and contradiction types. Use no alphabet selector, chart construction, key recovery or Eye plaintext beyond the original six literal outputs.

Encode each ordinary copy arrow x→y as equal bank and coordinate equation z_y−z_x=q_target−q_source modulo 41. Hold and advance carry an initial phase term throughout the body. Under reset this term disappears after the first divider. Use affine row differences in the two starts to form components and check all implied cycles and distinct coordinates within each component. A component larger than 41, a conflicting row cycle, or two distinct same-bank glyphs forced to one coordinate is impossible. An exact rejection requires no feasible starts for the stated scope. Intercomponent packing remains relaxed. For arbitrary-start counts use finite congruence masks over 41² starts, with no phase-pair witness serialized. Replay with an independent route: compute direct clocks and numeric graph potentials for each distinct relative-phase path over the active edges. Compare entire projected counts for every cell of the menu. Report separately the number of cases in which an actual divider disagreement is admitted, and how many windows can survive the same divider choice when windows are otherwise considered independently. Overlapping atlas windows remain conditional diagnostic entries.

Use 24 planted copy pairs (eight per clock, the 18 atlas window lengths cyclically repeated). Each has independent prefixes, a shared synthetic full-rank-alphabet excerpt with spaces, and a variant with one ordinary character replaced by a space. Encode with the independently wired rows, a supplied random display chart and row-zero starts in even trials or independent random starts in odd trials. Require no adjacent ciphertext doubles and use the next seed draw on rejection, at most 1,000 draws per trial. Use seed 2026120313801. Both projections must retain every supplied true start for the declared source assumption. Use independently permuted target labels with the same divider fixed as a structure-matched control for each exact plant, preserving each excerpt's equality pattern, divider positions and no-double status. Compare their compatibility descriptively. Also check a two-cell nonzero-translation cycle impossibility and a complete 41-cell true ordinary translation cycle. No hypothesis about Eye copies is established by survivors and no p-value is assigned.

Both routes agreed on all 4,482 divider–clock–window rows. They retained the supplied phases in all 24 exact and all 24 one-edit plants. The target-relabelled shams retained some feasible starts in 8/8 hold, 7/8 advance and 0/8 reset cases. Hold's individual-window projection therefore has weak discrimination on this control. The synthetic two-cell cycle admitted zero starts and the 41-cell cycle admitted 1,640 ordered start pairs.

Counts are divider–window combinations out of 1,494 per clock. The one-disagreement columns count cases with exactly one divider disagreement and exclude exact copies.

| Clock | Exact, row zero | Exact, free | One disagreement, row zero | One disagreement, free |
| --- | ---: | ---: | ---: | ---: |
| Hold | 638 | 695 | 122 | 154 |
| Advance | 695 | 695 | 506 | 506 |
| Reset | 674 | 683 | 157 | 333 |

Each clock has a divider for which 17 windows survive individually. This count relaxes shared coordinates and joint starts across windows. [Projection counts](../../results/work/W138/copy_projection.json)

### Follow-up B · One visible space rank and the no-double constraint

Fixed at 2026-12-03T17:08:27Z, after Follow-up A and before running this extension. All six literal settings gave sparse spaces. Test the fixed-divider assumption independently of the two display charts and starts. Use all 83 possible visible divider glyphs and report the maximum space count across the 1,027 cells, the smallest achievable longest ordinary run at the same divider across nine bodies, and per-body length and count extrema. Under the W004 plaintext order with space moved to 82, all uppercase letters are in the first bank. Across any display chart and any clock, letters must therefore emit in one bank of 41 glyphs. Bound the total count of letters plus spaces by the sum of the 42 highest glyph counts. Validate the bound from an independent histogram and by encoding supplied-chart controls.

In two adjacent ordinary source cells, a ciphertext double occurs exactly when the two plaintext ranks are in the same bank and the second local rank is the first plus one modulo 41. This holds under all three clocks irrespective of preceding spaces. Consecutive spaces also produce a double. Independently enumerate the explicit table's adjacent encodings for every rank pair, every phase, and every clock. For any fixed Eye divider mask and source window, count mandatory space-status flips. On each target ordinary run, consider source adjacent ordinary pairs forbidden by the no-double rule. Each forbidden edge needs a changed endpoint. The optimal extra number is the maximum matching on that path, or equivalently the minimum vertex cover. Space flips do not cover one of these remaining edges because they join existing ordinary source characters at target ordinary positions. Report both the space-only distance and the exact joint distance to the relaxed model of the target divider mask plus no forbidden adjacency. A legal completion to the relaxation can choose ordinary replacements that avoid each of the two forbidden neighbor values and the original character. The relaxation does not require the nondivider ciphertext to agree.

Use the local Gutenberg English 5186 and Finnish 7000 Kalevala editions, runes I–L only, each rune as a separate source segment. Use the same verse-heading boundaries as W060. Use NFC and uppercase. Compare two fixed normalizations. In the first retain only uppercase letters and spaces. In the second also retain the nine punctuation marks from the primary allowed set, folding curly quotes and dash forms to their straight equivalents. In each, replace other characters with spaces and collapse whitespace. Enumerate every start within a single normalized rune for each of the nine canonical lengths. Sum per-body minima for the same divider, separately by edition and normalization and allowing unrestricted mixtures of the four source pools. Different bodies may reuse the same window and starts need not fall on word boundaries. Report the minima by body and packet, the minimum source space count and the maximum no-double window count, with no source coordinates or selected text. A positive joint minimum excludes exact source windows from these defined pools under the fixed divider and no-double assumptions. It is not a general language exclusion.

Validate the distance recurrence on 128 seeded tiny cases with exhaustive plaintext enumeration, and compare the ordinary-run matching table for every scanned source start and length to a separate prefix/parity count of maximal forbidden-edge runs. Independently recount minimum space-only cost using bit masks at 256 seeded source windows per edition and normalization. For each edition and normalization, use three supplied-chart nine-body positive packets at the real lengths, one per clock, from fresh random rune windows. In each body flip the space status at one position after the start and one before the end, preserving no adjacent spaces. Construct legal completions by explicitly covering forbidden edges and changing characters, then check achieved distance and no doubles by explicit table re-encryption. Compare the raw source window's collision count to the run formula. Use Python Random(2026120313802) with the draws in the order above. These checks are finite certificates or supplied-source controls, with no inferential p-values or fitted Eye output.

Across the 83 divider choices, one glyph can supply at most 26 spaces in the entire Eye packet. Even the choice minimizing the longest ordinary run leaves a 93-cell run. The maximal per-body counts are 4, 5, 4, 4, 6, 6, 5, 5 and 5 in canonical order, with minima of zero for every body. The shortest achievable longest runs by body are 30, 27, 44, 27, 37, 41, 35, 39 and 35. These separate extrema may use different glyphs. The shared two-bank layout with the specified plaintext alphabet gives a separate upper bound of 677 letters or spaces, leaving at least 350 other symbols.

The explicit table agreed on all 847,347 adjacent-encoding checks. The 128 tiny brute-force tests, 1,024 seeded source-window mask audits and 12 supplied-chart packets passed. The census evaluated 22,384,546 eligible source windows across the four pools. The independent parity calculation agreed at every ordinary-run start and length. The table gives minimum edits summed across nine bodies while sharing a divider. It permits independent source starts in each body.

| Source pool | Fewest space flips, any divider | Fewest joint edits, any divider | Space flips / joint edits at literal divider |
| --- | ---: | ---: | --- |
| English, letters | 109 | 127 | 116 / 135 |
| English, punctuation | 94 | 111 | 100 / 115 |
| Finnish, letters | 66 | 76 | 72 / 82 |
| Finnish, punctuation | 48 | 52 | 53 / 53 |
| Mixed | 48 | 52 | 53 / 53 |

Per-body source minima and no-double counts are in the receipt. The largest no-double window count for any body length in a pool was 52,511 of 539,490 for 98-character Finnish punctuation windows. Finding such windows confirms that the adjacency rule alone can admit natural fragments. With the visible space mask added, every scanned exact packet is excluded. [Distances](../../results/work/W138/space_distance.json)

### Follow-up C · Joint copy bounds with a shared chart and clock

Fixed at 2026-12-03T17:13:13Z after Follow-up A showed many individually compatible windows. Use the same 18 registered windows, all 83 divider choices, three clocks, both initial-phase policies and the exact and at-most-one-divider-substitution assumptions from A. For each of these 996 combinations, enumerate all surviving subsets of individually compatible windows under the following shared necessary conditions. Every subset uses one display chart and, in the free-start arm, one phase variable per body. Assign no chart or phases to the Eye input.

Combine every ordinary equal-source arrow in a subset. Its endpoints must belong to a common bank, with affine modular coordinate difference as in A. All graph cycles must be compatible over the nine start variables. After reducing by the cycle equations, no two distinct glyphs in a common component may be forced to the same coordinate. Component sizes must also pack into the two banks of 41, with unrepresented ordinary glyphs unconstrained. When different coordinate collision constraints could interact, keep the relaxation. Counting unresolved subsets at a given size gives a certified upper bound on the number of registered windows that can jointly be copies under the declared assumptions. W126's exact-copy bound from bank size alone was six under arbitrary clocks. This tests tighter clock constraints and applies to one-divider substitutions, where the bank graph itself changes.

Use depth-first subset enumeration with monotone pruning, and independently enumerate upward by size, requiring all immediate subsets to survive the independently computed conditions. The first check uses breadth-first graph potentials, cycle elimination and a bit-mask capacity calculation. The second uses weighted union-find, separate modular reduction and a set-based capacity calculation. Compare all surviving subset masks in every completed cell. Cap the two implementations together at 480 CPU seconds and 1,000,000 joint checks per implementation. Keep any capped cells UNKNOWN. Report only counts and maximum sizes, not a phase, chart or plaintext fit.

Use 12 supplied-chart controls over full nine-body synthetic packets (four per clock), copying all 18 registered windows while respecting their actual overlap. Use seed 2026120313803. Assign one rank to each tied position class with spacing and successor constraints so no ciphertext double occurs. Check each true atlas at its planted start policy, then replace one ordinary occurrence inside a registered window by a divider so the affected windows each have one divider substitution. Require both implementations to retain the complete true atlas in both conditions, with exact supplied-key replay. Separately relabel each control panel independently while keeping the divider to preserve within-panel equality patterns, divider positions and no doubles, and report full-atlas compatibility descriptively.

Both enumerations agreed on every surviving subset in all 996 cells. They made 77,417 and 64,746 graph checks in 47.10 process seconds, with zero caps. All 12 genuine full-atlas plants survived with exact equality and after the divider edit, which affected one to six windows per plant. All 12 independent-panel shams failed the whole-atlas projection.

| Clock | Exact, row zero | Exact, independent starts | Up to one divider substitution, row zero | Up to one divider substitution, independent starts |
| --- | ---: | ---: | ---: | ---: |
| Hold | 2 | 2 | 3 | 4 |
| Advance | 2 | 2 | 3 | 3 |
| Reset | 2 | 2 | 3 | 4 |

The numbers are upper bounds across all 83 divider choices. A four-window subset survived for one divider choice in hold and one in reset under the independent-start relaxation. Each remaining subset still needs a chart with globally noncolliding coordinates. [Subset counts](../../results/work/W138/joint_copies.json)

### Follow-up D · Could several visible glyphs supply the spaces?

Fixed at 2026-12-03T17:17:21Z after Follow-up B ruled out the scanned sources under a single visible space glyph. Test the nearest relaxation of its spacing assumption. Let any fixed set of ciphertext glyphs denote spaces regardless of row, and require every occurrence of each glyph to have the same space status. Allow any set size and independently chosen starts, languages and normalizations. Reuse the four source pools and all legal starts from B. Use no alphabet assignment, encryption-key search or atlas copy assumption. This differs from SPACECLASS 2029, which constrained the space class through repaired atlas equalities and a stipulated density. [Prior space-class work](../IDEAS.md)

For each body and each source pool, compute the exact minimum number of source space-status flips to make each ciphertext label's occurrences uniform. Compute the per-glyph cost as the smaller of the counts of spaces and ordinary positions. Also count zero-cost source windows. Independently recompute the zero-cost mask for all source starts by intersecting the bitsets for equality to the first occurrence of every repeated glyph. Compare all minima to a second packed-census formula based on threshold counts per glyph. Report counts and distances only, with no candidate windows, ranks or masks.

To impose a single space class across more than one body, independently union the zero-cost mask signatures from the four source pools for each body, then repeatedly remove any signature lacking a compatible signature on every other body. Two signatures are compatible exactly when their assignments agree on the glyphs both bodies observe. Replay pairwise intersections using an independent sorted merge and compare the fixed point. Exhaustion of any body rules out an exact nine-window packet across these books under this fixed visible class. Surviving signatures are a relaxation with no all-body assignment chosen. Cap the comparison at 180 CPU seconds and 100,000 distinct signatures per body. Keep any capped result UNKNOWN.

Use 24 simulated nine-body positives, six each with nominal space-class sizes 1, 3, 5 and 7. Start at random rune windows in the mixed corpus pools, generate visible space labels from the same fixed class for each packet, and draw the remaining glyphs from its complement avoiding adjacent doubles. Check independent per-position class agreement and retention of every known compatible signature. For a negative, flip the observed space status at one occurrence of an ordinary glyph repeated elsewhere in the same body, requiring the exact distance at that body to become one. Use Random(2026120313804). This is a relaxation of the observable space assumption, irrespective of how a reciprocal clock would represent multiple divider glyphs.

Across the 22,384,546 scanned starts, all exact arbitrary-class space matches came from the Finnish edition. The four-pool union contained 1, 1, 2, 11, 0, 0, 0, 0 and 0 distinct per-body signatures in canonical order. The independent fixed-point routines emptied all nine sets. Even allowing a different arbitrary class per body, the minimum space flips across the four source pools are 0, 0, 0, 0, 3, 2, 1, 1 and 1. All 216 genuine synthetic masks survived and all 216 one-flip controls had exact distance one. [Class census](../../results/work/W138/visible_class.json)

### Follow-up E · How many atlas comparisons need repair?

Fixed at 2026-12-03T17:20:19Z after the complete joint bound in C. The atlas registers isomorphs and a proposed copy could contain ordinary substitutions as well as edited dividers. Quantify a necessary repair budget without pretending that arbitrary substitutions leave the full-window equality premise intact. Pool all 18 windows, deduplicating only identical ordered physical endpoints. Include all 83 divider glyphs and three clocks, at row-zero and freely independent starts. Retain all actual divider events in the clock path, even if an aligned comparison is discarded. Test only deletion of assumed equal-source comparisons at fixed offsets. Do not select or construct a display chart, initial phase assignment or Eye text.

An observation is impossible alone if its space statuses differ or, for ordinary glyphs, if its affine row equation alone forces a coincident coordinate for distinct glyphs, or different coordinates for the same glyph. Force those comparisons to be discarded. Among remaining ordinary observations that share a visible glyph, form a conflict edge when the two affine equations together force a contradiction for all permitted starts. Compute the minimum vertex cover of this conflict graph by connected components. Add its size to the forced comparisons. This gives a lower bound on the number of incorrect aligned comparisons under any single legal chart and starts, because three-or-more-cell obstructions can require further deletions. Separately pack a set of witnesses with disjoint physical endpoints for a lower bound on the number of physical cells touched by repairs. Report both minimum lower bounds across the divider choices for each clock and phase policy, and the bound at the literal divider.

Independently verify every single and paired decision through the second affine graph implementation from C. Independently solve the graph component cover via maximum independent sets using complement coloring. Check both optima against exhaustive enumeration on 128 seeded small random graphs. Cap each exact component route at 20,000 distinct search calls, in which case keep a verified maximal matching lower bound only and report exact component optima as UNKNOWN. Cap the Eye census at 480 CPU seconds. Independently verify the physical-endpoint packing by recounting all witness endpoints and their contradiction status. Use 12 full-size supplied-chart synthetic atlases as in C (four per clock), and a paired version with six edits to ordinary characters at unique registered endpoints without introducing ciphertext doubles. Require a zero bound on every true copy atlas and no bound beyond the number of genuinely unequal comparisons in every edited control. Use Random(2026120313805).

The 515 atlas occurrences gave 365 distinct ordered physical comparisons. The independent implementation checked all singleton decisions and 1,723,741 paired decisions in the 498 cases. Both solvers agreed on every completed graph-component optimum. One 108-vertex component capped at reset with divider 0 and row-zero starts. Its maximal matching certified a comparison lower bound of 130 in E. Follow-up I resolved the local optimum. All 12 true controls had zero bounds. The edited controls produced comparison bounds of 4–11 against 10–14 actual unequal comparisons.

Each cell below shows the certified comparison bound and the disjoint physical-cell bound. The two minima across divider choices can occur at different dividers.

| Clock | Row-zero minima | Free-start minima | Literal divider, row zero | Literal divider, free starts |
| --- | --- | --- | --- | --- |
| Hold | 41 / 29 | 9 / 5 | 102 / 64 | 11 / 8 |
| Advance | 70 / 41 | 9 / 7 | 72 / 43 | 11 / 8 |
| Reset | 38 / 24 | 8 / 4 | 70 / 40 | 11 / 8 |

These are lower bounds on repairs of the specified aligned comparisons and on touched physical positions. Changing an alignment offset is outside that calculation. [Repair certificates](../../results/work/W138/repair_bound.json)

### Follow-up F · Check separator constraints on prose

Fixed at 2026-12-03T17:23:19Z after Follow-up D, before downloading prose or computing prose results. The two Kalevala editions share a genre and underlying work. Repeat B's exact one-glyph spacing and no-double census and D's arbitrary fixed-class test on the first narrative chapter of Robert Louis Stevenson's *Treasure Island* and Aleksis Kivi's *Seitsemän veljestä*. Use the official English and Finnish Gutenberg editions. Read at most 98,304 bytes of each UTF-8 plain text into the owned generated directory. Start at the first narrative paragraph of chapter I and end before the chapter II heading. Use the same two independent normalizations, candidate divider menu and canonical lengths as B and D. If either chapter boundary cannot be verified within the byte cap, leave that pool unsupported. [English edition](https://www.gutenberg.org/ebooks/120) · [Finnish edition](https://www.gutenberg.org/ebooks/11940)

Report both prose-only and combined verse-and-prose results with the same cross-body constraints. The one-glyph joint distance uses unrestricted per-body source pools, starts, and source reuse but requires a common divider. The visible-class result uses the same pairwise agreement relaxation, with the same cap as D. Use the B and D independent matching and bit-mask checks, with fresh seeded supplied-source controls on the new editions and both normalizations. Use Random(2026120313806) for the numerical scan controls and Random(2026120313807) for 24 simulated visible-class controls. This tests exact excerpts from the added chapters. Leave arbitrary sources and other layout conventions open.

The two complete first chapters contained 11,545 and 37,522 source characters before normalization. The four prose pools supplied 857,273 eligible starts. The best common-divider packet needs at least 76 space flips or 90 edits when the no-double constraint is added. Combining all verse and prose pools leaves the lower bounds at 48 and 52. With an arbitrary fixed class there were zero exact matches for every Eye body in the prose pools. Adding prose left the combined per-body exact signature counts at 1, 1, 2, 11, 0, 0, 0, 0 and 0 before joining, and all sets emptied again. The new supplied-chart and visible-class controls passed. [Prose receipts](../../results/work/W138/prose_controls.json)

### Follow-up G · Three-observation copy cycle certificates

Fixed at 2026-12-03T17:27:44Z after E showed that independent body starts substantially weaken two-observation repair bounds. Test the free-start arm only, all 83 divider candidates and all three clocks. Take the unique physical comparisons from E. Remove the forced deletions and every observation incident to a pair conflict, so any further disjoint contradiction can be added to E's bound. Among the remaining ordinary nonself observations, inspect every triangle of three distinct glyphs and every three-edge path on four distinct glyphs involving at least two body pairs. A triangle can impose an inconsistent row cycle, or its cycle equation can force one edge's distinct glyphs to share a coordinate. A path is impossible if its three oriented affine differences sum identically to zero and force its endpoints to share a coordinate. Cross-check all decisions using C's independent weighted union and elimination. This only uses comparisons with fixed coordinates and the actual divider event paths.

Pack the contradictory triples without reusing any observation, choosing ascending sum of incident triple counts then lexicographic physical comparison order. Add one per retained triple to E's aligned-comparison lower bound. Independently verify each additional witness has no overlap with E's singles or pair graph and cannot satisfy the equations. Keep the 420 CPU-second aggregate cap for the Eye triple census. Missing cells remain UNKNOWN. Report counts and certified lower bounds, with the original E result preserved.

Use 12 fresh supplied-chart full-atlas controls as in E, with six ordinary substitutions on the paired arm and seed 2026120313808. Require zero contradiction on every genuine atlas and an augmented lower bound no larger than the known disagreement count on every edited atlas. Also test explicit triangles with contradictory constants, triangles whose shared start equation forces a collision, and true and false three-edge paths across full affine start variables.

All 249 cases completed within the cap. The exact cross-check covered 5,913,774 three-edge paths and 70,095 triangles. The additional triples improved the lower bound for 83/83 hold candidates, 83/83 advance candidates and 82/83 reset candidates. Both paths and triangles supplied witnesses. All 12 genuine atlases had zero contradictions. For edited atlases the combined bounds ranged from 3 to 14 and stayed at or below each actual mismatch count.

| Clock | Minimum before triples | Minimum after triples | After triples at literal divider |
| --- | ---: | ---: | ---: |
| Hold | 9 | 25 | 30 |
| Advance | 9 | 27 | 29 |
| Reset | 8 | 24 | 29 |

These comparisons give similar order-of-magnitude bounds for the three clocks. The ranking of minima is descriptive. [Triple certificates](../../results/work/W138/triple_certificates.json)

### Follow-up H · Exhaust tiny charts and starts to audit copy projections

Fixed at 2026-12-03T17:29:53Z. The shared-chart bound uses a relaxation that may retain a subset even when its components cannot occupy distinct coordinates in both banks. Audit the direction and usefulness of the projection on two smaller prime-width variants with banks of 3 or 5. Use 96 fixed-seed cases per width, balanced over hold, advance and reset and over exact known copies, one known divider substitution, and matched independent target relabellings. Use a randomly supplied chart, three bodies, and include independently chosen start phases as well as row-zero plants. Each case tests a whole registered set of three short synthetic windows. The relabellings preserve the divider, within-panel equality patterns and adjacency legality when present.

Enumerate every chart assignment on the glyphs touched by retained ordinary comparisons, with all other chart slots unconstrained, and all permitted starting phases. Validate actual plaintext equality at every retained comparison by independently oriented reciprocal rows. Compare exact feasibility to C's two affine projections. Require zero false rejections and exact genuine-control retention. Report projection survivors lacking an exact chart as expected limitations of the relaxation. This audit is synthetic only. Use Random(2026120313809), a ceiling of 1,000,000 chart/start assignments per case, and 240 CPU seconds overall. A capped exact check is UNKNOWN.

The tiny chart audit's follow-up check was fixed at 2026-12-03T17:33:16Z. Explicitly test two known limits of the copy projection. At width 5 use components with coordinate sets {0,1,2}, {0,2}, and all five coordinates. Count all placements under two banks and cyclic coordinate shifts. Size packing survives even though the first two components cannot tile the same bank. At width 3 use a single component with offsets 0, s, and 2s+1, and enumerate all three starts. Every start causes a collision even though no pair of offsets is identically equal. Require both projections to retain these cases and exact enumeration to reject them. These are controls on what a surviving Eye subset would mean.

Both projections matched the exhaustive decisions in all 576 randomized cases, with zero caps. There were 384 genuine exact or one-edit cases and 192 independent relabellings. One physical divider edit can affect two of the pooled comparisons while touching each individual window at most once. The exhaustive search retained all genuine cases and rejected all relabellings. The two targeted counterexamples passed the projections and failed direct enumeration, with zero of 1,000 bank placements and zero of three starts legal, respectively. They demonstrate exactly where a surviving projected subset can remain unresolved. [Tiny chart census](../../results/work/W138/tiny_charts.json) · [Adversarial audit](../../results/work/W138/audit.json)

### Follow-up I · Resolve the single capped copy-repair component

Fixed at 2026-12-03T17:36:05Z before rerunning the one capped case. Reconstruct only divider 0, reset and row-zero starts from the same 365 comparisons. Identify the exact 108-vertex capped component without changing E's original receipt. Compute its minimum vertex cover through a decomposition-based independent-set search and independently repeat the complement coloring search with an enlarged budget. Validate both searches against exhaustive solutions on 128 seeded small graphs. Each exact search has a 2,000,000-call cap and 240 CPU seconds. Agreement resolves this one local graph optimum. If either search caps, retain the original certified lower bound and mark the optimum UNKNOWN. Use Random(2026120313811).

Both exact routes returned a minimum cover of 57 for the 108-vertex component, compared with the original matching lower bound of 43. The decomposition took 94 search calls. Both routes passed the 128 new exhaustive checks. The case's comparison lower bound is now 144, with the physical-position bound still 62. The minima across divider choices are the same as in E. [Exact cover receipt](../../results/work/W138/capped_component.json)

## Limits

The negative decryption result covers exactly the two keyword charts and three clocks under the declared W004 alphabet and forward frame. Each copy claim is conditional on the specified plaintext equalities at the registered offsets. The windows overlap, and the higher-order checks give finite necessary conditions and lower bounds. Follow-up I resolved the single local graph cap. The resulting repair count still bounds only the obstructions tested. The spacing result is conditional on unchanged excerpts from the named verse and prose pools, the specified normalizations and a fixed visible space rule. Other source texts, omission of spaces, and delimiters whose displayed labels depend on state remain open. No fitted Eye key recovery or recovery gate ran.

## Next

- If independent evidence identifies a transmitted divider distinct from a word space, fix that event rule and test its phase transitions on fresh supplied-chart copies before any new literal Eye run. Estimated cost 45 minutes.

I ended after exhausting the six settings, the observable-divider relaxations and the fixed-offset copy checks, including independent verification, two prose source controls and the resolved graph cap. Further literal charts or spacing changes would need a separate basis.

WORK_SUMMARY id=W138 verdict=NOTHING readable=no gate=none eye_data=yes minutes=38
