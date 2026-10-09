# Noita Eye Messages

**Unsolved; October 9, 2026.** No recovered Eye plaintext, key or validated
Eye decoder. No community-first discovery is established.

## Current decision

The requested [deck-plus-counter construction](notes/COUNTER_DECK_FRAMING.md)
has been built and tested. Its counter closes a batch at the first record
boundary where the sum of new prefix-trie edges is zero modulo 101. It produces
labels 0..82, forbids adjacent repeats and preserves shared headers. It is a
reference construction, not a complete explanation: the three individual
message closures, marker accounting and observed frequency profile remain
unexplained. It stores a deck and prefix trie as well as a 101-valued counter;
**no global minimality is proved**.

Its prediction was that none of the first eight record boundaries had already
closed. That passed, but [the comparison without a counter](notes/COUNTER_DECK_NULL.md)
also passed in **169 of 189** simulated batches with final closure (89.4%).
For that event, under that synthetic source law, the advantage is only **1.12x**.
We will not repair this weak prediction by changing order, boundaries or budgets.
The [clocked-deletion draft's](notes/CLOCKED_DELETION_RECOVERY.md) full-size
recovery gate is deferred: it remains unrun and does not explain mod-101.

The next constructive proposal must specify the complete encoding and framing
rule, what memory and key it uses, and an observation that could falsify it.
It must address the three individual closures and the trie closure together,
and distinguish consequences of its mechanism from deliberately fitted facts.
Treating a closure as coincidence is allowed if its probability model and
selection limits are explicit. More checksum loopholes or solver tuning do not
supply that missing explanation. The overall research goal remains active.

## What is established

- The game's decode function and all 150 constants reproduce ordinary greedy
  base-7 storage. October 2020 constants match the modern reference; the May
  build remains unknown. [Historical evidence](notes/MECHANISM_SOURCES.md).
- The [known 83/101 wand rule exists in the May 2020 source](notes/MECHANISM_SOURCES.md#may-2020-wand-selector-the-83101-rule-predates-the-release).
  It selects spell types, not cipher labels; no Eye encoding link is established.
- The orthodox reading uniquely gives labels 0..82 among the 36 tested digit
  orders. Shared prefixes, no adjacent repeats and repeated equality patterns
  constrain mechanisms; equal ciphertext does not establish equal plaintext.
- The mod-101 and `lumikki` CRC clues reproduce **mvelzel's public findings**.
  The reported p approximately 0.0002 corrects the declared relabeling search,
  not the unknown history of choosing sums and tries. Overlapping statistics
  are not independent replications. [Evidence and attribution](REPORT.md#construction-clues).
- Lymm's formal work already covers the local deck-representation and
  left-inverse observations. [Attribution correction](notes/SOURCES.md#october-9-lymms-formal-source-already-covers-two-local-theory-points).

## Three leads and what each lacks

| Lead | Missing evidence |
| --- | --- |
| Mod-101 construction | A predictive mechanism explaining the individual and trie closures, with its selection uncertainty acknowledged. |
| Stateful/deck ciphers | A concrete recoverable generator explaining the numeric labels and content as well as structural patterns. |
| `lumikki` authoring clue | An independently supported connection from the selected CRC match to generation or plaintext. |

## Settled tests and stopped work

The [trailer-based toy cipher](results/joint_deck_construction_v1/PROTOCOL.json)
roundtrips authored texts but is [rejected in its stated family](results/joint_deck_construction_v1/ORBIT_RESULT.json).
The [Finnish anthology test](notes/ALIGNED_FINNISH_SOURCE.md) rejects 4,056
candidates under the fixed-hold/common-reset assumptions; it does not reject
Finnish or deck ciphers generally. Neither result supplies decoded text.

Legal-seed, [unknown-wheel](notes/HIDDEN_WHEEL_GRAPH_BOUNDS.md#exact-unknown-step-recovery-gate-october-9)
and [recursive-packet](notes/RECURSIVE_PACKET_RECOVERY.md) solvers remain stopped
at **0/4 exact planted recoveries**. Coordinate search is deferred. Timeouts
are not cipher exclusions. The [working rules](AGENTS.md) require at least 3/4
fresh exact recoveries before considering real-input recovery, with matched
nulls and independently checked predictions also required. All nine messages
have already contributed to the checksum analysis; message 9 is not a holdout.

The [interactive research tree](research-map.html) has 219 entries across seven
routes, with 64 exclusions limited to their stated assumptions. The
[detailed report](REPORT.md) and [data guide](data/README.md) preserve evidence.
Rebuild the tree with `python scripts/build_research_map.py`, then
`node tests/test_research_map.cjs`. Run `python scripts/check_artifact_budget.py`
on staged changes before committing. No new exclusion or calibration node is
needed for this steering decision.
