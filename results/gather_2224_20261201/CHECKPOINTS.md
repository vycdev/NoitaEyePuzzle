# Step 2224 checkpoints and receipts

Read-only gathering. No solver run, no glyph transcription, no measurement, no game, no login. All fetches were single polite requests with a plain `curl` user agent; bulk pages were saved under ignored `generated/gather2224/` and deleted at closeout.

## Clock

| Event | UTC | Note |
| --- | --- | --- |
| Start, clone check | 2026-12-01T18:03:44Z | `date -u`; `git status` clean apart from one pre-existing untracked `generated/oa1347/` belonging to another lane's earlier work in this clone; HEAD `511428924`, branch `main` |
| Stage 1 fetches (tracker, comments, tree, commits, deck repo) | 18:04–18:12 | file mtimes of `generated/gather2224/*.json` |
| Stage 3 fetches (Arctic Shift, gallery capture) | 18:08–18:10 | Arctic Shift comment search timed out once, not retried |
| Stage 2 window reads | 18:11–18:22 | both pinned exports read locally after two downloads (5.3 MB and 3.4 MB) |
| Clock re-read | 18:15:39Z and 18:17:06Z | |
| Closeout, last clock read | 2026-12-01T18:25:01Z | `date -u`; elapsed 21.3 wall minutes from the start read |

Measured reading time is reported as the interval between the first and last clock reads (see closeout). Intermediate minutes were not logged per stage, so the figure is an upper bound on reading: it also covers retrieval, parsing and drafting. The 120-minute floor was **not** met. The reason is stated rather than padded: the four named questions closed within that interval because each was answerable from a code state, a tracker state or a pinned archive window already on disk, and the residual items on all four lists are login-walled (Discord, 5ch, Twitch VOD, Tencent).

## Requests made

| Request | Result |
| --- | --- |
| `api.github.com/repos/Azertinv/cipher_fuzzer/issues?state=all` | 15 issues, 66 KB |
| `api.github.com/repos/Azertinv/cipher_fuzzer/issues/comments` | 11 comments, all by the owner |
| `api.github.com/repos/Azertinv/cipher_fuzzer/git/trees/master?recursive=1` | file list |
| `raw.githubusercontent.com/Azertinv/cipher_fuzzer/master/{README.md,src/measurements/mod.rs,src/samples/messages.rs}` | 70, 40, 17 lines |
| `api.github.com/repos/Azertinv/cipher_fuzzer/commits` | 32 commits |
| `api.github.com/repos/CyclohexAnon/noita_deck_cipher_sat/{issues,commits,commits/70e5f012,commits/e0614a14}` | 1 issue, 58 commits, 2 patches |
| `raw.githubusercontent.com/CyclohexAnon/noita_deck_cipher_sat/main/{README.md,permutation_sat.py}` | 198 and 1,926 lines |
| `arctic-shift.photon-reddit.com/api/posts/ids?ids=l72o6c,jzhm81` | 2 records |
| `arctic-shift.photon-reddit.com/api/comments/search?link_id=l72o6c` | timeout once, not retried (the post record gives `num_comments` = 1) |
| `web.archive.org/cdx/search/cdx?url=reddit.com/gallery/l72o6c*` | one capture, 2021-01-28 17:14:14 |
| `web.archive.org/web/20210128171414id_/https://www.reddit.com/gallery/l72o6c` | 260 KB shell; deletion string found, no image ids |
| `web.archive.org/cdx/search/cdx?url=reddit.com/r/noita/comments/l72o6c*` | 503 (Internet Archive temporarily offline), not retried |
| `raw.githubusercontent.com/lamia-zamia/Noita_eyes/6dfd9022…/corpus/threads/silmä-cryptography-…md` | 5.3 MB, 108,166 lines |
| `raw.githubusercontent.com/lamia-zamia/Noita_eyes/6dfd9022…/corpus/threads/silmä-novel-…md` | 3.4 MB, 72,152 lines |
| `twitchtracker.com/furyforged/streams` | 3.0 MB listing |
| `pastebin.com/u/Doomke` | 17 KB script shell, no paste list |
| one web search for a recording of the 2023-12-29 podcast row | no results |

## Counts

- New source bodies: 7 (S2224-1 to S2224-7). Own notes read: 6 (S2224-8 to S2224-14, the last grouping the shortlist, ledger, map and one exclusion check).
- New information items: 18 (F2224-1 to F2224-18), of which 7 rest on a newly read body and 11 on a covered body at a window no F-row had quoted.
- Stage 2 verification rows: 15 (A1–A15), 7 of them marked covered.
- Work-queue rows: 19 (I2224-1 to I2224-19), ranked, with eight named groups of exclusions.
- Nothing readable appeared; no glyph was transcribed, rendered or compared; no key was fitted.

## Closeout

Bulk downloads under `generated/gather2224/` (the 5.3 MB archive, the 3.0 MB listing, the 260 KB gallery capture, the JSON payloads, the two Python patches and the README copies) were deleted. Kept: this note and this receipts file. The repository's own ledger, map and other lanes' files were not touched.
