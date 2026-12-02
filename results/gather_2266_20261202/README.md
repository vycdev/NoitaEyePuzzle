# Receipts — gather 2266 (lane 2), 2026-12-02

Read-only gathering for `notes/gather/GATHER_2266.md`. No script, test, score, simulation, fit or
search was run; no eye input was opened, hashed or searched; nothing was done to the eye files.

Start `date -u` **20:05:36 UTC**.

## Requests

All requests used a generic client name (`Mozilla/5.0 (research reading client)`) and were issued one
to three at a time. No login, account, post, comment, vote, contact or purchase was made. Pages were
saved under the ignored `generated/gather_2266/` and read there with `grep`, `sed -n` and `head`.

| # | Requested | Result | Read as |
| --- | --- | --- | --- |
| 1 | `https://en.wikisource.org/wiki/1911_Encyclop%C3%A6dia_Britannica/Diplomatic` | 200, 157,673 B | S2266-1 |
| 2 | `https://www.newadvent.org/cathen/05013a.htm` | 200 but **wrong article** (Dionysius the Pseudo-Areopagite) — discarded unused | — |
| 3 | `https://archive.org/advancedsearch.php?q=…` (three queries: Zeumer formulae, *liber diurnus*, Marculf) | 200, JSON | discovery only |
| 4 | `https://archive.org/download/liberdiurnusour00rozigoog/liberdiurnusour00rozigoog_djvu.txt` | 200, 162,663 B; **OCR unusable** for the French introduction | listed under "Found, not read" |
| 5 | `https://ora.ox.ac.uk/objects/uuid:9ac6ea07-…/files/mf0e5248cda11b95adaa0c147d1d69312` | 200, 344,487 B (PDF despite the `.docx` name) | S2266-10 |
| 6 | `https://sourcebooks.fordham.edu/french/form.asp` | 200, 78,734 B; recognised as an excerpt of Giry | skimmed, not counted |
| 7 | `https://werkstatt.formulae.uni-hamburg.de/texts/urn:cts:formulae:marculf.form1_001.deu001/passage/all` | 200, 259,630 B; passage text is JavaScript-rendered and absent from the HTML | not read; noted |
| 8 | `https://wacclearinghouse.org/docs/books/textual_dynamics/chapter4.pdf` | returned HTML, not PDF | discarded |
| 9 | `https://ocw.mit.edu/courses/21w-747-…/MIT21W_747_01F09_study08.pdf` | 200, 392,861 B | S2266-11 |
| 10 | `https://chs.harvard.edu/henry-bayerle-speech-genres-in-the-twelfth-century-latin-historical-epics-of-italy` | 200, 209,049 B | S2266-12 |
| 11 | `https://journals.uu.se/Eranos/article/view/8` | 200, abstract only; PDF link not in HTML | skimmed |
| 12 | `https://jdmdh.episciences.org/9825/pdf` | 200, 2,615,724 B | S2266-14 |
| 13 | `https://unipub.uni-graz.at/obvugrhs/download/pdf/8653213?originalFilename=true` | 200, 3,960,362 B | S2266-15 |
| 14 | `https://library.oapen.org/bitstream/handle/20.500.12657/94334/9783111382692.pdf?sequence=1&isAllowed=y` | **bot-check HTML page** (4.3 kB), twice, both URL forms | not read |
| 15 | `https://archive.org/download/manueldediplomat00giry/manueldediplomat00giry_djvu.txt` | 200, 3,627,792 B | S2266-2 |
| 16 | `https://archive.org/download/bub_gb_QQ9CFcXT8a8C/bub_gb_QQ9CFcXT8a8C_djvu.txt` | 200, 1,427,702 B | S2266-8 |
| 17 | `https://www.dcvanderlinden.com/uploads/3/5/1/8/3518572/cost_hotson.pdf` | 200, 539,335 B | S2266-13 |
| 18 | `https://assets.cambridge.org/97805215/14996/excerpt/9780521514996_excerpt.pdf` | 200, 205,669 B | S2266-9 |
| 19 | `https://www.akjournals.com/view/journals/2062/73/1/article-p19.xml` | **403 CloudFront** | not read |
| 20 | `https://aclanthology.org/2020.lrec-1.117.pdf` | 200, 305,461 B | S2266-16 |
| 21 | `https://aclanthology.org/2022.lt4hala-1.17.pdf` | 200, 793,848 B | S2266-17 |
| 22 | `https://researchportal.helsinki.fi/…/Spelling_correctness…pdf` | file endpoint returned HTML (6,070 B) | not read |
| 23 | `https://www.formulae.uni-hamburg.de/das-projekt.html` | 200, 47,800 B | S2266-3 |
| 24 | `https://www.formulae.uni-hamburg.de/formulae/formulae.html`, `/formulae/briefe.html`, `/edition-und-datenbank/wie-entsteht-eine-edition.html` | 200 (42,613 / 36,912 / 41,726 B) | S2266-4 |
| 25 | `https://www.formulae.uni-hamburg.de/das-projekt/fokus-der-forschung/mueller-platzhalter-in-fruehmittelalterlichen-formelsammlungen.html` | 200, 42,552 B | S2266-5 |
| 26 | `https://www.formulae.uni-hamburg.de/das-projekt/fokus-der-forschung/valentinstag-merkel47.html` | 200, 45,961 B | S2266-6 |
| 27 | `https://www.formulae.uni-hamburg.de/schriftkultur/urkundenredaktion.html`, `/schriftkultur/schreibanlaesse.html` | 200 (39,641 / 39,174 B) | S2266-7 |

## Short quotations kept for checking

- S2266-1: "While the text followed certain formulae which had become fixed by common usage, the
  protocol was always special and varied with the practices of the several chanceries, changing in a
  sovereign chancery with each successive reign."
- S2266-2 (Giry, p. 482): "les compilateurs ont pris le soin de retrancher certaines parties du
  début et de la fin des actes et spécialement la date … et de remplacer les noms propres par le
  pronom ille, par N (abréviation de nomen), par T (abréviation de talis), ou par des noms de
  convention."
- S2266-2 (Giry, p. 588): "un clerc de la chancellerie devait aussitôt noter … tout ce qu'il était
  nécessaire au dictateur de savoir pour rédiger le diplôme, soit : le nom du destinataire, celui de
  l'ambassadeur, l'objet, le lieu et le jour de la concession."
- S2266-5 (Müller): "Als Platzhalter für Namens-, Datums- und Ortsangaben dienen meist Formen des
  Demonstrativpronomens ille …, manchmal genügt den Schreibern auch ein bloßes N. Für
  Mengenangaben wird für gewöhnlich tantus … benutzt."
- S2266-4: "Die so entstandenen Texte sind jedoch nicht als Formulare im modernen Sinne zu
  verstehen … Vielmehr dienten die Formulae als Beispiele für Textstrukturen und Wendungen, die …
  angepasst, umformuliert oder auch mit anderen kombiniert werden konnten."
- S2266-12: "a typical ars dictaminis provides long lists of sample salutations that can constitute
  more than half of the entire body of the manual."
- S2266-14: "Almost all the Invocationes are formulaic (99.6%) and 86% of all their content can be
  expressed using 15 terms or less."
- S2266-10: "nine of the letters (EA 31–39) are effectively identical … only one is needed to get
  the message. This surely is exactly what a book of model letters would avoid, providing one
  template in place of numerous exemplars."

## Files

`FETCH_MANIFEST.json` lists every file kept under `generated/gather_2266/` with size and SHA-256
(51 files, 16,681,234 bytes). That is 16.7 MB, far below the brief's ~1 GiB deletion threshold, so the
bulk is **kept** rather than deleted, for re-checking of the quotations above; it stays ignored and is
not committed. Nothing else was written outside the repository, and no other process was touched.

## OCR normalisation

The 1665 Marculf text and the 1894 Giry text are OCR of old print: long *s* appears as *f* or *ſ*,
*i/j* and *u/n* swap, words run together at line ends, and the page headers are interleaved with the
body. Quotations were normalised silently (long *s* to *s*, broken words rejoined, page headers
dropped); no normalisation changes a word's sense. Uncertain readings are not quoted.

## Times

See `TIMES.json`.
