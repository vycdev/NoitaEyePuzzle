# Receipts — step 2226, lane 3 (reading only)

Session start 2026-12-01T18:42:46Z. All fetches polite and read-only; no account, login, form,
post, install, game or system change. Bulk pages stayed under ignored `generated/gather2226/` and
were deleted at closeout; this directory keeps counts, endpoints and hashes only.

## Requests made (deduplicated)

| Host and endpoint | Count | Purpose |
| --- | --- | --- |
| `raw.githubusercontent.com` (pinned `lamia-zamia/Noita_eyes` corpus, 2 files) | 2 | the two credited exports, S2133-95/96 |
| `noita.wiki.gg/api.php` (`query`, `parse`, `compare` on Eye Messages, Talk:Eye Messages, Mysteries and Oddities, Game Lore) | 14 | revisions, bodies, diffs |
| `noita.fandom.com/api.php` (`query`, `parse`, `compare` on Eye Messages and its talk page) | 6 | revisions, bodies, diffs |
| `github.com` / `raw.githubusercontent.com/wiki` (Lymm37/eye-messages wiki, DeckLab README, wiki page bodies) | 8 | wiki clone, README, page texts |
| `api.github.com` (DeckLab repo, commits, readme) | 3 | repository state |
| `docs.google.com` public text exports (wall segments, decompilation guide) | 2 | two document bodies |
| `acris.aalto.fi` (ToDiGRA PDF) | 1 | the paper, re-extracted locally |
| `arctic-shift.photon-reddit.com` (post ids, comment trees) | 4 | two Reddit bodies and their trees |
| `reddit.com/r/noita/s/…` share-link resolution (HEAD-style follow) | 2 | canonical post ids |
| `scienceblogs.de` site search for "Noita" | 1 | German-language negative |
| `acris`/`docs`/`github` head requests used only to check availability | 3 | negatives recorded |

No page was fetched twice except the pinned exports (downloaded once, read locally) and the wiki
article (revision list, then two revision bodies, then current body).

## Artifacts fetched, with sizes (all deleted after the quotes were checked)

| Artifact | Bytes | SHA-256 (first 16) |
| --- | --- | --- |
| pinned silmä-cryptography export | 5,349,700 | 67d0306b5c5d6ad7 |
| pinned silmä-novel export | 3,368,479 | 309207fd16658da0 |
| ToDiGRA paper PDF | 4,758,518 | 55913259de56665b |
| ToDiGRA extracted text | 50,624 chars | c290a9da6eadb205 |
| wall-segment document text | 3,039 | a8ed8fe8b8e8a5c0 |
| decompilation guide text | 15,806 | 793d3616e737c90e |
| Lymm wiki clone (55 `.md`, 152 commits) | — | (git) |
| DeckLab README / page shell | 4,598 / 469 | b4ef011ccb1cfacc / 1177986d00a5d1fa |
| Reddit post records (1pmya43, 17cyz91) | 12,246 / 33,479 | f1566c6f3db1bad8 / 7981d508aaf3d891 |

## Counts used in the note

- New bodies read: **ten** — S2226-1 (wiki.gg article history), -2 (its talk page), -3 (Mysteries and
  Oddities), -4 with -5 (Fandom article history plus the API's "page missing" answer for its talk page),
  -7 (DeckLab), -8 (wall-segment document), -9 (the knit post and its tree), -10 (the Emerald Tablet
  post and its tree), -11 (decompilation guide), -13 (Game Lore history and footnotes). Existing bodies
  re-read and marked ▲: S2133-95, S2133-96, S2218-2; S2145-26 (the QR notebook) was checked and found
  already covered, so it is recorded as found-not-new rather than as a source here.
- Information rows: 35. Ideas: 4. Nothing was run.
- Pinned-export windows read whole: crypto 2025-11-19 (L54660–54715) and 2026-02-19 (L83685–83735);
  novel 2026-02-16 (L51290–51420) and 2026-02-22 (L54739–54800); novel June 2026 (L69900–72152)
  by day, with every message ≥200 characters read and the rest skimmed.

## Safety

No private fixture, historical answer artifact or broad recursive search. The Drive file linked
from the 2026-02-18 Fandom edit was not opened. No external post, Steam, game, login, install or
system setting was touched.

## Continuation session requests (deduplicated)

| Host | Count | Purpose |
| --- | --- | --- |
| `raw.githubusercontent.com` (pinned exports, x2) | 2 | re-fetch to locate the two named archive intervals |
| `raw.githubusercontent.com` (pinned `attachments.tsv` and 4 `corpus/files` bodies) | 5 | manifest and the crib tool pair plus the tester copy |
| `raw.githubusercontent.com` (Null-H3x/Eyes: `tools.md`, `WAY_FORWARD_next.md`, `order gate/order_gate.py`) | 3 | tool layer bodies |
| `api.github.com` (contents listing, two commit queries) | 3 | repository state and upload dates |
| `noita.wiki.gg` / `noita.fandom.com` `action=parse` | 2 | the confirmation-sentence negatives |
| `cdn.discordapp.com` (bingo image, crib tester) | 2 | both answered "This content is no longer available." |

Artifacts kept this session under ignored `generated/gather2226b/` (≈100 KB: two exports, manifest,
four tool files, two JSON) and deleted at closeout; the counts, quotes and dates above are the record.
Bodies read this session: S2226-18..22 (five new), ▲ S2226-17 (re-read), S2226-23 (negative re-read).

### Third block requests

`api.github.com` contents listings for six directories (report, cribscan, cribfit, isoscan, deck lab,
Iterative Field Reports), three commit queries (scoreboard, lattice, FR1/FR207), and six
`raw.githubusercontent.com` bodies (scoreboard, lattice, FR205, FR206, FR207, plus one index probe).
Bodies read: S2226-24..28, five new. Nothing fetched twice; the field-report directory listing was
read as an index only and is not counted as a source.

### Step totals (both sessions)

New bodies read: 26 (S2226-1..13, -18..-22, -24..-30, -32..-34, plus two negative interwiki reads).
▲ re-reads with no second credit: 5 (S2133-95 twice, S2133-96, S2218-2, both wikitexts for one
negative). Information rows: 61. Ideas: 11. Nothing was run, measured or fitted. Measured reading
span: 18:42:46Z start, last body 19:30:16Z, close 19:31:02Z, about 49 minutes, shortfall stated in
the note. All downloads stayed under ignored `generated/` and were deleted at closeout (9.6 MB in the
last block, 0 kept).
