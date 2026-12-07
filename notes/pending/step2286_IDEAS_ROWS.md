# Pending rows from step 2286 (lane 2) — for lane 1 to fold into `notes/IDEAS.md`

Step 2286, lane 2, 2026-12-07. Gathering only; nothing tested. Full note: `notes/gather/GATHER_2286.md`.
Counts (six sittings): 39 sources (S2286-1…39), 64 information rows (F2286-1…64), **0 new ideas** (reason below).
Nothing was tested; no eye input was opened, hashed or measured; no arithmetic was done at an eye parameter.

## Two-sentence plain-English summary

I read the U.S. Army's own 1946 volume on German high-level cryptography, two companion volumes on the
German agencies that did the work, two TICOM interrogation reports from the men who ran the attacks, the
U.S. Signal Security Agency's general cryptanalytic history and the British Admiralty's review of its own
naval ciphers, to find out how a real analyst linked two messages that might carry the same text and
aligned the repeated passage when the key and the message headings were gone.
The worked method is a three-step drill — find candidates (by a surviving fragment of the heading, by
repeats of five characters or more between messages, or by a known opening), score every offset of one text
against the other with a coincidence machine, and accept a linkage only on a **second, independent**
agreement at the same separation — and the sharpest figure in the whole reading is the German Army's own
minimum: at least three messages with the same additive, unless the code book was captured, while the
British assessed that with the book a depth of two would do. The second sitting's worked case (Rohrbach,
I-89) shows the drill in full: the pairing is manufactured from identical openings, the acceptance
threshold is calibrated on synthetic text and printed against its chance value, two statistics must agree
jointly, and the surviving grouping must reproduce when split — a test whose measured false-line rate fell
from 30% to 7% to 2.5% as the group was refined.
The fourth sitting added what the drill actually yielded in practice: a central register of pad numbers
broadcast candidate pairs across a whole front, depths of up to eight early and no five-figure traffic
broken after May 1943, about fifty depth cases and on the order of thirty per cent of intercepts in a day's
work, a second numeric floor by system class (six on an unknown book, three on a known one, against two for
a plain additive code with the book), and a failure where a depth of six to eight (peak fifteen) was ample
but the code book and continuity were missing.
The third sitting then found the step the record lacked, in a German lecture report on solving American
machine traffic: before reading anything, the analyst **screened the pair for whether it was worth working
on at all**, using a weighted sum over interval triples with printed boundaries (50,000 or more makes depth
probable, under 40,000 speaks against) and an independent doublet-frequency count (6–8% in a depth against
about 3% in plain text, 2.5% for a pair offset by one); a single guess was then confirmed not by a score but
by **containment** — the derived key material had to be a section of the machine's known key sequences — or
by fitting the letters already placed in the key square. Its limits are equally concrete: a pair can pass
every criterion and still not be workable, on a continuous-key cipher a single dropped symbol destroys the
alignment so only exact procedural copies are usable, and the services that knew all this abolished the
fixed opening altogether.
The fifth sitting adds a depth made inside one long message, whose overlap length was read as a prime machine
cycle, the finding that the machine built to look for more such depths returned only three or four, and two
procedural facts: the crib search belonged to the section registrar, and partial readings were completed from
a pooled "ideal code book" published during the war.
The sixth sitting finally read a keyless alignment drill end to end — a Greek box traffic written out in
vertical strips of varying depth and slid against each other until syllables appeared, its width then fixed
by the stereotyped openings, and a placement accepted only when the letters above *and* below both read —
together with the practitioner's own accounting of where candidate pairs come from (user mistakes, chiefly
one text sent twice or to several addressees) and a head whose position is computed from a count in the body.

## Tier 1 rows (no test run)

| id | hypothesis | expected observation | test | result | one numerical line |
|---|---|---|---|---|---|
| 2286 / 1 | A depth (same-key texts) is not "found" by a single strong repeat but accepted on a **second** coincidence at the same separation | Real services state the rule in that form for at least four different systems | Read (records only) | **GATHERED**, not tested | Vol. II §42c "two groups… at the same interval"; JMA "same page of the key book"; Turmuhr "greater than random" against a bank |
| 2286 / 2 | The historical substitute for a lost heading is a *screening rule on the surviving fragment*, not a content search | An actual service order or review states it | Read | **GATHERED** | Vol. IV: "all messages on the same setting or with indicators differing only in the first two letters"; ADM: comparison set shrank to same-indicator pairs |
| 2286 / 3 | A depth yields text and the key *at those positions* and not the generator | A contemporary statement about a specific machine | Read | **GATHERED** | Vol. II ch. III: "'pure key' did not provide data whereby the wheel settings and pin patterns could [be recovered]"; Russian teleprinter "read… but the machine itself was not solved" |
| 2286 / 4 | The historical signature of a state change inside one message is a *split*: a conjunction of checks valid on a prefix and broken after a point | A worked source names the split rather than treating it as noise | Read | **GATHERED** | I-45: "conditions are fulfilled separately for a left and a right part of the rows of figures" |
| 2286 / 5 | Pure statistics without a crib was demonstrable but unused in practice | A contemporary agency says so | Read | **GATHERED** | Vol. III: Pearson X2 route demonstrated on an artificial 5,000-letter message; "No actual traffic was ever solved by this method" |
| 2286 / 11 | A pair of candidate messages was first *screened* for "is this a depth at all" by a calibrated statistic with printed accept/reject boundaries, before any reading | A worked report prints the statistic, the normalisation and two thresholds plus an uncertainty band | Read (records only) | **GATHERED**, not tested | DF-120: weighted interval triples from the 300 commonest trigraphs, normalised per 100 positions — "50,000 or more make depth probable. Values under 40,000 speak against"; "scattering … especially in short messages" |
| 2286 / 12 | A second, independent and cruder screening criterion existed beside the first (doublet frequency) | A worked report prints both and the value for an off-set pair | Read | **GATHERED** | DF-120: plain English ≈3% doublets; "between 6 and 8 percent … signifies depth"; 2.5% for a pair offset by one |
| 2286 / 13 | A single guess was confirmed not by a score but by *containment* in a known key set | A worked report states the test and its failure | Read | **GATHERED** | I-175: derived pin sequels must be "sections of these sequels"; otherwise "the table is wrong and the supposed word is not there" |
| 2286 / 14 | A proposed word is also checked against already-placed neighbours in the key square | A worked report gives an example where the neighbourhood rejects a plausible word | Read | **GATHERED** | I-191: "COOБЩИТЕ" not "ПОДОШИТЕ", because the neighbours begin with the other letter |
| 2286 / 15 | Repetition is enough to rebuild a key table only within one fixed setting; the work is an iterative loop (partial key → more repeats → more key) | A solver describes the loop in that form | Read | **GATHERED** | I-191: "when these had been only partially recovered one could find further repeats and word structure"; "clearing away the poly-equivalence" |
| 2286 / 16 | On a continuous-key (progressive) cipher, linkage exists only through exact copies made by procedure, and one dropped symbol destroys the alignment | A solver states the practice rule | Read | **GATHERED** | I-169: "broken when messages are received on the same key"; "any omission of cipher text … can mean loss of the key"; work only on "perfectly received" messages |
| 2286 / 17 | Even a genuine repeat drifts: relayed retransmissions differ in punctuation and restarts | A worked case says so | Read | **GATHERED** | I-153: "basically the same but almost certainly with several alterations in punctuation, different mistakes and restarts" |
| 2286 / 18 | A fixed opening at the head is manufactured by enciphering the preamble with the body; its check then sits outside the cipher | A worked case states both halves | Read | **GATHERED** | I-30: "preambles … always enciphered which resulted in stereotyped and known beginnings"; the constant letter "sent in clear and repeated three times" |
| 2286 / 19 | A pair can pass every screening criterion and still be unworkable; a break-in can be "an accident" | A worked failure prints the numbers and the outcome | Read | **GATHERED** | DF-120: 51,000 on 170 letters, all criteria favourable, two break-ins, "a whole day dragging … without any success" until a proper name |
| 2286 / 20 | A target aware of the method abolishes the levers (no fixed opening, no nulls, mid-sentence starts, numbers as doubled letters) | A contemporary report lists the countermeasures | Read | **GATHERED** | DF-120 §D |
| 2286 / 21 | The repeat screen can find nothing on a real pool, and a captured table can do its work instead | Two independent cases | Read | **GATHERED** | I-100: "very few repeats" on ~400 messages, then a captured table; I-102: British met "without any success at all" for the whole war |



| 2286 / 6 | Row length is a security parameter: rows long enough for statistical matching are split in half to defeat it | A service's own security study states the experiment and the adopted split | Read (records only) | **GATHERED**, not tested | SRH-366: 30-letter generatrices matchable; 15-letter halves "no longer as successful" (Friedman, 1 Oct 1937); Friedman memo: 25-letter lines "extremely difficult", 30 easier |
| 2286 / 7 | When indicators are disguised, stereotyped traffic yields candidate overlaps at offsets fixed by the line length, checked by a second plaintext property | A worked case names the offset rule and the check | Read | **GATHERED** | Vol. 5: overlap "some multiple of five apart"; "validity tested by the use of known high frequency differences"; relative indicator table from 0000 |
| 2286 / 8 | Identical text repeated across different systems lets several recipherments be recovered in parallel, and homophone sets be reduced by parallel passages | A contemporary report states it from the solver's side | Read | **GATHERED** | I-120: Stalin order repeated across networks → "recipherments of numerous systems … recovered in parallel"; "common denominator … parallel passages enciphered in different ways" |
| 2286 / 9 | Dummies defeat alignment even when the plaintext is known | A designer/solver says so explicitly | Read | **GATHERED** | I-118 (H 40): "owing to the dummies, it is not possible to line up the clear text with the cipher text accurately enough"; stereotypes/parallels "not compromising" |
| 2286 / 10 | A linkage is accepted only if re-derivation reproduces the grouping; the false-line rate is measurable | A worked case prints the rates | Read | **GATHERED** | I-89: E95 30% wrong lines, E89 7%, E82 2.5% |

## Fifth-sitting rows (2026-12-07, 20:39–20:52 UTC)

| id | hypothesis | expected observation | test | result | one numerical line |
|---|---|---|---|---|---|
| 2286 / 22 | A repeated passage can be aligned inside a *single* long message, and the length of the agreeing run can be read as a cycle of the generator | A worked report gives the run length and the inference drawn from it | Read | **GATHERED** | I-64: "Part of the depth was created within the same long message … a cycle … of about 1450 letters", significant because prime; 1,400 letters of pure key recovered |
| 2286 / 23 | A purpose-built depth locator returns very few usable cases even in service | The report gives the yield | Read | **GATHERED** | I-64: Hollerith machinery "only found three or four more cases and none … furnished as much pure key as the first one" |
| 2286 / 24 | A content crib (place names, set phrases) substitutes for depth while practice is stable, and a change of practice ends it | A solver states both | Read | **GATHERED** | I-64: small depths "but were still able to solve almost all the traffic on … place names and set phrases", until Blocknote spread and "breaking slumped" |
| 2286 / 25 | The crib search was a registry function, not a statistic | An interrogation answer says who searched and from what | Read | **GATHERED** | I-84: "Search for cribs was made by the registrar of each language section, who kept the log books" |
| 2286 / 26 | Partial readings were completed by a pooled "ideal code book" built from many reconstructions and captures and published centrally | A contemporary account states the pooling and publication | Read | **GATHERED** | Werther: "compilation … from the multiplicity of reconstructed and a few captured code books … proved particularly useful in filling out partial recoveries … published a number of times during the war" |
| 2286 / 27 | A minimum depth appears as a *design restriction* on where a machine may be used | A contemporary order says so | Read | **GATHERED** | I-20: SZ 40/42 "only on Linieverkehr … because two messages in depth could be read"; Barbaraschlüssel at up to 100 in depth was "clear text" within a day or two |

## Sixth-sitting rows (2026-12-07, 20:51–21:02 UTC)

| id | hypothesis | expected observation | test | result | one numerical line |
|---|---|---|---|---|---|
| 2286 / 28 | Most candidate pairs in real traffic were supplied by an operator error, not found by search | A chief of the theoretical section gives a proportion and names the errors | Read | **GATHERED** | I-2: "80% of the breaks came about as a result of mistakes by the users"; the errors are one text in two systems, one text to several addressees, stereotyped beginnings/endings |
| 2286 / 29 | Against a one-time pad the only standing route is a repeat search, and it was judged hopeless | A practitioner states both | Read | **GATHERED** | I-2: "only observed and searched for repeats"; "it was realised that it could not be broken" |
| 2286 / 30 | A disguised indicator can still serve if its *distance* is constant | A worked system uses the interval rather than the value | Read | **GATHERED** | I-2: the enciphered indicator "usually occurred with the same interval" and "was also used in breaking" |
| 2286 / 31 | Depth supply, not method, separated the services that could read a machine | Two services on the same machine compared by one prisoner | Read | **GATHERED** | I-6: Navy "few depths … two or three days altogether"; OKW/Chi Army Hagelin "most days by means of depths, with 24 hour lag" |
| 2286 / 32 | A depth-free attack has a printed material threshold | A solver gives the trial size and the guarantee size | Read | **GATHERED** | I-6: "worked on one trial day with 30,000 letters, and failed on another. To guarantee success, a 100,000 would be needed"; key recovery: 39 letters, then "100 would nearly always succeed" |
| 2286 / 33 | Alignment without a key or a crib is staff work and was a named last resort | A report says who did it and how it was regarded | Read | **GATHERED** | I-160: "'Sliding', also called 'dragging' was looked on as a last resort and was carried out by a large staff" |
| 2286 / 34 | A key width can be *excluded* by message lengths under a rule of practice | A report gives the rule and the procedure | Read | **GATHERED** | I-160: "cipher regulations strictly forbid so-called 'full cages'"; widths that would make a full cage "could then be discarded", combining all messages of one indicator group |
| 2286 / 35 | A head's position can be computed from a count in the body, with a check immediately after it | A worked table gives lengths and positions | Read | **GATHERED** | I-160: "The first and second digits of the number of groups are added, giving the position of the indicator group. The following group is always the check group" |
| 2286 / 36 | The keyless alignment drill is stated as sliding strips of varying depth until language appears, with the width then fixed by stereotyped openings | One report describes the first break, the confirmation and the width range | Read | **GATHERED** | I-170: strips "slid … until a few Greek syllables appeared above one another"; openings "parakalw", "enaferw", "apesteilaren"; width "between 15 and 22 columns"; 50–60% read |
| 2286 / 37 | A placement is accepted when *both* layers read, and a linkage can pass that test and still be the wrong model | A report states the test and then records the surprise | Read | **GATHERED** | I-170: "confirmed when both the upper and lower letters made sense"; a repeated passage gave a box length correctly and "it was in fact a question of double boxes" |

## Ideas: none

Two candidate ideas were considered and both fail the standing rule (an idea whose answer the record
already holds is not an idea):

1. *"A true depth shares separations rather than symbols, so a pairing should be accepted only if the
   multiset of within-window repeat intervals agrees across the pair."* The record already holds the
   stronger fact (the windows match after relabelling; 246 aligned pairs), so the weaker prediction is
   implied and adds nothing new.
2. *"Matching offsets should be closed under composition, because the derived quantity is a schedule."*
   F2240-10 already holds the composition algebra for the bijections, and 2255 exhausted the chaining
   question.
3. *"Where two copies of one text are offset, the alignment is restored by deleting one symbol at the
   divergence"* (the third sitting's offset rule). The record already holds windows of differing lengths
   and the 246-pair alignment after relabelling, so the prediction is implied by accepted facts.
4. *"If the opening's place were computed from a count in the body, the nine lengths would determine where
   it sits."* The head is at one fixed place in all nine messages and does not move with length, so the
   prediction is contradicted by the published glyphs. The *mechanism* is kept as a rule for judging
   (below), not as an idea.

## Not an idea, recorded for the reviewer

The material supplies four **rules for judging a reading**, which the standing rule keeps out of the idea
table but which a later step may want: (a) two independent statistics must peak at one offset; (b) the
offset relation recovered from one pair must predict a third window; (c) a candidate must beat a bank of
per-position distributions, not just its partner; (d) a conjunction of relations must hold across the span;
(e) a proposed grouping must reproduce when split (the continuation's addition); (f) a candidate pair must
pass the calibrated depth criterion with its boundary and its stated uncertainty band (the third sitting's
addition); (g) a proposed placement must read in **both** layers, not only the one assumed (the sixth
sitting's addition); (h) a candidate width that a rule of practice would make impossible is excluded rather
than scored (the sixth sitting's addition).
Each is written up with its cost in `notes/gather/GATHER_2286.md` Stage 6 and none was run.
