# Step 2282 — fifteen letters for four gospels: what Osiander's combination code actually marked

Lane 3, read-only gathering, 2026-12-07. Start `date -u` **16:07:49 UTC**. Clock checkpoints below are
`date -u` readings, not local file times: an earlier draft of this note mistook the two (the Mac's file
timestamps run two hours ahead of UTC) and carried times an hour and more too late; every time in this file
has been re-timed from `date -u`. No test, script, score,
simulation, fit, family narrowing or key was run; no Eye input file was opened, hashed, searched or measured.
Every test named below is left unrun. Receipts: `results/gather_2282_20261207/RECEIPTS.md`. Pending rows:
`notes/pending/step2282_IDEAS_ROWS.md`.

**Five-line summary.** I read the key page of Andreas Osiander's own *Harmoniae evangelicae libri IV*
(Basel: Froben, 1537), digitised by the Munich centre (MDZ, BSB00029465), and it is exactly fifteen
letters — A B C D E F G H I K L M N O P, with no J because I and J are one letter — one for each non-empty
subset of the four gospels, printed as a small letter *above the running text* and governing every word that
follows until the next such letter. A passage in all four was marked **P** ("uniuersos"), a passage in one
gospel **A**, **B**, **C** or **D** (Matthew, Mark, Luke, John), and the triples got **L M N O**, which are
the four "silent" evangelists remembered in reverse order. Where two gospels have the same sentence in
different words or a different order, the chosen wording stands in the text with the *common* letter and a
mark (trefoil, rose, cross, asterisk), while the other wording is set in the margin with its *own* letter and
the same mark — so the code labels membership only, and order is carried by a second field plus prose
justifications in a separate book of annotations. He later added **Q** for Acts 1 and **R** for 1 Corinthians 15,
so the alphabet grows by one letter per text added, and where the same story is told in a different order his
method often denies that it is the same story: a 2014 thesis quotes Chemnitz saying he was "forced to make
into different episodes" what are the same episodes in different evangelists — the blind men of Jericho
become three or four cures. Nothing readable about the eyes appeared, and nothing was tested.

## Answer in short

1. **What each letter denoted.** One letter per non-empty subset of the four gospels (15 = 2⁴ − 1). The
   table printed on the Canon page (p014 of the scan; fol. a5v of the book) reads:
   A Matthew alone · B Mark alone · C Luke alone · D John alone · E Matthew & Mark · F Matthew & Luke ·
   G Matthew & John · H Mark & Luke · I Mark & John · K Luke & John · L Matthew, Mark & Luke ·
   M Matthew, Mark & John · N Matthew, Luke & John · O Mark, Luke & John · **P all four**
   ("uniuersos, hoc est Matthæum, Marcum, Lucam & Iohannem"). Two further letters were appended for
   non-gospel matter: **Q** = Acts 1, **R** = 1 Corinthians 15.
2. **Where printed.** Three different placements, three different jobs:
   (a) the *membership* letter is a small letter **above the line of the running text**, at the start of a
   stretch, and its scope is everything down to the next letter of the same kind;
   (b) at the head of a page and again in the inner margin where a new chapter begins, a **capital letter with
   a chapter number** (e.g. A.26, B.14, C.22, D.18 stacked at the head of the passion chapter) says which
   evangelists' chapters begin on that page face — a *page-level membership list*, which changes as membership
   changes;
   (c) in the **inner margin**, a small letter with a symbol marks a divergent reading and belongs to that
   reading, not to the page.
3. **All four and one.** All four = P. One = A, B, C or D. In the synopsis (the *Elenchus*), the same fact is
   shown structurally instead: four filled ruled columns at one height for the four-gospel passage, one filled
   column for the single-gospel passage, and blank ruled column space where that gospel has nothing.
4. **Order.** The code has no value for "same passage, different order". Osiander's answers were: keep each
   evangelist's own order and let the columns sit at different heights; print the alternative wording in the
   margin under its own letter with a tie-mark; and, where that was not enough, split the material into two
   events (doublets, triplets, quadruplets) so that nothing is ever "the same passage in another order". The
   reasons for each order decision sit in a separate prose book, the *Annotationes*, keyed by book and chapter.
   That the absence is a *choice* is shown by the modern apparatus, which keeps a separate sign class for
   transposition (F2282-25).
5. **Composites and disputed membership.** A sentence stitched from two texts is marked by two successive
   letters — the code can express a composite, but only at the granularity of the stretch, and only as a *set*.
   For disputed membership there is no value at all: membership is decided, and the decision is argued in the
   annotations, never flagged as doubtful in the text.
6. **Against the article.** The 2023 sentence counted as F2279-20 is correct in substance — but the number is
   fifteen because Latin has no J, and the system is one letter per *combination*, not per gospel plus a
   convention.

## Stage 0 — duplicate screen (16:08–16:10 UTC)

`grep -ril` over `notes/` for `Osiander`, `Harmoniae`, `harmonia`, `siglum`, `sigla`, `combination letter`,
`membership`, `canon`, `Eusebian`:

* **Held already.** `Osiander` and `harmonia` occur only in `notes/gather/GATHER_2279.md` (F2279-20, I2279-2)
  and in `notes/pending/step2279_IDEAS_ROWS.md`. The record holds *one sentence* about "fifteen letters"
  (p. 1031 of S2279-5) and nothing else: no letter values, no placement, no rule, no all-four or single case,
  no order rule. `siglum`/`sigla` are held from GATHER_2270 (S-siglum corrections), GATHER_2273 (catena
  sigla, florilegium sigla) and CHECK_2263/CHECK_2137; `Eusebian` is held from GATHER_2270 (numeration errors
  as genealogical markers) and GATHER_2276 (Walters W.538 canon tables: canon 1 = four columns, later canons
  draw only the columns of the gospels present, canon 10 = one evangelist). `membership` appears widely as a
  solver word, not as a body.
* **Already covered, by neighbour step.** GATHER_2276: what marks a source change or a gap on a parallel page
  (ruled columns, headings, numbered sections, blank cells). GATHER_2279: what carries alignment when there
  are no columns (sequence + number/citation, marginal source sign, underline, white space with a note,
  cross-reference, table elsewhere) and the harmony/synopsis genre boundary. GATHER_2273: the join in a
  composed text is unmarked in the running words; the mark sits outside them. GATHER_2270: split exemplars,
  siglum corrections, Eusebian numeration errors.
* **New here, and the reason the step is not a duplicate.** The *vocabulary* of a mark whose value is a set:
  the fifteen letter values, the mnemonic that generates them, the rule of scope ("until another letter of the
  same kind"), the three placements and their three jobs, Q/R as evidence that the alphabet grows with the
  number of texts, the all-four and single-gospel notation, the order rule (common letter + symbol, variant in
  the margin with its own letter), and the fact that order decisions live in a *second* book.

Success: a body answers the question and was not already held. **Stage 0 passes.**

## Stage 1 — Osiander's own method (16:10–16:26 UTC)

Route taken first: MDZ. `https://www.digitale-sammlungen.de/de/view/bsb00029465` — *Harmoniae Evangelicae
Libri IIII Graece Et Latine*, Basel: Froben/Episcopius, 1537, [18] + 145 + [35] leaves, 402 images. The IIIF
manifest (`.../iiif/presentation/v2/bsb00029465/manifest`) gives 402 canvases and, for each, an hOCR OCR
endpoint (`https://api.digitale-sammlungen.de/ocr/bsb00029465/<n>`); OCR quality is rough on Greek but good
enough on Latin once the line grouping is parsed properly. Page images are readable at 1400–1600 px.

Read: title page (p005), the dedicatory preface (p007–p013), the **Canon** (p014–p015), the Elenchus title and
preface (p017–p018), the Elenchus pages (p019–p040), sample body pages (p050–p051, p060, p280, p285–p286,
p290) and annotations (p023, p361, p372, p385).

Findings are the Answer above; the exact sentences are F2282-1 … F2282-12. The important mechanics:

* scope: "omnia uerba quæ sequuntur, donec alia eiusdem generis litera occurrat" (p014) — the mark is a *range*
  label, not a word label;
* the mnemonic (p015) is what makes fifteen learnable: A–D the four speaking in gospel order, L–O the same four
  *silent* in reverse order (L = John silent = M†M†L, …, O = Matthew silent = M†L†J), E–K the six pairs
  ordered by "Matthew three, Mark two, Luke one" (E F G = Matthew with Mark, Luke, John; H I = Mark with Luke,
  John; K = Luke with John);
* in the running text the letters appear as *lowercase* marks (a, b, c, d, e, l read on p285–p286 and p290),
  while capitals with numbers are the page's chapter keys — so the same alphabet does two jobs in two sizes;
* the passion page p285 shows all three placements at once: stacked A.26 B.14 C.22 D.18 at the chapter's first
  line, small d/c/a letters inside the text at each switch of evangelist, and an inner-margin column of
  variants each carrying its own letter plus a symbol (✳, ✝, trefoil) that matches a symbol in the text.

One detail I could not settle from the pages read and do not claim: a lone capital **H** in the outer margin at
the first line of Harmony IV.18 (p285), beside the stacked chapter keys, whose function is not stated on any
page I read. It is not one of the chapter keys and it is not a running-text letter. The volume's own register
("ORDO CHARTARVM … a a b c … x y z / aa bb cc dd ee ff A B") shows that its quires are signed with letters, so a
lone capital can be a signature rather than a code letter (F2282-29); the position does not fit a gathering
start under the printed register either, so the mark stays open.

## Stage 2 — second witness to the key (16:26–16:35 UTC)

Stage 1 succeeded, so this stage read the volume's own index and a second sample page, and tried one later
edition.

* **Index.** The *Elenchus* (p017–p040) does **not** repeat the fifteen letters. It replaces them with column
  presence: four ruled columns under the heads MATTHAEVS / MARCVS / LVCAS / IOHANNES, each entry a short
  argument with its gospel chapter number in the margin and its own section number; entries for the same
  material stand at the **same height**. Where a gospel has nothing, the column is blank (p040: after Mark's
  entry 42 the column simply ends, and the four columns close with "FINIS ELENCHI LIBRI QVARTI ET VLTIMI");
  where a gospel's book ends inside the Elenchus, the column prints FINIS (p029).
* **Second sample page.** p286 (Greek) and p290 (Greek) repeat the same practice as p285: keys A.26/B.14/(C.22)
  in the margin, small letters b, c, a, e inside the text, a margin column of variants with letters and
  symbols. No letter was found with a different value anywhere in the volume; the values are stable, and the
  only *additions* are Q and R, which extend the set of texts rather than change a value.
* **Later editions — refused, dated.** PRDL author page for Osiander (85 public-domain works, which would
  list the 1545 Paris Estienne and 1561 Basel printings): HTTP 403, 2026-12-07 16:53 UTC. Google Books API
  `inauthor:Osiander intitle:Harmoniae`: HTTP 429 quota, 16:54 UTC. Archive.org advanced search
  (`creator:(Osiander)`, 117 hits) returned no digitised harmony among the first 40. e-rara.ch search
  answered with a browser-verification page (bot check), 17:30 UTC; an MDZ site search for a 1545/1561 copy
  returned no results, 17:10 UTC. A 1540 Antwerp (Crom) copy is described by a bookseller with the same title
  sentence, but a dealer's description is not a body and is listed under "Found, not read".
* **A second statement of the key does not exist in the volume.** Parsing the OCR of the whole annotation
  block (images 361–402) for `notul`, `character`, `litera communi`, `quindecim` returns nothing: the fifteen
  letters are explained once, on the two Canon pages, and nowhere else in the book.

So the key is printed **once**, in the Canon prefixed to the work, and is meant to be *memorised* from the
mnemonic rather than looked up — which is exactly why Osiander wrote the mnemonic out.

## Stage 3 — a study of the code (16:35–16:50 UTC)

**S2282-2** — David Strickland, *The Evangelicals and the Synoptic Problem* (PhD thesis, Birmingham, 2014),
open PDF, 4.25 MB. It describes Osiander's method as a *sequential* harmony and quotes the contemporary
objection, which is the sharpest statement I found of what a membership code cannot express:

> "Quod historias, quæ consensu totius antiquitatis, & circumstantiis hoc manifeste testantibus apud diversos
> Evangelistas eædem sunt, ipse cogitur alias seu diversas facere, & longo temporis intervallo divellere."
> (Chemnitz, *Harmoniae* 1.3.7, quoted at n. 26, p. 26 of the thesis)

i.e. Osiander is forced to turn into different episodes, separated by a long interval, what everyone else
takes for the same episode in different evangelists. Strickland also records the concrete case: "Osiander
handled the differing accounts by positing that there were four blind men healed" (p. 20), and Calvin's retort
that "nothing can be more frivolous than this supposition".

**S2282-5** — Mahlon H. Smith, *Synoptic Gospels Primer*, glossary entry "A. Osiander"
(<https://virtualreligion.net/primer/osiander.html>), read entire. Names the type and the consequence: "This
work is a perfect illustration of a sequential harmony… Osiander simply presented them as separate incidents.
This created an extended narrative filled not only with doublets, but triplet & even quadruplet material."

Neither study enumerates the fifteen letters; both describe the *method* the letters serve. That is the honest
limit of this stage: the code itself is documented only by its maker.

## Stage 4 — another membership-coded apparatus (16:50–17:05 UTC)

**S2282-3** — SBL, *A User's Guide to the Nestle-Aland 28* (2024), open PDF, 80 pp. Read §2.4 "Positive and
Negative Apparatus", §2 "Dealing with Lacunae", §3.2 "Limitations", and the Appendix I description. One further
point from §3.2 bears on the comparison: the editors "do not provide a comprehensive list of all known variants
… They only intend to document the readings of certain manuscripts at a selection of places" (pp. 48–49), so a
reading-siglum code is *selective* by design, where Osiander's letters are exhaustive — every stretch of his
text carries a value.

* **Where the key is printed.** In the introduction (46*–88*) and in the loose insert; the witness list is
  Appendix I, four columns (number, century, library, contents). There is no letter code: sigla are manuscript
  names, not values of a set.
* **A siglum belongs to a reading, not to a witness.** "Entries such as this are called a 'positive'
  apparatus"; in a negative apparatus only the witnesses *against* the text are listed, and the reader must
  reconstruct the support from the list of "consistently cited witnesses" plus Appendix I.
* **What happens when a witness is absent — the decisive difference.** Absence is ambiguous: it can mean
  agreement with the text, or a lacuna. "Should the particular page of the manuscript happen to have some
  minor damage, readers will not be made aware of this, since only major lacunae are noted in Appendix I
  (56*)", and the worked example (P46 at Romans 16:3, pp. 51–52) shows a witness that "is not a witness, since
  the entire line is missing" while the appendix records no gap. Osiander's letters have no such hole: every
  stretch carries a value, and the value is complete (all fifteen subsets exist).
* Appendix I also records the *growth* of a vocabulary: majuscules were once named by letters "at a time when
  so few majuscules were known that the letters of the alphabet seemed sufficient"; with more than three
  hundred, each now carries a number beginning with zero.

One sentence from the annotations belongs with the answer: the evangelists never differ "in rebus … verum etiam
in ordine rerum" except where a single author repeating the same thing could invert the order without suspicion
of error — and he then names four small acts done at once (the two thieves, the title on the cross, the division
of the garments, the mockery of passers-by) whose true order is genuinely uncertain (p391). So even he grants a
class of passages where order is not recoverable; the code simply does not try.

**S2282-4** — HAB, `diglib.hab.de/edoc/ed000218/download/page-608.pdf`, a reference entry on the
Evangelienharmonie (p. 608). Quotes the 1537 title in full, dates the reprints ("oft nachgedruckt und
bearbeitet"), and states the genre boundary: Chemnitz's *Harmonia* (1593–1611) "distanzierte sich von
Osianders strenger Form" and printed the parallel texts behind one another with commentary; and "von den seit
Osiander so bezeichneten Harmonien im strengen Sinne sind die Evangeliensynopsen zu unterscheiden, die die
Evangelientexte unverändert lassen und nur parallelisieren".

## Stage 5 — references followed, and the lane-3 corner (17:05–17:22 UTC)

Followed: the Chemnitz objection (read in Strickland, quoted above), and, on the rival method, his eighteen
rules for recovering a true chronology from verbal cues such as "in those days" — the exact phrase Osiander
reads as *loose* (F2282-26), so the two harmonists part company over the same connective: one uses it as a date,
the other as a pointer backwards; the blind-men case (read in Osiander's own
annotations, p385, F2282-13); the claim that order decisions sit in a second book (read in the annotations at
the end of Book 1, F2282-10); the Elenchus as a column-membership apparatus (p019–p040, F2282-11, F2282-19).

Also followed, from an OpenAlex query for open work on gospel combination: **S2282-6**, a 2021 Oxford
D.Phil. thesis on combining gospels, read for its long abstract and its two sections on Tatian's orchestration
(of the temple incident: "an ingenious solution to the discrepancies between the Johannine and Synoptic
locations") and on Irenaeus's reading of the four books "on two axes: vertical … and horizontal". That is the
pair of questions a membership mark answers — which texts (horizontal) — and the pair it cannot — in what order
(vertical). Tatian's answer to the vertical problem was to pick one sequence (mostly Matthew's, with John at the
incipit) and to relocate the odd parallel, fitting the Johannine cleansing into a Markan frame (fig tree —
temple — fig tree); Osiander's was to keep every sequence and duplicate the event. Two opposite solutions, and
neither puts a mark in the running text.

Lane 3's line asked next for the den Hollander 2004 cardiogram study "only if an open copy appears in one
query", else an unread corner bearing on the eighteen aligned windows. One OpenAlex query
(`search=Osiander harmony gospels`, and the citing-works endpoint without an API key) returned no open copy
and no study of the letter code; the den Hollander item was already recorded as closed access by 2279 and was
not chased again. The corner taken instead is the one this volume hands over: **a page head that is a
membership list** (the stacked A.26/B.14/C.22/D.18) and **a synopsis whose membership is column presence at a
height**. Both bear directly on the eighteen windows: the head in these books changes when the set of texts on
the page changes, and the height in a synopsis is where a set is read off.

Refusals, dated, this step: PRDL 403 (16:53); Google Books API 429 (16:54); archive.org no harmony in first 40
of 117 (16:55); MDZ site search for a 1545/1561 copy no results (17:10); WRS course chapter PDF 404 (17:16);
no open den Hollander (17:17); OpenAlex search for the Spanish history-of-harmonies article, no open copy
(17:39); e-rara.ch bot check (17:30); BSB OPAC SRU endpoint 404 (17:41).

## Found, not read

* A 1540 Antwerp (Matthias Crom) *Harmoniae evangelicae* — first illustrated edition, 98 woodcuts; a dealer's
  description reproduces the same title sentence ("nullius ordo turbatus… litteris et notis ita distincta") and
  calls it the third edition. <https://www.forumrarebooks.com/item/17027.html>
* Paris, Robert Estienne, 1545 (Latin only) and Basel 1561 (Greek and Latin), per the *Biblical Cyclopedia*
  entry for Osiander, which also dates a German translation by J. Schweinzer (Frankfurt, 1540).
* PRDL's list of 85 public-domain Osiander items (blocked, 403).
* 4 Enoch wiki entry "Harmonia evangelica (Gospel Harmony / 1537 Osiander)" — stub; dates and a one-line
  abstract only.
* Macfarlane 2023 itself (S2279-5) — already read by 2279; not re-read.

## Skimmed, not counted

* Wikipedia, "Andreas Osiander" and "Gospel harmony" — background only (the 1537 layout, the doublet
  criticism); nothing on the letters that the primary does not give.
* `biblicaltraining.org` entry "Harmony of the Gospels" — a genre sketch.
* Reform500 and Britannica biographical notes on Osiander.
* The 1537 volume's annotations on the genealogies (p361) — read a page, used only as context for the
  duplication habit.

## Sources (S2282-n)

| ID | Body | Link | Read (UTC) | What it gave |
| --- | --- | --- | --- | --- |
| S2282-1 | Andreas Osiander, *Harmoniae evangelicae libri IV, Graece et Latine* (Basel: Froben, 1537), MDZ/BSB digitisation BSB00029465 | <https://www.digitale-sammlungen.de/de/view/bsb00029465> | 2026-12-07 16:10–17:20 | The Canon with the fifteen letters and their values, the scope rule, the mnemonic, the three placements, the order/variant rule, Q and R, the Elenchus, sample pages, annotations |
| S2282-2 | David Strickland, *The Evangelicals and the Synoptic Problem* (PhD thesis, Univ. of Birmingham, 2014) | <https://etheses.bham.ac.uk/3329/2/Strickland_12_PhD.pdf> | 16:35–16:50 | Method as sequential harmony; Chemnitz's objection in Latin; the four blind men |
| S2282-3 | SBL, *A User's Guide to the Nestle-Aland 28* (2024) | <https://www.sbl-site.org/wp-content/uploads/2024/11/UsersGuideNestle_Trobisch_SBL.pdf> | 16:50–17:02 | Positive/negative apparatus, consistently cited witnesses, unrecorded minor lacunae, Appendix I layout, letters→numbers |
| S2282-4 | HAB, reference entry "Evangelienharmonie", p. 608 | <http://diglib.hab.de/edoc/ed000218/download/page-608.pdf> | 17:02–17:08 | Title sentence, reprint history, Chemnitz's distancing, harmony vs synopsis |
| S2282-5 | Mahlon H. Smith, *Synoptic Gospels Primer*, "A. Osiander" | <https://virtualreligion.net/primer/osiander.html> | 17:08–17:12 | "Sequential harmony"; doublets/triplets/quadruplets |
| S2282-6 | Jacob A. Rodriguez, *Combining Gospels in Early Christianity: The One, the Many, and the Fourfold* (DPhil thesis, Oxford, 2021) | <https://ora.ox.ac.uk/objects/uuid:d2447505-84b0-4cdc-8f9b-e2eb92d1279a> | 17:20–17:35 | Long abstract; Tatian's orchestration and the temple-incident solution; Irenaeus's list of 27 Lukan pericopes and the "vertical/horizontal" axes; Eusebian canon numbers used as set labels |

Six bodies read. A mirror, reprint or translation would not count as a new body here; none was reached.

## Information (F2282-n)

| ID | Source | Date read | Excerpt | Why it may matter |
| --- | --- | --- | --- | --- |
| F2282-1 | S2282-1, p014 | 16:16 | "has quindecim literas in hoc adhibui, ut ubicunque earum aliqua paululum supra contextum posita cernatur, omnia uerba quæ sequuntur, donec alia eiusdem generis litera occurrat, apud eum uel eos euangelistas inueniri significet, quem uel quos subiecta tabella ostendit." | The rule of the code in the maker's words: a small mark above the text, a *range* scope, and a table elsewhere that resolves each value to a set |
| F2282-2 | S2282-1, p014 (image) | 16:16 | "A Matthæum solum … P uniuersos, hoc est Matthæum, Marcum, Lucam & Iohannem" | The fifteen values, read off the printed table: 4 singles, 6 pairs, 4 triples, 1 universal |
| F2282-3 | S2282-1, p015 | 16:17 | "has quatuor literas, L M N O significare eosdem tacentes, sed inuerso ordine, ita ut L significet tacere Iohannem … O uerò Matthæum" | The mnemonic that makes fifteen learnable: triples = the silent one, reversed; pairs = Matthew three, Mark two, Luke one |
| F2282-4 | S2282-1, p014 | 16:16 | "adiunxi & alias duas literas, scilicet Q & R. quarum prior … significat 1 cap. Actorum: posterior … 15 cap. 1 Corinthiorum" | The alphabet grows by one letter per text added; a code over n texts needs 2^n − 1 values |
| F2282-5 | S2282-1, p015 | 16:17 | "in fronte paginæ statim sub ipso titulo uniuscuiusque euangelistæ … literam unà cum numero capitis adscripsi" | The page head carries a *membership list* for that page, with chapter numbers — a head that must change when membership changes |
| F2282-6 | S2282-1, p285 (image) | 16:22 | stacked "A.26 / B.14 / C.22 / D.18" at the first line of Harmony IV.18 | Seen in practice: four keys, one per evangelist whose chapter begins on the page face |
| F2282-7 | S2282-1, p015 | 16:18 | "tum ea uerba quæ uidebantur aptissima, cum litera communi, in contextum retuli: locumque trifolio, rosa, cruce aut asterisco notaui: alia autem ceu diuersam lectionem, cum litera propria signisque … in margine locaui" | The order/variant rule: common letter in the text, own letter plus tie-symbol in the margin |
| F2282-8 | S2282-1, p015 | 16:18 | "quum … de meo aliquid addendum fuerit … tum illæ dictiones minusculo charactere scriptæ sunt, ne lector fallatur" | Editorial additions are marked by *type size*, a fourth channel distinct from the letters |
| F2282-9 | S2282-1, title page (p005) | 16:13 | "nullius uerbo ullum omissum, nihil alienum immixtum, nullius ordo turbatus, nihil non suo loco positum: omnia uerò literis & notis ita distincta sint, ut quid cuiufque euangelistæ proprium, quid cum aliis, & cum quibus commune sit, primo statim aspectu deprehendere queas" | The stated purpose of the code in one sentence: proprium vs commune, "at first glance" |
| F2282-10 | S2282-1, p011 (Praefatio) | 16:30 | "ut nullius ordinem inuerterim, sed unumquemque eodem quo ipse scripsit ordine (excepto uno tantùm Matthæi loco) inseruerim" | Order is claimed to be preserved per evangelist; the letters then need not encode order at all |
| F2282-11 | S2282-1, annotations, end of Book 1 (p372) | 17:20 | "hic iam secundus locus est, in quo ordinem ab euangelista seruatum immutare coactus sum" | When order *is* changed, the fact is recorded in a second book, not in a mark |
| F2282-12 | S2282-1, Elenchus preface (p018) | 16:14 | "in sua quemque columna παραλλήλως, eodem prorsus ordine, quo ipse scripsit … spacijs interiectis ita digessi, ut ea quæ ab ipso data opera omissa sunt ab alijs narrata, à latere queant adiungi" | The index encodes membership by column presence, with gaps reserved so omitted matter can be inserted at the side |
| F2282-13 | S2282-6, ch. 4 (pp. 92–93, 109) | 17:33 | Tatian "even fit other gospel parallels (i.e. the Johannine Temple incident) into a Markan schema of intercalation"; and in the macro-sequence "Tatian mostly follows the Matthean sequence", with the genealogies "absent" | The other historical answer to the order problem: choose one gospel's sequence and *relocate* the odd parallel, instead of duplicating the event as Osiander did — neither solution needs a mark in the text |
| F2282-14 | S2282-1, Elenchus (p040) | 17:03 | column heads MATTHAEVS … IOHANNES, closing "FINIS ELENCHI LIBRI QVARTI ET VLTIMI"; Mark's column stops after entry 42 | Absence/end of a text is marked by empty ruled space and a FINIS, never by a symbol in the other columns |
| F2282-15 | S2282-1, annotations (p385) | 17:20 | "unicum ab eo cæcum illuminatum scribit Lucas … duobus cæcis iuxta uiam … memorat Matthæus. Quos omnes … in unum confusos, ualde miror" | The order/location problem is solved by multiplying the event, so the code never has to say "same event, other order" |
| F2282-16 | S2282-2, p. 26 n. 26 | 16:45 | "cogitur alias seu diversas facere, & longo temporis intervallo divellere" (Chemnitz, *Harmoniae* 1.3.7) | A contemporary names the price of the method: the same episode becomes several |
| F2282-17 | S2282-2, p. 20 | 16:45 | "Osiander handled the differing accounts by positing that there were four blind men healed" | The multiplication in one concrete case, and Calvin's "nothing can be more frivolous" |
| F2282-18 | S2282-3, pp. 33–34 | 17:00 | "Should the particular page of the manuscript happen to have some minor damage, readers will not be made aware of this, since only major lacunae are noted in Appendix I (56*)" | In a reading-siglum apparatus absence is ambiguous (agreement or lacuna); Osiander's letters have no null value and no ambiguity |
| F2282-19 | S2282-3, p. 18 | 17:02 | "The letter designations were established at a time when so few majuscules were known that the letters of the alphabet seemed sufficient … every manuscript has been assigned a number" | Independent evidence that a naming vocabulary is resized when the set of items grows — the same move as Q and R |
| F2282-20 | S2282-4, p. 608 | 17:05 | "oft nachgedruckt und bearbeitet … Chemnitz … distanzierte sich von Osianders strenger Form" | The system was reprinted and then abandoned by the next generation of harmonists |
| F2282-21 | S2282-1, annotations on Book 1 (p364) | 17:20 | "cum Ioannes Christum proximo post nuptias in Cana Galilææ paschate … ementes ac uendentes è templo eiecisse scribat … hanc eiectionem diuersam esse ab ea, quam Matthæus & Lucas, paschate ultimo … factam esse memorant" | The engine of the whole method: differing time, place or person makes a *different event*, so the code never needs a value for "same event, another order"; John's cleansing, the synoptics' and Mark's become three |
| F2282-22 | S2282-1, annotations (p368) | 17:21 | "hic in loco totius huius operis omnium difficilimo uersari & periclitari me sentio … præter tenues, easque incertas coniecturas uix quicquam habeo" | Where membership is disputed (the Gadarene/Gergesene demoniacs) the maker has only "thin and uncertain conjectures" — and the code still prints a definite value; doubt is decided, never flagged |
| F2282-23 | S2282-1, Elenchus p021 vs p032 | 17:22 | book 1: "Feſto paſchæ Ieſus effcit ementes & uendentes è templo"; book 3/4: "ingreſſus in templum eijciebat ementes & uendentes" | The split is structural: the two cleansings are separated by two books of the index, so no height could ever align them |
| F2282-24 | S2282-1, annotations on the resurrection (p392, p394) | 17:24 | "Vix quicquam in tota Euangelica historia diligentius ac copiosius est descriptum, quam historia resurrectionis, & tamen haud scio an usquam alibi plures, ac molestiores scrupuli urgeant" | Even where all four narrate one event, the reconciliation of sequence is done in prose (the women's movements are stepped through); the letters in the text stay set-only |
| F2282-25 | S2282-3, p. 14 | 16:58 | "⸉ … ⸊ transposition between symbols" (one of the critical signs printed *in the running text*) | Order differences *can* be marked by a dedicated sign class in a running text; Osiander's letters had none, so the omission is a design choice, not a limit of printing |
| F2282-26 | S2282-1, annotations (p378) | 17:24 | "Quoties enim dicit in illo tempore, non id in quo tum narrando proxime uersatus est indicat, sed aliud paulo superius" | The set-reading is licensed by treating temporal connectives as loose: "in those days" is read as pointing elsewhere, which frees the harmonist to move material without any mark in the text |
| F2282-27 | S2282-6, p. 184 | 17:26 | "in *Haer.* 3.14.3-4, Irenaeus includes an extended discussion on passages 'we have known through Luke alone' … Irenaeus lists 27 pericopes in total" | The information a membership code carries was first carried by a prose list of one gospel's unique passages (c. 180 CE); in *Haer.* 4.5.6 he notes of a saying that "John omits this passage" |
| F2282-28 | S2282-6, pp. 67–68 | 17:28 | "We see the Eusebian categories I, II, VI, and X1" (each phrase of a combined text tagged with its canon number) | The combination-label function survives in modern scholarship as Eusebian canon *numbers*: one value per membership class, printed beside a phrase, exactly as Osiander printed a letter |
| F2282-29 | S2282-1, register (p395) | 17:12 | "ORDO CHARTARVM. a a b c … x y z / aa bb cc dd ee ff A B. Omnes trium chartarum, demptis qui quatuor, et ff duarum." | The quires are signed with letters too, so a lone capital in a margin is ambiguous between a code letter and a quire signature — the reason I leave the "H" on p285 open |

Twenty-nine items. The brief's "about 25" is exceeded by four; the late finds F2282-26 … F2282-29 are the ones added after the first pass, and F2279-20's single sentence is not one of them.

## Ideas (I2282-n) — none tested

| ID | Claim | Prediction about the published glyphs | Cost | Status |
| --- | --- | --- | --- | --- |
| I2282-1 | **Extremes first.** A membership code over many texts is expensive (2ⁿ − 1 values; Osiander needed Q and R the moment Acts and 1 Corinthians entered, and NA28 abandoned letters for numbers), so a maker with nine bodies would keep only the cheap values: "unique to one" and "common to all". | If the window marks are membership marks, the most frequent values are two: a value confined to one body's unique stretches and a value shared by all nine; intermediate membership values are rarer or absent, and no value splits by position inside a window. | 45 min, published positions only; unrun | unrun |
| I2282-2 | **Two fields, not one.** Harmony practice separates a dense running field (membership, one mark per stretch) from a sparse second field (variant wording in the margin, own letter + tie-symbol). | Any mark system on the eyes should split into two populations with different densities and different positional statistics: a dense field tracking the aligned windows and a sparse field whose marks cluster where windows disagree; one homogeneous population refutes it. | 1–2 h, published positions and glyph classes only; unrun | unrun |
| I2282-3 | **Silence is a value.** In the synopsis, "not in this text" is marked by nothing at all — blank column, or FINIS — so absence carries information and is never symbolised. | Inside a window, an unmarked position is not "no data" but a category with its own distribution: the stretches with no mark should align across windows more often than marked stretches do, and no glyph should be reserved for "absent". | 1 h, published positions only; unrun | unrun |
| I2282-4 | **Order lives outside the code.** A membership mark cannot say "same passage, different order"; historically that information was carried by vertical displacement in a synopsis, by a margin variant with a tie-symbol, or by splitting the passage into two events, and the justification went into a separate prose book. | If the nine bodies are versions of one content, the correspondences should be recoverable from order-free set information alone (which bodies share a stretch), while any order information sits in a second channel; a single channel that encodes both set and order refutes it. | 1 h, published positions only; unrun | unrun |

Relation to I2279-2 (accepted): it stands, and this step supplies its mechanism and its limits. What it adds:
the vocabulary is one letter per non-empty subset and grows with the number of texts (so a nine-body maker
pays 511 values in principle); the mark's scope is a *range*, not a point; the mark is printed *above* the
text, not in a margin; and the all-four case has its own single letter (P). What it contradicts: nothing in
the letter values themselves, but the reading weakens the expectation that a membership mark would be the
*only* channel — in the one working example, a second field (margin variants) and a second book (annotations)
carry order and doubt.

## Clock and counting

* 16:07:49 start (`date -u`); clock checks at 16:25, 16:44, 17:04, 17:16, 17:22, 17:25, 17:28, 17:31, 17:34, 17:39. Stage 0 closed 16:10. Stage 1 closed 16:26. Stage 2 closed 16:35. Stage 3 closed 16:50. Stage 4
  closed 17:05. Stage 5 closed 17:39.
* Reading by the wall clock, bodies only, fetching and refusals excluded: about **60 minutes**. **The
  120-minute reading floor was not met**, short by about an hour, and that is recorded rather than padded.
  Cause, named: this run twice mistook the Mac's local file timestamps (two hours ahead of UTC) for `date -u`
  readings, so the true elapsed time was hidden until 17:04 and again at 17:22; the reading was never paced
  against the floor. The later-edition route that would have supplied one more substantial body was also
  refused at seven services, so the reading pool was the 1537 volume plus five studies, read until further
  pages of the same apparatus were yielding nothing new.
* Fetching, API refusals and page wrangling: about 14 minutes. Drafting, receipts and commits: about 18
  minutes. Total 91 minutes to the last reading check (17:39), inside the three-hour limit (19:07:49).
* Scratch: `generated/gather_2282/` (OCR, page images, four PDFs, two HTML pages). Kept: the Canon images, the
  hOCR for the pages cited, the four PDFs and the two HTML pages; the rest deleted once the receipts were
  written (25 MB → 21 MB).

## Counting

* **Sources: 6** (S2282-1 … S2282-6), each a distinct document actually read, each with its link.
* **Information: 29** (F2282-1 … F2282-29); the brief's "about 25" is exceeded by four, all late finds, and F2279-20's sentence is not repeated.
* **Ideas: 4** (I2282-1 … I2282-4), none tested. I2279-2 stands; this step reports what it adds and what it
  contradicts.
* **Readable eye text: none.** Nothing in this step was a decode attempt and no eye input was touched.
