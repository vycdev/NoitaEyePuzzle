# Step 2251, session 6 — the comment layer completed, two Fandom pages dated at creation

Gathering only. No test, no fit, no glyph count, no Eye input read. Times UTC from `date -u`,
2026-12-02. Fetched artefacts are in the ignored `generated/gather2251/`; hashes below are over
the bytes as served, from `shasum -a 256`.

## What was read first

`notes/gather/GATHER_2251.md` (903 lines, whole), `results/gather_2251_20261202/SESSION5.md`,
`~/eyeloop/RESEARCH_STATE.md`, `git log -3`. Nothing already listed in the note was re-read.

## Routes

| Route | Status | Bytes | Note |
| --- | --- | --- | --- |
| `api.bilibili.com/x/v2/reply/main?type=12&oid=10245623&mode=2&next=0` | 200 | 212,000 | `code 0`, 19 roots, `all_count 120`, `pagination_reply.next_offset` |
| `…&pagination_str={"offset":"<next_offset>"}` ×2 | 200 | — | 20 / 16 roots, `is_end` on the third → **55 distinct, 0 not in the hot pages** |
| `api.bilibili.com/x/v2/reply/reply?type=12&oid=10245623&root=<rpid>&pn=1&ps=20` ×55 | 200 each | — | 56 distinct sub-replies, **21 new** → 55 + 56 = **111 of 120** |
| `api.github.com/repos/Neontree0720/lumencrypt-research/commits` | 200 | — | HEAD `8a866747` 2026-12-02T09:21:19Z, unmoved at 11:09:22Z |
| `wiki.biligame.com/noita/api.php?action=flowthread&…&pageid=1924&type=1` (GET) | 200 | 349 | `missingparam token` |
| same, token in query string | 200 | 363 | `mustpostparams` (token must be POSTed) |
| same, POST `type=0`, `type=view`, `type=show`, `type=timeline` | 200 | — | `unrecognizedvalue` |
| same, `type=list` | 200 | — | `{"flowthread":{"posts":[],"popular":[],"count":0}}` for **pageid 1924** |
| same, `type=list`, **pageid 1** (front page, calibration) | 200 | — | `count: 0` as well → the zero is **not** evidence of absence |
| `api.php?action=paraminfo&modules=flowthread` | 200 | — | params: `type` (string), `pageid`, `postid`, `content`, `wikitext`, `offset`, `limit`, `token`; no description |
| `noita.fandom.com/api.php` — `prop=revisions&rvdir=newer` on `Eye Messages` (en/ru/zh) | 200 | — | en 2021-04-04T20:47:37Z Quiddity-wp; ru pageid 717 2026-02-20T07:35:22Z Neon Fox77; zh `Eye Messages` = **redirect** pageid 3585 created 2022-04-09T12:13:42Z |
| same on zh `眼睛密文` | 200 | 2,089 B first rev | **pageid 3581**, 2022-04-09T11:51:15Z Noel Cornehl, `{{Translation|needed}}{{SpoilerPage}}` + the English text |
| same on zh `坩埚房间` | 200 | — | 9 revisions, oldest **2022-04-09T11:48:06Z** Noel Cornehl, newest 2022-08-08 |
| same on ru `Eye Messages`, first rev content | 200 | 14,020 B / 8,330 chars | full Russian text at creation, opening "Добро пожаловать, искатель истинных знаний…" |
| `api.php?action=query&list=allpages&apnamespace=500` (en) | 200 | — | `allpages: []` — no user blogs |
| `api.php?action=query&list=search&srnamespace=500&srsearch=eye messages` | 200 | — | `search: []` |

## Artefact hashes

```
a8416a4642ccabb2f2d02f8cffe6c8c27f06c5cde70c5940947ffcc9339bc784  bili_mode2.json
d8cf6b93f2eff32cc092d7f5649db357b406a2109002dbafc3963dd0caff2849  bili_subs_all.json
fc20fd49af7b38b2f54d7e813655e97591ca63d3689e9c40f6c046eb973c0617  ft1.json
415b107302053ccc162ff6567482dbdf2fd2bef5eb6862ed89ef3af259c90b0c  ft2.json
```

## The counts

- Roots: 55 in the hot ordering (session 5), 55 in the time ordering (this session), intersection
  55. Root layer **complete**.
- Sub-replies: 35 inline (session 5) + 56 by per-root query (this session), 56 distinct, 21 new.
- Distinct comments: **111 of the 120** the endpoint reports. Nine are served by no route tried.
- Author `黑羽夜风`: 11 replies in total (8 inline counted in session 5, plus 3 reached here: the
  QQ-group invitation `696071040` of 2025-07-06, and two acknowledgements).
- Per-year coverage unchanged in shape: 2021 → 2026, latest **2026-11-12**.

## Fandom page states

| page | pageid | created | by | first size | revisions |
| --- | --- | --- | --- | --- | --- |
| en `Eye Messages` | 4725 | 2021-04-04T20:47:37Z | Quiddity-wp | — | = F2211-23 ("31 revisions to 2026-02-22"), already held |
| zh `眼睛密文` | **3581** | 2022-04-09T11:51:15Z | Noel Cornehl | 2,089 B | to 2022-08-09, 1,931 B |
| zh `坩埚房间` | — | 2022-04-09T11:48:06Z | Noel Cornehl | — | 9 revisions to 2022-08-08 |
| zh `Eye Messages` | 3585 | 2022-04-09T12:13:42Z | Noel Cornehl | redirect → 眼睛密文 | — |
| ru `Eye Messages` | 717 | 2026-02-20T07:35:22Z | Neon Fox77 | 14,020 B | 6 to 2026-07-18, 3 editors |

The note's earlier "zh pageid 3585" (Stage 1 table and S2251-1) is the redirect; the article is 3581.
The en creation date repeats F2211-23 and is filed as already covered, not counted.

## Refusals, 2026-12-02

- `action=flowthread` without POSTing the token: `missingparam` / `mustpostparams`; numeric
  `type` values rejected (`unrecognizedvalue`). `type=list` works and returns zero everywhere.
- No page on this BWIKI with a known comment thread could be found to calibrate the zero, so the
  module remains found-not-read.
- No new endpoint was retried: `wiki.biligame.com` was asked for four `type` spellings once each,
  and the front-page calibration once.
