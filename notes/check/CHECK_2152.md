# Check of GATHER_2152 (Codex checker, GPT-6, 2026-12-02T15:45:02–2026-12-02T15:54:13 UTC)

## Summary

All six information items are supported as stated. All 24 listed sources exist and contain enough material to support the reported reads.

The April 2022 Reddit thread frames the claimed West reading as a Rickroll. The repository already records Cipherbrain's relay as unverified.

The February 7 capture names West 1 and East 4 in numbered transcriptions and documents a spawn aid for the February 3 build.

The February 8 capture still offers generic triples. The February 9 capture credits The_Duck1 for the wrapping order and links the conversion sheet.

The note's “Already covered” section conflates Extol's ADFGVX-or-hybrid suggestion with the later five-symbol proposal.

The independent digit cuts are the strongest new idea. The 65–82 period sweep is a narrow follow-up, and conditional rank pruning was already proposed.

## Counts

| | in note | checked | CONFIRMED | PARTLY | WRONG | UNREACHABLE | NOT A FACT | ALREADY KNOWN |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Information | 6 | 6 | 6 | 0 | 0 | 0 | 0 | 0 |

| | in note | checked | NEW AND SOUND | DUPLICATE | ALREADY TESTED | CONTRADICTED | VAGUE |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Ideas | 3 | 3 | 2 | 1 | 0 | 0 | 0 |

| | listed | checked | problems |
| --- | ---: | ---: | ---: |
| Sources | 24 | 24 | 1 scope-only row |

I checked prior coverage as of the parent of the gathering commit, `ba0cc385f`. I searched Eye Facts, Developer Statements, Ideas, the research map, README and the earlier gathering notes. The ALREADY KNOWN count uses the specific finding in each row, including its date when the date is the finding. Earlier records of the same panel names, technique or link are cited below.

## Information items

| # | item (short) | verdict | evidence |
| --- | --- | --- | --- |
| F2152-1 | Extol's two lines of work | CONFIRMED | The July 3 post says “For the past 7 months we've been searching the map” and separately describes other players trying to get a message. The absence of a connection is Extol's report about that search. [Original Reddit post][gd] |
| F2152-2 | West claim's Rickroll context | CONFIRMED | The April 24 post directs readers to slide two and links the Rick Astley video, ID `dQw4w9WgXcQ`. Errosta's April 25 reply says they skipped to West 2 and closes with “good job at rickrolling.” The standalone comment route failed, but the original thread renders the exact reply from that permalink. The earlier note recorded the uncertain relay and Reddit locator. [Original thread][west] · [Reply][west-reply] · [GATHER_2149, Already covered](../gather/GATHER_2149.md#already-covered) |
| F2152-3 | Named West 1 and East 4 transcriptions by February 7 | CONFIRMED | The replayed document body has nine distinct panel headings, including “Message 1 (West 1)” and “Message 6 (East 4),” each followed by numeric rows. The earlier record had both names in Schmeh's August 2021 transcription and a February 9 link to the document. The February 7 capture supplies the earlier dated body. [February 7 replay][doc7] · [GATHER_2148 F2148-25](../gather/GATHER_2148.md#information) · [Earlier February link](../gather/GATHER_2149.md#information) |
| F2152-4 | Generic triples become an attributed wrapping order | CONFIRMED | The February 7 and 8 prose gives a generic five-by-five-by-five space. The February 9 main section credits “Reddit user The_Duck1” for the wrapping order, reports every value from 000 through 312, and relegates the earlier pair suggestions to the older material below it. On the printed numbers, `312` in base five is `3 × 25 + 1 × 5 + 2 = 82`. Including zero gives 83 values out of `5³ = 125`. Earlier notes already recorded the attribution's Reddit lead and the resulting range. [February 7][doc7] · [February 8][doc8] · [February 9][doc9] · [GATHER_2133 S2133-120](../gather/GATHER_2133.md#sources) · [GATHER_2149 S2149-1](../gather/GATHER_2149.md#sources) |
| F2152-5 | Conversion sheet cited by February 9 | CONFIRMED | “This spreadsheet contains the resulting trigrams” points to the same spreadsheet ID as Schmeh's December 2022 link. The archive points to tab `1929937409` and Schmeh points to tab `202652133`. This dates a public citation to the workbook. The cited December link is Schmeh's, while the December Reddit post in S2152-4 links three documents. [February 9 replay][doc9] · [Cipherbrain follow-up][cipherbrain] · [GATHER_2149 F2149-2](../gather/GATHER_2149.md#information) |
| F2152-6 | Version-specific spawn aid and reverse-engineering credit | CONFIRMED | The February 7 prose credits Ninji, names `mods_have_been_active_during_this_run`, and dates the executable patch to the “Feb 3, 2021 build of Noita.” The procedure is in the spawn instructions. The document's reverse engineering credit and the repository's existing mod-gate evidence give context for the earlier dated patch. [February 7 replay][doc7] · [GATHER_2133 S2133-124](../gather/GATHER_2133.md#sources) · [GATHER_2149 S2149-6](../gather/GATHER_2149.md#sources) |

## Ideas

| # | idea (short) | verdict | pointer or reason | promise 1–5 | sharpest prediction | cheapest test, cost |
| --- | --- | --- | --- | ---: | --- | --- |
| I2152-1 | Independent interior cuts in serialized coordinate blocks | NEW AND SOUND | The short-block screen begins with a separately serialized short block and explicitly leaves cuts through a serialized block open. The carried-phase and global-concatenation tests use different boundary rules. [Breadth screen](../BREADTH_SCREEN.md#leading-short-block-framing) · [Research map, `joint-fractionation` and `global-crossbody-coordinate-blocks`](../../data/research-map.json) | 2 | One common width from 2–32 and one digit offset per body must yield a union of at most 30 triples from the complete blocks. The clipped boundary fragments must agree with codewords in the same catalogue. | Verify the alignment on small planted cuts and enumerate complete-block support at each permitted offset. Discard local supports over 30, then check whether one offset per body keeps the union at most 30. About 1–2 hours for this filter and controls. Check partial boundaries only for surviving assignments. |
| I2152-2 | Additive period gap 65–82 over consecutive ranks | NEW AND SOUND | The old within-body interval screen covers 1–64 and the follow-up covers 83. The universal no-repeat result assumes a guarantee for every plaintext word. The lore-wheel gate uses cross-body differences and restricted wheel orders. [Luna checkpoint](../LUNA_BREADTH_CHECKPOINT.md#independent-periodic-key-exclusion) · [No-repeat proof](../PERIODIC_NOREPEAT.md) · [Lore-wheel gate](../PERIODIC_SMALL_WHEEL_PREFLIGHT_20261016.md) | 1 | At a common period, every body must have some single nonzero scale for which every within-phase glyph set fits a cyclic interval of at most 30 ranks. A different interval start is allowed for each phase. | Extend the existing arc check and validate against literal arc starts and a planted three-entry bucket. The printed menu is `82 − 65 + 1 = 18` periods and `(83 − 1) / 2 = 41` reflected scale pairs, or 738 settings per body. About 30–45 minutes. |
| I2152-3 | Project conditional whole-body paths back onto ranks | DUPLICATE | The source already fixes all occurrences of one label to one candidate difference and explicitly proposes forward/backward support to prune rank domains. The union over surviving differences and intersection across labels spells out that proposal. The completed capped search tested conditional path emptiness and inverse-value pruning and ended UNKNOWN. [Original proposal](../PLAINTEXT_DIFFERENCE_MATCHING_PATHS.md#conditional-wholebody-paths-can-reject-a-shared-inverse-value) · [Completed test's scope](../PLAINTEXT_DIFFERENCE_MATCHING_PATH_RESULT.md) | — | — | — |

## Sources spot-check

I checked every row. Direct Reddit requests returned HTTP 403. The public Reddit reader supplied the thread bodies, and Arctic Shift's public API corroborated dates and recovered the West thread's later check proposal. The three Wayback replays returned HTTP 200. The linked prefix CDX query timed out, so I retried with the exact document URL and recovered the same three HTTP-200 index entries. I inspected archive prose and heading structure and left the sheet, images and transcription contents outside the audit. [Reddit post metadata](https://arctic-shift.photon-reddit.com/api/posts/ids?ids=ocs0qe,tz0m2i,ub5hmk,zmcbtm,18sgoc8,1japue3) · [West comment archive](https://arctic-shift.photon-reddit.com/api/comments/search?link_id=ub5hmk&limit=100) · [Exact-URL CDX query][cdx]

| # | source check |
| --- | --- |
| S2152-1 | Extol's post reports the split between map work and reading work, describes lengths divisible by three, and mentions ADFGVX or a hybrid. The source row gets the cipher spelling right. The later “Already covered” bullet incorrectly groups it with the five-symbol proposal. [Reddit][gd] |
| S2152-2 | Vierra's post names Phi and Kappa coincidence tests, Kasiski and isomorphs and supplies a transcript in the comments. The Vigenère inference is his interpretation. [Reddit][codes] |
| S2152-3 | The post gives the slide pointer and Rickroll link. The thread contains the West 2 reply and a separate noisy-QR redirect anecdote. The archived May 18 comment proposes checking in-game and reports no result. [Reddit][west] · [May 18 comment](https://www.reddit.com/r/noita/comments/ub5hmk/comment/i94enkj/) |
| S2152-4 | The December 15 post links the overview, progress and analysis. Vierra's December 16 reply describes his progress as only slight. The r/Cipher mirror is identified separately and does not add a listed row. [Reddit][qute] |
| S2152-5 | The post names East 5 as unpaired. The replies give the d-pad question, Konami-code joke and direction-to-color suggestion. [Reddit][mensa] |
| S2152-6 | The thread contains the five-symbol adaptation and the author's March 26 request for more detail. The visible exchange supplies no completed test. [Reddit][arg] |
| S2152-7 | **Scope-only.** Dunin's list was modified September 18, 2023, gives the 241 signs and 45-symbol inventory for the Phaistos Disk, and files Chaocipher under solved cases. It names Cipherbrain and Cipher Mysteries. Its silence about Noita supplies no Eye evidence. [Dunin's list](https://elonka.com/UnsolvedCodes.html) |
| S2152-8 | The replayed body contains the credits, build-specific prose, line delimiter, named headings and generic decoding suggestions. [February 7][doc7] |
| S2152-9 | The later replay contains the wrapping attribution, range, conversion link and ASCII offset display above the older suggestions. This is a changed revision of S2152-8. [February 9][doc9] |
| S2152-10 | The report gives the 100,000-child cap, layer 6 of 909, lower bounds 62,489 and 64,593, and separate slot-1 and slot-2 examples. [Weighted anchor report](../WEIGHTED_ANCHOR_RECOVERY.md) |
| S2152-11 | The report gives the 272-setting coordinate bound, eight per-body graph contradictions, 15,330 tiny enumerations and the 639,132-setting bound of 64 under short-block framing. [Breadth screen](../BREADTH_SCREEN.md) |
| S2152-12 | It reports zero matches in 76,958,640 windows across 320 cases and 55,986 tiny oracle pairs. It links the unknown-text follow-up. [COPY source screen](../COPY_OPERATOR_SOURCE_SCREEN.md) |
| S2152-13 | The report has four passing controls and three selected opcode choices with zero fitting occurrences and one held-out occurrence. Its fourth Eye setting gives no complete reading. [COPY language search](../HOMOPHONIC_COPY_LANGUAGE_SEARCH.md) |
| S2152-14 | It reports zero body matches in 153,347,872 offsets and describes the faulty last-offset assertion followed by the independent 3,066-case check. [Fixed polygram screen](../HOMOPHONIC_FIXED_POLYGRAM_SCREEN.md) |
| S2152-15 | All twelve positives expose 83 fitting labels. Eleven recover exactly, and the remaining English COPY candidate has 242/243 withheld characters and a higher fitting score than the planted key. [Full-coverage calibration](../HOMOPHONIC_HIGH_COVERAGE_CALIBRATION.md) |
| S2152-16 | It reports 128 cases, 76,695,872 windows and zero matches. The predicate permits homophones and separate body maps, and its 33 checks include the final legal offset. [Kalevala screen](../HOMOPHONIC_KALEVALA_SCREEN.md) |
| S2152-17 | The two plant percentages are 98.35% and 99.18%. Actual withheld scores of 0.7120–0.7380 beat their paired shuffles and fall well below the plant scores. The proposed follow-up allows groups or context. [Stationary homophone search](../HOMOPHONIC_LANGUAGE_SEARCH.md) |
| S2152-18 | Twelve positives pass and nine are exact. Four Eye outputs are syntactically valid with no complete reading. The forward English null starts a held-out body with its opcode and leaves its score undefined. [Letters-only search](../HOMOPHONIC_LETTERS_LANGUAGE_SEARCH.md) |
| S2152-19 | Three separately bounded Newton subtexts give 192 cases, 262,768 windows and zero matches. The driver checks that section joins cannot introduce windows. [Newton screen](../HOMOPHONIC_NEWTON_SCREEN.md) |
| S2152-20 | The report checks periods 1–64 and separately 83, recovers three full-size random plants, and records the Finnish whole-source recovery and English cap. The map records the later Eye trial. [Luna checkpoint](../LUNA_BREADTH_CHECKPOINT.md) · [Research map](../../data/research-map.json) |
| S2152-21 | The derivation's two seven-residue bands give fourteen differences of capacity 27. The 18-state bound is global and requires all 83 distinct inverse differences to appear among the interior outputs. The proof counts nine forced states plus one from each of nine disjoint pairs. [Difference capacities](../PLAINTEXT_DIFFERENCE_CAPACITIES.md) |
| S2152-22 | The report proves the matching requirement, the conditional path rejection, and explicitly raises forward/backward rank-domain pruning. [Matching and paths design](../PLAINTEXT_DIFFERENCE_MATCHING_PATHS.md) |
| S2152-23 | Eleven controls, sixteen independent verifier calls and 2,808 literal candidates precede the capped UNKNOWN. The next proposal is the zero-label partition with rigid restrictions. [Matching result](../PLAINTEXT_DIFFERENCE_MATCHING_PATH_RESULT.md) |
| S2152-24 | The UNKNOWN result lists 48 producer calls, 55 verifier calls and 436,149 literal oracle candidates. It points onward to historical-text and language work. [Neighbor-Hall result](../PLAINTEXT_DIFFERENCE_NEIGHBOR_HALL_RESULT.md) |

## Padding and counting

The three tables contain 24 distinct source rows, six information items and three ideas, matching the stated counts for the tables. The note also explicitly reports reading the unlisted February 8 capture, which F2152-4 uses, and skimming twelve uncounted forum pages. The table count therefore understates the literal number of pages consulted. No listed source is a search results page or a duplicate of another listed row.

I count two padded entries. S2152-7 is a scope-only negative and I2152-3 re-registers an existing proposal. No information row is padded. The February 9 attribution and the dated workbook link are independently checkable findings from the same revision. The sampled forum negatives were kept outside the information table. No experiment was run.

[gd]: https://www.reddit.com/r/gamedetectives/comments/ocs0qe/noita_eye_puzzles/
[codes]: https://www.reddit.com/r/codes/comments/tz0m2i/noita_eye_glyphs/
[west]: https://www.reddit.com/r/noita/comments/ub5hmk/finally_solved_noitas_mysterious_eye_glyphs/
[west-reply]: https://www.reddit.com/r/noita/comments/ub5hmk/comment/i640p1a/
[qute]: https://www.reddit.com/r/codes/comments/zmcbtm/noitia_eye_puzzle_unsolved/
[mensa]: https://www.reddit.com/r/mensa/comments/18sgoc8/anyone_heard_of_the_noita_eye_puzzle/
[arg]: https://www.reddit.com/r/ARG/comments/1japue3/noita_eyes_encrypted_messages/
[doc7]: https://web.archive.org/web/20210207023122id_/https://docs.google.com/document/d/1s6gxrc1iLJ78iFfqC2d4qpB9_r_c5U5KwoHVYFFrjy0/edit
[doc8]: https://web.archive.org/web/20210208122600id_/https://docs.google.com/document/d/1s6gxrc1iLJ78iFfqC2d4qpB9_r_c5U5KwoHVYFFrjy0/edit
[doc9]: https://web.archive.org/web/20210209145705id_/https://docs.google.com/document/d/1s6gxrc1iLJ78iFfqC2d4qpB9_r_c5U5KwoHVYFFrjy0/edit
[cdx]: https://web.archive.org/cdx/search/cdx?url=docs.google.com%2Fdocument%2Fd%2F1s6gxrc1iLJ78iFfqC2d4qpB9_r_c5U5KwoHVYFFrjy0%2Fedit&from=2021&to=20210324&output=json&fl=timestamp%2Cstatuscode
[cipherbrain]: https://scienceblogs.de/klausis-krypto-kolumne/news-about-noita-cryptograms/

CHECK_SUMMARY step=2152 info=6 confirmed=6 partly=0 wrong=0 unreachable=0 notfact=0 known=0 ideas=3 new_sound=2 duplicate=1 tested=0 contradicted=0 vague=0 best_promise=2 padded=2
