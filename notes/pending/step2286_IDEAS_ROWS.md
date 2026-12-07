# Pending rows from step 2286 (lane 2) — for lane 1 to fold into `notes/IDEAS.md`

Step 2286, lane 2, 2026-12-07. Gathering only; nothing tested. Full note: `notes/gather/GATHER_2286.md`.
Counts (both sittings): 17 sources (S2286-1…17), 28 information rows (F2286-1…28), **0 new ideas** (reason below).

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

## Tier 1 rows (no test run)

| id | hypothesis | expected observation | test | result | one numerical line |
|---|---|---|---|---|---|
| 2286 / 1 | A depth (same-key texts) is not "found" by a single strong repeat but accepted on a **second** coincidence at the same separation | Real services state the rule in that form for at least four different systems | Read (records only) | **GATHERED**, not tested | Vol. II §42c "two groups… at the same interval"; JMA "same page of the key book"; Turmuhr "greater than random" against a bank |
| 2286 / 2 | The historical substitute for a lost heading is a *screening rule on the surviving fragment*, not a content search | An actual service order or review states it | Read | **GATHERED** | Vol. IV: "all messages on the same setting or with indicators differing only in the first two letters"; ADM: comparison set shrank to same-indicator pairs |
| 2286 / 3 | A depth yields text and the key *at those positions* and not the generator | A contemporary statement about a specific machine | Read | **GATHERED** | Vol. II ch. III: "'pure key' did not provide data whereby the wheel settings and pin patterns could [be recovered]"; Russian teleprinter "read… but the machine itself was not solved" |
| 2286 / 4 | The historical signature of a state change inside one message is a *split*: a conjunction of checks valid on a prefix and broken after a point | A worked source names the split rather than treating it as noise | Read | **GATHERED** | I-45: "conditions are fulfilled separately for a left and a right part of the rows of figures" |
| 2286 / 5 | Pure statistics without a crib was demonstrable but unused in practice | A contemporary agency says so | Read | **GATHERED** | Vol. III: Pearson X2 route demonstrated on an artificial 5,000-letter message; "No actual traffic was ever solved by this method" |

| 2286 / 6 | Row length is a security parameter: rows long enough for statistical matching are split in half to defeat it | A service's own security study states the experiment and the adopted split | Read (records only) | **GATHERED**, not tested | SRH-366: 30-letter generatrices matchable; 15-letter halves "no longer as successful" (Friedman, 1 Oct 1937); Friedman memo: 25-letter lines "extremely difficult", 30 easier |
| 2286 / 7 | When indicators are disguised, stereotyped traffic yields candidate overlaps at offsets fixed by the line length, checked by a second plaintext property | A worked case names the offset rule and the check | Read | **GATHERED** | Vol. 5: overlap "some multiple of five apart"; "validity tested by the use of known high frequency differences"; relative indicator table from 0000 |
| 2286 / 8 | Identical text repeated across different systems lets several recipherments be recovered in parallel, and homophone sets be reduced by parallel passages | A contemporary report states it from the solver's side | Read | **GATHERED** | I-120: Stalin order repeated across networks → "recipherments of numerous systems … recovered in parallel"; "common denominator … parallel passages enciphered in different ways" |
| 2286 / 9 | Dummies defeat alignment even when the plaintext is known | A designer/solver says so explicitly | Read | **GATHERED** | I-118 (H 40): "owing to the dummies, it is not possible to line up the clear text with the cipher text accurately enough"; stereotypes/parallels "not compromising" |
| 2286 / 10 | A linkage is accepted only if re-derivation reproduces the grouping; the false-line rate is measurable | A worked case prints the rates | Read | **GATHERED** | I-89: E95 30% wrong lines, E89 7%, E82 2.5% |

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

## Not an idea, recorded for the reviewer

The material supplies four **rules for judging a reading**, which the standing rule keeps out of the idea
table but which a later step may want: (a) two independent statistics must peak at one offset; (b) the
offset relation recovered from one pair must predict a third window; (c) a candidate must beat a bank of
per-position distributions, not just its partner; (d) a conjunction of relations must hold across the span;
(e) a proposed grouping must reproduce when split (the continuation's addition).
Each is written up with its cost in `notes/gather/GATHER_2286.md` Stage 6 and none was run.
