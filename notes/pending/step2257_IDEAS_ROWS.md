# Step 2257 pending rows (lane 2) — Sacco's solution and Friedman's isomorph attack on irregular progressive alphabets

Reading-only step, 13:54–15:2x UTC, 2026-12-02. Nothing was run. These are the **9** unrun rows from
`notes/gather/GATHER_2257.md` (section *Ideas*), in the ledger's Tier 1 shape; lane 1 owns `notes/IDEAS.md` and should
fold or strike them there. The step's reconciliation is not an idea and is not tabled here; it is a proposed **wording
correction to F2228-23**, recorded at the foot of this file.

| # | Idea | Hypothesis (one line) | Prediction about the published glyphs | Test | Result |
|---|---|---|---|---|---|
| 1 | I2257-1 | An interrupted-key progression is anchored by a single trigger letter that restarts the alphabet series. | One glyph's occurrence pattern explains the offsets between the windows; if the offsets match no single glyph's positions, the reset reading fails. | Synthetic interrupted-key plants, then a read-only comparison against the record's offset list. | unrun |
| 2 | I2257-2 | The windows are latent repetitions enciphered at a cyclical offset (the MCA §64 situation). | Windows come in two or three sets whose internal gap patterns coincide exactly after an integer offset; every window having a distinct gap pattern refutes it. | Bookkeeping over the published window alignments. | unrun |
| 3 | I2257-3 | A periodic step pattern (1-2-3 or 2-5-7-3-1) is present, so transcription at the pattern length should raise column monoalphabeticity. | A χ/φ rise at exactly one candidate pattern length and not at its neighbours. | Declared transposition widths with matched shuffles. | unrun |
| 4 | I2257-4 | The alphabets are unrelated rather than shifted copies of one component, so chaining cannot leave the relabelling class. | Every chained "value" is free up to a common relabelling; no naming of a plaintext letter survives a relabelling. | Structural check of the chained equivalences; no fit. | unrun |
| 5 | I2257-5 | The maker used a dinome/frequential matrix of the kind Sacco's manual is cited for (100 cells, double-transposed). | Glyph pairs behave like two independent coordinates, not one shared symbol: no adjacent equality within a coordinate, different repeat profile. | Synthetic dinome plants at the eyes' length and alphabet. | unrun |
| 6 | I2257-6 | A Kryha-style fixed gear drives the progression, so the step cycle has few distinct values. | Offset statistics cluster into a small number of step classes; all-distinct offsets refute it. | Synthetic fixed-gear plants, then a read-only offset tally. | unrun |
| 7 | I2257-7 | A probable-word attack of the A60206 kind is defined only if one window's equality pattern matches a candidate word exactly. | At most one or two words fit a window without edits; no fit at all kills the route for that window. | Interval-pattern matching against a declared word list; no key work. | unrun |
| 8 | I2257-8 | If a trigger letter exists, it cannot lie between two copies of a repeat (MC III §21c), so the repeat map excludes glyphs. | A non-trivial excluded set that shrinks as more repeats are used. | Set arithmetic over the published repeat map. | unrun |
| 9 | I2257-9 | A text-derived (autokey) progression leaves monoalphabetic conditional distributions at exactly one interval. | Monoalphabeticity at one interval and not at others; all intervals looking alike refutes it. | Conditional distributions with volume checks, matched nulls. | unrun |

**Two-sentence summary.** The step read the classical progressive-alphabet and isomorph literature, including Friedman's
worked isomorph solutions and a 1950s method memorandum, and found that these methods recover the cipher *alphabet
component* or the relative *offsets* of messages that share one keying sequence, never an arbitrary irregular step list,
and that they need either a repeating step pattern, a restart anchor, or a known period. The record's F2228-23,
"Sacco's solution, Isomorphism, Friedmans technique", turns out to be a lecturer's three-word annotation of a borrowed
taxonomy with a bibliography pointer to Sacco's 1947 manual, which no reachable library copy allows one to read, so no
readable text and no key appeared and nothing was tested.

**Proposed wording correction for F2228-23 (lane 1 decision).** The row should be marked as a *bare taxonomy entry*
rather than as evidence that a method exists: Lanaki's Lecture 9 says the classification is his own rearrangement of
Lauer's, the entry gives no inputs, yield or page reference, and the Sacco third of it is a bibliography line for the
1947 *Manuale*, which is lending-restricted in its only English form. The two methods that do exist in the classical
record should be described in their own rows: isomorph chaining to an *equivalent* primary component (MCA II ch. IX
§§64, 71; MC III §28, five isomorphs of 10–11 letters in three messages), and χ/κ distribution matching to the
component and the relative offsets of messages in one keying sequence (MCA §§69, 72; MC III §§41–51), neither of which
recovers an arbitrary irregular step sequence, and both of which defer mechanical progression to a "next text" that the
interim edition never issued.

## Session 2 additions (14:32 onward, same step, same note)

The second session read the worked attacks on irregular progressive machines (Hitt 1929/1930, a 1942 Kryha working paper,
Callimahos 1973 and 1977) and the 1937 isomorph-locator documents. Four further unrun rows, in the same Tier 1 shape; lane
1 owns `notes/IDEAS.md`.

| # | Idea | Hypothesis (one line) | Prediction about the published glyphs | Test | Result |
|---|---|---|---|---|---|
| 10 | I2257-10 | A cyclic irregular progression of cycle length L can produce isomorphs only at offsets that are multiples of L. | The pairwise offsets of the eighteen windows share a common factor; pairwise-coprime or scattered offsets refute the cyclic reading. | Bookkeeping over the published window alignments; no cipher work. | unrun |
| 11 | I2257-11 | Passages enciphered at coinciding relative shifts can have their column distributions pooled to fill each other's gaps. | A set of column pairs whose pooled distributions are clearly more monoalphabetic than random pairs of columns. | Declared pair list with matched shuffles. | unrun |
| 12 | I2257-12 | If the alphabets are shifted copies of one component, letters should be pooled by cumulative shift rather than by position, and the right cycle length is the one that makes that pooling monoalphabetic. | Exactly one width-and-phase gives an average index of coincidence above the shuffled controls, with every neighbouring width at the random value. | Declared width menu, phases and nulls; distinct from I2257-3, which pools by position. | unrun |
| 13 | I2257-13 | A machine-like step sequence consists of small integers with few repeats rather than uniform draws. | A shift series read off a hypothesised component concentrates on small values with repeated blocks; a uniform spread refutes it. | Synthetic fixed-gear plants first, then a read-only tally. | unrun |

**Two-sentence summary (whole step, revised).** The step read the classical progressive-alphabet and isomorph literature
and found that the record's taxonomy row is a lecturer's three-word annotation with a bibliography pointer, while the two
methods it names are real: the isomorph attack was mechanised as a pattern-and-sort search by 1937, and five documents
give worked attacks on an irregular progressive machine that recover the component, the selector position and the step
sequence itself — always with one component shifted, a known or few-valued cycle, messages in one phase, and a format crib
for the step values. Sacco's manual could not be read on any route and the only downloadable Sacco text has no progressive
content, so that third of the claim stays a citation; no readable text or key appeared and nothing was tested or scored.

## Session 3 additions (same step, same note)

**Correction to the two-sentence summary above.** The summary's claim that the methods never recover an arbitrary
irregular step list is superseded inside the same step's note: the second session read five worked attacks on an
irregular progressive *machine* (Hitt 1929/1930, NR2417 1942, Callimahos 1973, MCA III §52–53) that do recover the step
sequence, given a machine-type invariant, a known or few-valued cycle, one phase, and a format crib or the known cycle.
The third session adds the Sacco side: an Italian 1928 handbook credits Sacco with decryption methods and states them as
the Kasiski-type key-length and column method, harder on underived alphabets and needing much more traffic — a method for
periodic polyalphabetic systems, not for irregular per-position stepping.

| # | Idea | Hypothesis (one line) | Prediction about the published glyphs | Test | Result |
|---|---|---|---|---|---|
| 14 | I2257-14 | A structural invariant (reciprocity, family partition, fixed relabelling) survives across the window pairs, as in MCA §77e. | Implication sets from different window pairs intersect non-trivially; a matched shuffle gives none. | Bookkeeping with matched shuffles. | unrun |
| 15 | I2257-15 | The step schedule is a keyed generator of the AMC §41d/§44e kind (numeric key sequence, interruption rule, decimal expansion). | One declared generator reproduces the offset multiset better than chance. | Bookkeeping over the published offsets, declared menu. | unrun |
| 16 | I2257-16 | A plugboard-style relabelling between two cryptoperiods makes the composed alignment map an involution. | At least one window pair yields an involutive alignment; a non-involutive map refutes it. | Bookkeeping. | unrun |

**Wording note for F2228-23 (beyond the correction above).** The course that printed the row classifies polyalphabetic
systems as periodic or non-periodic and puts "Progressive Alphabet Ciphers ... used either in regular succession ... or in
irregular order according to a prearranged shift" under the **periodic** head, so the row names a cyclic irregular
progression rather than an aperiodic step list; and the same course (Lecture 15) warns that for an unknown cipher alphabet
"isomorphs may not be produced by the system" and that each column needs "15 - 20 letters minimum". Both qualifications
belong with the row if lane 1 marks it.

## Session 4 additions (15:27–15:46 UTC, same step, same note)

The fourth session read the 1935 *Advanced Military Cryptography* §§41, 44e, 45 and Section XII §§59–60: the keyed
100-alphabet schedule with its indicator-initial convention, and the Wheatstone dial, the one classical irregular
progressive device whose step is derived from the plaintext rather than from a key — described and worked in the course,
with a doubles rule and a strip equivalent, but with no attack anywhere in that course. Two further unrun rows; lane 1
owns `notes/IDEAS.md`.

| # | Idea | Hypothesis (one line) | Prediction about the published glyphs | Test | Result |
|---|---|---|---|---|---|
| 17 | I2257-17 | The shared opening glyph is an *indicator* in the AMC §44e convention ("the indicator letter ... given as the initial letter of the cryptogram"), labelling a keyed schedule rather than carrying text. | One schedule from a declared contemporaneous menu decodes all nine bodies with the opening glyph excluded; needing different schedules despite one shared indicator refutes it. | Bookkeeping on a declared menu; no fitting. | unrun |
| 18 | I2257-18 | The maker used a Wheatstone-type device, where the step depends on the plaintext letter's position and a doubled plaintext letter is replaced by an infrequent one. | No plaintext doubles in any recovered text, and every window-to-window alignment map is a power of one displacement; a map outside that cyclic group refutes the device reading. | Synthetic plants first, then bookkeeping. | unrun |

**Two-sentence summary (whole step, final).** Four sessions of reading found that the record's taxonomy row is a
lecturer's three-word annotation with a bibliography pointer to a manual nobody has a readable copy of, and that the two
methods it names are real and were read from worked cases: isomorph chaining yields an *equivalent* component, and the
Kryha working papers recover the component, the selector position and the step sequence itself, always with one shared
component, a known or few-valued cycle, one phase and a format crib, while the aperiodic case is treated as key material
carried by an indicator. The last session added the one classical device whose progression is plaintext-driven — the
Wheatstone dial, with its 27/26 circles, its doubles rule and its strip equivalent — printed in full with no attack, and
nothing readable, fitted or scored appeared anywhere in the step.

**Wording note for F2228-23 (third qualification).** All of the worked attacks on irregular progression in the literature
read here are on *key-driven* machines whose alphabets are shifted copies of one component; the course's own text-driven
device (Wheatstone, §60) is printed without an attack, and the 1977 diagnosis explains why (isomorphs at "no consistent
factorable interval", κ inapplicable). So even the "isomorphism/Friedman" third of the row should be read as a statement
about key-driven cyclic progressions, not about a plaintext-driven or aperiodic one.

## Session 5 closeout (15:34–15:44 UTC, same step)

No new source row was added and no further idea is proposed: the fifth session spent its reading window on the modern
isomorph-statistics corner, and every route (HAL, arXiv, OpenAlex, Semantic Scholar, Cryptocellar's index) answered
empty, an error, or only material already read; the route list is in `results/gather_2257_20261202/ROUTE_NEGATIVES_SESSION5.md`.
The whole step therefore stands at 18 unrun rows above and the wording corrections to F2228-23 already stated, of which
the decisive one is that the isomorph and Friedman thirds should be read as attacks on *key-driven cyclic* progressions
whose alphabets are shifted copies of one component, not on a plaintext-driven or aperiodic system. Reading closed at
15:44:57 UTC in session 6 (correction: session 5 itself closed at 15:38:59, so the mark was crossed in session 6, not
in session 5), reaching the continuation's 110-minute mark while leaving the 120-minute reading floor unmet; nothing was
generated, fitted, scored or run, and no readable text appeared.

## Session 6 closeout (15:39–15:45 UTC, same step) — the duplicate-edition check

Session 6 read the one unread body left on the line, TM 11-485 *Advanced Military Cryptography* (1944), the wartime
training edition of the same title as the 1935 issue already credited as S2257-34, and added **no new information row and
no new idea**: the 1944 edition reprints §45's "cannot avoid being cyclic in operation" theorem verbatim from 1935 and
1943, reprints the Wheatstone §60 with no attack, and its §41 "Progressive-alphabet systems" exists only as a table-of-
contents line in the available text layer. The one thing it adds is a third dated printing of the indicator-as-first-
letter convention ("the indicator letter H given as the initial letter of the cryptogram"), which strengthens that
wording note rather than changing it. *Military Cryptanalysis* Part IV (1941) was screened for its two "progression"
passages and they are transposition material, already covered at step 2255; neither volume contains the word "isomorph".
So the step's counts stand at 25 counted information items, 18 unrun ideas, and the F2228-23 wording corrections above,
the decisive one unchanged: the row's isomorph and Friedman thirds describe attacks on *key-driven cyclic* progressions
whose alphabets are shifted copies of one component, and no printing read here supplies a method for an arbitrary
per-position step list. Reading closed at 15:44:57 UTC, the continuation's 110-minute mark crossed within 2 minutes of the
last source read; the 120-minute reading floor was not reached, because every remaining body on the line was refused at
the provider or already read. Nothing was generated, fitted, scored or run, and no readable text appeared.
