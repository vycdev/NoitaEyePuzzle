# W008 — Close or retain two visible LZW Clear codes (Codex worker, GPT-6.2 Sol, 2026-12-03T08:17:34Z–2026-12-03T08:23:15Z UTC)

## Result

Fifty-six of 3,403 possible pairs of Clear labels break every repeated adjacent data pair across the nine Eye bodies.
The same 56 survive in either reading direction, and independent segmentation verified all 6,694 rejection witnesses.
Sixty-nine of 199 matched shuffles had at least as many surviving pairs. The result gives no structural signal under the fixed rule.
The duplicate-pair condition leaves two visible Clears possible. Greedy LZW encodability and plaintext remain unverified.

## Test as fixed before running

Fixed at 2026-12-03T08:19:18Z, before opening the Eye input for W008. Use `data/derived/trigrams.csv` in the canonical E1, W1, E2, W2, E3, W3, E4, W4, E5 order. Remove only raw glyph index 0 from each panel. Use raw trigram values as labels and zero-based forward body coordinates for witnesses in both directions. Reverse each trimmed body separately for the reverse view.

Choose one unordered pair from the 83 observed labels for the entire corpus. Both labels are reserved as Clear codes. Every occurrence resets the dictionary, and all other labels represent data codes through a fixed injective map within the body. The dictionary grows at every nonterminal phrase boundary until a reset, with no freeze, eviction, code reuse, or additional internal reset. Never form an adjacent pair across a Clear or body boundary. If the same adjacent data codes A,B were emitted twice in a segment, the first boundary would already have added phrase(A) followed by the first character of phrase(B). The greedy encoder would then consume that longer match at the second occurrence. Thus every repeated adjacent pair at oriented positions i and j needs a marker somewhere from i through j+1 inclusive, either at an endpoint or between the occurrences.

Exhaust 3,403 unordered marker pairs in each of two directions. Zero or one hidden initial data code in the oriented stream are the historical prefix options. An omitted initial data code cannot change a repeated pair whose two occurrences are fully visible. Count these as two settings sharing the same visible predicate, for 6,806 evaluations and 13,612 settings after counting the prefix aliases. For each rejection retain the first unbroken duplicate in natural body order, scanning by the later oriented pair start and then the earlier start. Independently split the bodies at actual marker occurrences, replay every recorded witness, and compare the entire survivor set.

Before reading Eye data, use literal codes 0, 1, 2 for A, B, C and Clear codes 3 and 4. Greedily encode three copies of `ABABABABABABABAB` in separate reset segments, insert Clear 3 then Clear 4, and require each marker to prevent a duplicate across its boundary. The missing-Clear controls use unused label 99 as the second candidate marker. Decode and re-encode the synthetic stream, and check its mirrored storage order and its omitted-first-code variant. Also check the decoder-legal uninterrupted duplicate `0,1,0,1` that fails greedy re-encoding, the overlap `0,0,0`, and the Clear boundary cases `0,4,1,0,1` and `3,0,1,3,4,0,1,4`. Compare the interval and split implementations on every sequence of length 0 through 5 over four labels, all six marker pairs, and both directions.

For comparison run 199 shuffled packets with Python `random.Random(20261203008)`, drawing in replicate then natural body order. Shuffle a fresh copy of the trimmed body's multiset for each proposal and redraw if there is an adjacent equal pair, with at most 1,000 proposals per body. This keeps lengths, label counts, and absence of adjacent doubles. Exhaust the same menu in every null. The comparison statistic is the number of global marker pairs that pass in both directions. Use the upper-tail rank including ties and the plus-one correction. Zero observed pairs with passed controls is NOTHING and excludes the scoped always-growing two-visible-Clear model. A surviving pair only passes the necessary condition. A positive survivor count is SIGNAL only at a corrected empirical tail of at most .05 and is otherwise UNCLEAR. A failed control prevents grading, and an incomplete null precludes grading a survivor as SIGNAL.

The earlier `lzw-single-clear-label-screen` tested one visible Clear on eight bodies. The `lzw-reset-intervals` entry constrains arbitrary hidden boundaries. Targeted ledger searches and the I2140-3 check found no prior exhaustive two-label screen. W008 checks two global visible Clear labels across all nine bodies. [Research map](../../data/research-map.json), [I2140-3 check](../check/CHECK_2140.md), [Idea ledger](../IDEAS.md)

## What was run

Run in order with Python 3.9.6. Read the Eye CSV only after the control stage passed. The run started at 2026-12-03T08:22:12Z and finished at 2026-12-03T08:22:20Z.

| Command | Runtime | Output |
|---|---:|---|
| `python3 -B scripts/work/W008/audit_clear.py controls` | 0.129 s | [Synthetic controls](../../results/work/W008/controls.json) |
| `python3 -B scripts/work/W008/screen_clear.py` | 1.138 s | [Eye and null counts](../../results/work/W008/screen.json), [witness for every rejected setting](../../results/work/W008/witnesses.csv) |
| `python3 -B scripts/work/W008/audit_clear.py replay` | 2.785 s | [Independent replay](../../results/work/W008/replay.json) |

Body lengths in natural order were 98, 102, 117, 101, 136, 123, 118, 119, and 113, totaling 1,027 data-or-marker cells. Each packet ran 6,806 direction-specific checks, each also valid for the other hidden-prefix setting. The null stage accepted 1,791 shuffled bodies from 7,038 total proposals.

## Results

| Eye result | Forward | Reverse |
|---|---:|---:|
| Marker pairs checked | 3,403 | 3,403 |
| Pairs passing the necessary condition | 56 | 56 |
| Pairs rejected with independently replayed witness | 3,347 | 3,347 |

For example, proposing Clear labels `0` and `1` leaves W2's ordered pair `(34,25)` at body starts 25 and 53 in one segment. The first pair in the sorted survivor list, `(3,5)`, passes segmentation in both directions. The receipt gives all 56 pairs. [Witnesses](../../results/work/W008/witnesses.csv), [survivors](../../results/work/W008/screen.json)

The 199 matched null packets had a minimum, median, and maximum of 0, 13, and 2,500 surviving pairs. Of these, 156 had at least one survivor, 69 exceeded 56, and none tied 56. The upper-tail rank across the full menu was `(69 + 1)/(199 + 1) = .350`. This yields UNCLEAR under the fixed rule.

The two-Clear plant round-tripped all three segments, and each true Clear was needed even with the first data code omitted. Both implementations rejected `0,1,0,1` as one segment. It decodes to `ABAB`, whose greedy re-encoding is `0,1,5`. The two implementations agreed on all 16,380 tiny comparisons. The outputs reviewed were code streams, marker pairs, and their witness coordinates. [Control receipt](../../results/work/W008/controls.json)

## Limits

The rejections apply to one-code-per-label greedy LZW with continuous dictionary growth within each segment and the proposed two fixed visible Clears as the only internal resets. The shuffles preserve body length, histogram, and absence of adjacent repeats, while randomizing opening alignments and other positional structure. Whether the survivors admit legal code assignments and canonical greedy encodings remains UNKNOWN. Frozen dictionaries, hidden resets, other code mappings, and other body framings remain open.

## Next

For the 56 survivors, derive a lower bound on the size of one common initial dictionary from the first appearances of code labels after every reset. Share index assignments across segments, reserve the two Clear codes, and allow the same hidden-prefix options. Compare the bound to a predeclared small seed alphabet. About 30 minutes.

WORK_SUMMARY id=W008 verdict=UNCLEAR readable=no gate=none eye_data=yes minutes=6
