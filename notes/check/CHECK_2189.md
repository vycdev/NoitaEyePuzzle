# Check of GATHER_2189 (Codex checker, GPT-6, 2026-12-02T14:37:08Z–2026-12-02T14:42:30Z UTC)

## Summary

The note accurately reports five of the six archived exchanges and describes itself as a partial pass.  
F2189-5 changes Lymm’s suggestion about **where** an insertion would go into a suggestion about **additional** insertions.  
The strongest prior result is the W4–E5 end alignment. The local record finds one internal repeat, and neither of its two shared-closing tests cleared the threshold. [ENDFIELD2, step 1845](../ENDFIELD2_20261126.md)  
A prior deck witness also shows how an ordinary encrypted first glyph can precede a shared opening. The published first glyph’s role remains open. [FRAMETEST, step 2105](../FRAMETEST_20261130.md)  
All seven sources are accessible. The two archive links point to narrower passages than their source descriptions imply.  
The note credits zero new ideas, and the checkpoint documents at most 2 minutes 10 seconds of the requested 120 minutes of reading. [Step 2189 checkpoint](../../results/gather_2189_20261130/CHECKPOINTS.md)

## Counts

| | in note | checked | CONFIRMED | PARTLY | WRONG | UNREACHABLE | NOT A FACT | ALREADY KNOWN |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Information | 6 | 6 | 5 | 1 | 0 | 0 | 0 | 2 |

| | in note | checked | NEW AND SOUND | DUPLICATE | ALREADY TESTED | CONTRADICTED | VAGUE |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Ideas | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

| | listed | checked | problems |
| --- | ---: | ---: | ---: |
| Sources | 7 | 7 | 2 |

## Information items

| # | item (short) | verdict | Evidence |
| --- | --- | --- | --- |
| F2189-1 | Gonzo’s moved-ending and numbering suggestions | CONFIRMED | On 2025-03-30 the archive uses the name “gonzo” for the speaker. Lines 6069–6076 record the last-to-first suggestion and the lack of evidence. The preference for numbering with a rule that prevents the first character from affecting the next appears at line 6079, just beyond the cited range. The distinct initials and numbering hypothesis were already recorded. I found no earlier record of this particular suggestion and attribution. [Archive, lines 6069–6079][novel1] · [S2140-141](../gather/GATHER_2140.md#sources) · [COUNTFIELD1856, fact 114](../EYE_FACTS.md#eye-facts-constraints-on-letter-dependent-card-moves) |
| F2189-2 | Lymm’s initial-key and delayed-effect alternatives | CONFIRMED · ALREADY KNOWN | At 03:49 on 2025-07-22 Lymm contrasts an initial key before autokey with methods whose state changes have a delayed effect on ciphertext. The prior record already has the substantive point that an ordinary encrypted first glyph can precede a shared opening. Step 2105 gives a legal Separator16 witness for that possibility. The July attribution and its specific delayed-effect explanation add provenance. [Archive, lines 19129–19133][novel2] · [FRAMETEST, step 2105](../FRAMETEST_20261130.md) |
| F2189-3 | Row-ID objection and possible exceptions | CONFIRMED | On 2026-01-30 Akraticcer suggests a first-trigram row ID. sdlwdr answers that there are “isomorphs that span linebreaks,” calls a whole-message first trigram a possible exception, and allows rarely used controls or assignments that vary with the deck state. The verdict confirms the exchange and its qualifications. [Archive, lines 81495–81519][crypto3] |
| F2189-4 | Weak end-aligned pattern in messages 8 and 9 | CONFIRMED · ALREADY KNOWN | Crabmaster raises end alignment on 2025-11-20 at 23:31. Lymm replies at 00:22 the next day that alignment favors the copy interpretation, with insufficient statistical significance for the pattern alone. Step 1844 inventories end overlap. Step 1845 already records W4–E5 as the sole repeat-bearing pair at the tested end anchors, with one internal repeat in the 11-glyph final window, and neither shared-closing test cleared its threshold. I verified the archived prose and the prior result. The attachment stayed unopened. [Archive, lines 55833–55847][crypto4] · [ENDFIELD, step 1844](../ENDFIELD_20261126.md) · [ENDFIELD2, step 1845](../ENDFIELD2_20261126.md) |
| F2189-5 | Pairing, odd lengths and possible padding | PARTLY | On 2026-04-28 sdlwdr floats an extra terminal symbol and discarding the final character in odd-length messages. Lymm says apparent matches start at both parities and suggests **that insertion would have to go in the middle**. The note’s “additional internal insertions” implies keeping the terminal insertion and adding others, which the reply does not say. I2166-1 separately permits a terminal partial pair under a shared dictionary. [Archive, lines 95683–95695][crypto5] · [I2166-1](../gather/GATHER_2166.md#ideas) |
| F2189-6 | Chained state versus cross-message ciphertext move | CONFIRMED | On 2026-05-19 Divides By Zero asks about using the previous message’s final character. Lymm reads that as a chaining rule needing a specially arranged reset. Divides clarifies that the move would occur after enciphering, from one message’s end to the next message’s start. Lymm allows a possible transposition at the beginning. Earlier that morning sdlwdr floats a within-message move. The existing conditional header-digit relation is a different proposal. [Archive, lines 100876–100898][crypto6] · [F2133-18](../gather/GATHER_2133.md#information) |

## Ideas

| # | idea (short) | verdict | pointer or reason | promise 1–5 | sharpest prediction | cheapest test, cost |
| --- | --- | --- | --- | --- | --- | --- |
| — | — | — | The Ideas section credits no distinct test. It points to earlier work at steps 1844 and 2105 and to the paired-body proposal I2166-1. | — | — | — |

## Sources spot-check

| # | Access and scope check |
| --- | --- |
| S2189-1 | Public text export returned HTTP 200. Its first lines give the 2021-03-25 update date. “Messages” describes the staggered rows and the use of 5 for a displayed line break. “Trigrams” credits The_Duck1 for the wrapping grouping. Prior source S2133-124 covers the same export. [Introduction][intro] · [GATHER_2133](../gather/GATHER_2133.md#sources) |
| S2189-2 | Public wiki page exists and displays a 2025-11-09 edit date. It is an index of message features with no separate edge rule. The earlier community scan lists it. [Message Features][features] · [Community scan](../COMMUNITY_SCAN_20261023.md) |
| S2189-3 | Public wiki page exists and displays a 2026-01-16 edit date. Its gap-pattern caveat explicitly allows coincidental matches from different plaintext. The earlier community scan lists it. [Isomorphs][isomorphs] · [Community scan](../COMMUNITY_SCAN_20261023.md) |
| S2189-4 | Public wiki page exists and displays a 2025-12-04 edit date. It gives indexing, checksum and moved-last possibilities, and says a deck cipher can reproduce the opening feature with slightly different post-first-character states. [Message Starts][starts] |
| S2189-5 | Public wiki page exists and displays a 2025-11-09 edit date. The two-character gap is between recurring patterns in W1 and E2. Prefix, infix, suffix and separate-word interpretations refer to the purported repeated phrase. Prior source S2157-39 covers the same page. [The Caboose][caboose] · [GATHER_2157](../gather/GATHER_2157.md#sources) |
| S2189-6 | The pinned novel archive returned HTTP 200 via GitHub’s raw route. **Locator problem:** the source row’s lines 6030–6100 cover March 30 only. July 22 is correctly linked separately by F2189-2. The Information table has no April or June novel-archive citation. Prior source S2133-95 covers the same file. [Listed window][novel6] · [July window][novel2] |
| S2189-7 | The pinned cryptography archive returned HTTP 200 via GitHub’s raw route. **Locator problem:** the source row points to the January 30 window only. F2189-4 through F2189-6 supply separate line ranges for the November, April and May exchanges in the same file. Prior source S2133-96 covers the same file. [Listed window][crypto3] · [November][crypto4] · [April][crypto5] · [May][crypto6] |

The seven rows are plausible reading sources. None is a search results page or a duplicate within the list. The line-range issues affect the two source-row descriptions. The text supporting all six Information items was available in the pinned files.

## Padding and counting

The note gives no numeric totals. Its tables contain seven source rows and six Information rows, and its Ideas section claims zero distinct deferred tests. The contemporaneous handoff also records six information items and zero new tests. The six rows describe distinct exchanges and explicitly attribute the speakers’ hypotheses. The two previously recorded findings have their own dated provenance. I counted **zero padded items**. There is no note-derived arithmetic in the Information table to redo. The prior-record check used the five requested files and earlier gathering notes, with the parent of the GATHER_2189 commit as the cutoff. [Step 2189 handoff](../IDEAS.md#step-2189-pending-handoff--partial)

[intro]: https://docs.google.com/document/d/1s6gxrc1iLJ78iFfqC2d4qpB9_r_c5U5KwoHVYFFrjy0/export?format=txt
[features]: https://github.com/Lymm37/eye-messages/wiki/Message-Features
[isomorphs]: https://github.com/Lymm37/eye-messages/wiki/Isomorphs-%28Gap-Patterns%29
[starts]: https://github.com/Lymm37/eye-messages/wiki/Message-Starts
[caboose]: https://github.com/Lymm37/eye-messages/wiki/The-Caboose
[novel1]: https://github.com/lamia-zamia/Noita_eyes/blob/6dfd9022505e73b46e5481450cea65f2b9b0ef7f/corpus/threads/silm%C3%A4-novel-1063583558154854521.md#L6069-L6079
[novel2]: https://github.com/lamia-zamia/Noita_eyes/blob/6dfd9022505e73b46e5481450cea65f2b9b0ef7f/corpus/threads/silm%C3%A4-novel-1063583558154854521.md#L19129-L19133
[novel6]: https://github.com/lamia-zamia/Noita_eyes/blob/6dfd9022505e73b46e5481450cea65f2b9b0ef7f/corpus/threads/silm%C3%A4-novel-1063583558154854521.md#L6030-L6100
[crypto3]: https://github.com/lamia-zamia/Noita_eyes/blob/6dfd9022505e73b46e5481450cea65f2b9b0ef7f/corpus/threads/silm%C3%A4-cryptography-817530812454010910.md#L81495-L81523
[crypto4]: https://github.com/lamia-zamia/Noita_eyes/blob/6dfd9022505e73b46e5481450cea65f2b9b0ef7f/corpus/threads/silm%C3%A4-cryptography-817530812454010910.md#L55833-L55847
[crypto5]: https://github.com/lamia-zamia/Noita_eyes/blob/6dfd9022505e73b46e5481450cea65f2b9b0ef7f/corpus/threads/silm%C3%A4-cryptography-817530812454010910.md#L95683-L95695
[crypto6]: https://github.com/lamia-zamia/Noita_eyes/blob/6dfd9022505e73b46e5481450cea65f2b9b0ef7f/corpus/threads/silm%C3%A4-cryptography-817530812454010910.md#L100876-L100898

CHECK_SUMMARY step=2189 info=6 confirmed=5 partly=1 wrong=0 unreachable=0 notfact=0 known=2 ideas=0 new_sound=0 duplicate=0 tested=0 contradicted=0 vague=0 best_promise=0 padded=0
