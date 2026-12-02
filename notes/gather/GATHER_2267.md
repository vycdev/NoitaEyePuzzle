# GATHER 2267 — How copies of one text agree: stemmatics, agreement blocks and correction

Lane 3, step 2267, 2026-12-02. Read-only gathering. No test, script, score, simulation, fit, family
narrowing or key was run; no eye input file was opened, hashed or searched; nothing was fitted to the
eyes. Reading window 20:57–21:50 UTC, with note-drafting and receipt-checking interleaved from 21:20;
closeout from 21:50 UTC. The 120-minute reading floor was **not met**: the measured window is about 53
minutes of reading and the shortfall is recorded here rather than rounded up (see Limits).

Five-line summary for a non-specialist:

1. This step asked how scholars who study hand-copied texts measure how much two copies agree, why
   agreement sometimes runs in long unbroken stretches, and how they tell a shared ancestor from
   coincidence or from a copy that was corrected against a second book.
2. The discipline measures agreement by counting *classes* of shared readings and then weighting each
   count by how easily that kind of change happens twice by accident: a reading that any scribe could
   hit on independently counts for little or nothing, and agreement in an "indicative error" counts for
   a lot.
3. The published numbers show that raw agreement is a poor guide: in one study of Chaucer's Wife of
   Bath's Prologue, 2,217 of 6,748 recorded variants were dropped as probably coincidental or borrowed,
   and five manuscripts that looked closely related turned out to share nothing but a habit of inserting
   the same punctuation mark.
4. Long blocks of agreement are real and are produced by identifiable causes: a copy made from two
   exemplars switches family at a point in the text (documented switches at a specific line in three
   traditions), and a copy of one exemplar drifts away from it slowly but then changes character at a
   change of hand in the exemplar.
5. Nothing was tested and no readable text appeared; every consequence for the eyes is written below as
   an unrun idea.

## Stage 0 — duplicate screen (passed)

**What a new body must add.** A source must say something checkable about how agreement between copies
is measured, how much of it is expected by chance, what makes it cluster into blocks, or how a corrected
or mixed copy is detected. A source that only restates "isomorphs exist" or "the messages share
openings" adds nothing.

`grep -ril` over `notes/`, before any edit:

| term | files | verdict |
| --- | --- | --- |
| `textual criticism` | **0** | new |
| `archetype` | **0** | new |
| `cladistic` | **0** | new |
| `Canterbury` | 2: `gather/GATHER_2223.md`, `check/CHECK_2223.md` | Dudeney's *Canterbury Puzzles* — a puzzle-book title, not the manuscript tradition. **new** |
| `stemma` / `stemmat` | 4 bodies: `MARATHON21…`, `MARATHON22…`, `ALIGNED_ANCESTRY_20261102.md`, `MARATHON27_OPENING_TREE_20261030.md` | all four use "stemma" for the record's own copied key trees or the opening tree; none reads stemmatics |
| `exemplar` | 8 bodies, chiefly `GATHER_2263.md`, `GATHER_2266.md`, `ALTAR_LATIN_AND_MAGICK_20261023.md` | "exemplar" as a model or sample text to copy; no agreement measurement |
| `contamination` | 11 bodies, chiefly `GATHER_2249.md`, `GATHER_2242.md`, `LEGALITY_TWINS_20261102.md` | data contamination in statistics, or contaminated controls; **not** copy-to-copy borrowing |
| `witness` | many | "witness" as a key or a control case, not a manuscript witness |
| `variant` | many | variant as a key variant or a parameter value |
| `paleograph` | 5 bodies (`GATHER_2139`, `GATHER_2263`, `GATHER_2260` check, `MARATHON98`, `MARATHON110`) | script and hand descriptions, no agreement statistics |
| `agreement` | many | agreement as score or consistency between runs |

**Bodies already covered, and what each lacks.** `GATHER_2263.md` (shorthand) inherits its exemplar's
errors as a single fact (F2263-256) and derives I2263-30 (an inherited-fault test) from it, but reads no
study of how copies of one text agree. `GATHER_2266.md` (charters and formulae) names the recension
method in one sentence — "use shared errors to establish dependence in a stemma" (its S2266-4) — and
never reads it. `GATHER_2255.md` and `GATHER_2257.md` are the record's own bookkeeping and community
extraction; neither mentions copies of one text. `GATHER_2253.md` touches oral transmission (the singer
learned by listening, "not from a written exemplar") but not manuscript agreement.

**Verdict: the corner is open.** No body in the record reads textual criticism, stemmatology,
contamination, or a measured agreement rate between witnesses. Step 2263's shorthand and step 2266's
charters are adjacent (both involve copying), and this step's items are kept distinct from theirs.

## Stage 1 — the vocabulary and the one rule

The 1911 *Britannica* article gives the whole classical apparatus in one place: a copy is never equal
to its exemplar, the stemma is built by inferring hypothetical ancestors from family resemblances, and a
"conflated" codex is one "produced by 'crossing' or 'intermixture'" to which "the 'genealogical' method
… cannot in strictness be applied". Its one rule is the one the whole discipline rests on: two copies
that agree in singular trivial mistakes, or in omissions "apparently without motive", must be connected,
because such agreement is not otherwise explicable.

The modern reference entries state the same rule in the technical vocabulary. A *Leitfehler* is an
error that "cannot be easily produced independently by several copyists (polygenesis), and cannot be
corrected easily"; Maas split these into separative and conjunctive errors. *Polygenesis* is "the
phenomenon of the same error – or change – being produced independently in different parts of a text's
transmission… either by chance or because under certain circumstances certain kinds of errors appear
more regularly". A *stemma* is "an oriented tree-like graph representing a scholarly hypothesis about
genealogical relationships between witnesses".

Two qualifications from the sources matter more than the definition. First, the rule only works on
*type-two* variants — readings that split a tradition into exactly two groups with at least two
witnesses each — and Kapitan shows experimentally that a tree built on 11 such variants differs in shape
from one built on 16. Second, agreement does not have to come from a shared book: the same hand copying
several manuscripts produces agreement that is not genealogical, which is exactly what Ásgeirsson's
Njáls saga deck and Robinson's Wife of Bath study both report.

## Stage 2 — measured agreement

The clearest published numbers come from the coherence-based method applied to Mark 1:1. Agreement is
counted over about two hundred test passages and expressed as a percentage: Codex Θ's closest relative
in Mark is 565 at **64% (125/195)**, then a gap to 700 at **51%**; Codex Sinaiticus's closest relatives
are L at 63%, B at 61%, C at 59%, while the nearest witness that shares its *short* reading sits at
**37%** in thirteenth place. The method's whole diagnostic is that a reading whose attestation cuts
across the affiliations of its own witnesses is probably a slip: "if their closest relatives have a
different reading, then the chance is that the reading in such a manuscript is a mistake." In Acts, the
editors decided **7,213 of 7,638 variation units (94%)** on this pre-genealogical evidence alone.

The Bayesian study of the *Martijn Trilogy* gives the other end of the scale: 18 witnesses, two datasets
of **116** and **435** variation units, 100 million sampled stemmata per analysis, and an estimated
scribal change rate of **0.247–0.698 changes per variation unit per copying event** — figures the authors
themselves call "suspiciously high" against simulation-based estimates.

Two figures make the chance baseline concrete. Hall reports Roos & Heikkilä's scoring scale: 100% is a
perfect match, 75% "the best achieved in practice", 60% "about average", and **50%** "the kind of score
that is achieved simply through random inputs". And Hall reports Spencer et al.'s sampling experiment on
Chaucer's Miller's Tale — 58 witnesses, 3,958 characters, 1,540 (39%) parsimony-informative — where even
the smallest subset of 123 characters produced stemmata "more similar than would be expected by chance",
and samples beyond about 1,000 characters "made little difference".

Robinson's Wife of Bath study supplies the working threshold that the rest of this note uses: of 100
readings characteristic of a group, a witness with **60** is probably descended from that group's
exemplar, one with **20** is probably contaminated by it, and one with **7** is "probably just chance".

## Stage 3 — the corrected or mixed copy

This is the stage that speaks most directly to the eye windows, because a copy that changes exemplar
mid-text produces exactly the observable in question: a long stretch of agreement with one family, then
a long stretch of agreement with another.

**El in the Wife of Bath's Prologue.** Robinson's variant-group profile shows El carrying 44 of 79 E-group
variants up to about line 400 and only **2 of 93** after it, while its O-group variants go from **1 of 16**
before line 400 to **8 of 12** after. His reading: the scribe copied an E witness for the first half,
then "realized about half-way through that this exemplar did not have these passages and so switched to
an exemplar that did have them". The same method finds Gl switching at about line 175 (26 of 42 CD
variants in the first 200 lines, then 4 of 111) and Ps contaminated by corrections in the hand of Jean
d'Angoulême.

**Caxton's second edition.** Cx2 is Cx1 corrected from a lost manuscript: **375** readings in Cx2 are
absent from Cx1, **238** of them are also in Hg, and a filtered **39** are attributed to the lost
exemplar. The correction is uneven — Cx2 has 10 of 12 B-variants in one 100-line section and 12 of 20 in
the next — so the same witness sits at different distances from the archetype in different sections, and
the cladogram moves it accordingly. The single best piece of evidence is an *error*: Cx2 has *troce* for
*croce*, a reading otherwise found only in four O-group witnesses, so Caxton's "better" manuscript
carried the archetype's mistake.

**Reykjabók in Njáls saga.** Einar Ól. Sveinsson's stemma has Reykjabók's parts 1 and 3 (chs. 1–38 and
116–140) copied from *x3 and its parts 2 and 4 (chs. 39–116 and 140–159) from *X: one manuscript, two
exemplars, with the switch falling at chapter boundaries. The same tradition supplies the vocabulary for
what a mixed witness looks like when it is not cleanly split: Möðruvallabók "takes a middle position
between the two classes" and is "almost equally closely related to all the more important manuscripts",
while Oddabók "appears strangely inconsistent, following now the one, now the other class".

**Two Armenian corrections.** In the Žamanakagrut'iwn tradition, W246 "was corrected against V" and
M6605 "derives on this basis from C but was checked against A"; manuscript D's text continues after the
group's colophon "in a second hand down to the year 1105" from manuscript E. The physical evidence of
direction is stated: a copy "cannot be an exemplar (on the basis of incorporation of marginal corrections
complete with signs into the core text)".

**A direct copy with a known exemplar.** Hadewijch manuscript B is a copy of A, and the computational
comparison shows the copy is faithful at the start, spikes in orthographic distance at about the eighth
sample (~8,000 words) where the *exemplar's* second scribe takes over, narrows again, and diverges
markedly when the exemplar's third scribe begins; transitions between genres "did not prompt the scribe
of manuscript B to engage with his exemplar in a different way". A sudden *decrease* in variation at the
end is read as evidence that the last part "was copied not off manuscript A, but off another exemplar".

## Stage 4 — traditions with long agreement

The 2026 Canterbury Tales edition states the position in one paragraph: relationships are "stable across
all sixty witnesses across the whole length of the Tales", with named exceptions — Ch moves away from the
o group for the Cook's Tale and El moves away from o in the first half of the Wife of Bath's Prologue.
Its o group is defined negatively, by retention of original readings rather than by shared innovation,
and such readings occur in "between one in every six to ten lines". Against Dempster's twenty-five
separate part-histories, the editors argue for one history for the whole text.

Robinson's study quantifies the same tradition: 58 witnesses, 2,217 of 6,748 variants removed as probably
coincidental or contaminated, 15 witnesses removed as unstable across eight section-trees, and 43 kept;
then 33 witnesses in four groups "represent just four independent lines of descent (or only three, if E
and F descend from a single hyparchetype)". His caution about the resulting blocks is the one to carry:
"a single whole-text tree gets you basically nothing but the general groups" (the wording is Andrews et
al.'s, for a comparable corpus).

The Old Norse material supplies both the clean case and the warning. Svipdagsmál survives in 46
manuscripts (1650–1830), 43 collated; 16 have external evidence of direct copying, and the cladistic
analysis placed each next to its documented relative. But "mere chance will see to it" that two of three
copies of one ancestor share more derived readings, so strict parsimony invents an intermediate ancestor;
and the Langebek manuscripts, heavily contaminated by B readings, "appear far closer to the B manuscripts
in Fig. 5 than they should".

## Stage 5 — methods, and references followed

Kapitan's experiment is the sharpest statement of how much the answer depends on what you count: 690
characters over about 3,600 words per witness, 255 parsimony-informative (37%), and trees whose shape
changes when two or three variants are added or removed; minor variants, 71% of one dataset's characters,
"overwrite any potentially genealogical information carried by major variants".

The variant-graph literature shows the same problem one level down: an alignment table places tokens in
the same column because they sit between the same matches, not because they match, so "aligned" and
"matching" are different relations; a variant graph merges only matches, and a collation hypergraph with
several revision layers "cannot be visualised in any meaningful way" at all.

From these bodies the most promising references were followed to: Hoenen's model paper (contamination as
a second edge set, with three named types and a counting formula), the CBGM paper, Robinson's Wife of Bath
analysis and O'Hara's Svipdagsmál challenge, Hall's sampling study, and the Martijn Bayesian study. Not
followed, because blocked or not held: see "Found, not read".

---

## Sources

Fifteen rows, each a link and a body actually read (fourteen works; S2267-14 is four entries of one
reference wiki, and S2267-15 is a collection of conference abstracts read in part).

| ID | Source | What was read | Extent |
| --- | --- | --- | --- |
| S2267-1 | J. P. Postgate, "Textual Criticism", *Encyclopædia Britannica*, 11th ed. (1911), vol. 26, Wikisource: <https://en.wikisource.org/wiki/1911_Encyclop%C3%A6dia_Britannica/Textual_Criticism> | the whole article: definition, the arithmetic of compounded copying, recension, families and the stemma, conflated MSS, the taxonomy of scribal error, *testimonia*, intrinsic probability, the two editorial schools | full |
| S2267-2 | Armin Hoenen, "An open problem in computational stemmatology — a model for contamination", *Umanistica Digitale* (2019), <https://umanisticadigitale.unibo.it/article/download/8555/9188> | the whole article: vocabulary, history (Bengel 1737, Schlyter 1827, Lachmann, Bédier 1928, Maas 1937, Pasquali), three contamination types, the graph model with a second edge set, the counting formula and tables, the visualisation excursus | full |
| S2267-3 | Katarzyna Anna Kapitan, "A Choice of Relationship-Revealing Variants for a Cladistic Analysis of Old Norse texts", CEUR-WS Vol-2021, paper 3: <https://ceur-ws.org/Vol-2021/paper3.pdf> | the whole paper: the variant-classification debate, the eight oldest *Hrómundar saga Gripssonar* witnesses, the major/minor typology, the four experiments and subtests, the tables, the discussion and conclusion | full |
| S2267-4 | Bjarni Gunnar Ásgeirsson, "The Top of the Stemma: A Case Study", Studia Stemmatologica IX, Bergen 2022: <https://www.uib.no/sites/w3.uib.no/files/attachments/bjarni-gunnar-asgeirsson-top-of-stemma_0.pdf> | the whole deck: Bédier's two hypotheses, the Njáls saga census, Schnorr von Carolsfeld's and Þorkelsson's stemmata, Sveinsson's stemma with the Reykjabók exemplar split, his rules for counting agreements, the chapter-by-chapter witness table, the Y-class discussion | full (slides) |
| S2267-5 | Tara L. Andrews, Tatevik Atayan, Anahit Safaryan, "The Stemma of the Žamanakagrut'iwn", same workshop: <https://www.uib.no/sites/w3.uib.no/files/attachments/andrews-atayan-safaryan-stemma-matthew-of-edessa_1.pdf> | the whole deck: the three end-groups, decoration and companion texts, the A/B and O/M1775 problems, the specific copying relations, the 48-tree experiment design, the correction cases, the conclusions on conflation detection | full (slides) |
| S2267-6 | Tommy Wasserman, "Historical and Philological Correlations and the CBGM as Applied to Mark 1:1", *TC: A Journal of Biblical Textual Criticism* 20 (2015): <https://rosetta.reltech.org/TC/v20/TC-2015-CBGM-Wasserman.pdf> | the whole article: counting and weighing (Fee), pre-genealogical coherence, the Mark 1:1 attestation and its measured percentages, local stemmata, the iterative process, the Acts figures, the conclusion | full |
| S2267-7 | Peter Robinson, "A Stemmatic Analysis of the Fifteenth-Century Witnesses to The Wife of Bath's Prologue", *Canterbury Tales Project Occasional Papers* II (1997), 69–132: <https://textualscholarship.org/newstemmatics/data/WBPanal.pdf> | the whole article: contamination/coincidence/exemplar-shift method, the punctuation accident, the filtering rules, the eight section-trees and the 15 unstable witnesses, the group queries and counts, 'variant drift', the Caxton exemplar, El, Gl, Ps, the conclusions | full |
| S2267-8 | Barbara Bordalejo and Peter M. W. Robinson, "Stemma and Manuscript Groups", *The Book of the Tales of Canterbury* (online edition, 2026): <https://www.talesofcanterbury.org/GP/html/editorial/menu/stemma.html> | the whole page: the stemma for "c. sixty full copies", the stability claim and its named exceptions, the o/ungrouped/a/b/cd definitions, the Caxton group, Ch–El–Hg and Scribe B, the Dempster disagreement | full |
| S2267-9 | Alaric Hall, "Stemmas with small samples" (working paper): <https://www.alarichall.org.uk/working_paper_on_stemmas_from_small_samples> | the whole paper: the case for stemmas as history, the Icelandic corpus (811 MSS, mean 30 witnesses per saga), Hast's and Spencer et al.'s sampling, the Konráðs saga test, the Zitzelsberger divergences, the two new Winnipeg manuscripts, the conclusions | full |
| S2267-10 | Peter M. W. Robinson and Robert J. O'Hara, "Cladistic Analysis of an Old Norse Manuscript Tradition" (1996): <http://rjohara.net/cv/1996-rhc> | the whole article: the 46-witness Svipdagsmál tradition, the 1991 challenge, the data matrix, the comparison with the documented stemma, the Langebek deformation, the bifid-tree and chance objections | full |
| S2267-11 | Wouter Haverals and Mike Kestemont, "From exemplar to copy: the scribal appropriation of a Hadewijch manuscript computationally explored", *JDMDH* (2023): <https://jdmdh.episciences.org/10949/pdf> | the whole article: the A→B attribution and van Mierlo's evidence, the three scribes of A, the HTR transcription (CER 2.52%/2.81%), Burrows' Zeta and the character n-gram Random Forest, the diachronic trend analysis | full |
| S2267-12 | Elli Bleeker, Bram Buitendijk, Ronald Haentjens Dekker, "From graveyard to graph: visualisation of textual collation in a digital paradigm", *International Journal of Digital Humanities* 1 (2019): <https://link.springer.com/content/pdf/10.1007/s42803-019-00012-w.pdf> | the whole article: the five visualisation types, aligned-versus-matching tokens, the variant graph and its CollateX form, stemmata and genetic graphs, HyperCollate | full |
| S2267-13 | Adam Vazquez, "Transcribing and Collating for Digital Stemmatology. The Case of Troilus and Criseyde", *Digital Studies/Le champ numérique* 11(1) (2021): <https://pdfs.semanticscholar.org/b69b/1edc579a00ad4c0beddaef5a3b4e899b3c34.pdf> | the whole article: the 18 witnesses, the transcription levels, the base-text problem, Salemans's list of non-significant variants, the *soule/heart* and *syn/sith* cases, the two trees, the appendix of witnesses | full |
| S2267-14 | *Companion to Stemmatology* wiki (University of Helsinki), entries "Contamination", "Error, indicative or significant", "Polygenesis", "Stemma": <https://wiki.helsinki.fi/xwiki/bin/view/stemmatology/Contamination>, `/Error%2C%20indicative%20or%20significant`, `/Polygenesis`, `/Stemma` | the four entries in full: Maas's dictum in German, Pasquali's vertical/horizontal, the Lachmann–Lucretius criticism, the *Leitfehler* definition and its two criteria, the definition of polygenesis, the history and formal definition of the stemma | full (four entries) |
| S2267-15 | *Studia Stemmatologica IX: New Insights in Stemmatology* (Bergen, 30 June–1 July 2022), collection of abstracts: <https://www.uib.no/sites/w3.uib.no/files/attachments/studstem-9-abstracts.pdf> | the abstracts of Roos (uncertainty quantification), Hoenen (deep learning), Tresoldi (Bayesian walk-through), Stankovitsová (*Króka-Refs saga*), Bambaci (Hebrew Bible), Cugliana and Macé (as located); read for their statements on agreement and confidence | part (about a third of the 27 pages) |

## Information

| ID | Source | Item (one checkable point, ≤25 words) |
| --- | --- | --- |
| F2267-1 | S2267-1 | Copying compounds: with one error in a hundred per copy, a copy of a copy is 97.02% correct against 98% for a direct copy, "assuming that there is no coincidence or cancelling of errors". |
| F2267-2 | S2267-1 | A copy betrays itself by agreeing "in singular though trivial mistakes" or by omitting words "apparently without motive"; the Propertius copy even transcribed its exemplar's marginal note about a lacuna. |
| F2267-3 | S2267-1 | "Accident apart, identity of reading implies identity of sources": families are inferred from peculiar resemblances, with hypothetical ancestors (X, Y, Z) standing in for lost exemplars. |
| F2267-4 | S2267-1 | Conflation "may take place to any extent"; the genealogical method "cannot in strictness be applied" to mixed codices, but a "common strain" shows as agreement "in peculiar corruptions". |
| F2267-5 | S2267-1 | Agreement of many editors is "no proof and often no presumption either that their agreement is independent"; coinciding emendations are likely partly "coincidences in error". |
| F2267-6 | S2267-1 | A faithful but stupid copyist's mechanical errors "may tell us more than the intelligent copyings of a less faithful one"; a corrector erases the evidence. |
| F2267-7 | S2267-1 | A scribe who preserves archaic spelling, or who "scrupulously records the presence of a lacuna", is judged trustworthy; these are the two objective fidelity tests. |
| F2267-8 | S2267-14 | A *Leitfehler* is an error that "cannot be easily produced independently by several copyists (polygenesis), and cannot be corrected easily"; Maas divided these into separative and conjunctive errors. |
| F2267-9 | S2267-14 | Polygenesis is the same change arising independently "either by chance or because under certain circumstances certain kinds of errors appear more regularly"; a *Leitfehler* is what resists it. |
| F2267-10 | S2267-14 | Maas: "Gegen die Kontamination ist kein Kraut gewachsen" ("there is no remedy against contamination"); Pasquali's terms are vertical (clean) and horizontal (contaminated) transmission. |
| F2267-11 | S2267-2 | Contamination is "the confluence of readings from more than one exemplar", in three named types: extra-stemmatic (from lost exemplars), simultaneous (two vorlagen at once), successive (exemplar shift). |
| F2267-12 | S2267-2 | "For the average tradition no more than 27% of the witnesses have presumably come down to us"; unexplained agreement can therefore come from lost copies. |
| F2267-13 | S2267-2 | Counting contamination scenarios: for a tree of eight nodes the number of contaminated scenarios exceeds the uncontaminated by more than 69 billion. |
| F2267-14 | S2267-3 | *Hrómundar saga Gripssonar*: 690 collated characters over about 3,600 words per witness, averaging 5.2 words per character; 255 characters (37%) parsimony-informative. |
| F2267-15 | S2267-3 | Minor variants are 71% of one dataset's characters and 79% of another; they "overwrite any potentially genealogical information carried by major variants". |
| F2267-16 | S2267-3 | Adding or removing two or three variants changes the tree: tests on 11, 13, 14 and 16 variants yield from three equally parsimonious trees to one. |
| F2267-17 | S2267-3 | Word-order agreements are "absolutely fortuitous": T1768 agrees with L222 in one place and with A345 in another, and "it is impossible to prove any relationship". |
| F2267-18 | S2267-3 | Manuscript A601 shows correction in progress: "Görðum" is crossed out, "í Danmörk" added above the line, and that too later crossed out. |
| F2267-19 | S2267-7 | Five witnesses looked closely linked only because 108 of their 112 shared readings were virgules inserted at the same point — "better than one line in eight of the 830 lines". |
| F2267-20 | S2267-7 | With the punctuation removed, four variants remained, "so few variants might have arisen out of simple chance"; punctuation was then excluded from all analysis. |
| F2267-21 | S2267-7 | Contamination shows as "a significant number of readings otherwise characteristic of two (or more) distinct groups"; a shift of exemplar shows as one group's readings up to a point, another's after. |
| F2267-22 | S2267-7 | Coincidence is excluded by "the simple improbability—unless special circumstances apply—of different scribes over a long text introducing the same new readings in significant numbers". |
| F2267-23 | S2267-7 | The working threshold: of 100 group readings, 60 in a witness means descent, 20 means contamination, 7 is "probably just chance". |
| F2267-24 | S2267-7 | Of 6,748 variants, 2,217 were removed as probably coincidental or contaminated; 15 of 58 witnesses were removed as unstable across eight section-trees. |
| F2267-25 | S2267-7 | El has 44 of 79 E-group variants before line 400 and 2 of 93 after it; its O-group variants rise from 1 of 16 to 8 of 12. |
| F2267-26 | S2267-7 | Gl has 26 of 42 CD variants in the first 200 lines and 4 of the remaining 111, implying an exemplar change at about line 175. |
| F2267-27 | S2267-7 | Cx2 has 375 readings absent from Cx1, 238 of them also in Hg, and 39 attributed to the lost exemplar; the correction is uneven between sections. |
| F2267-28 | S2267-7 | Cx2's *troce* for *croce* is an archetypal error found in only four O-group witnesses; it is the best evidence that Caxton's exemplar was near the archetype. |
| F2267-29 | S2267-7 | 'Variant drift': characteristic readings are removed by later copying, so CD-variant presence falls from 122 of 153 in Cp to 38 in Ra1, making later copies look nearer the archetype. |
| F2267-30 | S2267-7 | Thirty-three witnesses in four groups "represent just four independent lines of descent", so raw agreement counts overstate independent support. |
| F2267-31 | S2267-7 | Killough's experiment re-created the Hg punctuation system in an unpunctuated text with 80% success — the same agreement Hg and El show. |
| F2267-32 | S2267-6 | In Mark, Θ's closest relative is 565 at 64% (125/195), then a gap to 700 at 51%; Sinaiticus's nearest sharer of its short reading is Θ at 37%. |
| F2267-33 | S2267-6 | The diagnostic: "if their closest relatives have a different reading, then the chance is that the reading in such a manuscript is a mistake". |
| F2267-34 | S2267-6 | CBGM assumes "scribes in general wanted to copy a manuscript with fidelity… exemplars and copies normally have closely related texts"; in Acts, 94% of units were decided on that basis. |
| F2267-35 | S2267-6 | In Mark, only five of about fifty corrections in Sinaiticus were possibly made toward another exemplar. |
| F2267-36 | S2267-9 | Roos & Heikkilä's scale: 100% perfect, 75% best achieved, 60% average, and 50% "the kind of score that is achieved simply through random inputs". |
| F2267-37 | S2267-9 | Miller's Tale: 58 witnesses, 3,958 characters, 1,540 (39%) informative; the smallest subset of 123 characters still beat chance, and beyond ~1,000 characters little changed. |
| F2267-38 | S2267-9 | A two-character stemma scored 60.6% against a 98-character stemma's 62%, because "a scribe is still considerably more likely to copy his exemplar than to switch word". |
| F2267-39 | S2267-9 | Icelandic romance survives in 811 manuscripts, each saga on average in 30; stemmas from ~350 words or ~100 characters matched conventional results. |
| F2267-40 | S2267-10 | Svipdagsmál: 46 manuscripts (1650–1830), 43 collated, 16 with documented copying relations; parsimony placed each next to its documented relative. |
| F2267-41 | S2267-10 | "Mere chance will see to it" that two of three copies of one ancestor share more derived readings, so strict parsimony invents an intermediate ancestor. |
| F2267-42 | S2267-10 | Langebek manuscripts contaminated by B readings "appear far closer to the B manuscripts… than they should"; 26 readings run Ra→O→B. |
| F2267-43 | S2267-4 | Brennu-Njáls saga: 100,000 words in 159 chapters, 18 medieval manuscripts, 50+ later; Reykjabók's parts 1 and 3 come from *x3 and parts 2 and 4 from *X. |
| F2267-44 | S2267-4 | Sveinsson's rule: "if we find many of them, it is probable that the two manuscripts are copies of the same exemplar, an intermediary between them and the archetype". |
| F2267-45 | S2267-4 | Möðruvallabók "takes a middle position between the two classes" and is "almost equally closely related to all"; Oddabók is "strangely inconsistent, following now the one, now the other class". |
| F2267-46 | S2267-5 | W246 "was corrected against V"; M6605 "derives on this basis from C but was checked against A"; D's post-1097 text comes from E. |
| F2267-47 | S2267-5 | Direction is proved physically: a copy that has taken marginal corrections "complete with signs into the core text" cannot be the exemplar of the corrected book. |
| F2267-48 | S2267-5 | Of 48 trees, the groups were almost always recovered, but "a single whole-text tree gets you basically nothing but the general groups", and NeighborNet detected no multiple exemplars. |
| F2267-49 | S2267-8 | The 2026 edition finds relationships "stable across all sixty witnesses across the whole length of the Tales", with Ch and El as named local exceptions. |
| F2267-50 | S2267-8 | The o group is defined by retention, not innovation: "between one in every six to ten lines contains an o variant". |
| F2267-51 | S2267-8 | Ch, El and Hg agree "not just in readings but also in fine details of spelling", attributed to one scribe (Scribe B) — agreement in accidentals tracks the hand. |
| F2267-52 | S2267-11 | Hadewijch B copies A: the copy stays close at first, diverges at the exemplar's second scribe (~8,000 words), converges again, and diverges at the third. |
| F2267-53 | S2267-11 | Genre transitions in the exemplar "did not prompt the scribe of manuscript B to engage with his exemplar in a different way"; only scribal takeovers did. |
| F2267-54 | S2267-11 | A sudden decrease in variation at the end is read as evidence that the last part "was copied not off manuscript A, but off another exemplar". |
| F2267-55 | S2267-13 | An alignment places tokens in one column because they lie between the same matches, so "aligned" is not "matching"; a single token of difference can align unrelated words. |
| F2267-56 | S2267-13 | Vazquez refuses to count a spelling variant that would "partially reinforce" his *soule/heart* case: "filiation cannot depend on a single variant and that polygenesis could also explain the evidence". |
| F2267-57 | S2267-13 | Salemans's list of non-significant variants: capitals, spelling, dialect, punctuation, word division, clause headers, ungrammaticalities, nonsense, copy slips, names, archaisms, frequent words. |
| F2267-58 | S2267-12 | A variant graph merges only matching tokens and "doesn’t impose one single order"; a multi-layer collation hypergraph "cannot be visualised in any meaningful way". |
| F2267-59 | S2267-12 | Stemmata are "not a collation method": they encode the scholar's hypothesis about witnesses, while alignment tables and variant graphs encode token-level agreement. |
| F2267-60 | S2267-15 | A survey of 20 *DSH* papers using "computer-assisted" found 13 where uncertainty quantification was relevant and only 5 that supplied any. |
| F2267-61 | S2267-15 | The Hebrew Bible tradition is described as lacking significant common errors and as practising "controlled transmission", in which scribes suppressed readings deviating from the received text. |
| F2267-62 | S2267-15 | In the Hebrew Bible experiment, groups "could not" be validated where "the quantity or the quality of shared variants" was too small — an absence of clear agreement patterns is itself the finding. |
| F2267-63 | S2267-15 | *Króka-Refs saga* survives in 45 manuscripts and fragments of the 15th–20th centuries, with no comprehensive stemma before the current work. |
| F2267-64 | S2267-10 | Bédier found 105 of the 110 published manuscript trees "bifid", descending in just two main branches — a shape he suspected was made so editors could ignore it. |
| F2267-65 | S2267-10 | Only derived states identify branches: "polarity determination" must precede counting, otherwise a shared retention is read as a shared innovation. |
| F2267-66 | S2267-10 | The method's founding case: Politian, in 1489, related manuscripts of Cicero's Letters by "recognizing a significant error in one copy that also appeared in several other, later copies". |
| F2267-67 | S2267-10 | The Svipdagsmál matrix is 43 manuscripts by 3,138 readings (2,063 informative); the shortest tree has length 8,249, consistency index 0.38, retention index 0.625. |
| F2267-68 | S2267-7 | Se holds 26 of the 28 A-variants up to line 200 and 29 of 47 CD-variants in lines 200–399: an A exemplar replaced by a CD one. |
| F2267-69 | S2267-7 | Twenty-two witnesses carry one or more of five "added passages" (32 lines); in Ha2 two are written in the margin, which is how import rather than descent shows. |
| F2267-70 | S2267-7 | Ry1 imported the renumbering of the husbands but so few other AB readings "as to suggest that the scribe deliberately imported only major variants". |
| F2267-71 | S2267-7 | After line 420 El agrees with the Dd/A readings 15 times in 24 places, against 7 with Cp, 5 with Bw and 4 with Ld2: "So high a rate of agreement cannot be chance." |

## Ideas

Seven, none run. Each names its source, a prediction about the published glyphs or about how they were
made, and a rough cost. None evaluates a formula at 83, 1,027, the window lengths or the panel counts.

| ID | Idea | Prediction | Cost |
| --- | --- | --- | --- |
| I2267-1 | **One-class concentration test** (own reasoning from F2267-19, -20). Classify each of the aligned pairs in the eighteen published windows by the *kind* of position it occupies (same relative index, adjacent to a repeat, inside a run) and ask whether the agreements concentrate in one class. | A shared exemplar spreads agreements across classes; a shared habit (the virgule case) concentrates them in one class, and the block is then not evidence of descent. | 1–2 h, bookkeeping on the published window maps; record only |
| I2267-2 | **Independence weighting** (from F2267-30). Weight each message by one over the number of messages in its group before counting East–West agreement, then recompute the split. | If the East–West split rests on many copies of one line, the weighted split dissolves; if it rests on independent lines, it survives. | 1 h, bookkeeping |
| I2267-3 | **Boundary-at-a-clean-point test** (from F2267-25, -26, -43). For each block boundary between the East and West groups, ask whether it falls at a structural boundary already in the record (a header, a reset, a change of read direction) or inside otherwise continuous text. | Exemplar switches fall at physical boundaries (a change of quire, hand or exemplar); a boundary inside continuous text points to a format or habit change instead. | 1 h |
| I2267-4 | **Chance floor for block length** (from F2267-23, -36). Using the record's own label frequencies, write the chance rate at which two unrelated messages agree at a position, then compare the observed block lengths with that floor at Robinson's 60/20/7 scale. | Blocks that exceed the chance floor by the 60-versus-7 margin are candidate descent; blocks near the floor are noise regardless of length. | 1–2 h, published maps only |
| I2267-5 | **Counter-affiliation scan** (from F2267-33). List every alignment that contradicts a message's own group and check whether the contradictions are contiguous or scattered. | A genuinely mixed copy contradicts itself in blocks; an artefact contradicts itself at random positions. | 45 min |
| I2267-6 | **Drift prediction** (from F2267-29, -30). If one group descends from the other, its characteristic readings should be present in only a fraction of its members and its apparent distance from the archetype should shrink with copying. | Within-group agreement should decline away from the group exemplar, and later copies should look nearer the archetype than earlier ones. | 1–2 h |
| I2267-7 | **Hand-versus-exemplar partition** (from F2267-51). If a shared hand made several of the panels, agreement in "accidental" classes (stroke order, spacing, mark placement) should track the hand while substantive agreement tracks the group. | Accidental-class agreement between messages by one hand regardless of East–West group; substantive agreement across hands within a group. | 1 h, shape-only, no naming |

Method notes (not counted as ideas): a block boundary at a change of hand is a shift of exemplar and not
a change of text; a counted agreement is only as strong as the class it belongs to; and a witness's own
affiliation is the baseline against which any single agreement must be judged.

## Found, not read

| Body | Link | Why not read |
| --- | --- | --- |
| Paolo Chiesa, "Stemmatology" (Handbook of Stemmatology, ch. 2) | <https://air.unimi.it/bitstream/2434/764026/2/Chiesa%20Stemmatology.pdf> | HTTP 403 (Cloudflare challenge) on three attempts, including a browser-like request; the chapter's stemma algebra and its "not an indicative error" passage are known here only from the search snippet |
| Matthew Spencer, Barbara Bordalejo, Peter Robinson, Christopher Howe, "How reliable is a stemma? An analysis of Chaucer's Miller's Tale", *LLC* 18 (2003) | <https://academic.oup.com/dsh/article-abstract/18/4/403/1013903> | HTTP 403 at the publisher; its figures are used here only as reported by S2267-9 |
| Ben Salemans, *Building Stemmas with the Computer…* (2000) | <https://dbnl.org/arch/sale003buil01_01/pag/sale003buil01_01.pdf> | one copy returned HTTP 429 (rate limit) and the repository copy HTTP 403; not retried |
| Teemu Roos and Tuomas Heikkilä, "Evaluating methods for computer-assisted stemmatology…", *LLC* 24 (2009) | <https://www.cs.helsinki.fi/u/roos/st_jugend.pdf> | HTTP 403; the 50%/60%/75% scale is used here as reported by S2267-9 |
| Gerd Mink, "Problems of a Highly Contaminated Tradition: The New Testament" (2004) | cited in S2267-2, S2267-6 | book chapter, not located openly; not attempted beyond the citation |
| Manly and Rickert, *The Text of the Canterbury Tales* (1940) | cited throughout S2267-7, -8, -13 | not held; its groups are known here only through the later studies |
| Einar Ól. Sveinsson, *Studies in the Manuscript Tradition of Njálssaga* (1953) | cited in S2267-4 | not held; quoted only through the deck |
| A. C. Barbrook, C. J. Howe, N. Blake, P. Robinson, "The phylogeny of The Canterbury Tales", *Nature* 394 (1998) | bibliographic record only | not fetched; the paper's 58-witness result is subsumed by S2267-9's report of Spencer et al. |
| August den Hollander, "How Shock Waves Revealed Successive Contamination…" (2004) | cited in S2267-2 | book chapter; the lead (a printed-Bible tradition with successive contamination) is recorded, not followed |
| Marina Buzzoni et al., "Open versus Closed Recensions" (2016) | cited in S2267-2, -3 | paywalled journal article; not attempted |
| Paolo Trovato, *Everything You Always Wanted to Know about Lachmann's Method* (2014) | cited in S2267-3, -13, -14 | book; known only through citations |
| Scott D. Troyan / Handbook chapters beyond Chiesa | De Gruyter OA | the handbook's PDF endpoint answered 202 with an empty body and the OAPEN bitstream 403 |

## Skimmed, not counted

- *Textual Scholarship: The New Stemmatics* home page (textualscholarship.org/newstemmatics/index.html): three bullet points of method; too short to be a body and restated by S2267-7.
- *Canterbury Tales Project* "technology" page and the VBase example link: navigation only.
- The Bible historiale Exodus abstract (DH Benelux 2026): the PDF returned 403, so only the abstract sentence on "open recension" was seen.
- CollateX documentation and the Balisage paper's alignment-table discussion: read for one point (aligned ≠ matching) which S2267-12 states directly.
- Leiden Medievalists blog post on scribal interference, the Goucher chronology page and the Manchester Medium essay on Caxton: background on printing and dating, deciding no item.
- *Handbook of Stemmatology* search snippets and the Studia Stemmatologica IX abstracts page: used only to locate bodies.

## Limits

1. **No eye contact.** No eye input file was opened, hashed or searched; no glyph, trigram, window or panel
   was counted, aligned or measured; nothing was fitted; no readable plaintext was produced or expected.
2. **The reading floor was not met.** Measured reading ran about 53 minutes (20:57–21:50 UTC, with
   fetches), against a 120-minute floor; the shortfall is recorded, not rounded up. Most bodies were read
   in full rather than sampled, but the floor is not met and no claim to it is made.
3. **Two bodies are slide decks** (S2267-4, -5) and one is a reference wiki (S2267-14); they carry less
   argument than a paper and are weighted accordingly in the items.
4. **Numbers are the sources' own.** No figure here was recomputed; the only arithmetic is quotation
   (e.g. "10 of 12", "44 of 79"). Nothing was evaluated at 83, 1,027, the window lengths or the panel
   counts.
5. **The 1911 article is dated.** Its vocabulary is the classical one and its examples are Greek, Latin
   and Shelley; it is used for the rule and the definitions, not for modern practice.
6. **Four bodies were blocked** and are listed above; two of them (Chiesa's chapter, Spencer et al.) would
   have strengthened stages 1 and 2.
7. **Nothing here is a count of the panels**, and no source's agreement rate has been converted into an eye
   measurement.
