# Step 2155 reading locators

Read on 2026-11-30. The working baseline was `9dd6b192de5e`. The main report contains the claim excerpts and the interpretation of each source. [Gathering report](../../notes/gather/GATHER_2155.md)

## Forum

Anonymous HTTPS requests used a generic client with no cookies or account information. Dates are as displayed, with no verified timezone. Each page had 40 numbered posts. The digests identify the transient HTML responses, whose wrappers may vary on another fetch.

| ID | Page | Response bytes and SHA-256 | First and last forum posts |
| --- | --- | --- | --- |
| S2155-1 | [142](https://forums.somethingawful.com/showthread.php?threadid=3899511&pagenumber=142) | 146,777 · `27bc6aa161f5959ec4eef41051bd0038ac2c5d223af7b4f8c926287617e9edb0` | 516371031 · Jul 21, 2021 10:53 to 518040788 · Sep 26, 2021 20:30 |
| S2155-2 | [143](https://forums.somethingawful.com/showthread.php?threadid=3899511&pagenumber=143) | 150,779 · `00d9c8fb2ceb76b564c901d03447d8198c062d6215ce5e0b365ec671b565160e` | 518066230 · Sep 27, 2021 20:42 to 518951734 · Nov 2, 2021 22:30 |
| S2155-3 | [144](https://forums.somethingawful.com/showthread.php?threadid=3899511&pagenumber=144) | 153,194 · `cabe859f3150f3898584904aa6f3b6ad2d1698543a78e86f7fc8da8e2547a10a` | 518976471 · Nov 3, 2021 20:27 to 519401082 · Nov 20, 2021 15:19 |
| S2155-4 | [167](https://forums.somethingawful.com/showthread.php?threadid=3899511&pagenumber=167) | 144,571 · `df29bf0400e25736e56360f5a3817a3b6bca7b47a5269198e9de8d8c5e11ce50` | 527437329 · Nov 2, 2022 22:03 to 529278257 · Jan 22, 2023 07:13 |

| Page | Displayed date and time | Post | Locator status |
| --- | --- | --- | --- |
| 142 | Aug 14, 2021 03:09 | [516949132 resistentialism][516949132] | Summit notice |
| 142 | Aug 14, 2021 23:05 | [516965156 Zamujasa][516965156] | Reply with opinion on the Eyes and Cauldron |
| 142 | Sep 4, 2021 20:23 | [517481206 Pooky][517481206] | Museum relay, linked curator page unopened |
| 143 | Nov 1, 2021 22:35 | [518927931 KillHour][518927931] | Original hidden-content remark, no Eye claim |
| 143 | Nov 1, 2021 22:42 | [518928121 NoEyedSquareGuy][518928121] | Adds the Eye reference in a reply |
| 144 | Nov 5, 2021 04:26 | [519012466 Stoca Zola][519012466] | Ice caves and wands context |
| 144 | Nov 5, 2021 07:27 | [519013925 Jerusalem][519013925] | Quotes the Ice Caves reference, no independent report |
| 144 | Nov 10, 2021 18:31 | [519137239 Hempuli][519137239] | Developer locator for lane 1 |
| 144 | Nov 17, 2021 19:28 | [519328665 Nenonen][519328665] | Relays the already catalogued Kupla episode |
| 144 | Nov 17, 2021 23:18 | [519334577 KillHour][519334577] | Requests an answer, supplies no result |
| 167 | Nov 7, 2022 02:19 | [527538973 Zamujasa][527538973] | Firsthand document reread, missing linked image |
| 167 | Nov 7, 2022 12:01 | [527544768 Fayez Butts][527544768] | Opinion only |
| 167 | Nov 7, 2022 14:07 | [527545994 TooMuchAbstraction][527545994] | Unlinked recollection of developer comments |
| 167 | Dec 10, 2022 05:13 | [528324668 KillHour][528324668] | Leads to the original FuryForged publication |
| 167 | Dec 11, 2022 16:45 | [528351707 Zamujasa][528351707] | Quotes KillHour, reports reading the Discord channel |

## Followed and blocked routes

| ID or parent | Locator | Response and extent |
| --- | --- | --- |
| S2155-5 | [Noita Summit, August 15, 2021](https://noita.wiki.gg/wiki/Noita_Summit#15_August_2021) | Direct 403 via web reader. Search index returned the August schedule body. |
| S2155-6 | [めっちゃねたい, hidden-room guide, December 4, 2020](https://note.com/mechanetai/n/n305769713195?hl=en) | English view of the independent player guide, Buried Eye Room and adjoining entries read. |
| S2155-4 | [Image linked in 527538973](https://cdn.discordapp.com/attachments/618309646104657920/1038999748063014963/image.png) | HTTP 404, 36-byte text response, `c3fa59901d56ce8a95a303b22fd119cb94abf4f43c4f6d60a81fd78b7d00fa65`. |
| S2155-7 | [FuryForged, PAM5](https://www.youtube.com/watch?v=TdHYTu99GZ4) | The web reader missed the video. Direct watch HTML returned 200, 1,495,056 bytes, `3c7309c195b51bd5c718aefed3f76ceff99ed8713b84dc8f3f3399c1151ef964`. Read the description and publish date from publisher metadata. Public oEmbed returned 200 and the same title and uploader. The English auto-caption route returned 200 with 0 bytes. No playable media was fetched. |
| S2155-7 | [The Emerald Tablet](https://docs.google.com/spreadsheets/d/1Aih_3v9BMbVI-MQQgWP51HTTplgRwXi2jRKYgyhPMao/edit?gid=0#gid=0) | Unopened general reference linked in the description. |

## Local notes

Dates come from the earlier [S2135 catalogue](../../notes/gather/GATHER_2135.md#sources). Reads covered the note prose, conclusions and discussion of later work. Linked programs, frozen artifacts and raw data stayed closed.

| ID | Catalogue | First added | Document |
| --- | --- | --- | --- |
| S2155-8 | 442 | 2026-10-04 | [Conditional neighborhood matching and quota](../../notes/PLAINTEXT_DIFFERENCE_NEIGHBOR_HALL_SOURCE.md) |
| S2155-9 | 443 | 2026-10-04 | [Common-zero graph](../../notes/PLAINTEXT_DIFFERENCE_RIGID14.md) |
| S2155-10 | 444 | 2026-10-04 | [Wholeword difference test](../../notes/PLAINTEXT_DIFFERENCE_WHOLEWORD.md) |
| S2155-11 | 445 | 2026-10-04 | [Zero-label and rigid-membership design](../../notes/PLAINTEXT_DIFFERENCE_ZERO_CLASS.md) |
| S2155-12 | 446 | 2026-10-04 | [Zero-class result](../../notes/PLAINTEXT_DIFFERENCE_ZERO_CLASS_RESULT.md) |
| S2155-13 | 447 | 2026-10-05 | [Bacon orientations](../../notes/BACON_ORIENTATION_SCREEN.md) |
| S2155-14 | 449 | 2026-10-05 | [Fixed-hold assignment bound](../../notes/HOLD_ASSIGNMENT_PAIR_BOUND.md) |
| S2155-15 | 450 | 2026-10-05 | [All-label resource dominance](../../notes/HOLD_RESOURCE_DOMINANCE.md) |
| S2155-16 | 451 | 2026-10-05 | [Fixed overlapping codewords](../../notes/OVERLAP_FAMILY_BOUND.md) |
| S2155-17 | 452 | 2026-10-05 | [Prefix boundary diagnostic](../../notes/PREFIX_GRAMMAR_BOUNDARY_DIAGNOSTIC.md) |
| S2155-18 | 454 | 2026-10-05 | [Rank-deletion support](../../notes/RANK_DELETION_SUPPORT.md) |
| S2155-19 | 455 | 2026-10-08 | [Affine mod-101 states](../../notes/AFFINE_MOD101_STATES.md) |
| S2155-20 | 456 | 2026-10-08 | [Biased linear deck](../../notes/BIASED_LINEAR_DECK.md) |
| S2155-21 | 458 | 2026-10-08 | [Deck checksum potential](../../notes/DECK_CHECKSUM_POTENTIAL.md) |
| S2155-22 | 459 | 2026-10-08 | [Deck discrepancy](../../notes/DECK_DISCREPANCY.md) |

S2135-448 was rechecked for overlap and omitted from the count given the catalogue's focused wheel follow-up. S2135-453 and S2135-457 already supplied I2135-4 and I2135-3. The count resumes at S2135-460.

[516949132]: https://forums.somethingawful.com/showthread.php?threadid=3899511&pagenumber=142#post516949132
[516965156]: https://forums.somethingawful.com/showthread.php?threadid=3899511&pagenumber=142#post516965156
[517481206]: https://forums.somethingawful.com/showthread.php?threadid=3899511&pagenumber=142#post517481206
[518927931]: https://forums.somethingawful.com/showthread.php?threadid=3899511&pagenumber=143#post518927931
[518928121]: https://forums.somethingawful.com/showthread.php?threadid=3899511&pagenumber=143#post518928121
[519012466]: https://forums.somethingawful.com/showthread.php?threadid=3899511&pagenumber=144#post519012466
[519013925]: https://forums.somethingawful.com/showthread.php?threadid=3899511&pagenumber=144#post519013925
[519137239]: https://forums.somethingawful.com/showthread.php?goto=post&postid=519137239#post519137239
[519328665]: https://forums.somethingawful.com/showthread.php?threadid=3899511&pagenumber=144#post519328665
[519334577]: https://forums.somethingawful.com/showthread.php?threadid=3899511&pagenumber=144#post519334577
[527538973]: https://forums.somethingawful.com/showthread.php?threadid=3899511&pagenumber=167#post527538973
[527544768]: https://forums.somethingawful.com/showthread.php?threadid=3899511&pagenumber=167#post527544768
[527545994]: https://forums.somethingawful.com/showthread.php?threadid=3899511&pagenumber=167#post527545994
[528324668]: https://forums.somethingawful.com/showthread.php?threadid=3899511&pagenumber=167#post528324668
[528351707]: https://forums.somethingawful.com/showthread.php?threadid=3899511&pagenumber=167#post528351707
