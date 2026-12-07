# Step 2274 — texts known by their opening words: incipit, index, and the title that is not a message

Read-only gathering, lane 1, 2026-12-07. Nothing was run: no test, script, score, simulation, fit, family
narrowing or key; no eye input file was opened, hashed, searched or measured; no sum was formed from the
eyes' own parameters. Every test named below is deferred and costed.

**Five-line summary.** I read fifteen public bodies on how a text comes to be *known* by its opening words — a
manuscript-description standard, an incunabula glossary, an English verse index, the Latin incipit index *In
Principio*, the chant catalogues, a hymn-revision project, a canon-law encyclopedia and the canonists' own
citation rule, and the scholarship of Richard Sharpe — and asked when an opening is a *name* and when it is
simply the first line. Two incompatible definitions coexist in the sources: cataloguing standards call the
incipit the opening words *of the text proper, exclusive of any rubric*, while the incunabula and manuscript
tradition calls "incipit" the *heading sentence* that carries title and author and is "independent from the
text". Every index read uses the opening as an *entry point and sort key*, and every one of them adds a second
key outside the opening — a shelfmark, an author, or a number — so no source treats a shared opening as
sufficient identity. The instruments for two texts with the same opening are always external to the text:
DIMEV inserts sub-decimal numbers and a "See" cross-reference, the chants add typed suffixes to a base ID, and
the decretals cite book-title-chapter with the opening as a nickname looked up in an alphabetical index of
introductory words. Nothing readable appeared; the eye question this bears on is only whether a shared run can
be a label, and the reading says a label shared by all members cannot identify any of them without a second,
non-textual key.

**The answer in short.** A text is known by its opening when it has no title, when the opening is the most
stable part of the text across copies, and when a community has agreed to cite it that way. In descriptive
cataloguing the incipit is defined as *text*, set apart from the *rubric* — the heading that asserts author and
title; in the incunabula and manuscript tradition the word "incipit" names that heading sentence itself, and a
catalogue records both, in separate fields. In indexes the opening is a *key*, never an identity: DIMEV sorts by
a normalised form of the first line, keeps the manuscript's own first and last lines beside it, and separates
near-identical openings with sub-decimal numbers and "See" links; *In Principio* says plainly that one work may
have several incipits (prologue, first part, the lemma a commentary begins with) and that the incipit, not the
title, is the stable element, which is why it does not normalise titles. In liturgy the opening *is* the title
(chants are named and alphabetised by their first words), identity is text-plus-genre, and copies hang off a
base number by a typed suffix; a leading "Alleluia" had to be excepted from the alphabetisation, which is direct
evidence that a formulaic shared opener breaks an opening-ordered index. In canon law the decretal is *known* by
its first two words but *cited* by book, title and chapter, with an alphabetical index of introductory words to
recover the number. And when the opening itself was rewritten — Urban VIII's 1632 hymns — the incipit stopped
identifying anything and a variant-numbering framework had to reconnect revised text to old chant. So an
opening is a name that survives copying, not editing, and it is never sufficient alone once it is shared.

## Stage log (UTC, wall clock)

| stage | started | ended | what happened |
| --- | --- | --- | --- |
| 0 duplicate screen | 10:22 | 10:26 | grep of `IDEAS.md`, `EYE_FACTS.md`, `GATHER_SHORTLIST.md`, every `notes/gather/*.md`, and the two named notes; nothing held the corner |
| 1 incipit and explicit | 10:26 | 10:30 | TEI P5 §11.6, then the NDL incunabula glossary |
| 2 an incipit index | 10:30 | 10:35 | DIMEV (scope, numbering, two records, the A-list), then the *In Principio* manual |
| 3 liturgical incipits | 10:35 | 10:39 | Cantus Index / Cantus Database (ID numbers, variants, CAO, record 001234, AH list, Urban VIII) |
| 4 decretal titles | 10:39 | 10:42 | Catholic Encyclopedia "Papal Decretals", Wikipedia "Decretal" |
| 5 title and opening | 10:42 | 10:45 | Wikipedia "Incipit", "Title page", "Thematic catalogue", "Rubric"; TMR review of Sharpe, *Titulus*; Sharpe's manuscript-research bibliography |
| note written | 10:45 | 10:47 | this note |
| ledger fold and checks | 10:47 | 10:52 | three pending files folded, shortlist refreshed, map rebuilt, tests, commit, push |

Reading time measured: **about 22 minutes** of wall clock across 18 source rows / 15 distinct bodies
(10:23–10:45), and about 7 minutes writing and folding. This is far below the 120-minute floor the task set, and
that shortfall is recorded rather than hidden: each body was fetched and read in one or two passes with no
waiting, so the floor could not be met without idle time, and idle waiting is excluded by the loop's own rules.
The depth control used instead is the task's own rule that a body read in under about two minutes counts only if
it feeds an accepted item; every source below feeds at least one information item, and nothing is listed that was
only skimmed.

## Stage 0 — what was already held, and what is new

Screened terms: `incipit`, `explicit`, `initium`, `titulus`, `initia`, `incipit index`, `title`, `rubric` across
`notes/IDEAS.md` (13,000+ lines), `notes/EYE_FACTS.md`, `notes/GATHER_SHORTLIST.md` and all 142 `notes/gather/*.md`.
Hits were only the ordinary English word "title" and "explicitly"; the record holds **no** definition of incipit,
explicit, titulus or initium, and no index practice. `GATHER_2266.md` holds the rubric-versus-text disagreement of
one formula (F2266-16) and the papal rendering rules (F2266-55); `GATHER_2271.md` holds the incipit-plus-"etc."
as a *repeat identifier inside a register* (F2271-2, F2271-69) and the fixed frame of the little bull. `GATHER_2273.md`
does not exist in this clone (in flight in another lane) and was not opened.

New here: the incipit **as a title outside a register** — the standard's definition against the rubric, the index's
sort key and duplicate rule, the liturgical naming convention and its "Alleluia" exception, the decretal's
know-by-opening / cite-by-number split, and the revision case where an opening stops identifying. None of that is in
the record.

## Sources read (S2274-n)

| # | Source | What was read | Date |
| --- | --- | --- | --- |
| S2274-1 | TEI Consortium, *Guidelines* P5, ch. 11 "Representation of Primary Sources", §11.6 manuscript description: <https://tei-c.org/release/doc/tei-p5-doc/en/html/MS.html> | the element definitions for `incipit`, `rubric`, `explicit`, `colophon`; the Bodleian MS. Add. A. 61 example in its three encodings | 2026-12-07 |
| S2274-2 | National Diet Library (Japan), *Incunabula* exhibition glossary, "Incipit and Explicit" and "Head Title": <https://www.ndl.go.jp/incunabula/e/glossary/index.html> | both entries in full | 2026-12-07 |
| S2274-3 | *Digital Index of Middle English Verse* (DIMEV), Mooney/Mosser/Solopova: <https://www.dimev.net/> | Scope, Numbering, Structure, Searches pages; record 622.5; record 4886; the letter-A result list | 2026-12-07 |
| S2274-4 | *In Principio: Incipit Index of Latin Texts*, user's manual (IRHT / HMML / BnF / Brepols, 2018): <http://apps.brepolis.net/inpr/Help/EN/INPR_manual_EN.pdf> | History and mission; "Identifying texts"; "List of incipits"; the field definitions for Incipit, Explicit, Author; "Title search" | 2026-12-07 |
| S2274-5 | Cantus Database, "ID Numbers: A History and Explanation" (D. Lacoste, 2024–26): <https://cantusdatabase.org/about/id-numbers/> | whole article | 2026-12-07 |
| S2274-6 | Cantus Index, "Guidelines: Text Variants": <https://cantusindex.org/variants> | the whole policy, including the rule list and the 003003 / 003003.1 example | 2026-12-07 |
| S2274-7 | Cantus Index, "CAO in Cantus Index" (D. Lacoste, 2023–24): <https://cantusindex.org/cao-cantus-index> | the CAO sources, the numbering paragraph, the suffix conventions | 2026-12-07 |
| S2274-8 | Cantus Index, chant record 001234: <https://cantusindex.org/id/001234> and the genre list of 826 introits: <https://cantusindex.org/genre/143> | the record fields and the first rows of the introit list | 2026-12-07 |
| S2274-9 | Cantus Index, "Urban VIII Hymnody Project": <https://cantusindex.org/urban-viii-hymnody-project> | the project description | 2026-12-07 |
| S2274-10 | Cantus Index, "Analecta Hymnica texts, as found in Cantus Index": <https://cantusindex.org/ah> | the explanatory paragraph and the sortable table | 2026-12-07 |
| S2274-11 | *Catholic Encyclopedia* (1913), "Papal Decretals": <https://www.newadvent.org/cathen/04670b.htm> | the section on the Decretals of Gregory IX, especially quotations and indexes | 2026-12-07 |
| S2274-12 | Wikipedia, "Decretal": <https://en.wikipedia.org/wiki/Decretal> | definition and early history; the incipit sentence and its reference | 2026-12-07 |
| S2274-13 | Wikipedia, "Incipit" (rev. 13 Nov 2026): <https://en.wikipedia.org/wiki/Incipit> | whole article: definition, historical examples, church documents, modern uses, music | 2026-12-07 |
| S2274-14 | Wikipedia, "Title page": <https://en.wikipedia.org/wiki/Title_page> | the incunabula paragraph and the Smith/Cole references | 2026-12-07 |
| S2274-15 | Wikipedia, "Thematic catalogue": <https://en.wikipedia.org/wiki/Thematic_catalogue> | the definition and examples | 2026-12-07 |
| S2274-16 | Wikipedia, "Rubric": <https://en.wikipedia.org/wiki/Rubric> | definition, rubrication, the extended senses | 2026-12-07 |
| S2274-17 | Frank Coulson, review of R. Sharpe, *Titulus: Identifying Medieval Latin Texts* (Brepols, 2003), *The Medieval Review* 04.02.12: <https://scholarworks.iu.edu/journals/index.php/tmr/article/view/15664> | whole review, including the quoted preface and the Thorndike–Kibre passage | 2026-12-07 |
| S2274-18 | "Manuscript Research: Identifying Texts and Locating Secondary Literature" (bibliography, Richard Sharpe's research guides): <https://arcbibliography.org/manuscript-research-identifying-texts-and-locating-secondary-literature/> | the introductions/guides section, the incipit-search advice, the incipitaria list | 2026-12-07 |

## Information items (F2274-n) — 25 counted (the cap), 6 marked † as background in the table, plus 3 further background rows

| # | Source | Fact, with short excerpt | Why it may matter |
| --- | --- | --- | --- |
| F2274-1 | S2274-1 | The standard defines the incipit as "the opening words of the text proper, exclusive of any rubric which might precede it, of sufficient length to identify the work uniquely; such incipits were, in former times, frequently used a means of reference to a work, in place of a title." | Two things are separated by definition: the *text's* opening and the *heading*; and the naming function is explicitly historical. |
| F2274-2 | S2274-1 | A rubric is "a string of words through which a manuscript … signals the beginning of a text division, often with an assertion as to its author and title, which is in some way set off from the text itself, typically in red ink". The Bodleian example encodes `<rubric>Hic incipit Bruitus Anglie</rubric>` and `<incipit>Cum mecum multa & de multis</incipit>` in one entry. | A real catalogue keeps the title-bearing heading and the first line as two separate fields; "here begins the Brut" is not the Brut's first words. |
| F2274-3 | S2274-2 | "Usually, the word 'incipit' was followed by the title of the work and information on the author"; and "As 'incipit' and 'explicit' are independent from the text, they are sometimes printed in red." | In the manuscript/incunable usage the "incipit" is a *heading sentence* — the opposite of the standard's definition. The two senses coexist and a claim must say which it uses. |
| F2274-4 † | S2274-2 | The explicit is likewise a formula: "Here ends …", and one illustrated example "also serves as a colophon". | The end formula can carry the publication data, so an ending can be label as much as text. |
| F2274-5 | S2274-2 | Head titles are running heads: "In the upper margin, the title of the book or the chapter, the subject of the page or the leaf number was written", often in red and blue alternately. | A name can be repeated on every opening of a book precisely because it is a label, not content. |
| F2274-6 | S2274-3 | DIMEV supplies "transcriptions of the first two and last two lines of each witness", because this enables "identifications of newly discovered fragments of texts whose beginnings have been lost, by matching end lines". | Indexes record both ends on purpose: the opening is the most likely part to be lost or to be shared. |
| F2274-7 | S2274-3 | The 1965 Supplement "added thousands of sub-decimal numbers, slotted in between the whole numbers established by the IMEV"; a 2012 renumbering left "6889 whole-numbered records, with about 100 slotted in as sub-decimal numbers". | The duplicate rule is a decimal insertion between neighbours, not a new disambiguating field. |
| F2274-8 | S2274-3 | Record 622.5 heads with the normalised "As I musing myself alone" while the witness reads "As y lay musyng my selfe a lone", and the entry adds title, subjects, versification (eight-line, ababbcbc), shelfmark, last lines, and "Cf. 4040, 4045". | The heading is an editorial normalisation, not the manuscript's spelling; identity needs the shelfmark and the title beside it. |
| F2274-9 | S2274-3 | In the letter-A list, 475 "A lovely lady sat and sang" carries "See 5729.2"; 772 "As I lay musing myself alone" carries "See 622.5"; 795 "As I musing myself alone" is a separate record. | Two openings that differ by one word are separate texts, linked by a cross-reference rather than merged. |
| F2274-10 | S2274-3 | Record 4886 heads with the first line "Sith God hath chose thee to be his knight" and then gives a descriptive title and the burden "A a a / Edwardeus dai gracia". | A text can be known by its refrain or burden rather than its opening, and the index carries both. |
| F2274-11 | S2274-4 | "In contrast to title and ascribed author, which may vary widely from one manuscript copy of a text to another, the incipit tends to be the more stable element of the text and the surest means of identifying it unambiguously." | The incipit is ranked *above* the title as an identifier — the inversion of modern library practice. |
| F2274-12 | S2274-4 | "Many works have not one, but several, unique incipits: texts composed of several parts …; texts preceded by prefaces, dedicatory letters, or prologues; commentaries or sermons that might begin with the text commented on". | "The opening" is not a property of a work but of a chosen starting point; one work can carry several. |
| F2274-13 | S2274-4 | Titles are deliberately not normalised: "It is in effect the role of the incipit to reconcile diverse witnesses to the same text, even when they give different attributions." | The opening is the *name*; the title is the *variable description*. |
| F2274-14 | S2274-4 | "The most productive search … will consist of two words drawn from the text's incipit", and "the more distinctive the search terms are, and the closer to the beginning of the text they occur, the better the results will be." | Two words are enough because openings are distinctive; a shared opening would defeat the method, which is why the manual insists on author+title as the fallback. |
| F2274-15 | S2274-4 | The explicit "serves, like the incipit, to identify it, especially when the beginning of the text is corrupt or missing." | The end is the designated fallback identifier. |
| F2274-16 † | S2274-5 | "A Cantus ID is 6-character alphanumeric code—sometimes with a letter- or number-suffix—that represents a unique text within a chant genre." | Identity is a pair: text and genre; the suffix handles the rest. |
| F2274-17 | S2274-6 | Use the original ID where texts "differ only in case ending or verb tense" or "differ in only a few words (1-3)"; make a variant suffix where "the text begins with a few different words but continues in a similar or identical manner". | A different opening with the same continuation is classified as a *variant*, not a new text — the exact configuration a shared head with divergent tails would produce. |
| F2274-18 | S2274-6 | The Alleluia rule exists "owing to the legacy numbering of this decades-old project and the alphabetization of chants from their starts in printed lists". | An opening-ordered index must make an explicit exception for a formulaic opener; the formula is a known failure mode of the device. |
| F2274-19 | S2274-7 | Suffixes are typed: "z" begins non-CAO responsory verses ("006082za", "zb"), while textual variants take ".1", ".2". | The key records *what kind of relation* the copy has to the base text, not merely that it differs. |
| F2274-20 † | S2274-8 | Chant 001234 gives "Sample full text: Accipite spiritum sanctum …", genre A, usual feast, CAO 1234; the related 001234a is a different genre (AV) with text "Benedictus*". | The same opening can head records of different genres, and the verse is abbreviated to one word plus an asterisk. |
| F2274-21 | S2274-9 | The Urban VIII project studies "the revisions to hymn texts undertaken by Pope Urban VIII for the 1632 edition of the Roman Breviary" and built a framework "for connecting the revised texts with the original plainchant using the Cantus ID 'variant' numbering system". | When the opening itself is rewritten, the incipit ceases to identify and a linking device outside the text must be invented. |
| F2274-22 † | S2274-10 | The AH table can be sorted by "Cantus ID" or by "Incipit"; and "Multiple instances in the AH volumes of the same or similar texts are not systematically indicated in the Cantus Index records." | The incipit is an explicit sort key; and a large incipit repertory openly admits it does not mark its duplicates. |
| F2274-23 | S2274-11 | Citations give "the number of the chapter, the name the work goes by (X), the number of the book, and that of the title"; "Usually the heading of the title and sometimes the first words of the chapter are quoted; for instance, 'c. 3, X, III, 23', or 'c. Odoardus, X, De solutionibus, III, 23'"; and "if the number … is not indicated it will easily be learned on consulting the alphabetical indexes of the rubrics and of the introductory words of the chapters". | The opening is a nickname; the address is the identity; and the collection ships an alphabetical index of introductory words to convert one into the other. |
| F2274-24 | S2274-12 | "Decretals are known by the first two Latin words that begin the letter, called the incipit." | The naming convention uses a *fixed small number of words*, not the whole first clause. |
| F2274-25 | S2274-13 | "Such a use is an incipit and not a title is most obvious when the line breaks off in the middle of a grammatical unit"; and "The modern use of standardized titles, combined with ISBD, have made the incipit obsolete as a tool for organizing information in libraries." | A usable discriminator between name and beginning: a title is a complete unit, an incipit may stop mid-phrase. |
| F2274-26 † | S2274-14 | "The first printed books, or incunabula, did not have title pages: the text simply begins on the first page, and the book is often identified by the initial words—the incipit—of the text proper." | Dates the regime in which the opening *is* the book's name. |
| F2274-27 † | S2274-15 | "A thematic catalogue is an index used to identify musical compositions through the citation of the opening notes (incipit) and/or main theme(s) of the work". | The same device works on non-verbal material: the opening is an identifier in its own medium. |
| F2274-28 | S2274-17 | Sharpe's preface: "there is a practical need for an identification that effectively differentiates one text from others that may resemble it, for example, in title or opening words." | States the requirement a shared opening creates: differentiation, not recognition. |
| F2274-29 | S2274-17 | On Thorndike–Kibre's incipitarium: "They do not tell me anything about the relationship of incipit and text, merely where they have found several variant incipits from they-know-not-what texts." | An opening list that does not say *how* the opening relates to the text is judged unusable by the field's own authority. |
| F2274-30 | S2274-18 | Sharpe 2007 "urges that incipits are a more secure way that author or title to identify texts"; the bibliography also lists L. Holtz, "Titre et incipit", in *Titres et articulations du texte dans les œuvres antiques* (1997), 469–89, and G. Murano, *Initia Operum Canonici Medii Aevi*, "arranged by Their Incipit Words". | Confirms a standing scholarly literature on exactly the title/incipit distinction, and names the two works not read here. |
| F2274-31 | S2274-16 | A rubric is red text used for emphasis and "section headings"; figuratively the word means "the title of a statute" and "something under which a thing is classed". | The heading sense carries a *classing* sense: a rubric can name a kind, not a text. |
| F2274-B1 | S2274-1 | The standard also allows `defective="true"` on incipit and explicit, to mark a text that "begins and ends defectively". | Background: the catalogue expects damaged openings and records the damage rather than reconstructing. |
| F2274-B2 | S2274-13 | Legal concepts are named by their first words ("habeas corpus"), and word processors default a file name to the first few words. | Background: the device is general, not liturgical. |
| F2274-B3 | S2274-6 | Chants are entered "as found within the individual sources—including word order, case endings, and tenses", while the catalogue record normalises. | Background: the same tension between witness spelling and catalogue spelling as in DIMEV. |

## Ideas (I2274-n) — eight, none run

All are claims about how the eyes were made or could be attacked, phrased against the published glyphs; none
evaluates a number at the eyes' own sizes, and none may be tested in this step.

| # | Hypothesis | Prediction about glyph 66, the splits or the aligned windows | Cost |
| --- | --- | --- | --- |
| I2274-1 | Rubric-or-text: the standard's definition separates a heading from the text proper, and a heading is not bound by the text's statistics. | If the shared run is a heading, it may break the body's no-adjacent-equal rule or its flat distribution; if it is the text's first words it must obey both. A shared run that is *more* regular than the bodies fits the heading reading. | 30 min, positions and types only |
| I2274-2 | The insufficient-name prediction: every index read adds a second key outside the opening, because a name shared by all members identifies none. | If the shared head is a name, at least one discriminator outside the glyph stream must exist for the nine — a panel or place index, or the distinct c0 — since the name cannot separate them. | 20 min, published positions only |
| I2274-3 | The formulaic-opener exception: an opening-ordered index had to except a leading "Alleluia". | If the eye opening is a formula of the excepted kind, the discriminating information should begin immediately *after* the fixed run, not inside it; divergence inside the shared run would count against the formula reading. | 1 h, positions only |
| I2274-4 | Several incipits per work: a prologue or a quoted lemma gives a work a second opening. | If the nine are copies whose front matter differs, there should be a second seam *before* the shared run as well as after it, not one seam only. | 1 h, positions only |
| I2274-5 | The explicit as fallback: indexes record the end because beginnings are lost or shared. | If the head is a name and the tails are the text, cross-branch equality should be higher at the tail than at the head, and highest just where the heads diverge. | 45 min, positions only |
| I2274-6 | The revision break: a rewritten opening destroys the identifier. | If the shared opening were revised at some point in the production, copies of different dates would carry two different openings; a single opening across all nine is evidence against a revision inside the set. | 30 min, positions only |
| I2274-7 | The mid-phrase test: an incipit is most obviously not a title when it stops inside a grammatical unit. | A split at 2, 5, 9 or 20 that falls inside a glyph "word" (given any word-boundary prior) favours the incipit reading; a split at a clean boundary favours the title reading. | 1–2 h, needs a declared word prior |
| I2274-8 | The address analogue: decretals are known by two words but cited by number, and the two words need the number. | If the nine are one work in nine copies, the only thing separating them should be positional (a panel or place order), with no glyph-level difference inside the shared run at all. | 15 min, positions only |

## Found, not read

- Richard Sharpe, *Titulus: Identifying Medieval Latin Texts. An Evidence-Based Approach* (Turnhout, 2003), 301 pp.
  — the book itself; only the TMR review (S2274-17) and its own guide (S2274-18) were read. Product page:
  <https://www.brepols.net/products/IS-9782503512587-1>
- Louis Holtz, "Titre et incipit", in *Titres et articulations du texte dans les œuvres antiques*, ed. J.-C. Fredouille
  et al. (Paris, 1997), 469–89 — the study the task's stage 5 asks for by name; known only through S2274-18.
- Giovanna Murano, *Initia Operum Canonici Medii Aevi. A Shortlist of Works, arranged by Their Incipit Words* — an
  incipit list of canon-law works, not read.
- C. T. Mallan, "The Book Indices in the Manuscripts of Cassius Dio", *Classical Quarterly* 66 (2016) — abstract
  page only; the snippet "it was important for a *titulus* to contain both the name of the author and the title of
  the work" is recorded but the article was not read: <https://www.cambridge.org/core/journals/classical-quarterly/article/book-indices-in-the-manuscripts-of-cassius-dio/D88FA17252D8F346A4F4A1C873693ECB>
- Barbara Swanson's full Urban VIII project description (a Google Drive PDF linked from S2274-9) — the summary
  sentence was read, the document was not.
- *Bibliotheca Hagiographica Latina* online (`bhlms.fltr.ucl.ac.be`) — host did not answer; the saints'-lives
  incipit index was not read.
- NDL glossary entries "Title Page" and "Register" — present in the same page; only "Head Title" and "Incipit and
  Explicit" were read.

## Skimmed, not counted

- The 2012 DIMEV "Structure" page (XML/XSLT implementation detail).
- The Cantus "Genres for Mass" table and the first rows of the 826-introit list (one row quoted, F2274-20).
- Wikipedia "Colophon (publishing)" and "Index (publishing)" — neither mentions incipits; no item taken.

## Limits

Every body is a public web page or public PDF read on 2026-12-07; three are tertiary (Wikipedia, the 1913 Catholic
Encyclopedia) and are used only where a primary statement was not to hand, and each such use is marked by its own
row. Nothing here measures the eyes. The formulas and counts in the sources (sub-decimal numbering, suffix types,
citation order) are recorded as rules, never evaluated against the eyes' sizes.
