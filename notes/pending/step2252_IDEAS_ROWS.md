# Pending IDEAS rows — step 2252 (lane 2)

For lane 1 to fold into `notes/IDEAS.md`. Reading-only step; no data generated, nothing fitted, no test run.
Report: [GATHER_2252.md](../gather/GATHER_2252.md) · receipts: `results/gather_2252_20261202/`.

**Two-sentence summary.** I read twenty-six published works on how much information a text carries and on how
long a ciphertext must be before only one reading remains, and the useful finding is that the literature keeps
*two* different lengths apart and even two different unicity numbers for the same textbook cipher: a text can be
uniquely readable long before its key is unique, and the same 26-letter substitution gives 19, 26, 28 or 200-plus
depending on whether the question is about the worst case, the average, the plaintext or the key. The redundancy
any such calculation needs is itself published only to about a third of a bit per character and moves by nearly a
bit per character with the training corpus, so a verdict from a text of roughly a thousand characters must be a
conditional statement naming its object, alphabet, redundancy interval, candidate count and threshold.

| ID | Hypothesis | Expected observation | Test | Result |
|---|---|---|---|---|
| I2252-1 | Any future claim about what the decode determines must name which unicity quantity it uses (key versus plaintext class, alphabet, redundancy estimate and source, threshold and interval). | Claims naming these fields will not contradict each other; unnamed claims differ by orders of magnitude. | Written template only, from Stinson §3.5, Hellman 1977, van Tilburg–Boekee 1987, Lin 2026. | ADOPTED as a writing rule (F2252-16, -18, -21, -24, -34). No computation. |
| I2252-2 | For a label-permutation puzzle the attainable claim is about a plaintext class, not a key. | Pattern-only channels fix plaintext far earlier than keys. | Written argument from Lin 2026 (18 letters, ≥8! keys), van Tilburg (1,500 vs 25), Ravi–Knight (H(K\|C) = H(M\|C) + log₂ of the unused-letter factorial). | CONSISTENT with all three; no new arithmetic. |
| I2252-3 | Redundancy must be carried as an interval, not a point. | Published spread ≈1.06–1.75 bpc and the published sampling interval 1.124–1.467 at S=100 are as large as the effects short-text arithmetic tries to resolve. | Comparison of source-printed values only (Takahira 2016 ansätze; Ren 2019 bootstrap; Cover–King subject spread; Guerrero; Brown 95-symbol). | INTERVAL-CARRYING is the only defensible use; a point estimate overstates precision by ~⅓ bit/char. |
| I2252-4 | The relevant length for feasibility is a measured solver curve, not H(K)/D. | Substitution solving is near-perfect past 200 characters (Hasinoff) and the modern benchmarks already credited at 2151 reach ~0.7% symbol error only at 256 characters (S2151-6), while formula-unicity is 18–28. | Written comparison of Hasinoff 2003 and S2151-6/-8 with Stinson §3.5, Lin 2026 and Burda 2022. | A SOLVER-LENGTH claim must be measured, and "solved" must name an error tolerance; no transfer to another alphabet size is asserted. |
| I2252-5 | A family's effective redundancy is what its structure leaves unabsorbed. | Ciphers preserving repeats, isomorphs or flat histograms use a smaller D than the textbook value. | Written argument from Hellman 1977 (3.2 → 2.67 → 0.72 bits; factors 1.2 and 4.4) and Lin's pattern channel. | ADOPTED as a modelling rule for any future near-class family. No computation at any cipher parameter. |
| I2252-6 | Any authenticity claim must name a threshold and a count of candidate plaintexts, not only a length. | The practical recipe adds a chosen margin (≈31 vs 25 characters) and solver curves differ by an order of magnitude at the same length. | Written comparison of Shapiro (S2252-26, partial access) with Nair–Yuen 2008 and S2151-6. | ADOPTED as a writing rule; no computation. |
| I2252-7 | A redundancy number must be reported with its estimator's bias bound and its training corpus. | Short-sample bias can be large and one-signed (0.1407·M/N, diverging like ln(M/N)), and the same text moves from 2.40 to 1.49 bpc with 6.4 million characters of same-author priming. | Written comparison of Grassberger 2003, Teahan–Cleary 1996 and Ren 2019. | ADOPTED as a reporting rule; no estimator run. |
| I2252-8 | Split a feasibility claim into a provable ambiguity floor and an assumed expected ambiguity. | For bijective key families the worst case is pigeonhole (W = max(1, M+K−N)); only the average needs a uniformity model. | Written argument from Burda 2022, eqs. (10)–(17). | CONSISTENT with the source; the floor is the only part that survives without a random-cipher assumption. |

Notes for lane 1: the step also records three findings worth keeping — the same textbook substitution cipher has
published unicity values of 19 (worst case, Burda), 26 (average, Burda), 28 (classical, Lin) and 25 (Shapiro's
R = 3.53 version), so "the unicity distance" of a cipher is not a single number even in print; no published
Finnish character-entropy figure was located in this step (lane 1's 2250 owns that ground, so this is not claimed
as new); and no source read evaluates unicity at an alphabet whose plaintext letters are unidentified, which is
the record's own situation.
