# GATHER 2267 — How copies of one text agree: stemmatics, agreement blocks and correction

Lane 3, step 2267, 2026-12-02. Read-only gathering. No test, script, score, simulation, fit, family
narrowing or key was run; no eye input file was opened, hashed or searched; nothing was fitted to the
eyes. Reading ran in three sittings: 20:57–22:26 UTC (the first session, 22 bodies), and 22:27–22:34 UTC
(a short continuation, two more bodies); note-drafting and receipt-checking ran alongside and after them,
closeout from about 22:50 UTC. Measured reading is therefore about **95 minutes** against the 120-minute
floor. The ~25-minute shortfall is recorded here rather than rounded up (see Limits, point 2), because
this continuation was instructed to stop reading at 110 minutes elapsed since 20:54 UTC (22:44), which
falls ten minutes before the 120-minute floor could be reached. The earlier continuations added seven
bodies and thirty-two items without re-reading any body already listed; two of the seven (the Martijn
study and Hoenen's distance paper) had
been fetched in the first sitting but left uncredited, and are corrected here. This final sitting added
two further bodies (S2267-23, -24) and did not re-read any source already listed.

Five-line summary for a non-specialist:

1. This step asked how scholars who study hand-copied texts measure how much two copies agree, why
   agreement sometimes runs in long unbroken stretches, and how they tell a shared ancestor from
   coincidence or from a copy that was corrected against a second book.
2. The discipline measures agreement by counting *classes* of shared readings and then weighting each
   count by how easily that kind of change happens twice by accident: a reading that any scribe could
   hit on independently counts for little or nothing, an "indicative error" counts for a lot, and the
   working filters set aside 95–99% of the recorded differences as non-genealogical before a tree is built.
3. The published numbers show that raw agreement is a poor guide: in one study of Chaucer's Wife of
   Bath's Prologue, 2,217 of 6,748 recorded variants were dropped as probably coincidental or borrowed,
   five manuscripts that looked closely related turned out to share nothing but a habit of inserting
   the same punctuation mark, four more looked like a family only because all four spelled out a formula
   the poem repeats eighteen times, and six of the forty-six copies of one Old Norse poem share almost
   no informative readings with anybody.
4. Long blocks of agreement are real and have identifiable causes: a copy made from two exemplars
   switches family at a measurable point (Chaucer's El at line 404, Reykjabók at chapter boundaries), a
   copy of one exemplar drifts away at a change of hand in the exemplar, and a copy that shares few
   variants with anyone cannot be placed at all — absence of agreement is its own diagnosis.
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

Salemans's dissertation turns the rule into an operational filter, and the filter is the most useful
thing the discipline has for the question of *how much* agreement counts. His fourth basic principle is
Greg's type-2 limitation in modern dress: a place is usable only if "all the text versions show at
certain variation place together exactly two genealogically significant variants, which each occur in
at least two text versions", and this "requires the presence of at least four text versions"; places
with three or more competing readings "cannot be used immediately for chain development". Around that
core sit eleven characteristics — single-word variation places, grammaticality, word class (nouns, main
verbs, adjectives only, unless the word is in rhyming position), a ban on orthographic, inflectional,
word-boundary and "trivial vowel" differences, a ban on names, archaisms, frequent words and clause
headers — each of which can reject a place outright. Implemented as software, the filters are severe:
"less than five percent of the variation formulas come through this filter", and of "tens of thousands
of Lanseloet variants" only "a few hundred potential type-2 Lanseloet variations will remain which are
worthwhile to check and study carefully". He also refuses the word *error* — "the term 'errors' has a
negative connotation" — and speaks of "common (derived or unoriginal) changes"; the judgement is about
direction, not about blame.

Two of his cautions belong with the rule. Contamination is "too often used as a black box explanation
for bias in the variant material": before invoking a second exemplar one must first ask whether the
method and the variants are sound. And absence of evidence cannot be read as evidence of a clean text:
quoting Dekker, "the absence of indications ... that a manuscript is not intermediate does not
guarantee that the manuscript actually is intermediate". Both cautions are the same epistemic move the
eye blocks invite, in the opposite direction.

## Stage 2 — measured agreement

The clearest published numbers come from the coherence-based method applied to Mark 1:1. Agreement is
counted over about two hundred test passages and expressed as a percentage: Codex Θ's closest relative
in Mark is 565 at **64% (125/195)**, then a gap to 700 at **51%**; Codex Sinaiticus's closest relatives
are L at 63%, B at 61%, C at 59%, while the nearest witness that shares its *short* reading sits at
**37%** in thirteenth place. The method's whole diagnostic is that a reading whose attestation cuts
across the affiliations of its own witnesses is probably a slip: "if their closest relatives have a
different reading, then the chance is that the reading in such a manuscript is a mistake." In Acts, the
editors decided **7,213 of 7,638 variation units (94%)** on this pre-genealogical evidence alone.

The Bayesian study of the *Martijn Trilogy* (Moors and McCollum; eighteen witnesses, two datasets of
**116** and **435** variation units) gives the other end of the scale: 100 million sampled stemmata per
analysis, and an estimated scribal change rate of **0.247–0.698 changes per variation unit per copying
event** — figures the authors themselves call "suspiciously high" against simulation-based estimates.
Their traditional-algorithm arm is the more instructive number: the conflict-based method "required
lowering the conflict threshold to 0.01 to generate any usable results" on the 116-unit set and still
"encountered irreconcilable conflicts" at 0.0001 on the 435-unit set, and the expansion "rather than
resolving the computational conflicts ... introduced even more 'anomalous variant locations'". Where
the units are so contradictory, more evidence does not help; they read that as "genuinely
contradictory" relationships, i.e. as mixture.

A second measured study tests what the distance measures themselves can carry. Hoenen's multi-modal
distance uses psycholinguistic letter-confusion matrices (visual, acoustic, motoric) as weights inside a
Levenshtein distance and scores the resulting trees against three artificial traditions with known
ground truth: *Parzival* (21 copies, 855 alignment lines), *Notre Besoin* (13, 1,035) and *Heinrichi*
(64, 1,208). Across 6,732 parameter settings per tradition the best scores reached **69.35, 72.11,
76.04 and 74.32** on the average-sign-distance measure, against **77 and 87** for the best entries of
the original challenge — so a carefully weighted distance still did not beat the strongest existing
answer. His post-hoc classification is the useful number for the eye question: of 422 deviations in the
French and English sets, "roughly a third" were plausible visual confusions (127), 115 acoustic and 56
motoric, "in conjunction roughly half (206) of the variation was subject to MMD weighting" — that is,
about half of the differences between copies were not of the kind any letter-level model can explain.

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

**The switch point has its own statistic.** Windram, Howe and Spencer applied the maximum chi-squared
method — borrowed from the detection of recombination in DNA — to the Wife of Bath material. A putative
break-point is moved step by step along the pair of texts; at each point the numbers of differences on
either side are compared with what a uniform rate would give, and "the site at which there is the
greatest discrepancy ... is indicated as the most likely break-point". Two properties matter. The
statistic supplies a *significance* for the peak, "taking into account the number of taxa", so a block
can be told from "simply ... chance variation"; and it fails where the copy is a patchwork — the method
"is not directly applicable where there is a mosaic ... or where there is more than one exemplar used
throughout". In the Wife of Bath the peak landed at character 3384, "which corresponds to line 404 in
the text and is the location most likely to be the site of manuscript recombination" — the same place
Robinson's variant counts put the switch. Agreement between two independent methods (counts by group,
and a sliding statistic that uses no group labels) is the strongest evidence in this note that a block
boundary can be *located*, not merely noticed.

Bordalejo's account of the same tradition adds the second diagnostic instance: Gg "has the tendency to
shift positions in the stemmata, suggesting either a contaminated exemplar or multiple sources", and
"both Gg and El share a relatively high number of this characteristic agreement below the archetype, an
agreement that is both genetic and conflicts with the other textual characteristics these manuscripts
present". The same witness can carry two true signals that point to different places, and the editor's
job is to say which stretch belongs to which.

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

**Traditions where the copies barely agree at all.** Bordalejo and Robinson's *Manuscripts with Few
Significant Introduced Variants* (2018) is the exact complement of the mixed-copy case, and it is the
closest published analogue to a short text whose copies share only a few agreements. Four traditions are
surveyed (Svipdagsmál, the *Canterbury Tales*, Dante's *Commedia* and 1 Peter in the Greek New
Testament); in each, one or more witnesses fall into no family. In Svipdagsmál, six of the 46 copies
"did not fit into any of the five groups", no variant is "shared by all six (or even any three or more of
the six)", and the authors state the limit plainly: "this lack of positive evidence of affiliation within
the six cannot prove a negative, that there is no affiliation". Next to Robinson's method of counting
group readings this is the other half of the method: agreement supports a family, but the *absence* of
agreement supports nothing at all, and the manuscripts concerned may be one line of descent or six.

The same paper contains the arithmetic of too little evidence. In the *Commedia*, testing whether an
exemplar α sits below the archetype and above two pairs of witnesses, only **31** of the **110,382**
variants in 14,223 lines satisfy the three conditions, and "if one alters the query slightly ... the
number more than doubles, to 67". Their conclusion is quantitative: "we are dealing with so few variants,
among such a mass of variants ... that the addition or removal of just a few variants ... would change
the numbers disproportionately". This is the first body in this note to state a variant-per-variant
budget for a claim, as opposed to a percentage of group readings.

The paper also settles a definitional argument that runs through the other bodies. For Salemans,
significance is a property of the *kind* of change, decided a priori by the eleven characteristics. For
Bordalejo and Robinson it is a property of *distribution*: "significant variants are defined entirely by
how the variants are distributed across the whole tradition" — "if we find a number of variants which are
present, over and over again, in the same distinctive pattern of witnesses, then those variants are
significant". The two positions cannot both be right as stated, and the disagreement is the most useful
thing this step found: a method that filters first can miss the one variant that carries the signal, and
a method that counts distribution first can build a family out of a shared archetypal reading.

## Stage 5 — methods, and references followed

Kapitan's experiment is the sharpest statement of how much the answer depends on what you count: 690
characters over about 3,600 words per witness, 255 parsimony-informative (37%), and trees whose shape
changes when two or three variants are added or removed; minor variants, 71% of one dataset's characters,
"overwrite any potentially genealogical information carried by major variants".

Camps and Cafiero's *Stemmatology* package is the algorithmic form of the common-error method, and its
contamination test is exactly the "detect by removal" idea: "if a variant location is in conflict with a
relatively large number of variant locations, it can be considered as unreliable, and ruled out of the
further computations", with node degree centrality used to rank the conflicts; and "if removing one
specific witness induces a significant decrease in conflictuality between variant locations, the
function offers to label this manuscript as plausibly contaminated". The stemma itself comes from a
disagreement algorithm "based on disagreements opposing at least two witnesses to at least two others",
applied step by step with the descripti removed at each round. This is worth setting beside Robinson's
threshold: one method asks how many of a group's readings a witness carries, the other asks whether the
whole set of contradictions shrinks when the witness is deleted. The second is cheaper and needs no
prior family at all.

Two structural limits from the same handbook chapter bear on how any of these results may be read.
Bootstrapping "provide[s] an estimate of how robust groupings are to the consequences of stochastic
effects" and "do not provide a protection against systematic errors, for example in cases of model
misspecification" — a well-supported branch can still be an artefact of the wrong model. And the normal
way of giving a tree a direction, the outgroup, is unavailable: "it is generally not possible to use
outgroups for the study of textual traditions", so rooting must come from external evidence or from "an
understanding of the changes involved (i.e. if change X to Y is much more likely than Y to X)". An
unrooted chain of agreement therefore has no built-in arrow; only the class of the change supplies one.

What happens when the arrow is taken from elsewhere is visible in the coherence-based method. Its
"textual flow diagrams" exclude hypothetical ancestors and route flow by closeness to the edition text,
and the critics' account records the consequence: although the minuscule 0141 (c. 950) "is the direct
exemplar of 821 (written some 600 years later), the textual flow diagrams actually reverse this, and show
821 as the ancestor of 0141, because 821 differs from the Nestle-Aland text at only 27 points, while 0141
differs at 28". Direction inferred from similarity to a chosen base text can invert a documented copying
relation. Finally, the collation step itself has a measured error rate: re-collating the Caxton *Miller's
Tale* gave 150 raw differences against the 79 "correctly isolated" by hand, with 24 missed and 15 of
those unexplained — "around 20% of the variation", projected to "some 600 undetected variants" over the
text — while the machine-assisted collation has "an inaccuracy rate of only 2%". The evidence that a
study of agreement rests on is itself measured, and it is not perfect.

The variant-graph literature shows the same problem one level down: an alignment table places tokens in
the same column because they sit between the same matches, not because they match, so "aligned" and
"matching" are different relations; a variant graph merges only matches, and a collation hypergraph with
several revision layers "cannot be visualised in any meaningful way" at all.

From these bodies the most promising references were followed to: Hoenen's model paper (contamination as
a second edge set, with three named types and a counting formula), the CBGM paper, Robinson's Wife of Bath
analysis and O'Hara's Svipdagsmál challenge, Hall's sampling study, and the Martijn Bayesian study. The
continuation followed the citation trail one step further and read four bodies the first sitting had only
seen cited: Salemans's thesis (the filter and the type-2 limitation), Hoenen's weighted-distance paper
(what a letter-level distance can and cannot carry), the De Gruyter handbook's phylogenetics chapter (the
maximum chi-squared method, bootstrap, rooting), and the two Canterbury Tales papers on apparatus and on
witnesses with few variants. The last continuation took the trail to its two methodological poles:
O'Hara and Robinson 1993, the founding statement of the database arm of the method, and Howe and
Windram 2011, the field's own review a generation later. The remaining named references (Chiesa's
chapter, Spencer et al. 2003, Windram et al. 2005, Eagleton and Spencer 2006, Mink 2004, Trovato 2014)
are paywalled or not held, and are listed in "Found, not read" rather than pursued through mirrors.

The 1993 paper supplies what the other bodies lack: a worked set of *share-based thresholds* (below 7%,
between 7% and a third, above half) with a table showing one manuscript contaminated in the margin of one
group and in the text of another, and a documented case in which a formula repeated eighteen times made
four unrelated manuscripts look like a family. The 2011 review states the encoding practice (one character
per word, the matrix submitted unaltered to the same programs used for DNA), lists ten traditions to which
the method has been applied, notices that "studies of written scripts" are among the non-genetic
applications, and gives the recognition rule for transfer and convergence ("a poor fit between the data
and the preferred recovered tree"). Between them sits the paper's own warning that the tool "does not
obviate the need for critical thought" and the review's confidence that copying with change plus "a degree
of horizontal transfer" is "a reasonable model".

---

## Sources

Twenty-four rows, each a link and a body actually read (twenty-three works; S2267-14 is four entries of
one reference wiki, and S2267-15 is a collection of conference abstracts read in part).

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
| S2267-16 | Ben J. P. Salemans, *Building Stemmas with the Computer in a Cladistic, Neo-Lachmannian, Way: The Case of Fourteen Text Versions of Lanseloet van Denemerken* (PhD thesis, Nijmegen, 2000), 1,096 pp.: <https://dbnl.org/arch/sale003buil01_01/> | chapters 1–3 (the six principles, the type-2 limitation, parallelism and contamination), §5.1–5.2 (comparison with Leendertz, Goossens and Hüsken–Schaars), §5.4 and the final remarks; read selectively, about a fifth of the book | part (text extraction of the whole, close reading of ~200 pp.) |
| S2267-17 | Sofie Moors and Joey McCollum, "From a Computer-Assisted Stemma to a Phylogenetic Tree: The Medieval Dutch Martijn Trilogy by Jacob van Maerlant", *Anthology of Computers and the Humanities* 3: <https://doi.org/10.63744/vBRBHo3Hn4fX> | the whole article: the 1918 stemma, both computational arms, the conflict thresholds, the Bayesian setup, the results and the appendix's tree/clock priors | full |
| S2267-18 | Armin Hoenen, "Multi Modal Distance — An Approach to Stemma Generation with Weighting" (proceedings copy, pp. 2105–2110; no venue line in the copy): public copy at <https://aclanthology.org/L18-1332/> (LREC 2018); local `generated/gather_2267/mmd.pdf` | the whole paper: the artificial gold-standard corpora, the weighted Levenshtein model, the modality matrices, 6,732 configurations per tradition, the ASD results and the post-hoc classification | full |
| S2267-19 | Heather Windram and Christopher Howe, "Phylogenetics", ch. 8.1 of *Handbook of Stemmatology* (De Gruyter, 2020), CC-BY: <https://doi.org/10.1515/9783110684384-009>, chapter PDF at <https://pdfs.semanticscholar.org/a3c9/45b6d63ab572cb3566b1216ccc4bfc2f1daf.pdf> | §8.1.1–8.1.5 in full (history, methods, tree structure, reliability, extant ancestors, recombination and the maximum chi-squared algorithm, appropriateness) and §8.3 (phylomemetics) | §8.1 and §8.3 (about a third of the chapter) |
| S2267-20 | Barbara Bordalejo, "Well-Behaved Variants Seldom Make the Apparatus: Stemmata and Apparatus in Digital Research", *Digital Medievalist* 14(1): 7 (2021): <https://doi.org/10.16995/dm.8065>; read from the PDF at <https://pdfs.semanticscholar.org/5b22/1d793e5e04cbdd0d66a53f8e5ca7477d5e44.pdf> | the whole article: the NEXUS/variant-matrix description, the 5,463 places of variation, homoplasy as "agreement by coincidence", the two Wife of Bath stemmata and the chi-square site, the VBase queries and the O variants | full |
| S2267-21 | Barbara Bordalejo and Peter M. W. Robinson, "Manuscripts with Few Significant Introduced Variants", *Ecdotica* 15 (2018), 37–65: <https://zenodo.org/records/3344880> | the whole article: the definitional argument, the six unassignable Svipdagsmál copies, the O manuscripts of the *Tales*, the Commedia α query (31 of 110,382), the 1 Peter 4:16 case and the CBGM reversal | full |
| S2267-22 | Barbara Bordalejo and Adam Vázquez, "You're Collating Just Fine and Other Lies You've Been Telling Yourself", *Digital Medievalist* 14(2) (2021): <https://journals.openedition.org/digitalmedievalist/2482> | the whole article: the debate over a priori significance, regularization and alignment, the Reeve's Tale example, the Troilus change of filiation, the Claremont Profile Method, the Caxton re-collation error counts and the tool comparison | full |
| S2267-23 | Christopher J. Howe and Heather F. Windram, "Phylomemetics—Evolutionary Analysis beyond the Gene", *PLoS Biology* 9(5): e1001069 (2011): <https://doi.org/10.1371/journal.pbio.1001069> | the whole article: the pre-Darwinian trees, the manuscript section, the encoding procedure, the list of traditions, contamination and network methods, the general criteria for phylomemetic data | full |
| S2267-24 | Robert J. O'Hara and Peter M. W. Robinson, "Computer-Assisted Methods of Stemmatic Analysis", *Occasional Papers of the Canterbury Tales Project* 1 (1993), 53–74; web text at <http://rjohara.net/cv/1993-ctp> | the whole web text (figures excluded by the site): the Svipdagsmál cladogram, contamination and the Langebek case, coincident variation and the J case, bifid trees, rooting, the database queries, the group profiles and the 7%/third/half thresholds, the El/Hg spelling counts | full |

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
| F2267-72 | S2267-16 | Type-2 limitation: a usable place shows exactly two competing readings, each in at least two copies, so "at least four text versions" are required. |
| F2267-73 | S2267-16 | Places with three or more readings "cannot be used immediately for chain development", and Dearing's derivation of type-2 formulas from them is judged incorrect. |
| F2267-74 | S2267-16 | The software filter passes "less than five percent of the variation formulas"; of "tens of thousands of Lanseloet variants" only "a few hundred" type-2 formulas remain. |
| F2267-75 | S2267-16 | Rejected a priori: spelling, dialect, punctuation, word boundaries, clause headers, ungrammaticalities, nonsense, copy slips, names, archaisms, frequent words, synonymic and inflectional parallelism. |
| F2267-76 | S2267-16 | All 54 Lanseloet formulas agree with one chain ("optimal consistency"; elsewhere the same count is given as forty-five), yet many branches have length 1; "a single variant can give us more information ... than a thousand others". |
| F2267-77 | S2267-16 | Contamination is "too often used as a black box explanation for bias": first test the method and the variants, and only then invoke a second exemplar. |
| F2267-78 | S2267-16 | A chain is unrooted, a stemma is the rooted form; direction needs a judgement about which reading is derived, or non-textual evidence. |
| F2267-79 | S2267-17 | The conflict-based algorithm needed a 0.01 threshold to produce anything on 116 units and still met "irreconcilable conflicts" at 0.0001 on 435. |
| F2267-80 | S2267-17 | A fourfold larger collation "introduced even more 'anomalous variant locations'"; the authors read the contradictions as genuine mixture, not as missing data. |
| F2267-81 | S2267-17 | Bayesian sampling of 100,000,000 stemmata estimated 0.247–0.698 changes per unit per copying event, "suspiciously high" against simulation-based estimates. |
| F2267-82 | S2267-17 | Fragmentary witnesses survive in 5–52% of units (Ant 5%, K 6%, W 18%, L 52%), and that, more than mixture, is offered as the cause of unstable placement. |
| F2267-83 | S2267-17 | The tree prior raises the copying rate for 1350–1450 to the range glossed as one copy every 10–33 years, sets loss at 0.004–0.005, and targets ~7.5% survival. |
| F2267-84 | S2267-18 | Gold-standard artificial corpora: Parzival 21 copies over 855 alignment lines, Notre Besoin 13 over 1,035, Heinrichi 64 over 1,208. |
| F2267-85 | S2267-18 | Best average-sign-distance scores 69.35/72.11/76.04/74.32 against 77 and 87 for the best challenge entries: the weighted distance did not win. |
| F2267-86 | S2267-18 | Of 422 deviations, 127 were plausibly visual, 115 acoustic, 56 motoric; "roughly half (206)" could be modelled as letter confusion at all. |
| F2267-87 | S2267-19 | Bootstrap estimates robustness to site sampling but "do not provide a protection against systematic errors, for example in cases of model misspecification". |
| F2267-88 | S2267-19 | Outgroups are "generally not possible" for texts; direction must come from external evidence or from the asymmetry of change X→Y against Y→X. |
| F2267-89 | S2267-19 | In artificial traditions, extant ancestors sit at terminal nodes "of very short branches", not on internal nodes as a reader of the tree would expect. |
| F2267-90 | S2267-19 | Maximum chi-squared slides a break-point and compares difference counts either side; the peak is the likely break-point, and the test fails for mosaics or multiple switches. |
| F2267-91 | S2267-19 | Homology versus homoplasy is measured as fit to a tree; phylomemetic studies find branching descent "may even be as significant as it is in biological evolution". |
| F2267-92 | S2267-20 | The Wife of Bath's Prologue has 5,463 places of variation after regularization, with witnesses numbered 0 to 88. |
| F2267-93 | S2267-20 | Homoplasy is Manly and Rickert's "agreement by coincidence"; maximum parsimony "does not work well with highly contaminated traditions". |
| F2267-94 | S2267-20 | Contamination is "a less significant issue" for the fifteenth-century Tales than for the Mahābhārata or the New Testament, whose traditions span centuries. |
| F2267-95 | S2267-20 | El has two stemmata: before line ~400 it clusters with Hg and Ch, after it with Bo1, Ph2, Gg and Si. |
| F2267-96 | S2267-21 | Six of 46 Svipdagsmál copies fit no group; no variant is shared by all six or any three; "lack of positive evidence ... cannot prove a negative". |
| F2267-97 | S2267-21 | Significant variants are defined by distribution, not kind: variants "present, over and over again, in the same distinctive pattern of witnesses" are significant. |
| F2267-98 | S2267-21 | Commedia: 31 of 110,382 variants meet the α-exemplar conditions, 67 on a relaxed query; "the addition or removal of just a few variants" swings the numbers. |
| F2267-99 | S2267-22 | The Claremont Profile Method classified 1,385 Luke manuscripts from three sampled chapters and 196 test passages into fourteen groups. |
| F2267-100 | S2267-22 | Troilus and Criseyde has no stemma because filiation shifts: Wynkyn de Worde follows Caxton's edition after line 547 but not before it. |
| F2267-101 | S2267-22 | Re-collating the Caxton Miller's Tale: of 150 raw differences, 79 had been correctly isolated by hand and 15 were missed without explanation (~20% of the variation). |
| F2267-102 | S2267-22 | Machine-assisted collation has "an inaccuracy rate of only 2%": three regularization mistakes found in the Miller's Tale since 2004. |
| F2267-103 | S2267-22 | "Whether variants are polygenetic or monogenetic is not crucial": distribution, knowable only a posteriori, is "the essential factor" for significance. |
| F2267-104 | S2267-23 | Textual phylogenetics encodes a text with one character per word and submits the matrix "unaltered" to the same tree-building programs used for DNA. |
| F2267-105 | S2267-23 | Barbrook et al. removed 14 of 58 Wife of Bath witnesses because "their position in the analysis varied dramatically depending on which region was used". |
| F2267-106 | S2267-23 | Artificial traditions, where volunteers copy a text along a predetermined history and analysis is blind, give results "generally in agreement with the known copying history". |
| F2267-107 | S2267-23 | Applied to at least ten named traditions, including Lanseloet, Parzival, parts of the New Testament, Dante's *Monarchia*, the Mahābhārata and the Finnish legend of St Henry. |
| F2267-108 | S2267-23 | "Studies of written scripts" are listed among the non-genetic datasets to which phylogenetic analysis has been applied, citing Skelton on the Linear B script. |
| F2267-109 | S2267-23 | Transfer and convergence "may be recognized by a poor fit between the data and the preferred recovered tree", and modelled with network methods. |
| F2267-110 | S2267-23 | The method's success "lies in the fact that copying with incorporation of heritable changes, together with a degree of horizontal transfer, is a reasonable model". |
| F2267-111 | S2267-24 | Share thresholds: under 7% of a group's characteristic readings means coincidence, 7% to a third means contamination, over half means membership of the group. |
| F2267-112 | S2267-24 | NkS 1109 fol. carries contamination in two places: 13 of 53 Stockholm readings and 15 of 97 Luxdorph readings sit in the margin. |
| F2267-113 | S2267-24 | Contamination should form a definable "oilslick"; coincident variation "should be found appearing quite at random in manuscripts otherwise unrelated". |
| F2267-114 | S2267-24 | Four manuscripts spell out an eighteen-fold repeated question formula; J's agreement with the other three is "simple accident", and it distorts the tree. |
| F2267-115 | S2267-24 | El and Hg agree against four other early manuscripts 958 times over 856 lines; of the first fifty agreements, 47 are spelling and 3 punctuation. |
| F2267-116 | S2267-24 | Unique agreements against the other four: Cp/Ha4 777, Gg/Dd 203, Gg/Cp 154, Hg/Gg 49, Cp/Hg 47, Cp/El 46. |
| F2267-117 | S2267-24 | El, Ha4 and Gg share 22 readings against Hg in the first 428 lines of the Prologue and only 2 in the second half. |
| F2267-118 | S2267-24 | The database check finds that Manly and Rickert's claim of an El exemplar shift after line 387 "does not occur". |
| F2267-119 | S2267-24 | Cladograms agreed on the Cp/Dd and a/b groups from either end of the text, but put El beside Hg only in the second half. |

## Ideas

Fourteen, none run. Each names its source, a prediction about the published glyphs or about how they
were made, and a rough cost. None evaluates a formula at 83, 1,027, the window lengths or the panel counts.

| ID | Idea | Prediction | Cost |
| --- | --- | --- | --- |
| I2267-1 | **One-class concentration test** (own reasoning from F2267-19, -20). Classify each of the aligned pairs in the eighteen published windows by the *kind* of position it occupies (same relative index, adjacent to a repeat, inside a run) and ask whether the agreements concentrate in one class. | A shared exemplar spreads agreements across classes; a shared habit (the virgule case) concentrates them in one class, and the block is then not evidence of descent. | 1–2 h, bookkeeping on the published window maps; record only |
| I2267-2 | **Independence weighting** (from F2267-30). Weight each message by one over the number of messages in its group before counting East–West agreement, then recompute the split. | If the East–West split rests on many copies of one line, the weighted split dissolves; if it rests on independent lines, it survives. | 1 h, bookkeeping |
| I2267-3 | **Boundary-at-a-clean-point test** (from F2267-25, -26, -43). For each block boundary between the East and West groups, ask whether it falls at a structural boundary already in the record (a header, a reset, a change of read direction) or inside otherwise continuous text. | Exemplar switches fall at physical boundaries (a change of quire, hand or exemplar); a boundary inside continuous text points to a format or habit change instead. | 1 h |
| I2267-4 | **Chance floor for block length** (from F2267-23, -36). Using the record's own label frequencies, write the chance rate at which two unrelated messages agree at a position, then compare the observed block lengths with that floor at Robinson's 60/20/7 scale. | Blocks that exceed the chance floor by the 60-versus-7 margin are candidate descent; blocks near the floor are noise regardless of length. | 1–2 h, published maps only |
| I2267-5 | **Counter-affiliation scan** (from F2267-33). List every alignment that contradicts a message's own group and check whether the contradictions are contiguous or scattered. | A genuinely mixed copy contradicts itself in blocks; an artefact contradicts itself at random positions. | 45 min |
| I2267-6 | **Drift prediction** (from F2267-29, -30). If one group descends from the other, its characteristic readings should be present in only a fraction of its members and its apparent distance from the archetype should shrink with copying. | Within-group agreement should decline away from the group exemplar, and later copies should look nearer the archetype than earlier ones. | 1–2 h |
| I2267-7 | **Hand-versus-exemplar partition** (from F2267-51). If a shared hand made several of the panels, agreement in "accidental" classes (stroke order, spacing, mark placement) should track the hand while substantive agreement tracks the group. | Accidental-class agreement between messages by one hand regardless of East–West group; substantive agreement across hands within a group. | 1 h, shape-only, no naming |
| I2267-8 | **Filter-first block count** (from F2267-74, -75). Before measuring any block length, discard aligned pairs whose differences fall in Salemans's rejected classes (punctuation, word division, clause headers, names, frequent words) and recount. | If most of the 246 pairs are of the rejected kinds, the blocks are artifacts of wide alignment; if they survive, the signal is in "substantive" classes. | 2 h, bookkeeping on published maps |
| I2267-9 | **Easy-versus-hard divergence** (from F2267-96, -97 and the "diffraction" note in S2267-21). For each block, classify the minority reading as *harder* (archetypal, preserved by few) or *easier* (a simplification any copyist could hit). | Blocks where the divergent side is the easier reading are parallel change, not a mixed exemplar; blocks where it is harder are candidate archetypal retention. | 1–2 h |
| I2267-10 | **Single-variant leverage** (from F2267-76, -98). For each East–West block, delete its single strongest agreement and recompute the group assignment. | If the split collapses when one pair is removed, the block rests on a single variant and should not be read as descent at Robinson's 60-versus-7 scale. | 45 min |
| I2267-11 | **Detection by removal** (from the PCC.contam routine, F2267-77). Remove one message at a time and measure the change in cross-group contradictions among the remaining eight. | A genuinely mixed copy, when removed, lowers the total contradiction more than any other single removal; a clean copy does not. | 1–2 h |
| I2267-12 | **Network before tree** (from F2267-105, -119). Run a split-decomposition or NeighborNet analysis over the nine messages with no group labels and count the splits that carry support, rather than imposing the East–West partition first. | If East/West is the only supported split, the graph is one edge with a star of nine; extra splits indicate subgroups the published grouping missed. | 2–3 h, published windows only |
| I2267-13 | **Repeated-formula artifact check** (from F2267-114). For each long agreement block, ask whether its agreeing positions sit on a form the message repeats (a recurring glyph n-gram), as J's agreement sat on an eighteen-fold repeated formula. | Blocks carried by repeated forms are coincidental and should be discounted; blocks on unique positions are candidates for descent. | 1 h, bookkeeping |
| I2267-14 | **Script as a phylogenetic object** (from F2267-108, -109). Since written scripts have been analysed phylogenetically, test whether the published glyph shapes fit a tree better than a star, using homoplasy as the measure. | A good fit to a tree suggests glyphs borrowed one from another; a poor fit suggests a designed set with no copying between signs. | high (needs a shape dataset) |

Method notes (not counted as ideas): a block boundary at a change of hand is a shift of exemplar and not
a change of text; a counted agreement is only as strong as the class it belongs to; and a witness's own
affiliation is the baseline against which any single agreement must be judged.

## Found, not read

| Body | Link | Why not read |
| --- | --- | --- |
| Paolo Chiesa, "Stemmatology" (Handbook of Stemmatology, ch. 2) | <https://air.unimi.it/bitstream/2434/764026/2/Chiesa%20Stemmatology.pdf> | HTTP 403 (Cloudflare challenge) on three attempts, including a browser-like request; the chapter's stemma algebra and its "not an indicative error" passage are known here only from the search snippet |
| Matthew Spencer, Barbara Bordalejo, Peter Robinson, Christopher Howe, "How reliable is a stemma? An analysis of Chaucer's Miller's Tale", *LLC* 18 (2003) | <https://academic.oup.com/dsh/article-abstract/18/4/403/1013903> | HTTP 403 at the publisher; its figures are used here only as reported by S2267-9 |
| Heather F. Windram, C. J. Howe, M. Spencer, "The Identification of Exemplar Change in the Wife of Bath's Prologue Using the Maximum Chi-Squared Method", *LLC* 20 (2005), 189–204 | <https://doi.org/10.1093/llc/fqi001> | paywalled at the publisher; only the abstract was seen. The method and its result are read here from S2267-19 and S2267-20. |
| Catherine Eagleton and Matthew Spencer, "Copying and conflation in Geoffrey Chaucer's Treatise on the astrolabe", *SHPS* 37 (2006), 237–268 | <https://doi.org/10.1016/j.shpsa.2005.08.020> | paywalled (Elsevier); only the abstract and one review note were seen. |
| Teemu Roos and Tuomas Heikkilä, "Evaluating methods for computer-assisted stemmatology…", *LLC* 24 (2009) | <https://www.cs.helsinki.fi/u/roos/st_jugend.pdf> | HTTP 403; the 50%/60%/75% scale is used here as reported by S2267-9 |
| Gerd Mink, "Problems of a Highly Contaminated Tradition: The New Testament" (2004) | cited in S2267-2, S2267-6 | book chapter, not located openly; not attempted beyond the citation |
| Manly and Rickert, *The Text of the Canterbury Tales* (1940) | cited throughout S2267-7, -8, -13 | not held; its groups are known here only through the later studies |
| Einar Ól. Sveinsson, *Studies in the Manuscript Tradition of Njálssaga* (1953) | cited in S2267-4 | not held; quoted only through the deck |
| A. C. Barbrook, C. J. Howe, N. Blake, P. Robinson, "The phylogeny of The Canterbury Tales", *Nature* 394 (1998), 839 | <https://www.nature.com/articles/29667> | fetched 2026-12-02, HTTP 200, but the page serves a subscription preview: only the opening paragraph and figure caption. Its 44-of-58 display is known here through S2267-23. |
| Matthew Spencer, Eric A. Davidson, Adrian C. Barbrook, Christopher J. Howe, "Phylogenetics of artificial manuscripts", *J. Theoretical Biology* 227 (2004), 503–511 | <https://doi.org/10.1016/j.jtbi.2003.11.022> | cited in S2267-23 as the artificial-tradition experiment; paywalled at Elsevier, not attempted |
| Claire Skelton, "Methods of using phylogenetic systematics to reconstruct the history of the Linear B script", *Archaeometry* 50 (2008), 158–176 | <https://doi.org/10.1111/j.1475-4754.2007.00354.x> | cited in S2267-23 for the scripts application; paywalled at Wiley, not attempted |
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
- Digital Medievalist landing pages that redirect to the OpenEdition journal front page (`/article/8065/`, `/article/id/8065/`, `/article/8066/galley/...`): navigation only; the article PDF was used (S2267-20).
- The Academia.edu copy of Spencer et al. (2003) and the PhilPapers records for Eagleton and Spencer: bibliographic records, not bodies; no login was used to open a copy.
- The Canterbury Tales Project editorial index (`/GP/html/editorial/menu/index.html`): 404; the stemma page itself was read in the first sitting (S2267-8).

## Limits

1. **No eye contact.** No eye input file was opened, hashed or searched; no glyph, trigram, window or panel
   was counted, aligned or measured; nothing was fitted; no readable plaintext was produced or expected.
2. **The reading floor was not met.** Measured reading ran about 95 minutes across three sittings
   (20:57–22:26, then 22:27–22:34 UTC, fetches included), against a 120-minute floor; the ~25-minute
   shortfall is recorded, not rounded up. Most bodies were read in full rather than sampled, but the
   floor is not met and no claim to it is made. Each later sitting was a continuation of the same step
   (the first session ended early), not a new step; this last sitting was instructed to stop reading at
   110 minutes elapsed since 20:54 UTC, which falls 10 minutes short of the floor by design.
3. **Two bodies are slide decks** (S2267-4, -5) and one is a reference wiki (S2267-14); they carry less
   argument than a paper and are weighted accordingly in the items.
4. **Numbers are the sources' own.** No figure here was recomputed; the only arithmetic is quotation
   (e.g. "10 of 12", "44 of 79"). Nothing was evaluated at 83, 1,027, the window lengths or the panel
   counts.
5. **The 1911 article is dated.** Its vocabulary is the classical one and its examples are Greek, Latin
   and Shelley; it is used for the rule and the definitions, not for modern practice.
6. **Several bodies were blocked** and are listed above; among them Chiesa's chapter, Spencer et al. 2003
   and Barbrook et al. 1998 would have strengthened stages 1, 2 and 4.
7. **Nothing here is a count of the panels**, and no source's agreement rate has been converted into an eye
   measurement.
8. **Correction to the earlier sitting's bookkeeping.** Salemans (2000) was listed as blocked in the first
   sitting's "Found, not read" table, but a 10 MB copy had in fact been fetched to `generated/gather_2267/s.pdf`
   and only the failed 429 stub was checked. The thesis is now read and credited as S2267-16; the
   "Found, not read" row has been removed rather than left standing. The two remaining paywalled rows
   (Windram et al. 2005, Eagleton and Spencer 2006) were never fetched.
9. **Two bodies are mirrors.** S2267-20 and S2267-19 were read from Semantic Scholar PDF copies because
   the publisher endpoints 404'd or refused; the copies carry the publishers' pagination and licence lines,
   and each is a single body, not an extra one. S2267-18's proceedings copy prints no venue line, so its
   date and venue are not asserted here.
10. **The 1993 text is a web reprint without its figures.** S2267-24 reproduces the article "in its
   entirety but no figures are included", so the cladogram shapes are read from the prose only; the
   counts quoted (958/856, 22/2, 777/203/154/49/47/46) are the authors' own and were not recomputed.
   S2267-23 is an open-access review, and its ten-tradition list and blind-artificial-tradition result
   are its report of other studies, not new collations.
