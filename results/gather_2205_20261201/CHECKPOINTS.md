# Step 2205 receipts — workbook and guide instructions

## Timing (UTC, 2026-12-01)

| Interval | Activity | Notes |
| --- | --- | --- |
| 10:32:15–10:37:03 | Overlap and named workbooks | Six overlap guides; WarFairy, Nemare ×2, Xkeeper doc/Read Me, Toboter, Fryke, Muddykat baseline |
| 10:37:03–10:45:00 | Tool help and defaults | Muddykat wiki/source, Online templates/helper, Eye Inspector README |
| 10:45:00–10:50:51 | Reference and archive | Lymm wiki pages, wiki.gg, Dykoine, codewarrior0 docs, Lymm alignment legend; 18 silmä windows |
| 10:50:51–10:56:00 | Overlap checks | IDEAS/EYE_FACTS/DEV_STATEMENTS/research-map and the six overlap guides |
| 10:56:00–11:20:00 | Draft, receipts, commit | Note, receipts, pending rows, budget check, push |

Reading intervals total about **21 wall-clock minutes**. The inspected public prose is about **38,000 words** (≈152 minutes at 250 wpm). The 120-minute wall-clock minimum was not met; the volume measure is reported separately and is not used to claim clock time.

## Body inventory

- Distinct bodies inspected: **35**.
- Newly credited: 19 — S2205-1 (UI Suggestions wiki) and S2205-12 through S2205-29 (Muddykat wiki Home and desktop source, Online templates/helper, Lymm wiki Home/Trigrams/Reading Orders/Generation/Message Features/Shared Sections/Perfect Isomorphism/No-Doubles/Substitution/Hierarchy/Deck, wiki.gg current page, codewarrior0 isomorphism tutorial, Eye Inspector README).
- Revisited with new passages: 16 — WarFairy workbook; Toboter Progress; Xkeeper document and Read Me; Fryke method; Muddykat README, releases/issues; Nemare Experimenter and Eye Values; the March hosting window; the June reading-order window; the Lymm alignment document; the Lymm Isomorphs page; Dykoine guidelines; the Analytical Overview; both archived silmä threads.
- Information items: **38** (F2205-1–38). Ideas: **2** (I2205-1–2).

## Archive windows read

Cryptography thread: L405–450 (chaining explanation example), L540–620 (viewer screenshot and scores), L7770–7800 (native base-7 quote), L8040–8130 (chain-tool hosting), L10120–10160 (model/permutation check), L13040–13110 (representation convenience), L13690–13900 (reading-order/isomorph reasoning and legacy order), L18795–18830 (page definitions), L21330–21420 (Experimenter copy/DM and per-message order), L26700–26820 (201 vs 200 page error), L36215–36250 (ASCII+32 convenience), L44630–44680 (base-5 tab), L47680–47725 (custom input/char-32), L51955–52130 (glossary), L52930–52975 (Shared PT recipe), L62620–62670 (CSV export recipe), L92260–92380 (label order), L93515–93600 (digit/order substitutions and trailing 5), L101180–101260 (documentation consolidation).

Novel thread: L5540–5850 (March numbering/hosting), L69800–69960 (June reading-order exchange), plus the adjacent June 8 contact replies (noted, not used).

## Access notes

- WarFairy `.xls`: BIFF8 workbook; only `Finished Conversion` parsed. All tab labels are present in the workbook stream, but `GENERAL` and the remaining sheets could not be read by `xlrd`. Converters (LibreOffice, ssconvert) were not installed and no package install was attempted for this. Cells/formulas were not executed.
- Google Docs: only `export?format=txt` bodies were read; revision histories and comment threads were not opened.
- Eye Inspector: only the 120-byte README and previously recorded HTML defaults; the current JS parameter names were not re-read in this pass.
- No media, glyph table, numeric block or answer-labelled material was opened. One unrelated modded-puzzle plaintext appeared inside a 2025 glossary window; it is not an Eye result and was not used.

## Cross-check against registers

| Item | Register | Result |
| --- | --- | --- |
| WarFairy attribution/properties | IDEAS F2202-23; GATHER_2202 | Same body; new label inventory only, no duplicate claim |
| ASCII+32 and representation-as-convenience | GATHER_2159 F2159-2–4; GATHER_2200 F2200-21 context | Additional exact author statements; no new cryptographic conclusion |
| Digit naming / free labelling | EYE_FACTS 67–69 (DIGITMAP, SHAREDNAME, DIGITARROW) | The new rows are documentary; they neither support nor contest the “free glyph naming” result |
| Eye Inspector defaults / Shared PT | F2159-9 and F2159-28 | Recipe and negative README add scope, not a new default |
| Muddykat read-order/ASCII commits | S2183-1/S2183-2, F2183-1–2 | Source-level default `acb` is new |
| Native base-7 storage | Prior decompilation credit (GATHER_2159 F2159-8 family) | Quote corroborates; no new storage claim |
| Dev statements | DEV_STATEMENTS | No Eye cipher or label statement; nothing to update |
| Research map | data/research-map.json (332 nodes) | No node covers community input conventions; no map change attempted (lane 1 owns it) |

## Retention

All fetched public pages and the `.xls` copy were deleted after the note was written; only this receipt folder remains; no bulk source copies are retained. Nothing approached the ~1 GiB cleanup threshold.

## Addendum

`ADDENDUM.md` preserves the accepted unpublished facts **F2196-4** (from lane 3 stash `75f96f1b1`) and **F2200-22–24** (from `191db7328`). It is excluded from the counts above and the stashes were left intact.

## Publication

Files committed: `notes/gather/GATHER_2205.md`, this receipt, `ADDENDUM.md`, `WORKBOOK.md`, `notes/pending/step2205_IDEAS_ROWS.md`. Artifact budget passed. No research-map build (lane 1 owns it).

**Push blocked.** `git push origin main` failed before transfer: the HTTPS credential helper could not supply a username (`fatal: could not read Username for 'https://github.com': Device not configured`). The authenticated `gh` token reports `HTTP 401: Bad credentials`, and the local SSH key was denied (`Could not read from remote repository`). No login or credential change was attempted. The commits remain local; the remote ref was not changed.
