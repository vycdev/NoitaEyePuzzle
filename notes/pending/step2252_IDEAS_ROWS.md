# Step 2252 — pending IDEAS rows (lane 2)

Lane 1 folds these into `notes/IDEAS.md`; this lane does not edit that file. Reading only: no data generated,
nothing fitted, no test run, no Eye input read or hashed.

## Summary for the ledger (two sentences)

I read forty-five published works on language redundancy and unicity distance — Shannon 1951, the classical and
modern entropy estimators, four information-theory textbooks and one modern applied-cryptography textbook, solver
benchmarks, a 2026 model-based replay, a cryptanalysis monograph and a Ukrainian replication — and found that the
length at which a ciphertext becomes
readable is not a property of the language but of the reading method: the same cipher needs 28 letters by the
textbook formula, 78 for a bigram attack and 38 for an octagram attack, and 47 versus 491 for a rotor cipher under
monograms, while the standard modern text has dropped the length question altogether and kept only the key-length
theorem, although a current open course chapter still teaches the classical definition and ships a per-model-order
entropy table in code.
Nothing here decodes, scores or fits the eyes and no formula was evaluated at their parameters; the usable
conclusion is a writing rule, that any future claim about a fixed number of glyphs must name its object (key or
plaintext class), its alphabet, its length-indexed redundancy and the effective unicity length of the judge it
uses, and must quote an interval rather than a point.

## Tier 1 rows

| ID | Hypothesis | Expected observation | Test | Result |
|---|---|---|---|---|
| I2252-2 | For this puzzle the attainable claim is about a plaintext class, not a key. | Label-permutation ciphers transmit only the repetition pattern, so plaintext identification can precede key identification widely. | Written argument from the pattern-only channel, the 1,500-versus-25 comparison and the 18-letters-versus-8! result. | Consistent with all three; no computation. |
| I2252-3 | Redundancy numbers must be carried as intervals. | The published spread (about 1.06–1.75 bits per character) and the sampling interval at the sample size earlier studies used (1.124–1.467) are as large as the effects a short-text arithmetic tries to resolve. | Written comparison of six published estimates. | Interval-carrying adopted as a reporting rule. |
| I2252-4 | The relevant length is the solver curve, not the formula. | Published substitution solving is near-perfect past 200 characters while formula-unicity is 25–28. | Written comparison of four sources. | A feasibility claim must be measured, not derived. |
| I2252-14 | The length any verdict can trust is set by the judge's *effective* redundancy, which is measurable without any puzzle input. | Replacing the language redundancy with the redundancy of the statistic an attack uses turns 28 into 78 (bigrams) and 47 into 491 (monograms); a scorer's usable length is longer than the formula's, and a stronger search can make short texts worse. | Written comparison of the effective-unicity definition with the record's 2249 judge-calibration findings. | Adopted as the governing rule for any future fixed-length claim. |
| I2252-15 | Pre-processing choices belong inside the reported interval. | A published replication's trimming level moves its estimate by about 0.25 bits per character, over twice its own 95% interval width. | Written comparison of that table with its bootstrap interval. | Adopted as a reporting rule. |
| I2252-18 | The exponent describing short-length redundancy is method-dependent, so it belongs in the interval rather than in a constant. | Guessing-based estimates bound the exponent at 0.5 while universal-coding estimates bound it at 0.8 for the same six languages, and a third family fits 0.949. | Written comparison of the three families with their published figures. | Adopted: quote the exponent with its estimator family and both bounds. |
| I2252-19 | A claim about N glyphs must name which *kind* of security question it answers, because modern practice answers a third kind. | In 900 pages of the standard applied text "equivocation" never occurs and "unicity" occurs once, about packet sequence numbers; the modern definition is advantage against a named game, per adversary, not a length. | Written comparison of that absence with the retained key-length theorem (\|K\| ≥ \|M\|) and with the published critiques. | Adopted as a writing rule: state the object and the tradition; appeal to modern practice neither for nor against a unicity number. No computation. |
| I2252-20 | Any language-redundancy sentence must be per-language and per-register; the record's own Finnish pair shows why. | The two published Finnish–English bigram figures are 0.072 bits apart and a register change moves a Finnish word figure by a letter, so "Finnish is more redundant" is unsupported. | Written comparison of the 2250 credits with the 2019 replication's sampling interval. | Adopted: quote the pair with corpus and method. Corrects the note's earlier blanket "no Finnish figure" line. No computation. |
| I2252-21 | A judge's usable length is best reported as a null/signal *ratio pair* plus the counts it needs, not as a length. | The founding statistical paper of the tradition states a null (.038) and a signal (.066) coincidence ratio and calls the decision available "as soon as" the ratio is computed, with no length figure and a correction factor for unequal counts; modern effective-unicity work supplies the length that ratio needs to separate. | Written comparison of the 1922 passage with the effective-unicity definition and this lane's 2249 calibration findings. | Adopted as a reporting rule: quote the judge's null and signal ratio alongside its effective unicity length, because the ratio is testable on matched salads while the length is not. No computation. |

Reading and writing minutes: reading about 85 measured, writing/revision/checks about 35, wall about 114 (seven
sessions; clock in the note). The guide's 120-minute reading floor was not met (85 measured minutes); the
continuation's 110-minute wall marker at 11:39 UTC was reached in the seventh session, which opened no new body
because only refused metadata routes and sub-two-minute snippets were available, and it records that rather than
padding the count. Each refused route is named in the note (seven refused metadata/venue routes in total).

Fifth-session addition for the ledger: a 2025–26 open course chapter (S2252-44, Naskręcki ch. 13) was read as a
supporting body. It still defines unicity as the length at which the *expected* spurious-key count "drops to zero"
and still ships a per-model-order English entropy table (4.19/3.56/3.0/1.3 bits) in code, with "equivocation"
absent from the chapter. The narrow point: the classical quantity survives where classical ciphers are taught and
has vanished where security is defined as an adversary's advantage, so a later claim may cite neither tradition as
authority — only state its object and its tradition.

Sixth-session addition for the ledger: Friedman's 1922 War Department technical paper on the index of coincidence
(S2252-45) was read at its decision pages. The founding statistical criterion of classical cryptanalysis is stated
there as a **ratio pair** — expected coincidence ratios .038 for an incorrect assumption against .066 for a correct
one — with the decision described as available "as soon as" the ratio is computed, and with a correction factor for
unequal column counts rather than any statement of how many letters are needed. That is the pattern the ledger row
I2252-21 asks later work to follow: quote the judge's null and signal values, which can be measured on public
salads, alongside any length figure, which cannot be tested without the puzzle input.

Totals for the ledger: 45 new sources, 85 quotation rows (25 counted items, 60 supporting), 21 ideas; no duplicate
was newly credited; four bodies remain available only through a rendering or a single chapter, each flagged in the
note.
