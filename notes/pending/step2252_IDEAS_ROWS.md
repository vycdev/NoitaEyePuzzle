# Pending IDEAS rows — step 2252 (lane 2)

For lane 1 to fold into `notes/IDEAS.md`. Reading-only step; no data generated, nothing fitted, no test run.
Report: [GATHER_2252.md](../gather/GATHER_2252.md) · receipts: `results/gather_2252_20261202/`.

**Two-sentence summary.** I read twenty published works on how much information a text carries and on how long a
ciphertext must be before only one reading remains, and the useful finding is that the literature keeps *two*
different lengths apart: a text can be uniquely readable long before its key is unique, by a wide and quantified
margin. The redundancy that any such calculation needs is itself only known to about a third of a bit per character,
so a verdict from a text of roughly a thousand characters has to be written as a conditional statement naming its
object, alphabet, redundancy interval and threshold, not as "longer/shorter than the unicity distance".

| ID | Hypothesis | Expected observation | Test | Result |
|---|---|---|---|---|
| I2252-1 | Any future claim about what the decode determines must name which unicity quantity it uses (key versus plaintext class, alphabet, redundancy estimate and source, threshold and interval). | Claims naming these four fields will not contradict each other; unnamed claims differ by orders of magnitude. | Written template only, from Stinson §3.5, Hellman 1977, van Tilburg–Boekee 1987, Lin 2026. | ADOPTED as a writing rule (F2252-16, -18, -21, -24, -34). No computation. |
| I2252-2 | For a label-permutation puzzle the attainable claim is about a plaintext class, not a key. | Pattern-only channels fix plaintext far earlier than keys. | Written argument from Lin 2026 (18 letters, ≥8! keys), van Tilburg (1,500 vs 25), Cover–Thomas DPI. | CONSISTENT with all three; no new arithmetic. |
| I2252-3 | Redundancy must be carried as an interval, not a point. | Published spread ≈1.06–1.75 bpc and the published sampling interval 1.124–1.467 at S=100 are as large as the effects short-text arithmetic tries to resolve. | Comparison of source-printed values only (Takahira 2016 ansätze; Ren 2019 bootstrap; Cover–King subject spread; Guerrero; Brown 95-symbol). | INTERVAL-CARRYING is the only defensible use; a point estimate overstates precision by ~⅓ bit/char. |
| I2252-4 | The relevant length for feasibility is a measured solver curve, not H(K)/D. | Substitution solving is near-perfect past 200 characters while formula-unicity is 25–28. | Written comparison of Hasinoff 2003 with Stinson §3.5 and Lin 2026. | A SOLVER-LENGTH claim must be measured; no transfer to another alphabet size is asserted. |
| I2252-5 | A family's effective redundancy is what its structure leaves unabsorbed. | Ciphers preserving repeats, isomorphs or flat histograms use a smaller D than the textbook value. | Written argument from Hellman 1977 (3.2 → 2.67 → 0.72 bits; factors 1.2 and 4.4) and Lin's pattern channel. | ADOPTED as a modelling rule for any future near-class family. No computation at any cipher parameter. |

Notes for lane 1: the step also records two negative findings worth keeping — no published Finnish
character-entropy figure was located on open routes, and no source read here evaluates unicity at an alphabet whose
plaintext letters are unidentified (which is the record's own situation).
