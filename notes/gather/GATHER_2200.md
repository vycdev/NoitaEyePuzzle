# Step 2200 — community search boundaries, partial checkpoint

No readable Eye text appeared or was sought.  
Azertinv's public fuzzer tracker separates a proposed shared-pattern measure from the sample text needed to support it.  
Another contributor disputed a deck-solver encoding, but the allegation and its scope have not been independently checked.  
Earlier reports already cover the principal Doomke, Azertinv, awpr and CyclohexAnon bodies.  
The requested 120 minutes of reading and continuation are not yet complete.

## Sources

Sources were read on 2026-11-30. An issue's open state is a snapshot, not evidence that no work occurred outside the tracker.

| ID | Distinct body and scope |
| --- | --- |
| S2200-1 | [Azertinv, fuzzer issue 2](https://github.com/Azertinv/cipher_fuzzer/issues/2), November 21, 2022. Requirements for a sample; open when checked. The fuzzer README already has prior credit. |
| S2200-2 | [Azertinv, fuzzer issue 3](https://github.com/Azertinv/cipher_fuzzer/issues/3), November 21, 2022. The proposed shared-isomorph measurement; open when checked. |
| S2200-3 | [Azertinv, fuzzer issue 15 and author reply](https://github.com/Azertinv/cipher_fuzzer/issues/15), November 25, 2022. Proposed changes to a cipher component, including an unresolved injectivity check. |
| S2200-4 | [EloWeld, deck-solver issue 1](https://github.com/CyclohexAnon/noita_deck_cipher_sat/issues/1), August 13, 2026. A third party alleges an encoding bug and claims a different solver route could scale. The author gives no concrete run, version pin or supporting demonstration in this issue; the comments count is zero. This does not establish a defect or a result. |
| S2200-5 | [Cracklepappy, February 11, 2021 Reddit reply](https://www.reddit.com/r/noita/comments/ledvuk/comment/gmvq78c/), read via [public reply archive](https://arctic-shift.photon-reddit.com/api/comments/search?link_id=ledvuk&limit=100). The author describes a three-bit conversion and Baconian step and says the attempt was unfinished. The parent reply is already S2133-120. |

## Information

| ID | Passage and relevance |
| --- | --- |
| F2200-1 | S2200-1–2: “Probably need #2 fixed before trying this.” The author proposes a shared-isomorph measurement and makes the sample-text task a probable prerequisite. The sample request specifies shared starts and shared sections at different indices, with different material between; no completed experiment, number of messages or search bounds is stated. |
| F2200-2 | S2200-3: “have to check that it doesn't encrypt 2 plain letters to 1 cipher letter”. This is an author's proposed condition for a possible multiplier, not evidence it was implemented or tested. |
| F2200-4 | S2200-5: “so far I haven't been able to crack it from here”. The writer reported promising English-like coincidence and chi-square without numbers, message coverage, grouping details or a follow-up. This is the author's reported stopping point at the timestamp, not evidence that the route was exhausted or that its reported statistics were independently validated. |
| F2200-5 | [Lymm, October 19, 2025, archived discussion](https://github.com/lamia-zamia/Noita_eyes/blob/6dfd9022505e73b46e5481450cea65f2b9b0ef7f/corpus/threads/silm%C3%A4-cryptography-817530812454010910.md#L44996-L45000), read 2026-11-30: “maybe one swap is still viable”. The author says an earlier objection assumed a base shift and decimation, while other base permutations did not seem to share the same problem; the author calls exact ciphertext matching computationally infeasible and seeks further discriminators. No full parameter sweep or family exclusion is reported. The archive body is already S2133-95. |
| F2200-6 | [Lymm, November 23, 2025, archived discussion](https://github.com/lamia-zamia/Noita_eyes/blob/6dfd9022505e73b46e5481450cea65f2b9b0ef7f/corpus/threads/silm%C3%A4-cryptography-817530812454010910.md#L56650-L56659), read 2026-11-30: “I haven't made much progress on this”. The author lists following individual cards through repeat patterns as open-ended future exploration. The message does not specify a completed card-path search, budget, or data coverage. Local card-path work is already in the research map and does not gain a new idea credit. Archive source S2133-95. |
| F2200-7 | [rafern and Lymm, November 22, 2025, archived discussion](https://github.com/lamia-zamia/Noita_eyes/blob/6dfd9022505e73b46e5481450cea65f2b9b0ef7f/corpus/threads/silm%C3%A4-cryptography-817530812454010910.md#L56247-L56320), read 2026-11-30: “I don't know how to make it work.” Rafern asks about optimizing a score over a subset of a large key space; Lymm expresses concern that a stateful cipher can make downstream effects discontinuous and that nearby keys need not score similarly. The exchange provides no benchmark, exhaustive search or numerical success rate; this is a reason for uncertainty, not a proof that hill climbing fails. Archive source S2133-95. |
| F2200-8 | [Lymm, December 4, 2025, archived discussion](https://github.com/lamia-zamia/Noita_eyes/blob/6dfd9022505e73b46e5481450cea65f2b9b0ef7f/corpus/threads/silm%C3%A4-cryptography-817530812454010910.md#L61850-L61865), read 2026-11-30: “I've tested with completely random ones”. The author reports trying random base permutations and observes that additional swaps shorten shared sections on average. No sample count, random law, range or uncertainty is supplied; this is a bounded historical report, not evidence for every base permutation or a new model exclusion. Archive source S2133-95. |
| F2200-3 | S2200-4: “silently prohibits about 96% of legitimate keys”. This is the issue author's unverified allegation concerning an 83-symbol encoding, not an accepted correction, a demonstrated Eye run or a general limit on the model. The exact affected revision is unknown. |

## Ideas

| ID | Origin, prediction and future comparison |
| --- | --- |
| — | No distinct new glyph prediction identified. A proposal to complete a fuzzer component is not itself a prediction about the published glyphs. |

## Already covered

The [row tally](../../results/gather_2159_20261130/EMERALD_ROWS.md) credits Doomke's 36 first-message settings to S2157-18/F2157-15. It credits the Azertinv novel-cipher README and driver to S2159-42, awpr's plots to S2159-80, and CyclohexAnon's README and small counts to S2159-82/F2159-27. [Dykoine's guidelines](GATHER_2157.md) already have S2157-12/F2157-12; his stated filtering bottleneck and shared-pad reasoning are not counted again. The [fuzzer README](../SOURCES.md) was already credited as a synthetic mechanism search. Historical commits supply titles but not evidence of completed search coverage.

## Found, not read

The separate [Novel Cipher explanation](https://docs.google.com/document/d/1lLrICsL__b9Asn1P4O0bRMaqWeLU7-hjxDZCxnGpTlg/edit) still returned HTTP 410. Doomke's paste page displayed no follow-up comments; [the profile](https://pastebin.com/u/Doomke) lists two other output-oriented pastes which remained closed. The pinned Discord archive starts in 2025 and cannot itself provide the requested 2021–2022 posts. The earlier public forum pages, linked prose appendices and the remaining lane 3 continuation need further reading. An unavailable route is not a claim that no other public discussion exists.

This is an incomplete checkpoint, not a finished pass. [Timed receipts](../../results/gather_2200_20261130/CHECKPOINTS.md) record the intervals; none of the required 120 minutes is claimed merely because a download or idle time elapsed. No glyph calculation, solver run, claimed-answer artifact or sealed material was used.
