# Lazy W4 suffix transport · Step 1812

**Both Finnish regressions read exactly. All three archived English misses stayed unread, and both shuffles were unresolved.** The English searches produced zero prefix-consistent SAT candidates, so the sparse reader never reached the endings in development. The fresh 600-letter English deck, Finnish deck and shuffle stayed gated. [Development](../results/lazysuffix_1812_20261126/STAGE2.json) · [Pilot](../results/lazysuffix_1812_20261126/STAGE3.json)

The awake clock started at 04:31:34 UTC on November 26. All 119 frozen code pins and 18 build assets matched. The 1791 floor EN1 rerun reproduced its key in 23.05 CPU seconds. That key, the archived 1796 Finnish key and a fresh 600-letter floor control each re-encrypted nine messages. Free space was 122.5 GiB. [Preflight](../results/lazysuffix_1812_20261126/STAGE0.json)

The frozen reader already encoded the first hidden glyph per message, then added whole symbolic deck paths after failed replays. Step 1793 proposed lazy transport for the anonymous reader. This implementation adds a clause for the failing glyph and the earlier routes that force its site. Rare rows retain their full W4 domains, and common rows are soft assumptions. A frozen baseline pass shares the same reader budget. [Protocol](../results/lazysuffix_1812_20261126/DEV_PROTOCOL.json)

Across 30 full-size decks, 2,227 suffix windows cut zero planted keys. Exhaustive checks covered 67,416 keys on 24 toys. With all other planted moves held and reset names inferred, suffix replay listed 7/9 formerly missing moves. The bounded prefix-only check listed 5/9, matching step 1797. Row 10 fell from over 4,096 options to one. Row 3 was unique with the suffix, and its prefix-only enumeration timed out. Neither row absent from the prefix was fully listed. [Soundness](../results/lazysuffix_1812_20261126/SOUNDNESS.json) · [Suffix reach](../results/lazysuffix_1812_20261126/REACH.json) · [Prefix check](../results/lazysuffix_1812_20261126/ORACLE_PREFIX_ONLY.json)

| Archived case | Given letters and layout | Result | Reader CPU s | Common releases |
| --- | --- | --- | ---: | ---: |
| 1796 EN | 600, floor | No key at cap | 1,468.77 | 19 |
| 1791 EN0 | 720, floor | No key at cap | 1,468.99 | 21 |
| 1801 EN | 720, non-adjacent | No key at cap | 1,469.12 | 20 |
| 1796 FI | 600, floor | 1,027/1,027, nine exact replays | 238.31 | 0 |
| 1801 FI | 720, non-adjacent | 1,027/1,027, nine exact replays | 32.43 | 0 |
| 1796 EN shuffle | 600, floor | Unresolved at cap | 1,468.86 | 19 |
| 1801 EN shuffle | 720, non-adjacent | Unresolved after retry | ≥1,114.51 | 17 |

The sparse arm reached zero suffix windows and zero rare rows in all seven cases. The Finnish baseline keys reached rare row 24 at 600 and rows 9 and 24 at 720. The evaluator used the frozen width-four rule after correcting the inherited blanket reader-arc ban. A rebase interrupted the last shuffle by briefly removing its clock receipt. The retry kept the same inputs and search order. Combined CPU is a lower bound, and the timer now caches its start. The development cap was 1,500 CPU seconds per case, including an allowance for diagnostics. [Baseline](../results/lazysuffix_1812_20261126/BASELINE_KEYS.json) · [Grader correction](../results/lazysuffix_1812_20261126/GRADE_CORRECTION.json) · [Interruption](../results/lazysuffix_1812_20261126/INTERRUPTED.json)

The short oracle split listed 5/9, 2/3 and 8/9 missing rows with planted common rows held. It listed zero in every case with the found common rows held. The last found candidates were the archived proposals, with 4, 4 and 8 wrong common rows. Each split freed one target and held the other rare moves to their planted values. [600 floor](../results/lazysuffix_1812_20261126/SPLIT_en600-floor.json) · [720 floor](../results/lazysuffix_1812_20261126/SPLIT_en720-floor.json) · [720 non-adjacent](../results/lazysuffix_1812_20261126/SPLIT_en720-nonadj.json)

The sealed benchmarks remain 720 floor and 840 non-adjacent. Kept 45.5 MiB of local replay material, the eight requested earlier work areas and committed sealed packets. Every run used synthetic decks. [Tracked rows](../results/lazysuffix_1812_20261126/TRACKED_ROWS.json) · [Retention](../results/lazysuffix_1812_20261126/RETENTION.json)

NEXT: Generate arc-level suffix clauses from supplied glyph anchors before a full prefix key is available, and test them on the archived 600-letter English deck.
