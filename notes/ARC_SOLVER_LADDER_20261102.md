# I_ARC full-size solver ladder — step867, lane2

Synthetic plaintext was recovered in the supplied-key R0 controls. No complete plaintext appeared at R1 with all actions unknown. The result is **WALL_AT_R1**. Supplied-action probes below are separate diagnostics. No Eye ciphertext was read, hashed, fitted or decoded; no family weights change and no recovery-gate credit is earned.

Start 2026-11-02T00:05:54+00:00; four-hour measured-awake limit. UTC elapsed is charged awake on this never-sleeping Mac. Theory and freeze completed in 461.288s, within 40 minutes. One serial C++ search child and an idle Python controller, no worker pool. Every stage has a UTC/awake checkpoint in CLOCK.jsonl. Per-case caps refer to C++ search time; generation, launch overhead, grading and delivery are charged to the overall limit. All retained generated data/binaries and Python runtime temporary/cache paths are in this lane's owned generated directory. The initial clang invocations inherited macOS's default temporary directory rather than explicitly pinning it; compiler intermediates there were not audited. The reproduction commands now pin TMPDIR to the task directory. No scientific value changed.

The solver and its public action-domain rules were fixed before fresh R1 plants. It uses exact lazy physical card paths, reciprocal partial action images, exactly three disjoint transpositions on each side, deterministic propagation across nine reset bodies, and backtracking. It has no language score or source equality constraints at R1. It does not enumerate a generic full-deck CNF. See [THEORY](../results/arc_solver_ladder_20261102/THEORY.md) for the equations and [PROTOCOL](../results/arc_solver_ladder_20261102/PROTOCOL.md) for the frozen selection/cap rule.

An output is emitted before the action commit. At transition t→t+1, each card moves p→p−1 then through the action of letter t−3; the first three transitions use rotation only. Thus the first four outputs per body can be read without action guesses. The observed face names a letter only after its complete current card path is determined. Sparse action syntax lowers storage, but does not remove that dependency.

Nominal key descriptions, in bits: R0=0; R1/R2=812.991702; R3/R4=1226.891003; R5=1284.927083. These are legal-description counts, not recovered entropy. Per letter, choose(14,6)×15 times choose(13,6)×15 gives 30.110804 bits. The remaining components are 413.899301 deck-label bits, 53.281193 bank bits, and 4.754888 cyclic-origin bits. Language at R2/R4 changes a prior, not the ciphertext information count.

There are 1,027 outputs: raw ceiling 6547.165496 bits, or 6529.363296 after no-doubles alone. Shared opening paths leave 918 distinct observation nodes, giving a separate 5852.286198-bit raw ceiling. Unconstrained A27 plaintext carries up to 4883.269465 bits. The naive bank-membership count is 1663.896031 bits before dependence; it is not an independence/identifiability proof. The source has 537 equality classes, used in generation but withheld from R1.

Source framing follows step787’s exact SB3L class/inequality/no24 plan and the copied sample759 32-sweep order-three Gibbs generator with fresh seeds and public normalized books. A27 is required here. Historical Finnish used A30, so ä/å→a and ö→o are folded before building its A27 model; the English alphabet is unchanged. This explicit Finnish adapter changes that historical distribution. Both languages keep all nine lengths, 1,027 characters, shared-opening shape and map equalities. This experiment is conditional on that source law, not untouched natural prose.

R0 used two pilots then four fresh plants and two matched nulls. R1 used two pilots and two diagnostic matched nulls at 600s/case. UNKNOWN means cap, not exhaustion. Outputs were selected without answer-dependent ranking and hash-sealed as a whole cohort before plaintext grading. Input and answer directories are separate, but this is procedural solver-input separation, not OS-enforced experimenter blinding. The Actions column counts full functional maps matching the plant, including any explicitly supplied maps; all 27 R0 maps are supplied and are not learned key bits.

## r0pilot

|Case|Result|Correct full text / traced prefix|Actions|Exact re-encryption|Seconds|Nodes|
|---|---|---|---|---|---:|---:|
|r0pilot_N83_0 (en)|SAT|1027/1027|27/27|yes|0.000983|1|
|r0pilot_N83_1 (fi)|SAT|1027/1027|27/27|yes|0.001048|1|

## r0fresh

|Case|Result|Correct full text / traced prefix|Actions|Exact re-encryption|Seconds|Nodes|
|---|---|---|---|---|---:|---:|
|r0fresh_N83_2 (en)|SAT|1027/1027|27/27|yes|0.001026|1|
|r0fresh_N83_3 (fi)|SAT|1027/1027|27/27|yes|0.001011|1|
|r0fresh_N83_4 (en)|SAT|1027/1027|27/27|yes|0.001063|1|
|r0fresh_N83_5 (fi)|SAT|1027/1027|27/27|yes|0.000987|1|

## r0null

|Case|Result|Correct full text / traced prefix|Actions|Exact re-encryption|Seconds|Nodes|
|---|---|---|---|---|---:|---:|
|r0null_N83_0 (en)|UNSAT|null|—|no completed witness|0.000340|1|
|r0null_N83_1 (fi)|UNSAT|null|—|no completed witness|0.000365|1|

## r1pilot

|Case|Result|Correct full text / traced prefix|Actions|Exact re-encryption|Seconds|Nodes|
|---|---|---|---|---|---:|---:|
|r1pilot_N83_0 (en)|UNKNOWN|no full output; 67/120 traced|—|no completed witness|600.001000|212,708,353|
|r1pilot_N83_1 (fi)|UNKNOWN|no full output; 78/158 traced|—|no completed witness|600.004000|179,446,785|

## r1null

|Case|Result|Correct full text / traced prefix|Actions|Exact re-encryption|Seconds|Nodes|
|---|---|---|---|---|---:|---:|
|r1null_N83_0 (en)|UNSAT|null|—|no completed witness|0.000437|15|
|r1null_N83_1 (fi)|UNSAT|null|—|no completed witness|0.000298|1|

## scale23

|Case|Result|Correct full text / traced prefix|Actions|Exact re-encryption|Seconds|Nodes|
|---|---|---|---|---|---:|---:|
|scale23_N23_0 (en)|UNKNOWN|no full output; 60/136 traced|—|no completed witness|300.002000|41,919,489|
|scale23_N23_1 (fi)|UNKNOWN|no full output; 49/117 traced|—|no completed witness|300.004000|168,260,609|

## scale41

|Case|Result|Correct full text / traced prefix|Actions|Exact re-encryption|Seconds|Nodes|
|---|---|---|---|---|---:|---:|
|scale41_N41_0 (en)|UNKNOWN|no full output; 43/114 traced|—|no completed witness|300.004000|90,199,041|
|scale41_N41_1 (fi)|UNKNOWN|no full output; 38/90 traced|—|no completed witness|300.001000|153,008,129|

R1 totals: 0/2 complete witnesses, 0/2 exact texts; 392,155,138 nodes in 1200.005000s. Partial traces are the largest consistent propagation fixed points encountered by this frozen search. Their retrospectively correct characters are shown only as diagnostics; no full key, full-text accuracy, recovered complete action or re-encryption certificate exists for a capped trace. Later rungs R2–R5 were not run because the ladder stops at R1. No R5 gate freeze was drafted, and no owner gate was run.

## Scaling and action-oracle diagnostics

N23 uses A11/support11+12 and 291.690072 unknown action bits; N41 uses A20/support14+13 and 602.216076 bits. A27 is illegal at both sizes for an independent bank. The same source recipe uses a modulo-A alphabet quotient; these are adapted size comparisons, not a fitted exponential growth rate at constant alphabet or density. Capped timings are right-censored. The tables give the actual node/propagation work and prefix reach.

|N/A|Unknown action bits|Pair nodes|Pair search seconds|Complete witnesses|Per-case cap|
|---|---:|---:|---:|---:|---:|
|23/11|291.690072|210,180,098|600.006000|0/2|300s|
|41/20|602.216076|243,207,170|600.005000|0/2|300s|
|83/27|812.991702|392,155,138|1200.005000|0/2|600s|

The smallest tested analogue is N23; its failure is already a measured wall at 291.690072 nominal unknown action bits. No finite solve-time growth law can be fitted from these capped draws. At N23, the strict 14/13 supports do not fit; both support sizes are truncated as specified before drawing cases.

All 27 actions supplied: a full-key control on the original failed R1 packets.

|Case|Result|Correct full text / traced prefix|Actions|Exact re-encryption|Seconds|Nodes|
|---|---|---|---|---|---:|---:|
|r1pilot_N83_0 (en)|SAT|1027/1027|27/27|yes|0.000393|1|
|r1pilot_N83_1 (fi)|SAT|1027/1027|27/27|yes|0.001138|1|

1 action unknown; 782.880898 nominal action bits supplied. Exact functional matches among unknown actions: EN: 1/1; FI: 1/1.

|Case|Result|Correct full text / traced prefix|Actions|Exact re-encryption|Seconds|Nodes|
|---|---|---|---|---|---:|---:|
|r1pilot_N83_0 (en)|SAT|1027/1027|27/27|yes|0.013666|3,495|
|r1pilot_N83_1 (fi)|SAT|1027/1027|27/27|yes|0.458804|58,365|

2 actions unknown; 752.770095 nominal action bits supplied. Exact functional matches among unknown actions: EN: 2/2; FI: 1/2.

|Case|Result|Correct full text / traced prefix|Actions|Exact re-encryption|Seconds|Nodes|
|---|---|---|---|---|---:|---:|
|r1pilot_N83_0 (en)|SAT|1027/1027|27/27|yes|0.017819|3,542|
|r1pilot_N83_1 (fi)|SAT|1027/1027|26/27|yes|0.944929|122,356|

4 actions unknown; 692.548487 nominal action bits supplied. Exact functional matches among unknown actions: EN: unavailable; FI: 1/4.

|Case|Result|Correct full text / traced prefix|Actions|Exact re-encryption|Seconds|Nodes|
|---|---|---|---|---|---:|---:|
|r1pilot_N83_0 (en)|UNKNOWN|no full output; 237/285 traced|—|no completed witness|120.004000|14,689,281|
|r1pilot_N83_1 (fi)|SAT|1027/1027|24/27|yes|1.045220|159,049|

The smallest tested supplied-action set that unlocks exact plaintext on both original pilots is 25 of 27 actions, 752.770095 nominal bits, leaving 2 unknown actions. This is a tested sufficiency bound, not an information-theoretic minimum.

These oracle probes reused the already exposed R1 pilot ciphertexts and explicitly supplied action values. They diagnose sufficiency, earn no blind recovery/gate credit, and did not tune or change the frozen solver. If a later probe fails, no higher-unknown probe is started.

Nulls: 0 complete legal keys among 4 null runs; 0 capped/unknown, 4 exhaustively rejected under the supplied components. No readable null output was produced. The null channel preserves lengths, literal openings, exact prefix-tree forks and no adjacent doubles; it does not preserve all repeat-map relations or per-body histograms. All four are independently refuted at zero-based index 5 (the sixth output) using a letter-free reachable-site relaxation, so these are easy framing nulls, not a strong language-discrimination test. A cap would supply no evidence of null rejection.

## Verification and limits

Twelve full-key random controls pass through the production solver; four one-unknown-action tiny controls independently enumerate all 1,575 legal actions each (three SAT, one UNSAT), agreeing with search; one deliberately corrupted full-key packet is UNSAT. These controls enter the same compact receipt/validation/report path. Six full-size source cases decode exactly at R0. Every completed selected witness is checked by physical867, a separately written card-position encoder that does not use the solver or U table, and by unchanged decoder788 using inverse label locations. All source/key/input packets are regenerated by seed and compared with their sealed hashes. VALIDATION and REGENERATION retain each row.

REPAIRS preserves the preplant Python-path and corpus-case repairs, the theory decimal correction, counters-only progress addition, and pre-probe distinct witness-filename repair. These do not change a solver branch, source seed, selected value, cap or grade. The initial failed corpus adapter produced zero plants. All historical inputs/results are untouched. Shared ledger/map/AGENTS/README files are not edited. There was no private fixture, game/save/login access, external research post/contact, package installation, unrelated-process intervention, system/power setting change, or event-log inspection.

At least three unbuilt ideas, in proposed priority order; none is started here:

1. Intersect forward and backward card-path domains across every occurrence before choosing an action mate. Validate on complete tiny action catalogues, then fresh N83 supplied-label controls.
2. Learn reusable action-domain nogoods from outside-bank conflicts, so different plaintext prefix branches share failed partial matchings.
3. Represent confined actions by sparse edge variables with global matching propagation and time-shared routing constraints, avoiding a full generic permutation CNF.
4. Use a separately frozen public language prior to rank candidate prefixes only after an authorized next-rung design; measure its gain against identical no-language search and nulls.

The wall is a measured reach limit for this solver under this source/key prior. It says nothing about whether I_ARC is the true cipher. The owner’s 98% plus certified-equivalence gate remains unchanged, and no actual-input run is authorized by these results.

NEXT: Build bidirectional card-path domain propagation for fresh I_ARC plants with labels, bank and origin supplied, validated first against tiny exhaustive catalogues.
