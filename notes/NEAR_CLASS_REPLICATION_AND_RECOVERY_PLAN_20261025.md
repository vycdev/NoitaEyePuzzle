# Near-class replication and recovery plan — October 25, 2026

**The pooled fit replicates; the Finnish-only fit does not. Exact original-key recovery is not identifiable under the frozen prior.** On new books, the one-swap law scores **0.684720**, versus **1.060208** for the previous best two-class law, a **35.42%** reduction. It passes the pooled complete-mask and isomorph controls. English passes separately; the new Finnish source fails both the joint and complete-mask checks. Two swaps do not overtake k=1; three-cycles remain statistically close. Synthetic traces admit many genuinely different action keys for exactly the same plaintext and ciphertext. Two tiny recovery pilots succeed, with **zero original-key gate credit**. No Eye key or words are fitted.

Owner/orchestrator Tier 1, one worker, no subagents. Conservative start **17:42:00 UTC**, hard deadline **20:42:00 UTC**, three wall hours. The first successful UTC sample was 17:43:20; an earlier Windows PowerShell `Get-Date -AsUTC` call failed, so the start is rounded down. Each stage checks the absolute deadline and writes a receipt. [Scope and historical pins](../results/near_class_replication_20261025/SCOPE.json), [frozen protocol](../results/near_class_replication_20261025/PROTOCOL.json), [synthetic protocol](../results/near_class_replication_20261025/RECOVERY_PROTOCOL.json).

## Frozen comparison and independent sources

The [prior report](NEAR_CLASS_HYBRID_20261025.md) defines the unchanged law. An 83-card deck D maps slots to ciphertext labels. Letter a emits D[r_a] before the update Dnext[p] = D[S(T_a(p))]. Read sites are distinct. S alone maps the read set outside itself. Each T_a is identity with probability one half, otherwise one uniformly chosen legal transposition. Reset to the same D before every c1; c0 remains opaque and excluded. The English alphabet has 27 symbols and Finnish 30, including SPACE. The rate, activity prior, normalization, framing and all 36 opening relationships remain fixed.

The new public-domain texts are Charles Dickens's [Great Expectations, Gutenberg 1400](https://www.gutenberg.org/ebooks/1400) and Aleksis Kivi's [Seitsemän veljestä, Gutenberg 11940](https://www.gutenberg.org/ebooks/11940). Both were fetched without login into ignored storage. Ebook wrappers are removed; NFC uppercase and alphabet/space normalization are unchanged. These are different books and hashes from the prior English Kalevala 5186 and Finnish 45046. An exact-title/ID search of scripts, notes, README and AGENTS found no earlier use; this is not a claim about every external historical experiment. Raw/normalized hashes, URLs and extraction counts are in [SOURCES](../results/near_class_replication_20261025/SOURCES.json).

| Language | Raw bytes | Normalized characters | Natural 24-character triforks | Complete opening roots |
| --- | ---: | ---: | ---: | ---: |
| English | 1,058,204 | 951,726 | 17 | 4 |
| Finnish | 691,477 | 601,601 | 6 | 1 |

The complete-root preflight passes without manufacturing any opening. The very small Finnish root pool is a material limitation. The unchanged `all/char/.12` source uses a common continuation after natural fork words plus independent character-edit opportunities; it includes source-word length offsets. This is an edited-template prior, not a claim that the real text contains twelve percent typographical errors.

Six laws were fixed before the new results: half-active one-swap, two-swap, three-cycle and four-cycle variants with `all/char/.12`; the previous best two-class baseline with `triples/char/.04`; and the pure common-shuffle control with `all/char/.12`. There is no new source-cell or key optimization. Every law receives 768 main and 4,096 fresh draws, with alternating languages and new keys and edits. Source draws are coupled across laws sharing a cell. The primary main split remains exactly the first 128 training, 128 reference and 128 calibration sets. The extra 384 main sets permit a secondary 128/128/128 split within each language.

The original 532-column, fourteen-group clipped squared-z score is unchanged. All 564 original columns, six complete post-fork masks, historical HMM parameters, nearest-eight mask distance, order-three mask score, max-standardized-discrepancy calibration, group veto and secondary 32-column offset/map audit are retained. Fresh calibration/audit uses 2,048/2,048 packets; language checks use 1,024/1,024. This freezes the scoring **procedure**, not an old training mean that would make a corpus replication's target distance constant. Imported historical source and score functions are unchanged.

## Replication results and uncertainty

| Frozen law | Distance | Complete-mask rank | Primary joint rank | Secondary joint rank | All retained pooled checks |
| --- | ---: | ---: | ---: | ---: | --- |
| One swap, half active | 0.684720 | 0.336832 | 0.217667 | 0.221571 | Pass |
| Two-class baseline | 1.060208 | 0.000488 | 0.000488 | 0.000488 | Fail |
| Two swaps, half active | 0.793353 | 0.316573 | 0.260127 | 0.269400 | Pass |
| Three-cycle, half active | 0.744506 | 0.331950 | 0.233285 | 0.236701 | Pass |
| Four-cycle, half active | 0.765806 | 0.311203 | 0.400195 | 0.415325 | Pass |
| Pure common shuffle | 1.496478 | 0.492311 | 0.232308 | 0.237189 | Fail group veto |

[Complete fits and language results](../results/near_class_replication_20261025/FITS.json), [six-pair masks](../results/near_class_replication_20261025/MASK_PAIRS.csv), [all group checks](../results/near_class_replication_20261025/GROUPS.csv).

The one-swap advantage over the contemporaneous baseline is 35.42%; comparison with the older historical 1.034289 is descriptively 33.80%. The latter compares separate Monte Carlo training samples. The predeclared 1,024 balanced, paired packet bootstraps resample 128 training rows from fresh data. They give a median advantage of **33.98%**, central 95% Monte Carlo interval **24.36%–41.31%**. The baseline-minus-k1 distance difference is **0.3811 [0.2564, 0.4930]**. These intervals measure training-simulation variation conditional on these books, not uncertainty across books, model probabilities or evidence of cipher intention. [Uncertainty receipt](../results/near_class_replication_20261025/UNCERTAINTY.json).

The corresponding two-swap-minus-k1 interval is **0.0968 [0.0110, 0.1970]**; four-cycle-minus-k1 is **0.0983 [0.0114, 0.2091]**. Three-cycle-minus-k1 is **0.0246 [−0.0520, 0.1065]**. Thus no competitor wins the pooled point comparison, but a three-cycle can overtake under Monte Carlo variation. These are unadjusted exploratory pairwise intervals; the perturbation type is not uniquely selected. The English three-cycle point score, 0.703037, is slightly below k1's 0.705717.

For k1, the pooled primary-rank Wilson 95% interval is **[0.2000, 0.2357]**. Independent self-audit rejects **91/2,048 = 4.44%**, Wilson interval **[3.63%, 5.42%]**, at nominal .05. The original-group corrected rank is 1; six-component corrected rank is .393947. Inclusive-tie/add-one ranks are the unchanged diagnostics, not posterior probabilities.

**The language split prevents calling this an unconditional bilingual replication.** English k1 scores **0.705717**, with joint rank **.374634**, complete-mask **.667155**, and all checks passing. Finnish k1 scores **3.603055**, with primary/secondary rank **1/1,025 = .000976**, complete-mask **14/2,049 = .006833**, and group-corrected rank **.006833**. Its rejoin group contributes 32.4493 and focus-mask group 7.5830 before averaging the fourteen groups. The Finnish two-class baseline also fails its masks and joint checks, despite a better aggregate distance of 1.064973. All four sparse variants fail the separate Finnish check. The pooled language mixture can conceal a source-specific failure; this neither identifies English as the Eye language nor excludes Finnish plaintext or the broad hybrid family.

All nine real messages were already exposed. There is no blind target or new independent cipher SIGNAL. The single books, 4/1 roots, genre, template genealogy, uniform character edits, legal-base prior and equal language mixture remain assumptions.

## Exact parameters, legal counts and gauge

Let N = 83, A = 27 or 30, M = C(83,2) = 3,403, and (x)_j denote a falling factorial. The unknown key contains **two 83-element permutations D and S**, **A ordered distinct read sites**, and **A identity-or-one-swap choices**, including which letters are active and their unordered endpoints. The fixed .5 activity probability and .12 source rate are not extra fitted parameters. The alphabet is a separate two-way model choice; framing and reset are fixed. Plaintext/source choices are unknown data, not additional key entries.

For any fixed ordered read bank, the exact number of legal S is

`L_A = (83−A)_A × (83−A)!`.

For letter a, x = inverse(S)(r_a) is outside the read set R. Exactly A transpositions are illegal: swapping x with one of the A read sites. Thus every letter has exactly **3,376 legal active swaps in English**, or **3,373 in Finnish**, plus identity. The exact number of factorized, slot-labelled parameter tuples is

`83! × (83)_A × L_A × (3404−A)^A`.

Arbitrary slot relabeling H gives `Dprime = D o H`, `rprime = inverse(H)(r)`, `Sprime = inverse(H) o S o H`, and the same conjugation for every T. It preserves every plaintext/ciphertext pair and legality. This action is free because D is a bijection: **exactly 83! coordinate representations**, or 413.899301 bits. Choosing H = inverse(D) absorbs the initial deck and makes Dprime identity. **Initial-deck absorption is this same gauge, not a second 83! factor.** Alternatively fixing the reads spends `(83)_A` choices and leaves `(83−A)!` residual slot relabelings; their product is again 83!. Named plaintext letters and observed ciphertext labels are anchored, so there is no additional A! or output-label gauge.

After this coordinate gauge, the exact factorized count is

`83! × (83−A)_A × (3404−A)^A`.

It has log2 **876.230864 for English** and **922.362857 for Finnish**; before the coordinate gauge the counts have log2 1,290.130165 and 1,336.262158. These are **key-space cardinalities, not Shannon entropies**: identity has prior probability .5, much larger than one particular swap. Conditional on exactly m active letters, replace the last factor by `C(A,m) × (3403−A)^m`. [Exact integers and definitions](../results/near_class_replication_20261025/PARAMETERS.json), [tiny exhaustive count control](../results/near_class_replication_20261025/COUNT_CONTROLS.json).

There is also possible **common-factor redundancy**, with S and all T changing while every U stays identical. It is not a second group with one universal size. Enumerate exactly the 3,404 candidates `Sprime = U_0 o h`, where h is identity or a transposition; retain a legal base and identity/transposition residuals for all letters. If identity and at least two different active perturbations occur, the base is unique. If all actual actions U are identical, there are exactly **3404−A²**, or **2,675/2,504**, legal factorizations. All first 24 random plants have exactly one; degenerate controls independently match the formula. Consequently a complete behavior-key count is the exact sum of `1/f(tuple)` over the above coordinate-quotient tuples, not division by another constant. [Enumeration and special cases](../results/near_class_replication_20261025/GAUGE_CONTROLS.json).

**“Recovered up to the declared gauge” means:** absorb D into observed-label coordinates, then match every ordered read site and every entry of every U_a, including unused letters and unobserved entries. If S,T are displayed, select the lexicographically first legal common factorization. Matching only the observed ciphertext or plaintext is insufficient. This definition is for the analysis and toys; it does **not** replace or earn credit toward the retained exact-original-parameter gate.

## Eye-sized synthetic identifiability

There are 256 fresh plants, 128 per language, with the frozen winning source/key law, all nine lengths and the natural opening constraints. For each output, trace its slot dependency backwards through all preceding actions. Record the arguments actually queried in each T_a. Any legal identity/swap agreeing with the original on these queried arguments preserves that output. Replacing every T simultaneously by any such choice preserves **all 1,027 outputs** by induction. Their Cartesian product is therefore a certified count of distinct action keys with the **same complete plaintext and ciphertext**, after removing slot naming. Any plaintext-only natural-language prior assigning that text positive mass gives it the same language score under all these keys.

This is a lower bound; it does not enumerate changes to D, S, reads, unqueried traces or other plaintexts. Independent Python dependency paths, closed-form per-letter counts and physical alternative-key replays verify the first two plants. All 256 simultaneous replacement replays pass. [Identifiability results](../results/near_class_replication_20261025/IDENTIFIABILITY.json), [independent verification](../results/near_class_replication_20261025/IDENTIFIABILITY_VERIFY.json), [summary and uncertainty](../results/near_class_replication_20261025/IDENTIFIABILITY_SUMMARY.json).

| Source prior | Ambiguous plants | Median log2 lower bound | Median count lower bound | Strong-oracle optimal success ceiling |
| --- | ---: | ---: | ---: | ---: |
| English | 127/128 | 25.5908 | 50.5 million | .6811 [.6403, .7215] |
| Finnish | 128/128 | 57.7539 | 2.43 × 10^17 | .3225 [.2877, .3608] |
| Balanced | 255/256 | 43.3905 | 1.15 × 10^13 | .5018 [.4745, .5289] |

The balanced central 95% range of per-plant log2 lower bounds is **[8.7747, 89.0028]**, a distribution range rather than a confidence interval for the total number of keys. Ninety-three plants omit at least one plaintext letter; 119 have an active perturbation invisible on every traced wire. Ambiguity also occurs when every letter appears. Large counts do not imply uniformly weighted alternatives.

The last column accounts for the nonuniform key prior. Give a hypothetical recovery algorithm **D, S, reads, all plaintext and every queried T input/output**, substantially more than ciphertext. If identity remains possible alongside L legal swaps, its posterior mass is `(M−A)/(M−A+L)`: identity has mass .5 and each swap .5/(M−A). A queried moved endpoint pins its transposition. The product over letters is the optimal success probability for this stronger oracle's full action-key recovery. Averaging it therefore upper-bounds ciphertext-only recovery under this source/key prior, even up to coordinate gauge. The intervals are 4,096 stratified bootstrap intervals over plants, conditional on these books. The illustrative three-of-four probability at the balanced ceiling is .3152 for four independent draws from an equal language mixture; it is not the pass probability of an otherwise unspecified historical benchmark.

For the **original slot-labelled tuple**, the unresolved uniform coordinate orbit alone bounds optimal exact recovery by **1/83!**, even with unlimited known plaintext. More computation cannot identify an arbitrary original slot naming. The extra finite-wire ambiguity supplies a second, independent obstacle to reliable equivalent-key recovery at this data size. None of this proves a universal bound for different source genealogies or longer/different plaintexts.

## Concrete recovery design and two small pilots

A full constraint search can use permutation variables for S and the read bank, a Boolean activity flag and unordered swap endpoints per letter, latent plaintext, and one reset deck-state trace per message. Enforce each ciphertext as an element read before applying `S o T`, universal no-doubles, and the shared-opening trie. Absorbing D for a planning benchmark leaves roughly 86,000 deck-cell variables at this size; it does not reveal any letter or legitimately satisfy the original gate. Break endpoint order and common-factor symmetry explicitly. Branch first on corpus/word crib candidates and then letter actions; verify every candidate by independent complete re-encryption.

For an open-text version, train a smoothed character n-gram/word score on a separate corpus partition and model the shared template plus edit channel explicitly. Ordinary prose scores alone are mismatched to the frozen uniformly edited source. The decoder should retain several plaintext and key hypotheses and test unobserved behavior; a high n-gram score cannot settle invisible key entries. This is a concrete design, **not an executed full-size solver or an Eye search**.

The executable proof of concept instead uses a strong **finite natural-text candidate prior** and complete enumeration on six cards and three symbols. Each language supplies 64 fresh nine-message sets projected to vowels=A, other letters=B, SPACE unchanged. The total length remains 1,027; compression can extend opening equality. The search sees ciphertext and the complete candidate bank but neither the selected index nor original key. Every D,S,read bank and perturbation is initially unknown. Coordinate absorption reduces the search to **120 read banks × 36 legal bases × 13³ perturbation banks = 9,491,040 tuples**. A plaintext trie rejects at the first impossible read/edge. Equivalent common-factor representations are aggregated with their prior weights; the deterministic MAP action key is selected.

| Pilot | Complete tuple trials | Distinct surviving behavior keys | Exact equivalent key | Search time |
| --- | ---: | ---: | --- | ---: |
| English projection | 9,491,040 | 1 | Recovered | 0.174434 s |
| Finnish projection | 9,491,040 | 1 | Recovered | 0.204721 s |

The frozen cap is 120 seconds per case; both finish exhaustively. [English receipt](../results/near_class_replication_20261025/PILOT_EN.json), [Finnish receipt](../results/near_class_replication_20261025/PILOT_FI.json). Independent Python card-to-slot encryption and complete chosen-key decoding reproduce both cases. An audit-only output addition replays the identical seeds and enumeration counts; those replays supply **zero new independent-case or gate credit**. [Replay declaration](../results/near_class_replication_20261025/PILOT_REPLAY_PROTOCOL.json), [verification](../results/near_class_replication_20261025/DETAIL_VALIDATION.json).

The result is **2/2 on these two deliberately easier cases**, not an estimated 100% full-size success rate. Even under an iid toy interpretation, the exact two-sided binomial 95% interval is **[15.81%, 100%]**. Six cards, three symbols and 64 complete candidate texts are major restrictions. There is no justified runtime extrapolation to 83 cards or unrestricted English/Finnish. **A reliable three-of-four exact-original-key gate is not achievable under the frozen unanchored prior at any compute budget.** The gate is unchanged, not waived; no full gate or Eye fitting is launched.

## Controls, preservation and closeout

Main/fresh coverage is **29,184 nine-message sets /262,656 messages**, with **16,459,776 original 564-column cells** plus 933,888 secondary network cells. The 256 identifiability plants and 12,288 isolated-edit pairs are separate synthetic diagnostics. Deterministic replays earn no additional independent-set credit.

The retained controls pass: 108 preflight round trips and 9,774 universal two-letter checks; 7,152 independent preflight feature cells; 7,152 selected main/fresh feature cells; 256 matched no-double trie nulls with 4,112 relabel-invariance checks and 4,768 independent null-feature cells; 48 slot transformations/432 message replays; 12,288 isolated edits with zero support-bound/invariance violations and 24 independent physical messages; and exact replay of 866,304 Float32 cells. Maximum independent feature error is below 7.5 × 10^-14. Float64 training changes any pooled/language distance by at most **4.75 × 10^-8**, so the Finnish failure is not quantization. [Preflight](../results/near_class_replication_20261025/PYTHON_CONTROLS.json), [main/fresh replay](../results/near_class_replication_20261025/VERIFY.json), [nulls](../results/near_class_replication_20261025/NULL_CONTROLS.json), [single edits](../results/near_class_replication_20261025/SINGLE_EDIT_CONTROLS.json), [precision](../results/near_class_replication_20261025/PRECISION_AUDIT.json).

One metadata serialization failed on a NumPy integer after all identifiability calculations. Its partial JSON is preserved in ignored storage; the type is converted to a Python integer and JSON is serialized before creating the final receipt. No simulation, selection or scientific score changes. The original two pilot receipts and executed C++ version are preserved; later C++ additions only expose audit fields for deterministic independent verification.

All new files, TEMP/TMP and caches remain in this repository. Existing local NumPy and compiler are reused; no packages are installed. Only the two public Gutenberg texts are fetched. No private fixture, historical answer, saves, game, login, contact, external research posting, other-process intervention, power/event logs or persistent settings are accessed or changed. Historical source/receipt pins remain unchanged. Requested commit/push is closeout. [Preservation](../results/near_class_replication_20261025/PRESERVATION.json), [final source audit](../results/near_class_replication_20261025/FINAL_SOURCE_AUDIT.json), [complete generated manifest](../results/near_class_replication_20261025/FINAL_GENERATED_MANIFEST.json), [reproduction](../results/near_class_replication_20261025/REPRODUCE.md), [final checks](../results/near_class_replication_20261025/PRECOMMIT_CHECKS.json).

**NEXT:** Replicate the frozen comparison across several additional Finnish books, keeping book-level and opening-root controls separate. This single agent-only task requires new owner/orchestrator direction; it is not started here. The native suppression-counter task remains retired as UNKNOWN.
