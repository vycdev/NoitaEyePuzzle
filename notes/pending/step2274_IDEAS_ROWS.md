# Step 2274 pending rows (lane 1) — texts known by their opening words

> **FOLDED in the same run.** These eight rows are already in `notes/IDEAS.md` under "Step 2274"; the file is
> kept only because this step's brief names it as a deliverable. Do **not** fold it a second time; it may be deleted
> by the next lane-1 run.

Reading-only step, 2026-12-07, measured with `date -u`: start **10:22:12 UTC**, duplicate screen closed
10:26, stages 1–5 read 10:26–10:52, note written from 10:52. Nothing was run: no test, script, score,
simulation, fit, family narrowing or key, and no eye input file was opened, hashed, searched or measured.
Measured reading is about **22 minutes** across fifteen bodies (writing and folding about 7); the brief's 120-minute floor was **missed**,
and the note says so rather than padding the clock. Full note with links and quotations:
`notes/gather/GATHER_2274.md`; receipts in `results/gather_2274_20261207/`. No lane-1 shared file was edited by
this file; the ledger fold is the same run's separate duty.

**Two-sentence summary for the ledger.** An incipit is a text's opening words used as its name: cataloguing
standards define it as the opening of the *text proper, exclusive of any rubric*, while the manuscript and
incunable usage calls "incipit" the heading sentence that carries title and author and is "independent from the
text", and a good catalogue therefore keeps the heading and the first line in two fields. Every index read —
the Middle English verse index, the Latin *In Principio*, the chant catalogues, the decretal collections — uses the
opening as an entry point and sort key and always adds a second key outside the opening (a shelfmark, an author,
or a number: sub-decimal insertions and "See" links, typed suffixes on a base chant ID, book-title-chapter with an
alphabetical index of introductory words), and when the opening itself was rewritten (Urban VIII's 1632 hymns) the
incipit stopped identifying anything until a variant-numbering device reconnected old and new.

| ID | Hypothesis | Prediction about the published glyphs | Rough cost | Status |
| --- | --- | --- | --- | --- |
| I2274-1 | Rubric-or-text: a heading is not bound by the text's own statistics, so the shared run's regularity tells the two readings apart. | If the shared run is a heading it may break the body's no-adjacent-equal rule or its flat distribution; if it is the text's first words it must obey both, and a shared run that is *more* regular than the bodies fits the heading. | 30 min, positions and types only | unrun |
| I2274-2 | The insufficient-name prediction: every index read adds a second key outside the opening, because a name shared by all members identifies none of them. | If the shared head is a name, at least one discriminator outside the glyph stream must exist for the nine — a panel or place index, or the distinct c0; no such discriminator would argue against the name reading. | 20 min, published positions only | unrun |
| I2274-3 | The formulaic-opener exception: an opening-ordered index had to except a leading "Alleluia", so a formula does not carry the discrimination. | If the eye opening is a formula of the excepted kind, the discriminating material should begin immediately after the fixed run, not inside it; divergence inside the shared run counts against the formula reading. | 1 h, positions only | unrun |
| I2274-4 | Several incipits per work: a prologue, a dedication or a quoted lemma can give one work a second opening. | If the nine are copies whose front matter differs, there should be a second seam before the shared run as well as after it; a single seam only fits a set that starts at the text proper. | 1 h, positions only | unrun |
| I2274-5 | The explicit as fallback: indexes record the end precisely because beginnings are lost or shared. | If the head is the name and the tails are the text, cross-branch equality should rise toward the tail and be highest just where the heads diverge; flat equality across the body argues against a name-plus-text split. | 45 min, positions only | unrun |
| I2274-6 | The revision break: a rewritten opening destroys the identifier, as the 1632 hymn revision did. | If the shared opening were revised during production, copies of different dates would carry two different openings; one opening across all nine is evidence against a revision inside the set. | 30 min, positions only | unrun |
| I2274-7 | The mid-phrase test: an incipit is most obviously not a title when it stops in the middle of a grammatical unit. | A split at 2, 5, 9 or 20 that falls inside a glyph "word" (given a declared word-boundary prior) favours the incipit; a split at a clean boundary favours the title. | 1–2 h, needs a declared word prior | unrun |
| I2274-8 | The address analogue: decretals are known by two words but cited by number, and the two words need the number. | If the nine are one work in nine copies, the only thing separating them should be positional — a panel or place order — with no glyph-level difference inside the shared run at all. | 15 min, positions only | unrun |

Sources for these rows: `notes/gather/GATHER_2274.md` rows S2274-1…-18, F2274-1…-31 (22 counted, 3 background)
and I2274-1…-8. The bodies that decided the most are TEI P5 §11.6 (incipit exclusive of rubric; the Bodleian
rubric/incipit pair), the National Diet Library incunabula glossary ("incipit" as the heading sentence that carries
title and author, "independent from the text"), DIMEV (normalised heading, sub-decimal duplicate numbers, "See"
links, first and last lines recorded for lost beginnings), the *In Principio* manual (incipit more stable than
title; one work may have several incipits; two-word search), the Cantus ID and variant rules (text-plus-genre
identity, typed suffixes, the Alleluia alphabetisation exception), the Urban VIII hymn project (an opening that
was rewritten), and the Catholic Encyclopedia's decretal citation rule ("c. Odoardus, X, III, 23", with the
alphabetical index of introductory words). Not read and named in the note: Sharpe's *Titulus* itself (only its
TMR review), Holtz's "Titre et incipit", Murano's *Initia Operum*, and Mallan's Cassius Dio article.
