# Receipts — gather 2271 (lane 1), 2026-12-07

Reading only. No test, score, simulation, fit, family narrowing or key was run; the only scripts used were
`grep`-style counts of phrases in the sources read, and no eye input file was opened, hashed, searched or
measured. Downloads are in ignored `generated/gather_2271/` (174 files, about 46 MB; first-MiB SHA-256
prefixes in `FETCH_MANIFEST.txt`).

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
| second sitting starts (continuation) | 08:51 |
| t1 Gregory IX in Latin (t. 1, t. 3) | 08:52–08:58 |
| t2 British History Online rekeying (preface, four page ranges) | 08:56–09:00 |
| t3 Giffard's register (Latin and the editor's headings) | 08:59–09:04 |
| t4 *Registrum brevium* 1687 | 09:04–09:08 |
| t5 skimmed pages (Charter/inspeximus, *circulaire*, firman, Hamburg) | 09:08–09:14 |
| t6 Giffard at length (general addresses, inspeximus, memoranda) | 09:14–09:30 |
| t7 Gregory IX t. 1 at length; the dotted names; writ specimens | 09:24–09:28 |
| t8 the *Registrum brevium* title page and second specimen; British History Online entries | 09:28–09:32 |
| second-sitting writing (section, rows, summary, Time, Limits) | 09:08–09:12 and 09:32–10:00 |
| second-sitting checks, manifest, budget, commit, push | 10:00–10:25 |
| third sitting starts (continuation, after the 09:23 UTC commit) | 09:24 |
| t9 *Liber diurnus* (CE 1913, Wikipedia); 1911 *Britannica* "Letter"/"Encyclical" skimmed | 09:26–09:29 |
| t10 Stonor letters, vol. 1 (nos. 52, 59, 76, dorse addresses, Jhesu close) | 09:30–09:33 |
| third-sitting writing (section, rows, Time) | 09:33–09:35 |
| third-sitting checks, budget, commit`d0db7f05f`, push | 09:35–09:37 |
| fourth sitting starts (continuation 3) | 09:38 |
| t11 Rozière's *Liber diurnus*, vol. 1 (capitulation, incipit+"etc.", petition formula) | 09:38–09:42 |
| fourth-sitting writing (section, rows, Time, Limits), manifest, checks, commit, push | 09:42–09:58 |

**Clock correction.** The second sitting's written end-time "09:32" cannot be right: its commit `f06573c6e` is
timestamped 2026-12-07 09:23:14 UTC (11:23 +0200), and this continuation began at 09:24. The second sitting's
clock rows and its "10:00–10:25" checks row are therefore local-clock estimates, not `date -u` readings; the
third sitting's rows above are `date -u` readings. Nothing is re-based or rounded up: the reading total below
uses the clock blocks as blocks and is labelled an estimate.

Measured reading: **about 55 minutes in the first sitting**, **about 35 minutes in the second** (blocks t1–t8),
**about 9 minutes in the third** (blocks t9–t10) and **about 4 minutes in the fourth** (block t11) — **about 103
minutes in all**. The brief's 120-minute floor is therefore **short by about 17 minutes and was missed**. The
continuation's 110-minute reading point (09:43) was reached to within a minute in the fourth sitting (09:38–09:42),
which read the *Liber diurnus* text the third sitting had only through an encyclopedia; the remaining time went to
writing and checks. This is recorded as missed, not rounded up. `notes/gather/GATHER_2271.md` (Time) says the
same.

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
| source rows (S2271-n) | 43 |
| information item rows (F2271-n) | 70 |
| of which counted | 25 (listed below) |
| ideas (I2271-n) | 13 |
| bodies read in full or in long stretches | 22 |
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
| Gregory IX's register, t. 1 (Auvray, 1896) | *in eundem modum* (OCR hits) | 109 |
| Gregory IX's register, t. 3 | *in eundem modum* (OCR hits) | 455 |
| Giffard's register (Surtees 109) | "salutem etc." | 67 |
| Giffard's register | "Mem. quod" memoranda | 38 |
| *Registrum brevium* (1687) | "tali" / "&c." | 420 / 8,903 |
| Gregory IX's register, t. 1 | two-dot marks for lost names | 3,629 |
| *Liber diurnus* (Rozière, 1869) | "etc." / *ille* | 345 / 132 |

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

## The twenty-five counted items

Of the 67 item rows in the note, these are counted for the step (the rest are kept as background rows with
their quotations): **F2271-1, -2, -3, -5, -6, -7, -8, -9, -13, -14, -16, -18, -19, -20, -21, -24, -26, -27,
-37, -38, -43, -47, -52, -57, -65, -66.** The second sitting's counted rows are the Latin copy-note (F2271-37), the
*per Franciam / per Angliam* repeat (F2271-38), the English register's "same form of words and same date"
(F2271-43), the writ book's printed alternatives (F2271-47) and the "ut in prima, usque in finem" pointer
(F2271-52). The third sitting **adds F2271-65** (the chancery form book begins with superscriptions and closing
formulas by rank) **and F2271-66** (the Stonor letters share the Cely "Jhesu" close across different content),
**and demotes F2271-10** (the Close Rolls' short-note convention) **and F2271-12** (*a pari*) to background so the
count stays at twenty-five. The fourth sitting adds **no counted item**: F2271-68 to -70 are kept as background,
because they sharpen readings already counted (F2271-13, -65) rather than deciding a new named property.

## Requests made in the second sitting (polite, generic client, no login)

- Internet Archive metadata/advanced search: two `formulae` searches (no records), and `_djvu.txt` for
  `lesregistresdegr01cathuoft`, `lesregistresdegr03cathuoft`, `registerwalterg00browgoog`,
  `bim_early-english-books-1641-1700_registrum-brevium-tam-or_1687`.
- `british-history.ac.uk`: the volume 1 page, the preface and six page ranges of the same calendar, under a
  browser user agent (the generic agent had been refused in the first sitting).
- `en.wikipedia.org` / `en.wikisource.org` API: Charter, Inspeximus (redirect), Vidimus (missing), Firman,
  Papal register (missing), Mandement (missing), 1911 *Britannica* Roman Law and Diplomacy; the Wikisource
  section-extract call returned empty bodies, so the 1911 pages were read through `action=parse`.
- `fr.wikipedia.org` API: *Circulaire (droit)*.
- `formulae.uni-hamburg.de`: the home page and the "Schreibanlässe" page.
- Refusals or dead ends in this sitting: the two archive searches for the MGH *Formulae*; Wikipedia titles
  "Papal register", "Mandement", "Vidimus"; newadvent article numbers guessed wrong (one returned "St. Patrick",
  one a 404); Wikisource extracts empty.

## Requests made in the fourth sitting (polite, generic client, no login)

- `archive.org` advanced search: `title:(liber diurnus)` (7 hits); `_djvu.txt` for `liberdiurnusour01rozigoog`
  (read) and `bub_gb_ELyRZ5ydkwgC` (the 1680 editio princeps: fetched, OCR unusable, no *salutem* in 530 KB,
  recorded under "Found, not read").
- `grep` counts over the Rozière text: "etc." 345, *ille*/*illa* 132, *formata* 24.

## Requests made in the third sitting (polite, generic client, no login)

- `en.wikisource.org` API: CE 1913 "Letters of Communion", "Commendatory Letters", "Rescripts", "Brief",
  "Letters Apostolic" (all missing); 1911 *Britannica* "Circular" (missing), "Rescript" (missing),
  "Register" (parsed and read), "Letter" and "Encyclical" (parsed, skimmed).
- `en.wikipedia.org` API: *Liber Diurnus Romanorum Pontificum* (redirect), *Liber diurnus Romanorum
  pontificum* (parsed, read), *Letter of communion* (missing).
- `de.wikipedia.org` API: *Literae formatae*, *Litterae formatae*, *Epistola formata* (all missing).
- `archive.org`: advanced search for "epistolae formatae" (0), "litterae formatae" (1, irrelevant 1887 book),
  `title:(formulae) AND creator:(zeumer)` (0), `title:(stonor)` (2 volumes); `_djvu.txt` for
  `stonorletterspap01king`.
- `vatican.va` Liber diurnus collection page: HTTP 404.
- Handwriting note: the Stonor and the Cely texts are OCR, and the counts quoted from them are counts of OCR
  variants (one "cause of my wrytyng" hit, one "tradatur hec littera", eight "venerabili"), not editorial
  censuses.

## Artifacts kept

- `notes/gather/GATHER_2271.md` — the note (this step's only research output).
- `notes/pending/step2271_IDEAS_ROWS.md` — the thirteen idea rows for a later lane-1 fold.
- `results/gather_2271_20261207/RECEIPTS.md` and `FETCH_MANIFEST.txt` — these receipts; the manifest names the
  ignored downloads so a later step can regenerate or check them.
- Ignored downloads `generated/gather_2271/` (210 files, 49,038,539 bytes) are kept because the note's
  quotations can be re-checked against them by a later step; they are far below the 1 GiB scratch limit and
  nothing else was written outside the repository. Nothing was deleted: the whole scratch is under 50 MB.
- Disposable `tmp` copy used for whitespace-normalised `grep` of the Stonor OCR was deleted; only the downloaded
  text is kept.
