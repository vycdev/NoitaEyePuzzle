# Receipts — gather 2271 (lane 1), 2026-12-07

Reading only. No test, script, score, simulation, fit, family narrowing or key was run; no eye input file was
opened, hashed, searched or measured. Downloads are in ignored `generated/gather_2271/` (142 files, 28,470,462
bytes; first-MiB SHA-256 prefixes in `FETCH_MANIFEST.txt`).

## Clock

| Checkpoint | UTC |
| --- | --- |
| start | 2026-12-07 07:53:16 |
| stage 0 screen done | 07:58 |
| stage 1 (registers, calendars, Poole) done | 08:14 |
| stage 2 (encyclical) done | 08:20 |
| stage 3 (Paston, Cely) done | 08:31 |
| stage 4 (American circulars) done | 08:36 |
| stage 5 (forms, references) done | 08:41 |
| close-out reading done | 08:41 |
| supplementary reading sitting (letters patent, engrossing office, Lord Scales) | 08:48–08:58 |
| note written | 08:36 |
| ledger fold, shortlist, 2268 links done | 08:38–08:44 |
| pending rows and receipts done | 08:44–08:47 |
| checks, budget, commit, push | 08:44–08:49; follow-up note and receipts 09:00–09:10 |

Measured reading: **about 55 minutes** (the screen, the eight reading blocks of 07:53–08:41 and a supplementary
sitting of 08:48–08:58 that added items F2271-34…-36). The 120-minute floor is short by about 65 minutes and was
**missed**; `notes/gather/GATHER_2271.md` (Time) says so plainly and names what more reading would have
bought.

## Stage 0 screen (commands and counts)

```
cd /Users/vycdev/code/NoitaEyePuzzle
for t in eundem "circular letter" "form letter" "in eundem modum" salutation \
         "register copy" "multiple recipients" "letter book"; do
  grep -ril "$t" notes/IDEAS.md notes/EYE_FACTS.md notes/DEV_STATEMENTS.md \
       notes/GATHER_SHORTLIST.md notes/gather/*.md
done
```
Hits: `eundem` 0, `in eundem modum` 0, `circular letter` 0, `multiple recipients` 0; `form letter` 1
(GATHER_2219, the word "format"); `letter book` 1 (GATHER_2203, a codebook note); `salutation` 2 files
(IDEAS.md, GATHER_2266.md); `register copy` 1 (GATHER_2266.md). GATHER_2263, 2265, 2259 and 2225 were grepped
explicitly for `circular|eundem|recipient|salutation|letter book|form letter`; one irrelevant "circular emblem"
in GATHER_2265 and nothing else.

## Source counts used in the note

| Measure | Count |
| --- | --- |
| source rows (S2271-n) | 33 |
| information items (F2271-n) | 36 |
| ideas (I2271-n) | 8 |
| bodies read in full or in long stretches | 21 |
| bodies read at head and close only (encyclicals) | 6 |
| bodies read for one definition and listed as skimmed | 6 |

Repetition counts quoted from the sources (phrases in the editions, not eye data):

| Body | Phrase | Count |
| --- | --- | --- |
| Calendar of Papal Registers, vol. 1 (1198–1304) | "the like" | 385 |
| Calendar of Papal Registers, vol. 1 | "to the same effect" | 2 |
| Calendar of Papal Registers, vol. 7 (1417–1431) | "the like" | 35 |
| Calendar of Papal Registers, vol. 7 | *mutatis mutandis* | 28 |
| Calendar of Close Rolls, 1307–1313 | "the like" | 516 |

## Requests made (all polite, generic client string, no login)

- Internet Archive metadata + `_djvu.txt` for: `calendarofentrie01lond`, `CalendarOfEntriesInThePapalRegisterV7`,
  `lecturesonhistor00pool`, `CalendarOfCloseRolls_1307-1313`, `pastonletters01arbeiala`, `celypapers00malduoft`,
  the two 1779 *Journals* volumes.
- `vatican.va` encyclical pages: *Immortale Dei*, *Rerum Novarum*, *Providentissimus Deus*, *Quadragesimo Anno*,
  *Humani Generis*, *Pacem in Terris*.
- `newadvent.org` (Catholic Encyclopedia "Ecclesiastical Letters"), `catholic.com` ("Bulls and Briefs"),
  `en.wikisource.org` (1913 "Encyclical"; 1911 *Britannica* "Diplomatic", "Encyclical", "Writ"),
  `en.wikipedia.org` API (Encyclical, Papal bull, Formulary, Ars dictaminis, Letters close, Letters patent,
  Chancery, Writ, Massachusetts Circular Letter, 31-line Indulgence), `es.wikipedia.org` (Real cédula).
- `avalon.law.yale.edu` (Massachusetts circular, Hillsborough circular), `masshist.org` (transcript),
  `en.wikisource.org` (Washington circular), `archive.csac.history.wisc.edu` (Jay circular PDF).
- `formulae.uni-hamburg.de` (Formulae, Briefe, Urkunden), `werkstatt.formulae.uni-hamburg.de` (lexicon PDF).
- Refusals recorded: British History Online (bot challenge), Encyclopaedia Britannica (challenge),
  Princeton library (403), Digital Medievalist (Anubis), HathiTrust (Cloudflare), Google Books API (quota),
  Project Gutenberg (92-byte response), the Hamburg "Redaktion einer Urkunde" page (404),
  the Magna Carta Project feature (162 bytes).

## Ledger actions performed in this run (lane 1)

| Action | Rows |
| --- | --- |
| folded step 2266 (striking I2266-5, -10, -18, -21, -22) | 18 |
| folded step 2267 | 14 |
| folded step 2269 | 5 |
| deleted pending files | 3 |
| struck already-folded rows (2026-12-03 review): I2263-15, -16, -18, -21; I2264-2, -5, -7, -8 | 8 |
| removed I2268 rows (2268 review accepts none) | 12 |
| refreshed `notes/GATHER_SHORTLIST.md` to the twenty best accepted ideas | 20 |
| links or query strings added to `GATHER_2268.md` rows S2268-19, -21, -23, -24, -51 | 5 |

## Artifacts kept

- `notes/gather/GATHER_2271.md` — the note (this step's only research output).
- `notes/pending/step2271_IDEAS_ROWS.md` — the eight idea rows for a later lane-1 fold.
- `results/gather_2271_20261207/RECEIPTS.md` and `FETCH_MANIFEST.txt` — these receipts; the manifest names the
  142 ignored downloads so a later step can regenerate or check them.
- Ignored downloads `generated/gather_2271/` (28 MB) are kept until the manifest is committed and reviewed; they
  are far below the 1 GiB scratch limit and nothing else was written outside the repository.
