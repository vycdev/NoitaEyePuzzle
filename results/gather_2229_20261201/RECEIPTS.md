# Receipts — step 2229 (lane 3), read 2026-12-01T19:38–20:06Z

Compact record of what was fetched, from where, and how it can be re-fetched. Bulk bodies were kept
only under ignored `generated/gather2229/` and deleted at closeout; the hashes below identify the
bytes that were read when the note was written. `shasum -a 256` of each file is given to 16 hex digits.

## 1. Forum route (Arctic Shift, no login)

```
GET https://arctic-shift.photon-reddit.com/api/posts/search?subreddit=noita&limit=100&sort=asc&after=2026-08-01
GET https://arctic-shift.photon-reddit.com/api/comments/tree?link_id=<postid>&limit=200
GET https://arctic-shift.photon-reddit.com/api/comments/search?subreddit=noita&body=<term>&after=2026-08-01&limit=100
GET https://arctic-shift.photon-reddit.com/api/posts/ids?ids=<postid>
```

- Posts paged to 2026-12-01T19:21:48Z; 2,862 records in three runs (`posts_all.json`,
  `posts_tail.json`, `posts_tail2.json`); 27 title matches; 9 comment trees.
- Comment-term sweeps: "eye puzzle" (83), "eyes puzzle", "eye cipher" (89), "eye glyphs" (95);
  "eye messages" returned HTTP 422 and was retried as the other four terms.
- `https://www.reddit.com/comments/<id>.json` answers HTTP 403 ("Blocked") from this host, and the
  mirror has no post records for `1y8q5`/`1y9e9`/`1y9hm` (the correct id is `1y8q55p`, which does
  resolve). Recorded because it bounds what could be read of the November threads.
- Author check for the 2026-11-29 claim: `comments/search?author=DifferentFilm1040&after=2026-11-29`
  → three comments, all in `1y8q55p`, no later post.

## 2. Wiki routes (MediaWiki API)

```
GET https://noita.wiki.gg/api.php?action=query&prop=revisions&titles=<page>&rvlimit=N&rvprop=timestamp|user|comment|ids|size&format=json
GET https://noita.wiki.gg/api.php?action=compare&fromrev=<a>&torev=<b>&format=json
GET https://noita.wiki.gg/api.php?action=query&list=recentchanges&rcstart=2026-12-01T00:00:00Z&rcend=2026-07-11T00:00:00Z&rclimit=500&rcprop=title|timestamp|comment|user|type&format=json
GET https://noita.fandom.com/api.php?action=query&prop=revisions&titles=Eye%20Messages&rvlimit=6...
GET https://noita.fandom.com/api.php?action=query&list=recentchanges&rcstart=...&rcend=...
```

- wiki.gg recent changes: 1,090 entries from 2026-09-02 to 2026-12-01 plus 90 entries 2026-07-11 →
  2026-09-02 (four pages, `rccontinue`). Six eye-relevant hits; one (2026-09-17 achievements) and one
  (2026-11-18 QR) are counted.
- Diffs read whole: 84162→86284 (Mysteries and Oddities), 84825→84946, 84946→85183, 85183→85691
  (Hourglass Chamber), 85438→85439 (Achievements). `Game Lore` 2026-07-28 was confirmed by revision
  list only; its compare returned a page-level diff and is recorded as a minor lore edit, not quoted.
- Eye article wikitext: 12,080 characters, hashes below.

## 3. Code route (GitHub API / raw)

Repositories surveyed with `commits`, `git/trees/HEAD?recursive=1` and `raw.githubusercontent.com`:
`Null-H3x/Eyes`, `lamia-zamia/Noita_eyes`, `hansborr/noita-eye-puzzle-scratchpad`,
`Lymm37/eye-messages`, `allthemalware/noiteyes`, `trapperl/noita-eye-puzzle`,
`FrobtheBuilder/eye-cipher-field-notes`, `TheBlackTemple/NoMoreEyes`, `SuSMonkeR/noita-eyes`,
`tomster12/eye-inspector`, `EtienneMarec/NoitaEyeMessageResearch`, `kylegrover/eyeyeye`,
`jacoblnd/DeckLab`. Repository search: `GET /search/repositories?q=noita+eye&sort=updated&per_page=15`.
Forks of `lamia-zamia/Noita_eyes`: none.

## 4. Video route

`GET https://www.youtube.com/watch?v=<id>` and grep for `"uploadDate"` and `"title"`. Ten ids checked:
`RI9DDwTVcBI` 2026-07-14 · `ctmmguuF1e8` 2024-02-17 · `q4o8Q252450` 2024-07-07 ·
`E0wPFSc_jqI` 2024-04-26 · `TdHYTu99GZ4` 2022-12-09 · `fH0S5UXqy7w` 2021-02-17 ·
`hXEzoSyQlU4` 2023-01-11 · `evJsquy_1KU` 2020-11-16 · `ItzQh6K3hP8` 2022-08-01 ·
`lazcb7CiQW4` 2025-11-26. No caption endpoint was used and nothing was installed.

## 5. Hashes of the bodies read (first 16 hex digits of SHA-256)

| File in `generated/gather2229/` | Source | Hash |
| --- | --- | --- |
| `README.md` | lamia-zamia/Noita_eyes README | `20dd798e8168a7af` |
| `audit.md` | docs/Research audit — 2026-10-02 | `2a47fa0ace874a8a` |
| `clusterplan.md` | docs/Cluster plan — 2026-10-14 | `78a32c06f6123d75` |
| `clusterlog.md` | docs/Cluster log (template only) | `1beef1d4f4311cc8` |
| `disc0930.md` | allthemalware reports/discord-report-2026-09-30.md | `0312dbc6b4559375` |
| `atm_readme.md` | allthemalware README | `b11c3f4b512ea598` |
| `atm_guide.md` | allthemalware GUIDE.md | `bbfcbce62aa4d026` |
| `atm_noiteyes.txt` | allthemalware Noiteyes.txt (video transcript) | (8,926 B; read whole) |
| `fb.txt` | FrobtheBuilder solver/README.txt | `7f33e4769d05d7a3` |
| `fb_index.html` | FrobtheBuilder index.html | (30,837 chars of text read) |
| `bt.md` | TheBlackTemple README | `f36d81374f59efb6` |
| `tr.md` | trapperl README | `0de1f79beab86ebb` |
| `tr_find.md` | trapperl FINDINGS.md | `c874082f29310dbc` |
| `em_report.md` | EtienneMarec REPORT.md | `d0f435dbf1a36edf` |
| `k_ruled-out.html` | eyeyeye ruled-out page | `d8902f5a9774ab75` |
| `k_plaintext.html` | eyeyeye plaintext page | `0b6695563a982438` |
| `k_model.html` | eyeyeye model page | `b1fc2ae5ea06f940` |
| `k_iso.html` | eyeyeye isomorphs page | `cf8c4adb8122f75e` |
| `k_check.html` | eyeyeye crib checker | `b7b513573bd6440d` |
| `k_msg.html` | eyeyeye basics page | (7,368 chars of text read) |
| `sus_stats.html` | SuSMonkeR stats.html | `04a5f0557c94e647` |
| `hb_changelog.md` | hansborr CHANGELOG.md | `c001f565255370c6` |
| `wk.json` | wiki.gg Eye Messages wikitext (12,080 chars) | (API payload; page count not re-derived) |

## 6. What was not fetched

- No YouTube caption endpoint, no OCR, no image read: the Nov 29 LaTeX screenshot, the 1x/1m image
  posts and the Rickroll HTML body screenshot are unread.
- No Discord API and no login: the "Solving Eye puzzles with AI" channel and the 2026-10-13 XGAK
  conversation are known only through S2229-18/-19/-24.
- 2162's login-walled set (Tencent, 5ch, the 2021 VOD) not retried.
- `lamia-zamia`'s `corpus/threads/*.md` (11 MB) not re-read: the pinned export's contents are already
  credited (S2133-95/-96), only its manifest dates were used.

## 6. Second session (2026-12-01T20:08–20:29Z) — new routes and hashes

All new bodies were fetched with `curl` and kept under ignored `generated/gather2229b/`; repository
metadata was obtained with blob-filtered clones (`git clone --filter=blob:none --depth N`), so no
working tree or bulk data was checked out.

```
GET https://raw.githubusercontent.com/<owner>/<repo>/<branch>/<path>      (the raw bodies listed below)
GET https://api.github.com/repos/<owner>/<repo>/commits?path=<path>&per_page=N
GET https://api.github.com/repos/<owner>/<repo>/git/trees/HEAD?recursive=1
POST git clone --filter=blob:none --no-checkout --depth 30 https://github.com/<owner>/<repo>.git
GET https://api.stackexchange.com/2.3/questions/119923/answers?site=puzzling&filter=withbody
GET https://api.stackexchange.com/2.3/questions/119923/comments?site=puzzling
GET https://steamcommunity.com/app/881100/discussions/0/4700161534027181070/?ctp=<p>
GET https://docs.google.com/document/d/<id>/export?format=txt
GET https://docs.google.com/spreadsheets/d/<id>/export?format=csv
GET https://noita.wiki.gg/api.php?action=query&prop=revisions&titles=Talk:Eye_Messages
GET https://arctic-shift.photon-reddit.com/api/posts/search?subreddit=noita&after=2026-11-25&limit=100
GET https://arctic-shift.photon-reddit.com/api/comments/search?link_id=1y7oj9p&limit=50
GET https://www.youtube.com/results?search_query=noita+eye+glyph&sp=CAI%253D
```

Bodies read (SHA-256, first 16 hex digits, of the exact bytes read on 2026-12-01 at ~20:10–20:25Z):

| Body | Bytes | sha256[:16] |
| --- | ---: | --- |
| `Macuyiko/noita-eyes` `some_witnesses/FORMAL.md` | 23,785 | `3c49ea0ecaae594d` |
| `GarethLowe/Noita-Eyes` `NOTEBOOK.md` | 36,059 | `2c5aaeba8e360766` |
| `CyclohexAnon/noita_deck_cipher_sat` `README.md` | 14,188 | `ff9d846892a1b7d6` |
| `peluargo/noita-eye-messages` `README.md` | 2,973 | `161cc15495311400` |
| `Samwheez/noita-writeup` `README.md` | 17,039 | `4a2bb4a105fa8053` |
| `schaney/the-eyes-bro-what-are-they` `README.md` | 3,694 | `fd519584fb45967a` |
| `schaney` `dailies.md` | 234 | `fc3d0f889227d455` |
| `allthemalware` status report PDF (6 pp) | 139,376 | `2e8aaef4dbf9e360` |
| `allthemalware` community report PDF (4 pp) | 58,983 | `0e59bfa698feceb0` |
| Emerald Tablet directory (CSV export) | 5,906 | `c0a4310a87b592f5` |
| Toboter Progress document (text export) | 21,059 | `e756966318ea1032` |
| `Neontree0720/lumencrypt-research` `noita/RESEARCH.md` | 70,584 | `f881cfa4170d766c` |
| Steam thread page 1 | 152,651 | `3d89ad62c395c44a` |
| Steam thread page 2 (`?ctp=2`) | 85,391 | `88ee18d9450f3f7b` |
| Puzzling SE answers JSON (0 items) | — | `fb9e9b89b80d61ae` |
| `unsolved-puzzles` `index.html` | — | `53f0ac816a155190` |

Notes on routes. The GitHub REST API hit its unauthenticated limit (60/h, remaining 0 at 20:12Z), so
the repository-HEAD check was done with clones instead; the commit list of the 2026-11-11 index edit
was read before the limit. YouTube's result page is served with `publishedTimeText` in the initial
HTML, so no API key was needed. `blog.macuyiko.com` search returned no Noita post (fetch succeeded,
no matching text) — recorded as a route, not a negative about the author.

The Lymm wiki clone: `git clone https://github.com/Lymm37/eye-messages.wiki.git`, 32 pages, last
commit 2026-01-16T03:31:39-08:00. Every clone and export under `generated/gather2229b/` was deleted
after the note was written; only this table and the note remain.
