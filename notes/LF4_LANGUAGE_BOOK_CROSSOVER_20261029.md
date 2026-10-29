# LF4 language and book assignment crossover — October 29, 2026

**The prespecified FI > EN triangle-floor comparison does not reject:** 7 pairs succeeded only on FI, 11 only on EN, 7 on both and 39 on neither; exact one-sided p = **0.8810577393** on 18 discordances. This is not evidence that the assignments are equivalent. No readable Eye text appeared or was sought; only synthetic public-text inputs were used. There is no recovery-gate, actual-bit, cipher SIGNAL or Tier 2 credit.

## Design and pilot

The fixed source is 271 A+BE3, with the TC8 law and LF4/K0 definitions disclosed in the [prior convention](../results/lf4_independent_replication_20261029/CONVENTION.md), the task-local [factory](../results/lf4_language_book_crossover_20261029/factory.cjs), [protocol](../results/lf4_language_book_crossover_20261029/PROTOCOL.json) and [dependency pins](../results/lf4_language_book_crossover_20261029/INPUTS.json). The nine pinned books are EN 1400, 1342, 5186 and FI 11940, 13691, 13920, 36190, 7000, 45046. The original modulo-9 slot and its +3 modulo-9 counterpart each give 32 EN and 32 FI cases among 64 underlying IDs; all nine slots occur across the two assignments. Every ID uses the same source-edit namespace and key seed in both assignments, but the two alphabet sizes induce different realized keys. Within each assignment both arms share the actual plaintext, deck, shuffle, TC8 actions, readers and reservoirs. This intervention bundles book, alphabet and induced key law; it does not isolate language causally.

The disjoint eight-ID pilot gave **4 FI-only, 1 EN-only, 1 both, 2 neither**, tie rate **37.5%**. With independent favorable discordance probability .8 and this tie rate, the unconditional multinomial/binomial power at 64 pairs is **0.989113**, and the projected 40-discordance attainable p floor is **9.09495×10⁻¹³**. These calculations concern that stated alternative only. The pilot passed its power and instrument gates. Its complete generation, physical checks, null validation and full regeneration took 127.77 s; the 2× extrapolated main allowance was 2,044.38 s plus a separate 1,200 s delivery reserve. Details and the sealed IDs are in [PILOT.json](../results/lf4_language_book_crossover_20261029/PILOT.json) and [STUDY_SEAL.json](../results/lf4_language_book_crossover_20261029/STUDY_SEAL.json).

The main test is the one-sided fair-sign binomial tail for FI-only versus EN-only triangle hits, with alpha .05. Its observed attainable floor is 2⁻¹⁸ = **0.0000038147**. The binomial reference assumes exchangeable discordance directions under its null; matched seeds and book balancing do not prove this assumption or generalization to other books or languages. The two assignments and the two arms are not independent replicate groups.

## Results

Floor order is passages / extras / max offsets / closures / noncommuting / triangle. Counts in the assignment rows are out of 32, and pooled rows are out of 64; joint means all six floors in the same packet.

| Arm | Assignment | Language | Six floor hits | Joint |
|---|---|---|---|---:|
| LF4 | legacy | EN | 23 / 24 / 20 / 23 / 23 / 7 | 6 |
| LF4 | legacy | FI | 26 / 27 / 25 / 26 / 25 / 6 | 5 |
| LF4 | swapped | EN | 28 / 30 / 27 / 29 / 29 / 11 | 10 |
| LF4 | swapped | FI | 23 / 23 / 21 / 22 / 22 / 8 | 8 |
| LF4 | pooled | EN | 51 / 54 / 47 / 52 / 52 / 18 | 16 |
| LF4 | pooled | FI | 49 / 50 / 46 / 48 / 47 / 14 | 13 |
| K0 | legacy | EN | 30 / 31 / 31 / 30 / 30 / 15 | 15 |
| K0 | legacy | FI | 31 / 31 / 31 / 30 / 30 / 17 | 16 |
| K0 | swapped | EN | 30 / 31 / 30 / 30 / 30 / 13 | 12 |
| K0 | swapped | FI | 32 / 32 / 32 / 32 / 32 / 17 | 17 |
| K0 | pooled | EN | 60 / 62 / 61 / 60 / 60 / 28 | 27 |
| K0 | pooled | FI | 63 / 63 / 63 / 62 / 62 / 34 | 33 |

The descriptive LF4-minus-K0 floor differences in the same order are legacy EN **−7/−7/−11/−7/−7/−8**, legacy FI **−5/−4/−6/−4/−5/−11**, swapped EN **−2/−1/−3/−1/−1/−2**, and swapped FI **−9/−9/−11/−10/−10/−9**. Joint differences are −9, −11, −2 and −9, respectively. Mean paired S2 differences are −30.625, −35.1875, −28.375 and −21.21875, respectively. These are descriptive matched contrasts, not additional tests.

Triangle opportunities count oriented closed span triples and distinct-label comparisons within them; they are not independent trials. LF4 EN has **33,684 oriented cycles / 667,116 label agreements / 0 conflicts**; FI has **33,228 / 672,408 / 0**. K0 EN has **50,010 / 1,001,604 / 0**; FI has **50,634 / 1,034,196 / 0**. The fixed triangle floor additionally requires a single all-agreeing triangle with at least 25 distinct labels. The per-book LF4 opportunities are below; complete six-floor, joint, triangle, long-run and mask results for every book, assignment, arm and null are in [MAIN.json](../results/lf4_language_book_crossover_20261029/MAIN.json).

| Book slot / book | Assignment | n | Triangle hits | Oriented cycles | Label agreements / conflicts |
|---|---|---:|---:|---:|---:|
| 0 / EN 1400 | legacy | 11 | 3 | 5,184 | 108,282 / 0 |
| 1 / EN 1342 | legacy | 11 | 1 | 10,350 | 193,200 / 0 |
| 2 / EN 5186 | legacy | 10 | 3 | 3,246 | 65,412 / 0 |
| 6 / FI 36190 | legacy | 11 | 2 | 5,502 | 112,476 / 0 |
| 7 / FI 7000 | legacy | 11 | 2 | 4,572 | 91,806 / 0 |
| 8 / FI 45046 | legacy | 10 | 2 | 8,742 | 169,584 / 0 |
| 0 / EN 1400 | swapped | 11 | 6 | 4,638 | 100,344 / 0 |
| 1 / EN 1342 | swapped | 11 | 3 | 3,240 | 64,380 / 0 |
| 2 / EN 5186 | swapped | 10 | 2 | 7,026 | 135,498 / 0 |
| 3 / FI 11940 | swapped | 11 | 3 | 5,256 | 107,964 / 0 |
| 4 / FI 13691 | swapped | 11 | 2 | 7,134 | 146,580 / 0 |
| 5 / FI 13920 | swapped | 10 | 3 | 2,022 | 43,998 / 0 |

Pooled LF4 EN/FI S2 sums are 2,990/2,995 and E8 numerator/denominator sums are 684/2,990 and 663/2,995; K0 values are 4,878/4,800 and 2,137/4,878 and 1,992/4,800. These are descriptive pooled count ratios, not additional tests. LF4 has 0/64 EN and 0/64 FI packets with a 13-run; K0 has 0/64 and 1/64. All four arm/language groups have 0 masks among 192 eligible pairs each. The LF4 own null triangle hits are 30/64 EN and 31/64 FI, versus K0 nulls 40/64 and 45/64. The nulls preserve the prescribed blocks, histograms and opening/fork positions but have no certified mixing distribution; they are descriptive controls, not classifier thresholds.

## Rehearsal, sealing and validation

Nine throwaway legacy-slot cases reproduced the earlier factory's serialized source, key and both arm ciphertexts; [REPLAY.json](../results/lf4_language_book_crossover_20261029/REPLAY.json) records hashes. The adapter preserves the source's opening-tree structural rejection and records the complete edits and rejected plans. Main assignments used 62/30/10/10/4/6/4/2 attempts of lengths 1/2/3/4/5/6/7/8, with 164 opening-tree exclusions and no other exclusion. There were no outcome-dependent source retries. Each null used 2,048 feasibility-conditioned proposals; accepted counts ranged 4–2,048, median 133.5, with 382–852 changed positions.

The production-path rehearsal exercised full nine-body added/broken triangle carriers, both language labels, all success and all failure ties, no discordances, undefined return opportunities, mixed histogram keys 2/13/17, and missing, duplicate, truncated, wrong-book/language, broken-pair and valid-hash semantic corruption. The actual exporter, validator, paired report and clean reconstruction were used. Two early rehearsals exposed hash and then comparison normalization of integer histogram keys; both were fixed before the full successful rerun and before pilot freeze. The small physical machines passed 30,480 checks, 16 fixture packets and 32 pilot packets matched an independently pinned six-floor counter, and 45 small exact paired-tail tables matched exhaustive enumeration. This reuses canonical floor primitives and is not a blind detector replication. See [REHEARSAL.json](../results/lf4_language_book_crossover_20261029/REHEARSAL.json).

All **256 original packets / 262,912 characters** independently inverse-location decode and re-encrypt, and all **256 nulls** pass their invariants. The full 512-row dataset and per-cell descriptive counts were sealed before inference; all packets, nulls and tables were regenerated in a fresh owned directory with no discrepancies. The paired LF4-minus-K0 contrasts above were derived after inference from the already sealed rows and per-cell counts, rather than explicitly included in the pre-inference descriptive table; this is a qualification to the requested complete-descriptive-report seal, not a change to the primary endpoint. The finalizer and primary test were frozen before main. [CLOSED_SEAL.json](../results/lf4_language_book_crossover_20261029/CLOSED_SEAL.json), [VALIDATION.json](../results/lf4_language_book_crossover_20261029/VALIDATION.json), and [generated manifest](../results/lf4_language_book_crossover_20261029/GENERATED_MANIFEST.json) contain receipts. The inherited 47-file dependency list was hash-checked; the task-local factory does not itself enforce that list as a runtime read allowlist, a further qualification to the requested allowlist enforcement.

Start 22:11:13 UTC; main seal 22:27:50 and clean replay complete 22:37:16. One worker and numerical pools of one were used. No Eye input, private fixture, historical answer, game, login, download, contact, settings or other-process intervention occurred. The nine fixed books and this source/key construction bound the interpretation.

NEXT: Design a fresh, prespecified book-stratified synthetic crossover with a sealed runtime read allowlist and explicit pre-inference paired contrast table, after checking that its power is adequate under a declared alternative.
