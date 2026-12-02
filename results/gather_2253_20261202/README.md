# Step 2253 receipts (lane 1, 2026-12-02)

Reading-only step. Clock from `date -u`; no test, score, fit or measurement was run. The step ran in two sessions: the
first ended early, the continuation read only bodies not already in the note and closed the ledger.

## Clock

| UTC | Event |
| --- | --- |
| 11:00:30 | start |
| 11:01:44 | Stage 1 grep over IDEAS/EYE_FACTS/DEV_STATEMENTS/SHORTLIST/gather |
| 11:03:30 | Stage 2 first bodies (Finnish 1849 etext, muhi, termipankki, KaRuSe) |
| 11:10:00 | Stage 3 SKS Tietävä and heritage pages |
| 11:17:00 | Stage 4 poem eye passages and mythology pages |
| 11:23:00 | Stage 5 wiki.gg part pages via api.php |
| 11:28:00 | Stage 6 Finnish puzzle/cipher bodies |
| 11:30:58 | Sources table written |
| 11:32:12 | Information table written |
| 11:36:40 | Further reading and ledger corrections written |
| 11:41:36 | checkpoint commit pushed |
| 11:45:00-11:57:00 | second sitting: Kanteletar, Piechnik conclusions, runos 6-41 |
| 11:57:00 | first session ended early |
| 11:46:44 | continuation resumed (clock read; the session resumed while the first was still closing) |
| 11:54:00 | compound sweep of the etext; Sarmela atlas and Temenos PDF fetched and extracted |
| 11:58:00 | Kotus and Juminkeko pages; Noita Sampo/Kantele/Hiisi pages |
| 12:01:00 | evil-eye search; Sampo interpretation chapter; runo context checks |
| 12:03:00-12:09:00 | ledger edits; commits at 12:09:05 and 12:09:45 |
| 12:10:00-12:22:00 | Sarmela magic, bear and poetic-tradition chapters; runos 16-17, 26, 44-45 |
| 12:22:00-12:27:00 | final note, receipts, checks |
| 12:27:00 | close |

## Split

Defensible over the whole step (the first pass's 54+26 does not add inside 57 minutes): **reading about 65
minutes** (first sitting about 43, continuation about 22), **writing about 30 minutes**, step length 86 minutes
(11:00:30-12:27Z). About 55 minutes short of the 120-minute reading floor; stated, not padded.

## Counts

- Sources read and credited: **37** (S2253-1..37; the continuation added -33..-37).
- Counted information items: **25** (F2253-1..25; the continuation added -22..-25 and amended -14 and -19).
- Ideas: **10** (I2253-1..10), all unrun.
- Bodies already credited and not re-read: S2134-1..-9, S2199-1..-49, S2208-51, S2213-31, S2216-11.

## Ledger correction (what changed)

- 2251 is aligned to its reviewed thirteen (-1, -2, -3, -4, -7, -8, -9, -10, -11, -12, -13, -15, -19): -5 and -6
  removed, -15 and -19 added.
- 2252 is aligned to its reviewed two (-2, -10); its other nineteen rows were textbook writing rules and are not
  ideas under the counting rule.
- The five `notes/pending/step225*_IDEAS_ROWS*.md` files were folded where the step had a journal entry and deleted;
  none remains.
- `notes/IDEAS.md` daily summary rewritten (five sentences) and four Tier 1 rows added (T2253-7..-10).
- `notes/GATHER_SHORTLIST.md` twenty unchanged; I2253-9 and I2253-10 noted as unranked reading proposals.

## Inputs and files

All fetches are public, no-login pages saved under the ignored `generated/gather_2253/` (44 MB, 66 files). SHA-256 of
the continuation's principal bodies:

```
e1f8b88c1be96a9eaee70129f62a021bf43cba2a72b9a3d5617a87bbbeeec839  sarmela_atlas.pdf
8b0d24c1f9c1d58d18b14f6244b63d44b10979147a1a0822ed9be0722fc89d20  kotus2.html
463a62003ee44979ab8df30b3d28d8a00d19e4e234c4bbba911c895fadf583c9  juminkeko2.html
67beae135a6af277ec6fe5dba6a0f1714ad87eaf914a83bf42ea4a4f0d0c0425  noita_names3.json
65b450b155a15d0cbefd852810e870b330e030a50ba5181b4e8a77e691fbb5d3  sks_blog.html
```

The Finnish 1849 text was read from the committed copy `data/reference_texts/kalevala_finnish_pg7000.txt` (hash in
`kalevala_manifest.json`); the etext was not modified.

## Kept and deleted

Kept, not committed: `sarmela_atlas.pdf` (38.6 MB) with its text extraction, the Kotus and Juminkeko pages, the Noita
API JSON, and `hukantaival_temenos.pdf` (2.1 MB, read whole, no eye content, not credited) so the quotations can be
re-checked. Total 44 MB, far below the 1 GiB scratch threshold, so nothing was deleted.

## Not run

No test, script, simulation, score, statistic on the eyes, fit, family narrowing, key, gate or long job. No arithmetic
at 83, 1,027, the window lengths or the panel counts; the only counts are of printed words, compounds and quoted
numbers inside the bodies read.
