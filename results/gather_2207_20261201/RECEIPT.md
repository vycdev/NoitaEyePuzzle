# Receipt — step 2207 gathering (lane 1)

Run: 2026-12-01, clocked 11:15:05–11:54:18 UTC on the Mac mini (39 minutes elapsed; about 32 of them reading and retrieval, which is far below the 120-minute floor). Tier 1 gathering only. No experiment, measurement, fit or family narrowing; no Eye input read.

## Counts

| Kind | New bodies | Already-credited bodies re-read | Information | Ideas |
| --- | ---: | ---: | ---: | ---: |
| This pass | 15 (nine negative reads) | 6 | 23 | 0 |

Negative reads among the new bodies: S2207-2 (no announcement comments), S2207-3 (post-history login wall), S2207-9 (RPS design piece, no secrets), S2207-10 (GamesIndustry.biz feature, no secrets), S2207-12 (Mastodon feed), S2207-13 (hub scan), S2207-14 (no news archive), S2207-15 (no captions), S2207-16 (blog index).

## What was fetched

All source bytes are under the ignored `generated/gather_2207/` directory and are not committed.

| Body | Local file | Bytes | SHA-256 |
| --- | --- | ---: | --- |
| Aalto/Games Now! 2019 captions (json3) | `aalto2019.json3` | 1,719,098 | ffb6f5c64c6c0b58b72e09ad545c753f6d4465ef3380d405de3ded6a467b9f1c |
| Noita Summit 2021 captions (json3) | `summit2021.json3` | 924,040 | 171ac80e6bb73eee3044476694ca1b555682b72fc3343c735eaffb0859bcbdba |
| Roguelike Celebration 2021 captions (json3) | `rlc2021.json3` | 543,566 | d9d5553dc1c266e9279712578fd29620ea8a5cc7508f0b89cac374630127526d |
| Reddit AMA 2019 archive | `ama_2019.html` | 851,070 | e7346eac9e3e712fa22945d30af92208ab14d989b3eb91e73bc1b0cf1a3d11d5 |
| RPS developer interview, 23 May 2019 | `rps_2019_interview.html` | 248,457 | 797fd9f43286fda1f110274f5adb4cab45693bd7e4109b7edf0d347c206efa92 |
| RPS Mechanic, 20 Nov 2019 | `rps_gods.html` | 253,427 | 975fc3f5cad933a6aff8413bdf06ec4a5901c8f9c5cce1a313b06f9033d8b819 |
| Steam news API response | `steam_news.json` | 252,856 | c2db33e3a1e035cfc796ad8d29a97dec9136be6fc39fa5ed43d76e8037ebfd46 |
| Steam Official FAQ thread | `steam_seeker.html` | 125,811 | 0919d6d2e5ac135c0bff3d60d0162d0634a43eb5bf889361e3369ea703a6fa94 |
| 2021 written Q&A (page source) | `qa_2021.txt` | 210,355 | 4a3322edac855d0781539a06370fae8b0d3889dcb0ce0d7c631f903cc60d1ad7 |
| Purho Mastodon statuses (json) | `purho_statuses.json` | 172 statuses | not pinned; feed is live |

## Method notes

- Captions were retrieved with the repository's documented method: `yt_dlp` (2026.11.23 in `~/eyeloop/venv`), metadata only, the `en-orig` JSON3 track fetched with `urllib`. No media was downloaded.
- Developer badge detection on Steam uses the `commentthread_author_officer` class, which appears on `NollaOlli` posts in this app and on no player post observed. The class is also used for moderators, so a badge was only accepted together with a Nolla account name.
- Announcement comments were queried through the public comment renderer for eight announcement IDs; all returned `total_count: 0`.
- The hub scan fetched 56 distinct threads from eleven search terms and parsed each for the badge class. Fetches were serialised with one-second pauses.
- Reddit's anonymous JSON API returns 403; the archived AMA page was used instead.
- `noita.wiki.gg` and `noita.fandom.com` both return a 403 challenge to a generic client; no bypass was attempted.

## Deletions

The ignored scratch for this step is small (about 8 MB of HTML, captions and text extracts) and is retained so later steps can re-read a passage without refetching. Nothing exceeds 1 GiB; no bulk material was downloaded.
