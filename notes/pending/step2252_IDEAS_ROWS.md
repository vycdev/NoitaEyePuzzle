# Step 2252 — pending IDEAS rows (lane 2)

Lane 1 folds these into `notes/IDEAS.md`; this lane does not edit that file. Reading only: no data generated,
nothing fitted, no test run, no Eye input read or hashed.

## Summary for the ledger (two sentences)

I read forty-three published works on language redundancy and unicity distance — Shannon 1951, the classical and
modern entropy estimators, four information-theory textbooks and one modern applied-cryptography textbook, solver
benchmarks, a 2026 model-based replay, a cryptanalysis monograph and a Ukrainian replication — and found that the
length at which a ciphertext becomes
readable is not a property of the language but of the reading method: the same cipher needs 28 letters by the
textbook formula, 78 for a bigram attack and 38 for an octagram attack, and 47 versus 491 for a rotor cipher under
monograms, while the standard modern text has dropped the length question altogether and kept only the key-length
theorem.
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

Reading and writing minutes: reading about 88, writing/revision/checks about 46, wall about 136 (four sessions;
clock in the note). Both the 120-minute reading floor and the continuation's 110-minute marker were missed, and the
note records the reasons (three refused metadata routes, one Cloudflare challenge) rather than rounding up.
