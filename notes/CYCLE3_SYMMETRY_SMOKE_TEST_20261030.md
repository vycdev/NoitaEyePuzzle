# Cycle3 N20 known-text symmetry smoke test — October 30, 2026

The naming symmetry of unobserved card faces is sound and nontrivial on tiny legal instances, but it is inactive on all eight fresh N20 plants. Both arms solve 8/8, return the exact planted keys, and pass independent physical decoding and re-encryption. Their scientific CNFs and search counters are identical pair by pair; no speed improvement is demonstrated. No readable text appeared: these are supplied uniform toy tokens, and no Eye input was read, hashed or fitted.

## One proved reduction

For a packet, let U be the card labels absent from every ciphertext body. The group Sym(U) acts on a complete key by relabelling those faces in the reset deck and fixing every observed face. Reader sites, supplied semantic letters, the shuffle, and every complete oriented action are fixed. Face relabelling commutes with the positional pull update, so each intermediate deck is relabelled by the same permutation and every observed emission is unchanged. This preserves reset, decoding and re-encryption.

The representative places sorted U labels at their occupied initial sites in increasing site order. The variant adds `not i[u,x] or not i[v,y]` for adjacent sorted u<v and x>=y. Each orbit has exactly one representative because the reset deck is a permutation. Initial rows for U are permuted; complete actions, their inverse maps, and all represented observed-face trajectories stay fixed. The sequential-counter auxiliary variables are re-extended to the new one-hot rows and columns. This is a physical-key equivalence and extension argument, not an assumed literal automorphism of ordered cardinality auxiliaries. Every physical solution orbit retains a representative, and every variant key is a baseline physical key. Exact original-key grading is reported separately from physical validity and canonical-key matching.

No site or semantic-letter symmetry is used. The centralizer of the supplied full cyclic shift consists of rotations; fixing the supplied reader at site zero leaves only identity. We never set the deck to identity, reorder letters, or fix planted coordinates. With fewer than two unobserved faces, the group is trivial and no clause is added. This is therefore a globally nontrivial naming reduction with an explicitly degenerate specialization on this main cohort, not an unsupported claim of a useful N20 symmetry. [Pre-test design](../results/cycle3_symmetry_smoke_test_20261030/DESIGN.md).

## Preserved model and freeze

Both arms retain N20/A6, r(a)=2a, S(p)=p+1, emit before `D_new[p]=D_old[(T_a(p)+1) mod N]`, identity or either orientation of a three-site cycle, and universal `(T_a(r_b)+1) mod N != r_a` for every a,b. Each key is a uniform reset permutation and one uniform legal complete action per letter. The unchanged 259/274 generator supplies three reset bodies of lengths 40/48/56, the fixed eight-token prefix, the next shared eight tokens in the first two bodies, and independent uniform suffixes. No natural-language prior is introduced.

`baseline_274.py` is byte-identical to 274's whole scientific script: SHA-256 `8ee8944ec4d97b2810adc6c0ff583595b5ec52edaf11a71ee86599c58e4d6d8e`. The harness executes that scientific function with identical common timing, fixed-seed and DIMACS bookkeeping in both arms. Its only arm-dependent operation inserts the proved clauses before the explicit supplied-key controls. Source and settings were frozen at 03:26:30 UTC before pilot generation, with CaDiCaL195 / PySAT 1.9.dev17, solver seed 452, first SAT witness and a 300-second end-to-end arm cap. No alternative reduction or answer-based selection was tried. [Protocol](../results/cycle3_symmetry_smoke_test_20261030/PROTOCOL.json).

## Exhaustive and operational preparation

At N4/A2, independent physical enumeration reproduces all 600 legal keys and all 256 packets, with 108 nonempty and 148 empty fibers. Both encodings reproduce the exact expected complete-key fibers: baseline has all 600 keys, variant has the 552 canonical representatives; 48 noncanonical keys map to representatives. SAT packet sets agree exactly. The checks cover every key, multiple-key fibers, complete action legality and the transformed full face-location trajectories, rather than just comparing SAT status or one selected witness.

At the smallest possible active scale, N3/A1 with two one-token reset bodies, exhaustive enumeration covers 12 legal keys and all nine packets: three nonempty fibers, six empty fibers, and six canonical representatives. N5/N6 examples exercise noncommuting and non-involutory oriented actions through both scientific encodings and the separate physical auditor. [Barrier](../results/cycle3_symmetry_smoke_test_20261030/BARRIER.json).

Before the pilot, the serialized packet → both solvers → independent auditor → paired summary/table and prose → empty-directory rebuild route passed on development seed 452000000. Controls reject wrong reset/emission/shuffle conventions, a universal-ejection violation, illegal decks/actions, missing and duplicate results, a missing file, truncated JSON, rehashed false CNF counts and rehashed summary/report edits. Both arms have an actual cap-cancellation control returning UNKNOWN. Scientific invalidity is checked after recomputing hashes. Tiny empty fibers are certified by complete physical enumeration; no larger UNSAT or checked SAT proof is claimed. [Preparation](../results/cycle3_symmetry_smoke_test_20261030/PREPARATION.json).

## Excluded pilot and bookkeeping correction

Pilot seeds 452010000/1/2 were generated only after the freeze, for free N8/A3, supplied-key N20/A6, and free N20/A6 respectively. All six arms returned complete legal witnesses: free N8 totals 0.055/0.053 seconds, supplied N20 0.725/0.728, and free N20 16.476/16.583. The six outputs were sealed before independent pilot grading. No planted key enters a free solver packet; the supplied-key control receives its explicitly declared key through a separate parameter.

The initial pilot finalizer stopped because its CNF-count reconstruction treated the supplied-key control as free, omitting 20 deck pins and six action pins. This was an audit-bookkeeping defect, not a SAT or physical-model failure. The frozen solver and reduction remain byte-unchanged. A separate finalizer rebuilds the actual supplied-key encoding, tests both corrected routes and rehashed bad counts on development seed 452000001, and completes the gate on the same six sealed outputs. No pilot search was repeated, no new symmetry was tried, and no main packet existed at that correction. This post-pilot bookkeeping correction is disclosed rather than described as fully pre-pilot validation. [Correction](../results/cycle3_symmetry_smoke_test_20261030/PILOT_FINALIZER_FIX.json).

Observed total pilot arm cost was 34.620 seconds. At its corrected checkpoint, 505.625 elapsed seconds plus the bounded 4,800 seconds for all 16 main arms, 600 reconstruction seconds and the 1,200-second delivery reserve projected 7,105.625 seconds, within the 14,400-second hard cap. No favourable speed ratio was required to continue. [Pilot](../results/cycle3_symmetry_smoke_test_20261030/PILOT.json).

## Eight fresh matched main plants

All eight seeds 452100000–452100007 were generated before any main answer file was opened. Arms ran serially with baseline first on even case indices and variant first on odd indices. Each cap includes packet read, build, DIMACS write, solver load, search, extraction and physical audit. The full suite was sealed at 03:31:59 UTC; independent audits finished before exact-key grading began. The solver packet schema is exactly `n,reads,shuffle,words,cipher`, with answers in a separate evaluator directory. This is input separation, not a claim that the root executor lacks filesystem access to answers. [Input seal](../results/cycle3_symmetry_smoke_test_20261030/MAIN_INPUT_SEAL.json), [output seal](../results/cycle3_symmetry_smoke_test_20261030/OUTPUT_SEAL.json).

The following numerical block is generated from the sealed measurements and rebuilt byte-for-byte in empty storage. Ratios use baseline divided by variant, so values above one would favour the variant. Every case is included in the capped totals; solved-pair ratios explicitly use all 8/8 pairs.

<!-- BEGIN VERIFIED NUMERICAL REPORT -->
| Seed | Unseen | Baseline status / s | Variant status / s | Capped B/V |
| --- | ---: | --- | --- | ---: |
| 452100000 | 0 | SAT / 0.999 | SAT / 1.001 | 0.9974 |
| 452100001 | 0 | SAT / 2.966 | SAT / 2.967 | 0.9997 |
| 452100002 | 0 | SAT / 2.629 | SAT / 2.635 | 0.9977 |
| 452100003 | 0 | SAT / 6.995 | SAT / 6.972 | 1.0032 |
| 452100004 | 0 | SAT / 32.228 | SAT / 32.453 | 0.9931 |
| 452100005 | 0 | SAT / 7.383 | SAT / 7.370 | 1.0018 |
| 452100006 | 0 | SAT / 22.884 | SAT / 23.010 | 0.9945 |
| 452100007 | 0 | SAT / 7.842 | SAT / 7.901 | 0.9925 |

Baseline physically solved 8/8; variant 8/8. Both solved 8/8. Active reduction 0/8. All-case capped baseline/variant ratio 0.995441.

The baseline total end-to-end time was 83.924973 s; the variant total was 84.309308 s. The all-case capped baseline/variant ratio was 0.995441; the geometric mean solved-pair ratio was 0.997477 over 8/8 pairs.

Independent main audits checked 2304 emissions and decoded tokens and 576 universal legality inequalities with zero residuals. Exact original-key matches were 8/8 baseline and 8/8 variant; this is not a uniqueness claim.

The added symmetry clauses were active on 0/8 main cases. The two DIMACS files were byte-identical on 8/8 pairs. Observed timing differences cannot demonstrate a reduction benefit on identical CNFs.

| Seed | Arm | Build s | Write s | Load s | Solve s | Audit s | Variables | Clauses | Conflicts | Decisions |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 452100000 | baseline | 0.304975 | 0.239977 | 0.148428 | 0.274493 | 0.000422 | 103436 | 1147258 | 3170 | 13923 |
| 452100000 | variant | 0.307086 | 0.241117 | 0.148648 | 0.275576 | 0.000444 | 103436 | 1147258 | 3170 | 13923 |
| 452100001 | baseline | 0.303739 | 0.235263 | 0.145779 | 2.253778 | 0.000413 | 101018 | 1118924 | 16277 | 110368 |
| 452100001 | variant | 0.303189 | 0.234398 | 0.146027 | 2.255554 | 0.000467 | 101018 | 1118924 | 16277 | 110368 |
| 452100002 | baseline | 0.304811 | 0.237065 | 0.146752 | 1.913141 | 0.000418 | 101213 | 1121209 | 15876 | 58026 |
| 452100002 | variant | 0.305947 | 0.237093 | 0.145863 | 1.918708 | 0.000493 | 101213 | 1121209 | 15876 | 58026 |
| 452100003 | baseline | 0.305104 | 0.234571 | 0.146505 | 6.273980 | 0.000426 | 100043 | 1107499 | 36264 | 288235 |
| 452100003 | variant | 0.304056 | 0.233136 | 0.143672 | 6.257031 | 0.000475 | 100043 | 1107499 | 36264 | 288235 |
| 452100004 | baseline | 0.307690 | 0.237417 | 0.146596 | 31.505123 | 0.000427 | 100979 | 1118467 | 311396 | 2760861 |
| 452100004 | variant | 0.307552 | 0.235180 | 0.147143 | 31.730924 | 0.000467 | 100979 | 1118467 | 311396 | 2760861 |
| 452100005 | baseline | 0.304560 | 0.230473 | 0.148507 | 6.670534 | 0.000439 | 98639 | 1091047 | 80044 | 610010 |
| 452100005 | variant | 0.304395 | 0.229587 | 0.145166 | 6.661379 | 0.000462 | 98639 | 1091047 | 80044 | 610010 |
| 452100006 | baseline | 0.350112 | 0.255620 | 0.161117 | 22.083951 | 0.000436 | 107921 | 1199813 | 236120 | 1845364 |
| 452100006 | variant | 0.349615 | 0.255626 | 0.163242 | 22.208205 | 0.000494 | 107921 | 1199813 | 236120 | 1845364 |
| 452100007 | baseline | 0.345652 | 0.247291 | 0.154611 | 7.063366 | 0.000428 | 105308 | 1169194 | 52438 | 390233 |
| 452100007 | variant | 0.371677 | 0.246961 | 0.155241 | 7.096196 | 0.000463 | 105308 | 1169194 | 52438 | 390233 |

Times include a separate DIMACS write column. End-to-end caps cover packet read, build, DIMACS serialization, solver load, search, witness extraction and physical audit. Parent supervision and JSON delivery add small observed overhead; every unsuccessful status is charged the full 300 seconds in the capped comparison.
<!-- END VERIFIED NUMERICAL REPORT -->

## Interpretation, reconstruction and limits

There are zero UNKNOWN, uncertified UNSAT or physically invalid main outputs. All sixteen complete decks/actions and all three resets per arm pass independent face-location replay, gather decoding, universal legality and exact re-encryption. No uniqueness claim follows from exact-key agreement. All eight main packets observe all 20 labels, so the naming symmetry is inactive, with zero added clauses or removed variables. The clause/variable counts, DIMACS bytes, conflicts, decisions, propagations and restarts match pair by pair. The small timing differences are execution variation, not evidence that the proved reduction helps. Its correctness is resolved on the exhaustive tests; its useful active-case speed effect remains inconclusive because the main active-case denominator is zero.

Step 274's historical N20 solve times, 263.823/277.435 seconds, belong to different exposed plants and timing boundaries. They are historical context only and are not a speedup denominator. The primary comparison here uses the same eight new packets, machine, solver settings and cap in both arms.

From empty storage, reconstruction reproduces all eight deterministic packets, all sixteen complete-key witness audits and scientific encodings, paired summaries and numerical prose. A further independent pass rebuilds every DIMACS byte stream and verifies its saved hash/size; no replacement SAT search is needed. The final numerical block is also checked semantically against the reconstructed sealed outputs, including a rehashed report-tamper test. [Rebuild](../results/cycle3_symmetry_smoke_test_20261030/REBUILD.json), [completion audit](../results/cycle3_symmetry_smoke_test_20261030/COMPLETION_AUDIT.json).

This is a bounded supplied-plaintext smoke test on uniform toy sources, not ciphertext-only recovery, family exclusion, an owner recovery-gate run or evidence about an Eye key. No larger-N/N83, alternate source, prior/rung-c work, language scoring, Eye access, private fixture or historical answer access, game/Steam/login, installation/download, external post/contact, unrelated-process intervention or power/settings/event-log work occurred. No readable text appeared. One scientific worker ran at a time, with numerical pools of one, and every own child was joined or terminated.

The recorded start is 03:20:33 UTC. Scientific reconstruction completed at 03:32:48 UTC (735.474 measured awake seconds); delivery remains under the same four-hour cap. The short `python` command was absent from the tool shell PATH, so all work used the explicit existing Python 3.12 venv. The sandbox rejected lowering this process's own priority; that attempt was caught and serial execution continued. Initial own bytecode caches were moved into ignored generated storage. All task writes remain in this repository; shared ledgers, map, AGENTS.md, README and scripts were not changed.

Compact receipts and source are under [the results directory](../results/cycle3_symmetry_smoke_test_20261030/REPRODUCE.md); bulk packets, CNFs and raw witnesses are ignored and [manifested](../results/cycle3_symmetry_smoke_test_20261030/GENERATED_MANIFEST.json). No proof or executable was produced. The pending Tier 1 rows are [scoped to step 452](pending/step452_IDEAS_ROWS.md). Staged artifact-budget, whitespace and delivery checks are recorded in DELIVERY.json; final commit/push status is supplied with the delivery response.

NEXT: Prove and benchmark a nontrivial auxiliary-map redundancy reduction in the N20 cycle3 known-text CNF on fresh synthetic plants, preserving complete physical action semantics.
