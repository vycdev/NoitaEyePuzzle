# Check of GATHER_2200 (Codex checker, GPT-6, 2026-12-02 14:15:09–14:23:14 UTC)

## Summary

- The checkpoint is generally reliable about what contributors reported and how far they got. Nine information items are confirmed and twelve need corrections.
- Eleven items give the wrong prior source ID for the Discord cryptography archive. Lymm's one-swap passage also falls just before its linked range.
- Capybar shows three examples for separate-message coincidence and another three for averages across the messages. Torben leaves the identity of the larger-group ciphers unspecified.
- Azertinv's two fuzzer issues confirm the proposed sample structure and its role as a probable prerequisite for measuring shared isomorphs.
- The wiki history confirms that the same anonymous attribution added the Progress link and narrowed the coverage claim a few minutes later. The deck-solver issue confirms that EloWeld made the allegation, whose technical basis remains unverified.
- The note lists zero new glyph predictions. Its evidence is about the history and scope of community work.

## Counts

| | in note | checked | CONFIRMED | PARTLY | WRONG | UNREACHABLE | NOT A FACT | ALREADY KNOWN |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Information | 21 | 21 | 9 | 12 | 0 | 0 | 0 | 7 |

| | in note | checked | NEW AND SOUND | DUPLICATE | ALREADY TESTED | CONTRADICTED | VAGUE |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Ideas | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

| | listed | checked | problems |
| --- | ---: | ---: | ---: |
| Sources | 7 | 7 | 0 substantive row problems. Public APIs supplied the body or diff where the direct page did not expose it. |

## Information items

A wrong prior source ID counts as **PARTLY** even where the linked passage supports the description. **ALREADY KNOWN** applies to the specific part named in each row. I searched the five requested record files and earlier gather notes against the repository snapshot before the first GATHER_2200 commit, then checked earlier source exports for exact matches.

| # | item (short) | verdict | Evidence |
| --- | --- | --- | --- |
| F2200-1 | Sample text and shared-isomorph measure | CONFIRMED | Issue 2 specifies common starts, shared sections at different indices, and intervening differences. Issue 3 says “Probably need #2 fixed before trying this.” Both leave the measure and experiment open. [Issue 2][az2], [issue 3][az3] |
| F2200-2 | Possible multiplier and collision check | CONFIRMED | Azertinv's sole reply to issue 15 proposes a multiplier and says to check that it “doesn't encrypt 2 plain letters to 1 cipher letter”. The issue proposes renaming Shift and adding a subtractor. [Issue 15 and reply][az15] |
| F2200-3 | Deck encoding allegation | CONFIRMED | EloWeld alleges it “silently prohibits about 96% of legitimate keys”. The issue provides no pinned revision, patch or concrete run and has zero comments. The earlier solver credit covers the repository and small counts. [Issue][deck], [S2159-82 and F2159-27](../gather/GATHER_2159.md) |
| F2200-4 | Cracklepappy's unfinished Baconian attempt | CONFIRMED | Archive record `gmvq78c`, February 11, 2021 at 00:16:31 UTC, is a reply to `gmct23v`. The writer describes the three-bit conversion, Baconian step and English-like chi-square and coincidence, without values or grouping details. The reply says “I haven't been able to crack it from here”. The archive response contains no reply to this comment. [Arctic Shift comment archive][reddit] |
| F2200-5 | One-swap reconsideration | PARTLY | The quoted reconsideration is at lines **44992–44994**, outside the cited 44996–45000. Lymm says the earlier objection assumed shift and decimation, other base permutations seemed different, and exact matching looked infeasible. The prior source ID is **S2133-96**. [Correct passage][one-swap], [prior index][prior-archive] |
| F2200-6 | Following individual cards | PARTLY · ALREADY KNOWN | Lines 56650–56659 describe open-ended work on paths in repeat patterns with little progress. The prior archive ID is **S2133-96**. The repeated-card-path approach already appears in local step 1425 and the SITEPATH summary. [Passage][archive], [prior step 1425](../../README.md), [Eye facts 87](../EYE_FACTS.md) |
| F2200-7 | Error minimization and nearby keys | PARTLY | Lines 56247–56252 and 56316–56318 show rafern asking for heuristic error minimization with a possible early threshold, then Lymm discussing unpredictable downstream changes and poor score locality. The exchange gives no benchmark. The prior archive ID is **S2133-96**. [Passage][archive] |
| F2200-8 | Random bases and shorter shared sections | PARTLY | At lines 61856–61859, Lymm reports trying random bases and says mean shared-section length decreases as swaps increase. The message gives no sample count or random law. The prior archive ID is **S2133-96**. [Passage][archive] |
| F2200-9 | Wiki narrows the Progress link claim | CONFIRMED · ALREADY KNOWN | Revision 21498 adds “All progress” at 20:00:14 UTC. Revision 21500 changes it to “A lot of the progress” at 20:05:48 UTC. Metadata gives both edits the same anonymous attribution. F2135-25 already preserves the later wording from January 2022. The exact October edits add provenance. [First diff][wiki-add], [second diff][wiki-edit], [metadata][wiki-meta], [F2135-25](../gather/GATHER_2135.md#information) |
| F2200-10 | First-three-message alphabet chaining | CONFIRMED · ALREADY KNOWN | TXT line 157 says “only the first three messages” and “Partial success” and cites too few isomorphs to deduce the alphabet. The exact entry was already in the committed export. [Toboter export][progress], [prior export](../../data/raw/toboter_progress.txt#L157), [S2133-125](../gather/GATHER_2133.md#sources) |
| F2200-11 | Homophonic hillclimbers | CONFIRMED · ALREADY KNOWN | TXT lines 129–130 list “English using AZdecrypt” and “Finnish using custom hillclimber”, both tagged `Failure` under Toboter. The two entries give no settings or budget. The exact entries were already in the committed export. [Toboter export][progress], [prior export](../../data/raw/toboter_progress.txt#L129) |
| F2200-12 | Hidden-state scope and loop-autokey examples | CONFIRMED · ALREADY KNOWN | At lines 69957–69968 both authors state the no-hidden-state restriction. Lymm reports “testing a few loop autokey examples” that appeared imperfectly isomorphic. The open extension was already recorded in S2157-42 and is explicit in the linked January wiki note. [Archive][archive], [S2157-42](../gather/GATHER_2157.md#sources), [Lymm's wiki note][loop] |
| F2200-13 | Earthquake-wheel experiments | PARTLY | At lines 106843–106844 Divides By Zero reports rotating rings by plaintext-letter group with binary as a multiplier. At lines 106861–106862 Lymm describes a poor fit for the methods tried on irregular rings. Neither supplies a parameter menu. The prior archive ID is **S2133-96**. [Passage][archive] |
| F2200-14 | Permutation search on larger groups | PARTLY | At lines 107338–107348, Lymm praises Torben's practice-cipher work and Torben says the permutation brute force blew up on larger-group ciphers. The exchange identifies the method's practice origin and leaves the larger inputs unspecified. Calling that larger trial “practice-only” goes beyond the passage. The prior archive ID is **S2133-96**. [Passage][archive] |
| F2200-15 | Capybar's coincidence plots and reading-order change | PARTLY · ALREADY KNOWN | TXT lines 24 and 36–54 report all 36 transformations, first plotting separate messages and then averaging over all messages. The HTML has three example plots in each section, six total. The prose's three-of-36 line refers to the averaged set. Line 88 confirms the later preference for the contiguous range. The earlier committed export already includes the trial and reconsideration. [TXT][capybar], [HTML][capybar-html], [prior export](../../data/raw/capybar_research.txt#L24), [S2133-128](../gather/GATHER_2133.md#sources) |
| F2200-16 | Chaining conflicts grouped by boundary edits | PARTLY | Lines 5928–5933 distinguish the example practice cipher from the Eyes and describe the Toboter discussion of blocks explainable by a few precise boundary typos. Simplesmiler says the idea went no further. The prior archive ID is **S2133-96**. [Passage][archive] |
| F2200-17 | Isomorph visibility by length and word frequency | PARTLY | Lines 5953–5974 propose comparing visibility by length across mechanisms and weighting dictionary words or common n-grams by frequency. Tomster12 cautions that plaintext affects frequency. The prior archive ID is **S2133-96**. [Passage][archive] |
| F2200-18 | Tentative isomorph-backbone metric | PARTLY | Lines 52132–52144 outline a mean change across pairs of starting states for a given word, mention sensitivity to the settings, length and repeats, and flag possible errors. There is no comparison with another method in that passage. The prior archive ID is **S2133-96**. [Passage][archive] |
| F2200-19 | Split rings and same-ring set sizes | PARTLY | Lines 25520–25541 describe the contiguous example and arbitrary 41/42 partition. Lines 25561–25576 give the conditional same-ring argument and the reports of 50 from the first three messages and then 72 without a stated scope. These counts are historical reports. The prior archive ID is **S2133-96**. [Passage][archive] |
| F2200-20 | Proposed swaps of consecutive cards | PARTLY | Lines 73649–73663 show tomster12 asking about consecutive blocks. Lymm says the block variant was untested at that point, after discussing individual swaps. The prior archive ID is **S2133-96**. [Passage][archive] |
| F2200-21 | Limited quadratic-residue exploration | CONFIRMED · ALREADY KNOWN | TXT lines 134–135 say “We haven’t tried many encryption methods” involving quadratic residues or related maps, then report unsuccessful primitive-root trials with many variants remaining. The latter report already has F2157-11 credit. The export does not date the quadratic-residue sentence. [Why 83?][why83], [F2157-11](../gather/GATHER_2157.md#information) |

## Ideas

The dash row is a statement that the note has no distinct prediction. The Information table attributes unfinished proposals and prior tests to their authors. There are zero Idea rows to score.

## Sources spot-check

| # | Check |
| --- | --- |
| S2200-1 | The public GitHub API supplies Azertinv's November 21, 2022 issue body. The sample requirements match and the issue is open. [API](https://api.github.com/repos/Azertinv/cipher_fuzzer/issues/2) |
| S2200-2 | The public GitHub API supplies the distinct open measurement issue, also by Azertinv on November 21, 2022. [API](https://api.github.com/repos/Azertinv/cipher_fuzzer/issues/3) |
| S2200-3 | GitHub's issue and comment endpoints supply Azertinv's November 25, 2022 issue and same-day reply. [Issue API](https://api.github.com/repos/Azertinv/cipher_fuzzer/issues/15), [comments API](https://api.github.com/repos/Azertinv/cipher_fuzzer/issues/15/comments) |
| S2200-4 | The GitHub page and API confirm EloWeld's August 13, 2026 report and zero comments. [Issue][deck], [API](https://api.github.com/repos/CyclohexAnon/noita_deck_cipher_sat/issues/1) |
| S2200-5 | The direct Reddit response did not expose the comment text. The archive API supplied the full matching body, author, timestamp and parent ID `gmct23v`. [Reddit permalink](https://www.reddit.com/r/noita/comments/ledvuk/comment/gmvq78c/), [archive][reddit], [S2133-120](../gather/GATHER_2133.md#sources) |
| S2200-6 | The direct wiki diff returned HTTP 403. The MediaWiki compare and revisions APIs show the distinct narrowing edit at revision 21500 and its timestamp. [Compare][wiki-edit], [metadata][wiki-meta] |
| S2200-7 | The direct wiki diff returned HTTP 403. The same APIs show the earlier link addition at revision 21498 and its timestamp. [Compare][wiki-add], [metadata][wiki-meta] |

All seven listed rows identify distinct bodies or revisions that could supply the described information. The Arctic Shift query returns the comment body itself. The unlisted primary links in F2200-5–8, F2200-10–21 were checked as well. F2200-11 uses the same Progress export as F2200-10. The Discord source credits refer to a single pinned cryptography export. **S2133-95** is the separate silmä-novel export. [Prior archive index][prior-archive]

## Padding and counting

The note does not state explicit totals. The numbered tables contain seven Source rows and 21 Information rows. The sole unnumbered Ideas row contributes zero ideas. The checkpoint receipts also describe the 120-minute reading task as incomplete. [Timed receipts](../../results/gather_2200_20261130/CHECKPOINTS.md)

Five rows look padded. F2200-6 adds a dated status report with little progress on an already recorded approach. F2200-10 and F2200-11 repeat exact Progress entries. F2200-15 largely restates a previously preserved journal account and misstates the total displayed examples. F2200-21 adds an unquantified coverage remark alongside a previously credited primitive-root report. I counted no split fact as an additional padding case. The note claims no new arithmetic. There are six permutations of three positions for each parity, which gives 6 × 6 = 36 paired settings.

[az2]: https://github.com/Azertinv/cipher_fuzzer/issues/2
[az3]: https://github.com/Azertinv/cipher_fuzzer/issues/3
[az15]: https://github.com/Azertinv/cipher_fuzzer/issues/15
[deck]: https://github.com/CyclohexAnon/noita_deck_cipher_sat/issues/1
[reddit]: https://arctic-shift.photon-reddit.com/api/comments/search?link_id=ledvuk&limit=100
[prior-archive]: ../gather/GATHER_2133.md#sources
[archive]: https://github.com/lamia-zamia/Noita_eyes/blob/6dfd9022505e73b46e5481450cea65f2b9b0ef7f/corpus/threads/silm%C3%A4-cryptography-817530812454010910.md
[one-swap]: https://github.com/lamia-zamia/Noita_eyes/blob/6dfd9022505e73b46e5481450cea65f2b9b0ef7f/corpus/threads/silm%C3%A4-cryptography-817530812454010910.md#L44992-L44994
[wiki-add]: https://noita.wiki.gg/api.php?action=compare&fromrev=21497&torev=21498&prop=diff%7Cids%7Ctitle&format=json
[wiki-edit]: https://noita.wiki.gg/api.php?action=compare&fromrev=21499&torev=21500&prop=diff%7Cids%7Ctitle&format=json
[wiki-meta]: https://noita.wiki.gg/api.php?action=query&prop=revisions&revids=21497%7C21498%7C21499%7C21500&rvprop=ids%7Ctimestamp%7Cuser%7Ccomment%7Cflags&format=json
[progress]: https://docs.google.com/document/d/1XMNXktCoSabnFWZf9rJFoaKMzsA1bbv7x1Xh9tXkKYk/export?format=txt
[loop]: https://github.com/Lymm37/eye-messages/wiki/Proof-that-non%E2%80%90associativity-breaks-perfect-isomorphism
[capybar]: https://docs.google.com/document/d/1CT4VW_A20peJBt49F93sQEbnrYogcnO_igvjAtzYpyo/export?format=txt
[capybar-html]: https://docs.google.com/document/d/1CT4VW_A20peJBt49F93sQEbnrYogcnO_igvjAtzYpyo/export?format=html
[why83]: https://docs.google.com/document/d/1H3dpTLw8oE5TGQLsjQEk4O9tT8B106N93AH1e5-ag2c/export?format=txt

CHECK_SUMMARY step=2200 info=21 confirmed=9 partly=12 wrong=0 unreachable=0 notfact=0 known=7 ideas=0 new_sound=0 duplicate=0 tested=0 contradicted=0 vague=0 best_promise=0 padded=5
