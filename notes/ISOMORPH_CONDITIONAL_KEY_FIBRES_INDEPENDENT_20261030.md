# Conditional key fibres under fixed ciphertext — step 466

The finite grid confirms the conditional statement: **for each fixed ciphertext, CEI equals CE when the observed arrow/kernel predicate passes, and is zero when it fails**. All 48 synthetic ciphertexts were exhausted by two independent counters and rebuilt from empty task-owned storage. No readable text appeared or was sought. This is not an Eye fit or a recovery-gate test.

## Support and what was counted

For N sites and A letters, S(i)=i+1 modulo N and R_a=2a. Each T_a is one transposition, U_a=S∘T_a, R must be disjoint S(R), and every U_a(R_b) must differ from R_a. Initial decks are arbitrary permutations, and letters may use the same action. The measure counts each distinct effective-action tuple once, not transposition recipes. For a fixed letter, S⁻¹(R_a) is outside R; exactly A of the N(N−1)/2 transpositions put some reader there. Thus the domain has m=binom(N,2)−A actions per letter and the support has N!m^A keys. Direct domain and key enumeration agree:

| Cell | Per-letter domains | Legal keys |
|---|---:|---:|
| N4/A2 control | 4, 4 | 384 |
| N5/A2 | 8, 8 | 7,680 |
| N6/A2 | 13, 13 | 121,680 |
| N6/A3 | 12, 12, 12 | 1,244,160 |
| N5/A3 | empty | 0 |

N5/A3 is negative-only: R={0,2,4} intersects S(R) at 0. More generally a five-cycle has independence number two, so no three-site independent reader bank exists.

C0 comprises keys which decode all observed symbols; CE additionally imposes every literal decoded passage equality jointly, including overlaps. CEI further imposes the observed passage kernel/partial-injection and any supplied sigma. This last condition is a constant of the fixed ciphertext, not an extra key filter. Where C0 and CE are positive, log2(C0/CE) describes the additional **assumed plaintext equalities**; the additional observed-isomorph count is zero when its predicate passes. CE=0 with C0>0 gives infinite equality reduction; 0/0 is undefined. Neither is reported as zero added bits.

The backward counter enumerates every key and independently scatters positions to inverse-decode. The forward counter enumerates legal actions and possible input strings, maintaining a global injection from initial faces to ciphertext labels and adding factorial initial-deck completions. Both respect resets, the LF4 last-three-input reader, temporary previous-face guard and persistent updates. They agree on C0, CE and the raw-key multiplicity of every canonical decoded-plaintext class. No coordinate quotient or generic LF4 gauge is assumed.

## Frozen grid and results

The predeclared deterministic grid has four carriers for each reader in each feasible cell: equal reset openings, shifted overlap, overlapping passage constraints across three bodies, and independent-prefix/common-tail. Two or three bodies have length eight. Each has a single-draw, legally re-encrypted replacement block with the same asserted equalities; no carrier was retried for a favorable count. Each ciphertext also has a deliberately wrong full sigma. Exact seeds, plaintexts, keys, constraints, arrows, outputs, witnesses and timings are in the generated receipts; the compact [counts](../results/isomorph_conditional_key_fibres_independent_20261030/COUNTS.json) list each case.

| Cell and reader | Variants | CE positive | CEI positive | Observed predicate passes | Positive CE strictly below C0 |
|---|---:|---:|---:|---:|---:|
| N5/A2 TC | 8 | 4 | 4 | 7 | 1 |
| N5/A2 LF4 | 8 | 4 | 3 | 5 | 1 |
| N6/A2 TC | 8 | 5 | 5 | 6 | 2 |
| N6/A2 LF4 | 8 | 5 | 5 | 8 | 3 |
| N6/A3 TC | 8 | 6 | 6 | 8 | 5 |
| N6/A3 LF4 | 8 | 6 | 5 | 6 | 5 |

All 48 C0 fibres are positive, 30 CE fibres are positive and 18 are zero after complete exhaustion. All 40 passing observed predicates yield CEI=CE; all eight failing ones yield CEI=0. Two failing predicates have positive CE, making the distinction observable. All 48 deliberately wrong full sigmas fail and give CEI=0. Every passage map is partial; repeated passage labels occur in 12 ciphertext variants. Among positive CE fibres, equality reductions range from 0 to 4.826214 bits; these are finite support ratios, not estimated Eye information. There is no guaranteed ordering for replacements: in N6/A3 LF4 common-tail, CE is 2 for the plant and 3 for its replacement.

All 30 positive CE witnesses are legal and independently re-encrypt their decoded classes exactly; all 18 zero CE certificates are exhaustion of the stated support, not solver timeouts. In every fibre, class multiplicities sum to the corresponding key count. The two counters and the empty-directory rebuild match exactly, including class histograms and numerical prose. LF4 guard activation is present in successful decodes; the run counts 7,486 such events across the grid.

## Controls, pilot, and limitations

Before the final pilot and freeze, the counters agreed on all 512 N4/A2 two-body length-two named ciphertexts, including failed and passing equalities, and on six short target-support prefixes. A real constraint reduced a guard-active control from four keys to two; an invalid map changed the actual CEI report to zero. Rehashed missing/duplicate count, changed action, multiplicity, map and report mutations were caught by comparison with the independently rebuilt reference; local validation also caught the first four, while map and report edits required that comparison. A forced cap returned UNKNOWN, and the empty support returned zero counts with undefined 0/0. Pilot reconstruction matched on three disjoint development carriers. An initial exploratory pilot preceded the full consumer rehearsal; the implementation was repaired and all controls, rehearsal and final pilot were rerun before the frozen main.

The final pilot covers N5/A2 under each reader and N6/A3 LF4. Its slowest plant/replacement count took 0.421 seconds; a conservative 96-times-slowest main-plus-rebuild forecast was 40.4 seconds, plus the 900-second delivery reserve. The slowest measured main variant took 0.393 seconds, below the 120-second cap; no cap was reached and generated storage remains below 512 MiB. Start was 2026-10-30 03:47:19 UTC; stage checkpoints are in [CLOCK](../results/isomorph_conditional_key_fibres_independent_20261030/CLOCK.jsonl). The Mac is stated not to sleep, so UTC elapsed conservatively bounds awake time. One worker and single-thread numerical settings were used.

The main output was sealed before opening step 362's STAGE1 file. The explicitly requested step 362 note had already disclosed its headline numbers, so this is not a blind comparison. Step 362's **THEORY_MISMATCH remains preserved**: its wrong null direction and unqualified generic LF4 gauge were withdrawn; its eight exact comparisons concerned a larger variable-S/R support. These fixed-frame counts need not match them.

This finite result establishes only the stated conditioning identity for the declared support and fixtures. It supplies no universal LF4 covariance or settling result, N83 estimate, Eye key bits, prior or posterior gain, decoder, family weight, cipher signal, or recovery-gate credit. No Eye input or other running task was accessed. Reproduction commands, sealed code and manifest are under [the task results](../results/isomorph_conditional_key_fibres_independent_20261030/REPRODUCE.md); lane 1 receives the handoff in [pending step 466](pending/step466_IDEAS_ROWS.md).
