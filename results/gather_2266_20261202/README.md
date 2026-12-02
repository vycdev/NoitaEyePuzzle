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
(127 files, 127,309,852 bytes after the fifth sitting added one 5 MB article and one 40 MB thesis).
That is about 121 MiB, far below the brief's ~1 GiB deletion threshold, so the bulk is **kept** rather
than deleted, for re-checking of the quotations above; it stays ignored and is not committed. Nothing
else was written outside the repository, and no other process was touched.

## OCR normalisation

The 1665 Marculf text and the 1894 Giry text are OCR of old print: long *s* appears as *f* or *ſ*,
*i/j* and *u/n* swap, words run together at line ends, and the page headers are interleaved with the
body. Quotations were normalised silently (long *s* to *s*, broken words rejoined, page headers
dropped); no normalisation changes a word's sense. Uncertain readings are not quoted.

## Times

See `TIMES.json`.


## Continuation (same day, second sitting)

Start `date -u` **20:31:45 UTC**; reading ended **20:56**; eleven new bodies in five further
traditions. Same rules: generic client, one to three requests at a time, no login, no posts.

| # | Requested | Result | Read as |
| --- | --- | --- | --- |
| 28 | `https://www.cei.lmu.de/VID/` | 200, 746,994 B | S2266-18 |
| 29 | `https://www.rmoa.unina.it/7518/1/Gallo-DEF-online.pdf` | 200, 6,766,261 B | S2266-19 |
| 30 | `https://archive.org/download/lecturesonhistor00pool/lecturesonhistor00pool_djvu.txt` | 200, 410,235 B | S2266-20 |
| 31 | `https://archive.org/download/liberdiurnusour01rozigoog/liberdiurnusour01rozigoog_djvu.txt` | 200, 1,470,160 B | S2266-21 |
| 32 | `https://pure.manchester.ac.uk/ws/portalfiles/portal/68511939/Material_Aspects_of_Letter_Writing_in_the_Graeco_Roman_World.pdf` | 200, 9,103,950 B | S2266-22 |
| 33 | `https://lirias.kuleuven.be/retrieve/539053` | 200, 854,663 B | S2266-23 |
| 34 | `https://www.diva-portal.org/smash/get/diva2:409138/fulltext01.pdf` | 200, 303,475 B | S2266-24 |
| 35 | `https://archive.org/download/handbuchderurku00bresgoog/handbuchderurku00bresgoog_djvu.txt` | 200, 3,357,551 B | S2266-25 |
| 36 | `https://digital.ntu.edu.tw/hsiang/pdf/Discovering%20Relationships%20from%20Imperial%20Court%20Documents%20of%20Qing%20Dynasty.pdf` | 200, 1,229,195 B | S2266-26 |
| 37 | `https://www.cambridge.org/core/services/aop-cambridge-core/content/view/16C2D2DF…/S0041977X23000228a.pdf/…` | 200, 768,279 B | S2266-27 |
| 38 | `https://www.repository.cam.ac.uk/bitstreams/d9b0cc84-5ca6-40e0-9f9b-57c5fcd2a34d/download` | 200, 13,942,357 B | S2266-28 |
| 39 | `http://www.mgh-bibliothek.de/dokumente/a/a012646.pdf` (Constable 1976) | 200, 3,319,614 B; **page scan, no text layer**, no OCR on this Mac | not read |
| 40 | `https://onlinelibrary.wiley.com/doi/pdfdirect/10.1111/emed.12619` | HTML "Just a moment…" (Cloudflare) | not read |
| 41 | `https://researchportal.helsinki.fi/files/262956956/…pdf` | Cloudflare challenge page | not read |
| 42 | `https://brill.com/view/journals/mnem/78/2/article-p325_8.xml` | 919 B stub | not read |
| 43 | `https://theleme.enc.sorbonne.fr/cours/diplomatique` | connection timeout, twice | not read |
| 44 | `http://www.regesta-imperii.de/fileadmin/user_upload/downloads/Regesta_Imperii_Beiheft_37.pdf` | Anubis bot-challenge page | not read |
| 45 | `https://www.repository.cam.ac.uk/bitstreams/01c03a87…/download` and the search endpoint | HTTP 503 | not read |
| 46 | `https://eprints.soas.ac.uk/29385/` | DNS did not resolve | not read |
| 47 | `https://library.oapen.org/bitstream/handle/20.500.12657/98796/9783111070162.pdf` | bot page | not read |
| 48 | `https://euppublishing.com/doi/pdfplus/10.3366/ijhac.2012.0036` and `/doi/full/…` | bot pages; the NTU author PDF (row 36) was used instead | — |
| 49 | `https://www.dmgh.de/mgh_ll_5/index.htm` (Zeumer's MGH volume) | 200, 8,226 B; BookReader shell, no text layer reachable | not read |
| 50 | `https://www.medievalists.net/2012/10/letter-collections-in-the-middle-ages/` | 200, 255,164 B | skimmed, not counted |
| 51 | `https://www.zora.uzh.ch/entities/publication/…` and `https://benjamins.com/catalog/jhp.16004.tim` (Timofeeva 2019) | abstract only; article closed | not read |
| 52 | `https://archive.org/advancedsearch.php` (Exler, Bresslau, *Liber diurnus*) | JSON; Exler returned 0 hits | discovery only |
| 53 | `https://www.cei.lmu.de/guidelines/` | 239 B redirect stub | unused |

## Short quotations kept for checking (continuation)

- S2266-18 (VID 182): "dont les éléments ne sont pas nécessairement formulés en fonction de l'acte en
  question, mais qui répondent aux règles en usage pour un même type de document."
- S2266-18 (VID 314): "les éléments concrets ou certains d'entre eux (noms de personne ou de lieu,
  chiffres, dates, etc.) peuvent être volontairement transformés, supprimés, banalisés (Petrus,
  Jacobus, Caius...) ou remplacés par Nomen (N.), talis, ille, X ou par une initiale."
- S2266-20 (Poole, p. 21): "The formal beginnings and endings of the documents—what are technically
  known as the protocols—are abbreviated or altogether omitted; and in this process the date of issue
  is most commonly left out."
- S2266-20 (Poole, p. 22): "The Protocols on the other hand are strictly bound to a model which
  permits little or no variation. The Pope announces his title and names the person whom he
  addresses, with or without a greeting. This is all put in the third person, whereas in the Text the
  writer speaks in the first and speaks to the person whom he addresses in the second."
- S2266-20 (Poole, p. 118): "The Address often omits the name of the dignitary … and gives instead two
  full points. This was done not from ignorance of the name but in order to secure that the order
  should be carried out in the case of another dignitary having been appointed after the document was
  issued."
- S2266-20 (Poole, p. 190, Appendix V): "In all Letters the initial of the following word is written
  large, but in Simple Letters it is an ordinary majuscule."
- S2266-25 (Bresslau, p. 42): "die Fassung seiner Formeln selbst ist von dem letzteren meistens
  unabhängig. Sie wird hauptsächlich bestimmt durch die in der Kanzlei des Ausstellers … geltenden
  Anordnungen, ferner durch zeitlich und örtlich wechselnden Gebrauch sowie durch die individuelle
  Gewöhnung des Schreibers der Urkunde."
- S2266-25 (Bresslau, p. 42): "Darum ist häufig das Protokoll zweier Urkunden ein- und desselben
  Ausstellers … wörtlich das gleiche, mag auch ihr Rechtsinhalt noch so verschieden sein."
- S2266-22 (Sarri, pp. 40–41): "it seems more likely that it was an early convention to style letters
  as if they were oral messages transferred by a third person."
- S2266-22 (Sarri, p. 157): "this transformation is very common in farewell greetings and dating
  clauses, because these parts, being formulaic and conventional, were often rapidly written."
- S2266-23 (Dogaer & Depauw, p. 174): "In Demotic, some seven opening formulae make up most of the
  attestations."
- S2266-24 (Almbladh): "194 letters in the sample have some kind introductory formula … about one
  fifth of the total number of letters"; "Arabic-script letters are thus usually introduced by the
  Muslim formula … The opposite feature, that an Arabic-script letter has a Hebrew or Aramaic formula,
  is not found."
- S2266-26 (Hsiang et al., §3.2): "The major differences among the 221 documents are only at the name
  of the reporting official, the month being reported, and the prices."
- S2266-27 (Staack, p. 151): "the formula gan yan zhi 敢言之 'to venture to report it', which frames the
  actual content of the official correspondence"; "gan gao 敢告 'to venture to inform', marks
  communication on the same level, whereas gao 告 'to inform' or wei 謂 'to instruct' designate
  downward communication."
- S2266-28 (Fenton, §1.2): "writs uniformly begin with an opening clause (or 'protocol') that
  identifies the sender of the writ and (usually) their social rank, and delineates the addressees";
  Group A is "the 'standard' formulation, upon which other improvisations could be made, and within
  which other individuals could be slotted."

## Second continuation (20:59:31 → 21:18 UTC)

Same client name, same one-to-three-at-a-time pace, no login or account. Nine bodies were read and
five routes failed.

| # | Requested | Result | Read as |
| --- | --- | --- | --- |
| 54 | `https://www.dbnl.org/tekst/_han005196001_01/_han005196001_01_0053.php` | 200, 29,336 B | S2266-29 |
| 55 | `https://orbi.uliege.be/bitstream/2268/134432/1/09OffprintBauden.pdf` | 200, 2,083,226 B, 13 pp. | S2266-30 |
| 56 | `https://austriaca.at/0xc1aa5572_0x00416249.pdf` | 200, 1,594,523 B, 110 pp. | S2266-31 |
| 57 | `https://medieval.ucdavis.edu/20B/Ars.Dictandi.html` | 200, 44,781 B | S2266-32 |
| 58 | `https://ojs.ppke.hu/verbum/en/article/download/257/268/315` | 200, 74,821 B, 14 pp. | S2266-33 |
| 59 | `https://www.csmc.uni-hamburg.de/publications/mc/files/articles/mc09-9-5-2-celik.pdf` | 200, 8,702,044 B, 11 pp. | S2266-34 |
| 60 | `https://www.tandfonline.com/doi/full/10.1080/0268117X.2023.2223569` | HTTP 403, 5,640 B | read only through the search client's rendering; S2266-35 is marked provisional |
| 61 | `https://durham-repository.worktribe.com/OutputFile/5726953` and `/OutputFile/1715955` (with `-e` referer) | HTTP 403 both, HTML challenge | not read as a file |
| 62 | `http://elec.enc.sorbonne.fr/CID2003/gastgeber` | timeout (60 s), then timeout (25 s) | — |
| 63 | `http://archive.org/wayback/available?url=elec.enc.sorbonne.fr/CID2003/gastgeber` | 200, JSON, snapshot 2026-10-13 | — |
| 64 | `http://web.archive.org/web/20261013184042/http://elec.enc.sorbonne.fr/CID2003/gastgeber` | 200, 96,526 B | S2266-36 |
| 65 | `https://www.degruyter.com/document/doi/10.1515/islam-2024-0021/html` | HTTP 202, 0 B | read only through the search client's rendering; S2266-37 is marked provisional |
| 66 | `https://deepblue.lib.umich.edu/bitstream/handle/2027.42/77783/smirza_1.pdf` and `…?sequence=1&isAllowed=y` | 200 but a 1,910 B HTML shell (JS-gated) | not read |
| 67 | `https://eprints.soas.ac.uk/29385/1/10731480.pdf` | DNS did not resolve | not read |
| 68 | `https://www.persee.fr/doc/anisl_0570-1716_2007_num_41_1_1611` and `/docAsPDF/…pdf` | 200 (abstract only) and HTTP 403 | skimmed, not counted |
| 69 | `https://archive.org/advancedsearch.php` (Zeumer) and `https://archive.org/metadata/{formulaemerowingi00zeume, formulaee00zeume, formulaemerow00zeume}` | JSON, 0 hits; three empty metadata records | not read |
| 70 | `https://orbi.uliege.be/bitstream/2268/59301/1/Bauden%202005%206578.pdf` (Bauden 2005, *Mamluk Era Documentary Studies*) | DNS did not resolve, twice, after the host had served row 55 | not read |

## Short quotations kept for checking (second continuation)

- S2266-29 (Frankena): "elke brief begint met de zogenaamde bodeformule … 'Zeg tot PN, aldus (zegt)
  PN₂' (*ana PN qibima umma PN₂-ma*)"; the men "noemen … als eerste god vaak de stadgod van de
  geadresseerde … terwijl de vrouwen … de eigen goden" noemen.
- S2266-30 (Bauden, p. 33): "the treatise … structured in multi-layered patterns … each referred to
  with a technical term … sometimes expressing the idea of rank or level"; (p. 39) "inscribe the
  different forms of addresses … on top of the scroll; leave three sheets blank; inscribe the basmala
  on top of the fourth sheet … leave a blank space for the sultan's ʿalāma"; (fn 12) "the spaces
  reserved for the parts to be written in red ink were left blank by the copyist, who indicated in
  the margins, vertically, the text that had to be written later on in that ink. These indications
  would normally have been trimmed off when the MS received its binding."
- S2266-31 (Gastgeber 2025, p. 96): "hier interessieren Formularsammlungen, die vorwiegend auf
  Beginn, Ende und eventuell Briefaufschrift ausgerichtet sind"; concrete names "in der Regel durch
  ein verallgemeinerndes ὁ δεῖνα … oder ein Demonstrativpronomen ersetzt, oder man beließ sie"; the
  health-wish rule (fn 2): "Gesundheitswunsch darf um die Bemerkung zum eigenen Gesundheitszustand des
  Absenders ergänzt werden, wenn Letzterer gleichrangig oder höherrangig ist; ist er hingegen dem
  Adressaten untergeordnet, hat diese Ergänzung zu unterbleiben"; (p. 119) the exercise: "achtzehnmal
  wiederholte Schreibübung eines Briefes an einen Protomaistor von Zypern", then "einundvierzigmal
  wiederholt eine Kaufnotiz".
- S2266-32 (*Rationes dictandi*, X–XI): "the Conclusion … is many times left out"; "the Salutation
  with the Narration alone, or the Petition alone, constitutes a complete letter"; "if the Salutation
  is removed … he would present no Salutation but would merely use the regular place of the Salutation
  to list the names involved—for example, 'Petrus to Johannes'"; "the Salutation should always come
  first".
- S2266-33 (Visegrádi, pp. 402–404): "in tredici dei diciotto casi" the war letters run
  salutatio–narratio–petitio; of the register copy: "è stato indicato a margine che il testo doveva
  rimanere lo stesso, ma oltre all'indirizzo, si dovevano cambiare anche la salutatio e la petitio";
  "L'exordium è lo stesso in tutte e quattro le varianti inviate"; "la conclusio resta immutata in
  tutte le versioni".
- S2266-34 (Çelik): "auf fol. 1v 'so schreibt man Paşas' … 'auf diese Art und Weise schreibt man
  Wesiren'"; "Muster mit festgelegten Formeln … wie er seinen Brief anzufangen, sein Anliegen zu
  formulieren und das Schreiben zu beenden hatte".
- S2266-35 (Woodhead): "as many letters also lack the original salutation, addressees may be
  identifiable only through the compiler's heading added in contrasting red ink. In some cases even
  these headings have been omitted, with a blank line left between items."
- S2266-36 (Gastgeber 2003, I.2): "vermied, ein Prooimion wortwörtlich aus einer Vorlage oder einer
  Mustersammlung zu übernehmen; zumindest eine Variatio minima verlangte byzantinisches
  Selbstbewusstsein"; (V.2.a) "bis … nur mehr die eine Formel ἡ βασιλεία μου übrig blieb, die dann bis
  zum Ende des byzantinischen Reiches … beibehalten wurde"; (VI.2) the patriarch "missfiel … der
  formelhafte Beginn des Auslandsschreibens".
- S2266-37 (Garosi): "discursive Arabic official letters show a prescript comprising up to five
  formulaic parts"; shorter orders "only feature a shortened prescript consisting of the invocation
  and the internal address without opening or closing greetings"; "letters are almost invariably
  undated".
- S2266-20 (Poole, pp. 188–189, read again for its editor's introduction): "the *Datum* came to be
  spaced out so as to fill up nearly the whole of the last line of the document"; the rule-book comes
  from the *Audientia Litterarum Contradictarum*, "a department of the Chancery in which … Letters were
  examined before they were registered".

## Third continuation (21:24:04–21:31 UTC)

Reading-only again. Four bodies, all fetched as files or pages and read from `generated/gather_2266/`:

| # | Requested | Result | Read as |
| --- | --- | --- | --- |
| 116 | `http://www.rmoa.unina.it/6012/1/4d0ed2464571974eb47753d2c73ebc51.pdf` | 200, 262,192 B (25 pp., text layer) | S2266-38 (Sinisi) |
| 117 | `https://hist-hh.uni-bamberg.de/hilfswiss/Urkundenformulare.html` | 200, teaching page, full text | S2266-39 |
| 118 | `https://www.hist-hh.uni-bamberg.de/forschung/arenga.html` | 200, eight arenga examples | S2266-39 (*Arengen*) |
| 119 | `https://www.rmoa.unina.it/5641/1/08ce388a6e6e3adb5decef20151784b5.pdf` | 200, 3,688,108 B (68 pp., text layer) | S2266-40 (Costamagna), about 20 pp. |
| 120 | `https://www.persee.fr/doc/rbph_0035-0818_1959_num_37_3_2291_t1_0807_0000_1` | body text only via the search client's rendering | S2266-41 (review of Fichtenau) |

Two searches were issued (`notarial formulary "liber formulariorum" medieval Genoa Venice open access
study`; `Fichtenau "Arenga" Urkundenformeln full text archive.org`) and nothing else. No login, account,
post, comment or purchase. The two PDFs were extracted with `pypdf` locally and read with `grep`/`sed -n`
in slices of about 50 lines.

Negative routes found in this sitting: Fichtenau's *Arenga* has no open full text (catalogue entry and
review only); Sinisi 1997, Costamagna 1970, Rolandino's *Summa*, Viceti's *Formularium*, Hunger, Mazal,
Hausmann–Gawlik and Santifaller were not fetched and are listed under "Found, not read" in the note.

## Fourth continuation (21:34:08–21:42 UTC)

Reading-only again, and this sitting is mostly a record of what could not be reached. One body was
read, a general reference article on modern diplomatic correspondence; seven routes failed with the
errors below and are listed in the note under "Found, not read".

| # | Requested | Result | Read as |
| --- | --- | --- | --- |
| 121 | `https://archive.org/advancedsearch.php?q=title:(salutatio formulas)` and `title:(letters and letter-collections)` | 200, JSON: 0 and 2 irrelevant hits — no copy of Lanham 1975 or Constable 1976 | — (not read) |
| 122 | `https://www.persee.fr/search?ta=article&q=formulaire protocole charte` then `/doc/bec_0373-6237_1923_num_84_1_448687` | 200; page carries scan images only, 2,571 characters of page furniture, no text layer | — (the 1923 Marculf article, not read) |
| 123 | `https://theleme.enc.sorbonne.fr/cours/diplomatique/` | timeout (40 s) | — |
| 124 | `https://en.wikisource.org/wiki/Catholic_Encyclopedia_(1913)/Diplomatics`; four newadvent number guesses | 404 each | — |
| 125 | `https://api.openalex.org/works?search=…` (two queries) | HTTP 429 | — |
| 126 | `http://www.rmoa.unina.it/cgi/search/simple?q=formulario` | 200 but no parseable result rows | — |
| 127 | `https://duckduckgo.com/html/?q=…` | HTTP 202, no results (bot gate) | — |
| 128 | `https://en.wikipedia.org/wiki/Note_verbale` (redirects to "Diplomatic correspondence") | 200; two sections read in slices (~2,900 characters of the letters section, ~1,200 of the note verbale) | S2266-42 |

The page was saved as `generated/gather_2266/wiki_diplomatic_correspondence.html` and its plain text
beside it; the failed-search page as `rmoa_search.html`. All three are in `FETCH_MANIFEST.json`.

## Counts after the fourth sitting (superseded; see the updated final counts at the end)

| Field | Value |
| --- | --- |
| Source rows | 42 (S2266-1…-42) |
| Distinct works | 40 |
| Information items | 72 (F2266-1…-72) |
| Ideas | 21 (I2266-1…-21) |
| Reading measured | about 91 minutes at that point (floor 120 not reached; superseded) |
| Writing measured | not separately measured at that point (the earlier per-sitting figure of 99 double-counted; superseded) |
| Eye input read, hashed or searched | none |
| Scripts, tests, scores, fits or searches run | none |
| Arithmetic performed at 83, 1,027, the window lengths, the split positions or the panel counts | none |

## Fifth continuation (21:45:32–21:51 UTC)

Reading-only. One body, read in five slices from a local extraction under `generated/gather_2266/`:

| # | Requested | Result | Read as |
| --- | --- | --- | --- |
| 129 | `https://ir.library.osaka-u.ac.jp/repo/ouka/all/8205/mgsl051_A032.pdf` | 200, 5,270,714 B, 56 pp., text layer | S2266-43 (Moriyasu) |
| 130 | `https://etheses.whiterose.ac.uk/id/eprint/10795/1/249352.pdf` | 200, 40,257,809 B, 371 pp., text layer; the salutation appendix could not be located by index within the sitting | skimmed, not counted |

One search was issued (a query for open-access corpus studies of salutation and opening formulas); its
other results were left at snippet level. No login, account, post, comment, vote, contact or purchase.

Short quotations kept for checking (S2266-43):

- "mention of formats generally calls to mind structural aspects, such as the order in which the various
  elements of a document are arranged, but it should be noted that they also include the conventional
  expressions (or stock phrases) that are actually used with great frequency in particular sections of a
  document"; formats "change only slowly over time within the confines of a single language" but "spread
  with comparative ease through cultural exchange between different languages and different peoples".
- Type A: "the addressee comes at the start … There is then a line break with an indention, followed by
  the sender's name"; Type B is Type A "without any indention following the line break", and "also came
  to be used for letters to peers"; Type C: "the sender comes at the start of the first line. There is
  then a line break with an indention, followed by the addressee's name. This pattern is the reverse of
  Type A"; Types D and E are "with" and "without a term indicative of a letter" and "used for superiors,
  peers, and inferiors"; "the word qutïnga is never used to refer to the addressee in Type C".
- "even äsängü used alone can have the same meaning as äsängü bitig 'salutatory letter, greeting letter'";
  "yarlïγ and sav/söz were used only for letters from a superior to an inferior and ötüg only for letters
  from an inferior to a superior, while äsängü and bitig were neutral general-purpose terms".

### Updated final counts for the step

| Field | Value |
| --- | --- |
| Source rows | 43 (S2266-1…-43) |
| Distinct works | 41 |
| Information items | 75 (F2266-1…-75) |
| Ideas | 23 (I2266-1…-23) |
| Reading measured | about 83 minutes (floor 120 not reached; see the note's Time section) |
| Writing measured | about 33 minutes, by the gap measure (see the note's Time section) |
| Eye input read, hashed or searched | none |
| Scripts, tests, scores, fits or searches run | none |
| Arithmetic performed at 83, 1,027, the window lengths, the split positions or the panel counts | none |

## Closeout (21:53:34–22:0x UTC)

No request and no new body: the continuation's 110-minute mark (21:55) arrived one minute after this
sitting began. The time went to re-reading the note, receipts, `git log` and the lane-2 state file, and
to reconciling the counts (six sittings; about 83 reading minutes; 43 rows / 41 works / 75 items / 23
ideas). Lane 1 folded and removed `notes/pending/step2263_IDEAS_ROWS.md` at 21:52:37 UTC in commit
`e00eabd72`; it was not recreated, and the twenty rows were verified in `notes/IDEAS.md`.
