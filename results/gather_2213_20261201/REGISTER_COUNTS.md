# Step 2213 — compact counts

Read 2026-12-01 UTC. Source: Steam public news API for appid 881100 (101 items, 2018-06-18 – 2026-11-02,
`maxlength=0`), plus the makers' aggregate at noitagame.com/release_notes/ as an independent copy.

## Middle window (2020-07-01 00:00 UTC – 2023-09-17 23:59:59 UTC)

| measure | all | maker announcements |
| --- | --- | --- |
| items | 37 | 26 |
| words (tags stripped, whitespace split) | 13,148 | 10,538 |
| maker items by year 2020/2021/2022/2023 | — | 12 / 7 / 1 / 6 |
| maker words by year 2020/2021/2022/2023 | — | 5,942 / 3,985 / 74 / 537 |

Keyword counts (word tokens, case-insensitive):

| token | all | maker |
| --- | --- | --- |
| secret | 9 | 8 |
| secrets | 5 | 5 |
| hidden | 5 | 4 |
| hint | 1 | 1 |
| puzzle | 0 | 0 |
| leaderboard | 0 | 0 |
| encrypt / encrypted / encryption | 0 | 0 |
| cipher | 0 | 0 |
| datamine / datamining | 0 | 0 |
| eye | 3 | 1 |
| mystery | 0 | 0 |
| mysterious | 2 | 2 |
| crypt | 1 | 1 |
| cryptic | 1 | 0 |
| code | 3 | 3 |
| easter | 1 | 0 |

## Whole register (101 items, 2018-06-18 – 2026-11-02)

- `leaderboard`, `leader board`, `ranking`, `ranked`, `scoreboard`, `highscore`, `encrypt`: **0** occurrences.
- `daily run` / `daily practice` / `online features`: 8 items, all about mode or seed fetching
  (2020-03-03 attributes bugfix, 2020-10-15 1.0, 2020-10-16, 2020-10-18, 2020-10-19, 2020-11-24 Sauna).
- `REDACTED`: 2020-10-15 ×1, 2021-03-30 ×64, 2024-04-08 ×2; total 67.

## Redaction census inside the 30 March 2021 Epilogue post

- Section headings in the post: 25; `*SECRETS*` is the second, between `*GENERAL AND BALANCE*` and `*UI*`.
- The `*SECRETS*` body is 7 lines, each exactly 9 `REDACTED` tokens: 63 tokens, no other characters.
- Elsewhere in the same post: `FEATURE: [REDACTED] might affect your reality!` (1 token).
- The identical text appears in the makers' aggregate release-notes page, so it is not a Steam rendering artefact.
- The post itself says its change list is 319 entries.

## Route notes

- `store.steampowered.com/news/app/881100?p=1` and `?p=3` both ship the same 50 event records
  (`rtime32_start_time` sets identical, spanning 2019-11-05 .. 2025-01-25); pagination is client-side.
- Wayback availability API: no snapshot for either paged URL.

## Counting method

Counts are over word tokens (`[A-Za-z']+`, lower-cased), so `secret` (9) and `secrets` (5) are separate rows and
`hidden` does not absorb `hiddenness`. A second independent pass over the raw HTML with tags replaced by newlines
reproduced `hidden` 5, `hint` 1, `puzzle` 0, `leaderboard` 0, `encrypt` 0, `cipher` 0, `datamine` 0 and the word totals
13,148 / 10,538 exactly; its `secret` row is 15 only because a substring match also counts `secrets`, which is why the
token table above keeps them apart. `eye` is counted as a token, so `eyes` is not included anywhere.
