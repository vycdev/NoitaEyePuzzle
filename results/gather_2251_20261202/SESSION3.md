# Step 2251, session 3 — routes, quotes and hashes

All times UTC, 2026-12-02. Gathering only: no test, no fit, no glyph count, no Eye input read.

## Clock

| # | UTC | Where |
| --- | --- | --- |
| 1 | 10:31:24 | resume; `date -u`; read `GATHER_2251.md`, `CLOCK.md`, `RESEARCH_STATE.md`, `git log -3` |
| 2 | 10:32:00 | GitHub tree of `lamia-zamia/Noita_eyes` (321 entries, not truncated) |
| 3 | 10:35:46 | citation census of 96 threads and 11 `docs/` files against `notes/` |
| 4 | 10:38:52 | `date -u` sample |
| 5 | 10:40:42 | `date -u` sample (after the CDX empty answer) |
| 6 | 10:41:31 | Internet Archive transient page, then 200 one minute later |
| 7 | 10:47 | note edits done |

Reading 10:31–10:45 (15 min), writing 10:45–10:47 and the receipts after.

## Routes

| Route | Answer |
| --- | --- |
| `api.github.com/repos/lamia-zamia/Noita_eyes/git/trees/6dfd902…?recursive=1` | 200, 321 entries, `truncated: false`; `corpus/threads/` = 96 files, 10,081,410 B |
| `web.archive.org/cdx/search/cdx?url=noita.wiki.gg/wiki/&matchType=prefix&filter=original:.*(Talk\|talk).*` | rows only for `Category_talk:*?redlink=1` edit views (403/`warc/revisit` 2023–2025); no content talk page |
| `…cdx…?url=noita.wiki.gg/wiki/Talk:Eye` | 200, zero rows (queried 10:41:32Z) |
| `steamcommunity.com/sharedfiles/filedetails/?id=2961180299` | **500**, 173,462 B, no body (third dated attempt) |
| `arctic-shift.photon-reddit.com/api/comments/search?subreddit=noita&body=eye+messages&limit=25` | `{"data":null,"error":"Timeout. Maybe slow down a bit"}` |
| `docs.google.com/document/d/1XMNXkt…/export?format=html` | 200, 73,641 B, `grep -ci comment` = **0** |
| `docs.google.com/document/d/1XMNXkt…/mobilebasic` | 200, 203,980 B, `grep -ci comment` = **0** |
| `docs.google.com/document/d/1XMNXkt…/revisions` | **404**, 8,050 B |
| `cdn.discordapp.com/attachments/…1520047966122151947/eyes_where_to_start.txt` | **404** (signed token expired) |
| `api.github.com/repos/Neontree0720/lumencrypt-research/commits` | HEAD `8a86674`, 2026-12-02T09:21:19Z — unchanged since session 2 |
| `api.github.com/repos/CptButtocks/NoitaEyes/commits` | HEAD `1ebb59c`, 2026-02-09 — unchanged |
| `raw.githubusercontent.com/…/corpus/threads/a-funny-looking-cipher-puzzle-1229165336448860341.md` | 200, 4,407 B, 22 messages |
| `raw.githubusercontent.com/…/corpus/threads/eye-message-reflection-1369637835354804295.md` | 200, 2,658 B, 3 messages |

## Coverage census

- 96 thread files. Every file above 200 B is cited in ≥3 note files except
  `a-funny-looking-cipher-puzzle-…` (2 mentions, no read). Files under 200 B are export stubs.
- 11 `docs/` files, each cited; `Divergence signature — session 2026-07-11b.md` is **S2231-3**,
  read whole there, and `Geometry construction search — session 2026-07-12.md` is named with its
  numbers in the same table.
- Sampled claims from the 2026-05→07 window, each found already held: Nuumm's Finnish decode
  (**F2133-4**), Lymm's 3-of-86 alignment count (**F2224-18**), Setanta's `poro` pointers
  (`notes/AUTHOR_OPERATION_LEADS.md`), the render "entered biome" condition (**S2251-6**).

## Quoted strings (S2251-17)

- "Instead of using an alphabet based on occurrence order, try to use ASCII+32. More will become
  apparent" — Työskentely Juho, 2025-09-19 07:44.
- "`insert A1Z26 forward`" — codewarrior0 quoting his own worksheet, 2025-09-22 09:08.
- "I inserted something AZ26 positions forwards. I couldn't spell ahead clearly without the A" —
  Työskentely Juho, 2025-09-22 20:23 (in spoiler tags).
- "Key insight here is that it needs to be reversible. So the decoder needs to know what has been
  inserted" — same, 2025-09-22 20:44.
- "I saw 29 below 0 in my worksheet and then noticed the 29th letter of the alphabet is the first
  one that is inserted. From there I took the distances from the beginning and got 'OH GLITT' but
  I can't make it keep going." — codewarrior0, 2025-09-23 05:36.

## Quoted strings (S2251-18)

- "reencoding of 2<->4 and possibly 1<->3", "inverting the reading order 201->102 for 51->27",
  "some weird 5s compliment nonense" — Clockwork Sphinx, 2025-05-07 12:31.
- "east/west imparity breaks a lot of the really interesting patterns we've found, like shared
  sections and isomorphs"; "treat East and West as 2 discrete sets" — sirreldar, 2025-05-07 17:20.

## Quoted claim (F2251-39, partly credited body)

- "counts how often CT[i] == CT[i+4]… by pure chance that should happen about 1 time in 83.
  Across all 9 messages you'd expect roughly 12 such matches. The eyes have 26." — Setanta,
  2026-07-10.

## SHA-256 of fetched artefacts (all under ignored `generated/gather2251/s3/`)

Computed over the bytes as served on 2026-12-02; the files are not committed.

```
b02a9435ba3b6147cb50e6a1e1cc505c354feaed52118e0dcf2e60c4b1669f2f  a-funny-looking-cipher-puzzle-1229165336448860341.md  (4,407 B)
18d6d9445b2321b98853349e883f350a60e1ef06e21eca527b0baf2faf8c7fdb  eye-message-reflection-1369637835354804295.md          (2,658 B)
af6731f56741b0fa8252ea340ecc272e8dc9db6a5b1dee0a39fc4f956248ab23  as2.json                                               (54 B, the timeout error)
fde2443bb021d2003cceaa2b1740f09b35c7d9bad9d4e5a28c0fd73015856e61  gdoc_probe.html                                        (last Docs probe)
c3fa59901d56ce8a95a303b22fd119cb94abf4f43c4f6d60a81fd78b7d00fa65  primer.txt                                             (36 B, the 404 body)
```
