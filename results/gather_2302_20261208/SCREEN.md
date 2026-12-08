# Step 2302 screen — held and dropped bodies

Command run 2026-12-08 06:05 UTC:

```
grep -il -E "Automaton|4Gamer|Game Spark|Famitsu|IGN Japan|GCORES|indienova|游研社|DTF|Kanobu|IGN Russia|GameStar|GamePro|Gry-Online|Vandal|3DJuegos|IGN Brasil" notes/*.md notes/gather/*.md notes/DEV_STATEMENTS.md
```

## Held bodies (earlier step)

| Outlet | Bodies held | Step |
| --- | --- | --- |
| 4Gamer | Noita summary page `games/423/G042319` and its article list | S2220-20 / GATHER_2220 |
| denfaminicogamer | Noita tag page (release/update articles only) | S2220-20 |
| GameStar | guide index `spiele/noita,guides,466.html` and two article pages | S2220-24 |
| GamersGlobal | early-access news | S2220-24 |
| DTF | `3199461`, `3704667` | S2220-40 |
| GCORES | `115428`, `132675`, `193573` | S2220-41 |
| Steam guide hub | ~60 non-Latin-titled guides | S2220-39 |
| ru/zh/ja wiki editions | ru Wikipedia, zh Wikipedia, ja Fandom, ja wiki.gg | S2220-21, -36, -37 |
| Google News editions | Japanese/German/Russian feeds, titles only | S2287-22, S2296-17 |

## Dropped bodies (no Noita body, or no maker speech)

| Outlet | Finding |
| --- | --- |
| Game Spark | four Noita items (2017, 2019, 2020, 2024), all product news; 2026 items cite Noita only as *Sandustry* inspiration |
| IGN Japan | search shell, no Noita item |
| 游研社 | search returns no Noita item |
| indienova | `/games/noita` 404, `/gamedb/search` no row |
| Kanobu | three news notes + catalog blurb |
| IGN Russia | search shell, no Noita item |
| GamePro | search shell only |
| Gry-Online | search returns no Noita item |
| 3DJuegos | game hub (release/trailer) and one 2024 listicle |
| IGN Brasil | search shell, no Noita item |
| DTF | held |
| GameStar | held; 2017 announcement and 2024 sale note read via Wayback; 2022 list page 2 still 403 |
| 33bits | one review, read via its 2026-08-08 Wayback capture (fourth sitting) |
| Vandal | one review read |
| Famitsu | five items; three bodies read (2018-11-14, 2019-09-30, 2019-12-02), two title-only |
| Automaton | eleven Noita-tagged items; all screened, seven read |
| 4Gamer | eight game-page items; five read |
| GCORES | three held essays; 2024 discussions/talks are user posts |
| Chinese Steam page | store copy only |
| Japanese Steam page | store copy only |

## Title screen (fifth-pass rule)

A second, site-restricted Google News screen (`site:gamespark.jp Noita`, `site:famitsu.com Noita`) found four
Game Spark items and five Famitsu items that the outlets' own search shells had hidden; the first screen's
"zero" for Game Spark was corrected. Before counting, the exact titles of the two counted bodies were grepped
across `notes/gather/*.md`:

- `ピクセルの1つ1つが物理シミュレート` (4Gamer GDC 2019 demo report) — zero hits in any earlier note.
- `又是产自芬兰` (GameRes/Sina Chinese feature) — zero hits.
- `每个像素点都用物理演算` (Sina preview) — zero hits.
- `GDC 2019` — hits in GATHER_2144, 2232 and 2238, but all are Purho's Independent Games Summit talk/vault
  session, a different body from the 4Gamer floor-demo report; the quote is not in those notes.

## Machine-translation duplicates

- AUTOMATON WEST (English) and `automaton-china.com` were checked only to avoid double-counting; the Chinese API
  returns zero Noita items. No translated duplicate of a read body was counted.

## Continuation additions (2026-12-08, second session)

| Outlet/item | What was found | Why not counted |
| --- | --- | --- |
| 4Gamer, CEDEC 2021 marketing-talk report (2021-08-27) | A journalist's indie-marketing talk, keyword-tagged `PC: Noita` | Not a Nolla talk; no maker speech |
| 4Gamer "Access Accepted" IGF round-ups (2019-01-21, 2019-03-18) | IGF-nominee round-ups, not indexed by the news feeds | Screened by title; no maker interview |
| GCORES / indienova `Nolla` searches | Zero records; 1,167-byte shell | No body |
| Interview-term queries (ja/zh/ru + English controls) | Third-party dev interviews citing Noita as inspiration; held English bodies only | No non-English maker interview |

## Third-sitting additions (2026-12-08, 07:31–07:53 UTC)

| Body | Status | Detail |
| --- | --- | --- |
| Gamereactor 中国, 《Noita》- Arvi Teikari 訪談 (2019-04-25) | **Read; counts nothing** | Localised duplicate of the held English Gamereactor GDC 2019 interview (S2164-15): two-sentence Chinese blurb plus clip catalogue, no transcript, no 眼/秘密/謎/密碼 |
| GamePro (`gamepro.de`) | **No body (archive-verified)** | Wayback availability API: no snapshot for `gamepro.de/*noita*` or `gamepro.de/spiele/noita*`; domain CDX filter on `noita`: no rows |
| GAME Watch, Inside, gamebiz, Dengeki Online | **No body** | Site searches return 404 shells / one 308 redirect; none serves a Noita item |
| Google News es/pt/de/pl interview-term sets | **No Noita item** | `Noita entrevista` 53 (es) and 76 (pt) results, all the homograph *noite* or unrelated; German 0; Polish 1 (an unrelated *Devil's Hunt* interview) |

The held/unread list is unchanged by this sitting: no new held item and no new counted source.

## Fifth sitting — screens appended 2026-12-08 07:51 UTC

| Outlet | Finding |
| --- | --- |
| Google News `ノイタ インタビュー` (ja) | 100-item RSS: mostly アニメ「ノイタミナ」 interviews (same three katakana prefix), one GameWith 4,966-hour **player** review; no maker interview, no Noita press body |
| GameWith | one player review; a user account, not maker speech, so dropped |
