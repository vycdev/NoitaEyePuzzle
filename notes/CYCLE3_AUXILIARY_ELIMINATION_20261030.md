# Cycle3 auxiliary-map/trajectory exclusivity elimination — October 30, 2026

The proved representation preserves every complete physical key and saves 34.8–36.2% of variables and 9.2–9.5% of clauses on eight fresh N20 plants. Both arms solve 8/8, but the variant takes 72.79 seconds versus 49.20 for baseline; there is no measured speed benefit. The variant removes exclusivity constraints and their counter variables from auxiliary map and trajectory rows; the map and trajectory relay variables themselves remain. This is a representation reduction, with no physical symmetry or quotient. All experiments use supplied synthetic toy tokens; no readable text or Eye result is claimed.

## Exact projection proof and explicit auxiliary extension

For letter a and physical site x, define `F_a(x)=T_a^{-1}((x-1) mod N)`. The baseline chooses exactly one complete legal action for each letter, makes every auxiliary map row `m[a,x,*]` exactly one, and adds `action[a,j] -> m[a,x,F_j(x)]`. For each observed face and body, it represents locations from the reset to that face's last observation. Each noninitial location row is exactly one. Its transition clauses are `prev[x] AND m[a,x,y] -> next[y]`; its observation constraint is the positive reader-location unit.

The one chosen variant deletes the exactly-one constraints on auxiliary map rows and noninitial trajectory rows. It retains every action-to-map implication and every forward transition clause, and replaces each positive observation unit with the full known site row: true at the supplied reader, false everywhere else. Reset-deck permutation constraints and complete-action exactly-one constraints are unchanged. This eliminates counter variables and constraints; it does not eliminate complete action choices or unused key components.

For soundness, the selected complete legal action forces `m[a,x,F_a(x)]` for every x. The reset deck fixes the actual initial position of each face. Induction through the retained forward clauses forces the actual location true in every represented row, regardless of any extra auxiliary truths. At each observation all incorrect sites are false, so the actual location must be the supplied reader. Hence a variant witness projects only to a complete key whose physical encryptions equal all ciphertext bodies. The complete permutation actions define all future states, including suffixes after a particular face's last observation.

For completeness, take any complete physical key fitting the packet. Set each map row to its single actual `F_a(x)` target and every trajectory row to its single actual physical location. This explicit auxiliary extension satisfies the variant. It also satisfies the baseline; extend sequential at-most-one counter auxiliaries by the prefix OR of their row literals. Action and reset-deck counter extensions are identical in the two encodings. Conversely the baseline's exactly-one rows and implications force precisely those locations and maps. Therefore both projected complete-key fibres equal the physical oracle, not merely each other's SAT status. The variant can admit extra auxiliary assignments, which are neither extra keys nor a physical symmetry.

Every body resets to the same unknown deck. Emission precedes `D_new[p]=D_old[(T_a(p)+1) mod N]`. Readers remain `2a`, the shuffle is `+1`, each action is identity or either orientation of a three-site cycle, and universal legality requires `(T_a(r_b)+1) mod N != r_a` for every a,b. No timing, orientation, action completeness, source or observation condition is relaxed. The design was written before task-owned plants: [DESIGN.md](../results/cycle3_auxiliary_elimination_20261030/DESIGN.md).

## Frozen implementation and complete preparation

The owned [baseline copy](../results/cycle3_auxiliary_elimination_20261030/baseline_274.py) is byte-identical to step 274's permitted scientific script, SHA-256 `8ee8944ec4d97b2810adc6c0ff583595b5ec52edaf11a71ee86599c58e4d6d8e`. Its historical drivers are never called. The owned harness instruments the scientific `_solve` function identically in both arms and applies exactly the proved transformation in the variant. Source, design, independent physical auditor and instrumented source hashes are pinned in [PROTOCOL.json](../results/cycle3_auxiliary_elimination_20261030/PROTOCOL.json). No timed menu or answer-based representation selection was used.

The unchanged 274 generator samples the reset permutation and independent complete legal actions, with three reset bodies of lengths 40/48/56, the eight-token prefix, a further shared eight tokens in the first two bodies, and independent uniform suffixes. N20/A6, CaDiCaL195 through PySAT 1.9.dev17, seed 469, first complete witness, one scientific worker, numerical pools one, and 300-second whole-arm caps are fixed. Caps include packet reading, build, DIMACS writing, solver loading, search, extraction and physical/auxiliary audit. Parent supervision is included in the measured total; unsuccessful results cost the full cap in the capped comparison. Raw output JSON persistence follows the timed worker return. Search time alone is not the primary timing boundary.

Independent physical enumeration produces exactly 600 N4/A2 keys with two reset bodies `[0,1]` and `[1,0]`. For all 256 possible ciphertext packets, each arm enumerates its complete projected fibre, blocking complete deck/action choices rather than auxiliary assignments. Both totals are exactly 600 keys, across 108 nonempty and 148 empty fibres, with exact key-set equality in every fibre. Every one of the 600 keys also passes a supplied-key check in both encodings. The physical oracle uses a separately implemented gather update. [BARRIER.json](../results/cycle3_auxiliary_elimination_20261030/BARRIER.json).

N5/N6 controls exercise noncommuting, non-involutory oriented actions. An unused-action/unused-card two-body packet has all 150 physical keys recovered by each projected enumerator. Both free and supplied-key serialized packet → solver → physical/auxiliary audit → projected comparison → numerical report routes pass, including reconstruction into empty owned storage. Actual controller cancellation in both arms returns UNKNOWN; actual tiny empty-fibre outputs remain named UNSAT_UNCERTIFIED in the solver route and are certified empty only by the complete finite oracle. No larger UNSAT is called certified.

Before freezing, adverse controls reject malformed/truncated/missing files, missing/duplicate arms, and rehashed incorrect map, trajectory, key, CNF count, physical-audit count, auxiliary-audit count, time, status, paired count and numerical prose. Wrong reset, emission, shuffle and universal-legality conventions are rejected. Supplied-key reconstruction includes all deck and action pins before any pilot exists. The freeze follows the complete preparation seal at 04:15:30 UTC; scientific code and pass rules remain fixed thereafter. [PREPARATION.json](../results/cycle3_auxiliary_elimination_20261030/PREPARATION.json).

## Excluded pilot and enlargement forecast

Pilot seeds 469010000–469010003 were generated only after the complete preparation freeze: one free N8/A3 pair, one supplied-key N20/A6 pair and two free N20/A6 pairs. Every arm returns a complete legal physical key and valid map/trajectory certificate, and both arms solve both free N20 plants. All eight outputs were sealed before pilot grading. Each paired scientific CNF is changed. The deterministic size gate passes; the 10% timing gate fails. This is the predeclared engineering enlargement rule, not evidence of a speed improvement. No variant, threshold or solver setting was changed on pilot outcomes.

| Seed | Baseline status / total s | Variant status / total s | B/V capped | Variables saved | Clauses saved |
| --- | --- | --- | ---: | ---: | ---: |
| 469010000 | SAT / 0.060 | SAT / 0.043 | 1.394977 | 44.439% | 22.940% |
| 469010001 | SAT / 0.718 | SAT / 0.631 | 1.137203 | 35.194% | 9.296% |
| 469010002 | SAT / 10.841 | SAT / 16.077 | 0.674316 | 35.031% | 9.256% |
| 469010003 | SAT / 57.159 | SAT / 96.609 | 0.591652 | 36.144% | 9.532% |

Physical solves: baseline 4/4, variant 4/4; both 4/4. Active reduction 4/4. All-case capped B/V 0.606718.
Total measured end-to-end: baseline 68.777525 s; variant 113.359923 s. Solved-pair geometric mean B/V 0.8919362180261206 over 4/4 pairs.
Exact planted keys: baseline 4/4; variant 4/4.

| Seed | Arm | Build s | Write s | Load s | Search s | Audit s | Variables | Clauses | Conflicts | Decisions |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 469010000 | baseline | 0.017042 | 0.018484 | 0.011985 | 0.002363 | 0.001186 | 15563 | 86050 | 48 | 700 |
| 469010000 | variant | 0.011690 | 0.014771 | 0.009466 | 0.000704 | 0.001136 | 8647 | 66310 | 8 | 11 |
| 469010001 | baseline | 0.323972 | 0.233569 | 0.123030 | 0.000749 | 0.002150 | 98093 | 1084675 | 0 | 0 |
| 469010001 | variant | 0.279001 | 0.208145 | 0.110769 | 0.001301 | 0.002184 | 63570 | 983842 | 0 | 0 |
| 469010002 | baseline | 0.325339 | 0.228269 | 0.139182 | 10.110463 | 0.002137 | 96923 | 1070939 | 87107 | 675561 |
| 469010002 | variant | 0.277254 | 0.207406 | 0.126387 | 15.431293 | 0.002152 | 62970 | 971816 | 140916 | 1216676 |
| 469010003 | baseline | 0.336408 | 0.246191 | 0.149422 | 56.381972 | 0.002403 | 105503 | 1171479 | 595782 | 5428904 |
| 469010003 | variant | 0.290180 | 0.230112 | 0.139359 | 95.880688 | 0.002325 | 67370 | 1059816 | 1007517 | 8051609 |

The measured pilot arm total is 182.137448 seconds; validation/comparison/empty reconstruction adds 7.290578 seconds. At 440.776306 elapsed seconds, the conservative forecast adds 4,800 seconds for all sixteen whole-arm capped attempts, 757.712103 seconds for twice the full-route point forecast, 60.000000 reconstruction seconds and 1,200 delivery seconds. Projected completion is 7258.488409 seconds, below 14,400. All pilot conditions pass through size reduction and valid controls. [PILOT.json](../results/cycle3_auxiliary_elimination_20261030/PILOT.json), [sealed outputs](../results/cycle3_auxiliary_elimination_20261030/PILOT_OUTPUT_SEAL.json).


## Eight fresh matched main plants

All eight fresh seeds 469100000–469100007 were generated and sealed at 04:18:56 UTC before any main search. Free solver packets contain exactly `n, reads, shuffle, words, cipher`; complete planted keys are stored separately under the task-owned evaluator directory. Free workers open only their packet. This is dataflow separation, not technical blindness of the root executor, which retains access to evaluator storage. Arm order alternates baseline-first on even case indices and variant-first on odd indices. No main search was repeated.

All sixteen outputs were sealed at 04:20:58 UTC. Complete key, map and trajectory audits finished before the main evaluator answers were reopened. Every output is SAT, physically valid and an exact planted-key match; alternative legal keys would also have counted as physical success. There are zero UNKNOWN, uncertified-UNSAT, interrupted or malformed main outputs. Exact key agreement does not establish uniqueness. Independent audits check 2,304 emissions and decoded tokens and 576 universal legality inequalities, with zero residuals. [Input seal](../results/cycle3_auxiliary_elimination_20261030/MAIN_INPUT_SEAL.json), [output seal](../results/cycle3_auxiliary_elimination_20261030/OUTPUT_SEAL.json), [AUDIT.json](../results/cycle3_auxiliary_elimination_20261030/AUDIT.json).

The following block is generated from the sealed raw outputs and reconstructed byte-for-byte in empty storage. B/V ratios divide baseline by variant; values above one favor the variant. Every case enters the capped comparison, with unsuccessful results charged 300 seconds; the solved-pair denominator is explicitly eight.

<!-- BEGIN VERIFIED NUMERICAL REPORT -->
| Seed | Baseline status / total s | Variant status / total s | B/V capped | Variables saved | Clauses saved |
| --- | --- | --- | ---: | ---: | ---: |
| 469100000 | SAT / 10.173 | SAT / 9.750 | 1.043436 | 35.711% | 9.425% |
| 469100001 | SAT / 12.489 | SAT / 17.936 | 0.696319 | 35.815% | 9.450% |
| 469100002 | SAT / 9.158 | SAT / 18.952 | 0.483257 | 36.200% | 9.545% |
| 469100003 | SAT / 0.894 | SAT / 2.400 | 0.372459 | 35.970% | 9.489% |
| 469100004 | SAT / 4.974 | SAT / 8.500 | 0.585194 | 34.761% | 9.188% |
| 469100005 | SAT / 4.826 | SAT / 6.777 | 0.712084 | 35.380% | 9.343% |
| 469100006 | SAT / 4.478 | SAT / 5.207 | 0.859913 | 35.731% | 9.430% |
| 469100007 | SAT / 2.203 | SAT / 3.264 | 0.674794 | 35.473% | 9.366% |

Physical solves: baseline 8/8, variant 8/8; both 8/8. Active reduction 8/8. All-case capped B/V 0.675891.
Total measured end-to-end: baseline 49.195864 s; variant 72.786704 s. Solved-pair geometric mean B/V 0.6493792866283342 over 8/8 pairs.
Exact planted keys: baseline 8/8; variant 8/8.

| Seed | Arm | Build s | Write s | Load s | Search s | Audit s | Variables | Clauses | Conflicts | Decisions |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 469100000 | baseline | 0.315637 | 0.242005 | 0.145377 | 9.426063 | 0.002280 | 101993 | 1130349 | 63653 | 464593 |
| 469100000 | variant | 0.312011 | 0.214582 | 0.132942 | 9.053621 | 0.002233 | 65570 | 1023816 | 112194 | 769214 |
| 469100001 | baseline | 0.316319 | 0.240646 | 0.148268 | 11.743467 | 0.002264 | 102812 | 1139946 | 111920 | 1052931 |
| 469100001 | variant | 0.296389 | 0.219185 | 0.132669 | 17.250821 | 0.002251 | 65990 | 1032216 | 179380 | 1156288 |
| 469100002 | baseline | 0.354451 | 0.248692 | 0.152419 | 8.360135 | 0.002383 | 105971 | 1176963 | 55167 | 358804 |
| 469100002 | variant | 0.298656 | 0.223252 | 0.136180 | 18.255472 | 0.002350 | 67610 | 1064616 | 133053 | 728599 |
| 469100003 | baseline | 0.346928 | 0.242897 | 0.147978 | 0.109510 | 0.002319 | 104060 | 1154570 | 536 | 8486 |
| 469100003 | variant | 0.297048 | 0.222305 | 0.133983 | 1.711584 | 0.002273 | 66630 | 1045016 | 9247 | 41015 |
| 469100004 | baseline | 0.304925 | 0.222606 | 0.134930 | 4.274145 | 0.002135 | 95051 | 1049003 | 39938 | 256881 |
| 469100004 | variant | 0.283471 | 0.202217 | 0.122148 | 7.857206 | 0.002122 | 62010 | 952616 | 79064 | 482459 |
| 469100005 | baseline | 0.311374 | 0.235353 | 0.142356 | 4.096858 | 0.002282 | 99458 | 1100644 | 40922 | 250773 |
| 469100005 | variant | 0.290536 | 0.213497 | 0.126978 | 6.111934 | 0.002218 | 64270 | 997816 | 57801 | 401502 |
| 469100006 | baseline | 0.314102 | 0.239721 | 0.146767 | 3.738095 | 0.002301 | 102149 | 1132177 | 47782 | 280063 |
| 469100006 | variant | 0.306728 | 0.218406 | 0.132883 | 4.513446 | 0.002255 | 65650 | 1025416 | 64893 | 280914 |
| 469100007 | baseline | 0.311042 | 0.236106 | 0.142378 | 1.474722 | 0.002246 | 100160 | 1108870 | 15532 | 93821 |
| 469100007 | variant | 0.292022 | 0.213860 | 0.127814 | 2.596055 | 0.002250 | 64630 | 1005016 | 28090 | 143343 |
<!-- END VERIFIED NUMERICAL REPORT -->

The variant is slower on seven of eight paired cases, and its measured aggregate time is about 48% greater. These are eight plants on a shared machine, not a population runtime law or a statistical significance claim. The stable result is the exact representation and deterministic size reduction, with no measured speed benefit on this cohort. Every paired DIMACS file differs; no timing benefit is inferred from identical encodings. Full conflict, decision, propagation and restart counters remain in [PAIRED.json](../results/cycle3_auxiliary_elimination_20261030/PAIRED.json).


## Empty reconstruction, interpretation and scope

The empty reconstruction regenerates all eight packets and all sixteen encodings, checks serialized CNF hashes, independently decodes and re-encrypts all sixteen sealed witnesses, audits their full auxiliary certificates, and reproduces the paired numerical table and prose. Original measurements and outputs are immutable reconstruction inputs; no SAT search is rerun and no scientific output is repaired. [REBUILD.json](../results/cycle3_auxiliary_elimination_20261030/REBUILD.json).

For an independent closed size check, let L be the number of represented noninitial trajectory rows, A the alphabet size, N the deck size and M the total observed tokens. Exactly `R=A*N+L` auxiliary exactly-one rows disappear. For N>=3 the sequential exactly-one encoding has N-1 counter variables and 3N-3 clauses per row. The saved variable count is `(N-1)*R`; the saved clause count is `(3N-3)*R-(N-1)*M`, where the final term pays for the added negative observation units. Existing map and site literals are retained. At N20, M=144, these formulas match every main pair exactly.

An additional delivery verifier was written after the scientific freeze; it does not modify the frozen encoder or settings and performs no searches. It reconstructs into a second empty task-owned destination, parses all DIMACS clause counts, checks the closed count formulas, independently reduces raw status/time/exact-key numbers, and compares this note's numerical block to the frozen reducer. It also detects a rehashed tampered note. [final_verify.py](../results/cycle3_auxiliary_elimination_20261030/final_verify.py) and [COMPLETION_AUDIT.json](../results/cycle3_auxiliary_elimination_20261030/COMPLETION_AUDIT.json). No freeze defect, scientific repair, omitted main case or external blocker occurred.


This proof establishes exact projected-key equivalence. A useful speed effect is a separate empirical question, evaluated only from changed encodings under the paired caps. Synthetic known-text feasibility gives no ciphertext-only result, family exclusion, plaintext recovery, uniqueness claim, recovery-gate credit or Eye-bit credit. No Eye input was read, searched, hashed or fitted; no N83 run, language prior or live step 463 dependency was used. No historical answer artifacts or private fixture were opened, and no old planted key was reused.

No game, Steam/login, installation/download, contact/external post, unrelated-process intervention, system/power setting or event-log access occurred. The sandbox declines lowering this process's own priority; serial execution continues. The machine is specified never to sleep, so UTC elapsed is conservatively used for the overall awake cap and monotonic time for each arm. Every own child is joined or terminated. All task, temp, cache and bulk writes are within the owned results directory, this note and step 469's pending row; no shared ledger/map/README/AGENTS or scripts are edited.

Recorded UTC start: **2026-10-30 04:11:30**; hard limit 14,400 seconds, with 1,200 seconds reserved for delivery. The additional independent reconstruction completed at **04:22:30 UTC**, 660.970 elapsed awake seconds; delivery remains within the same cap. [CLOCK.jsonl](../results/cycle3_auxiliary_elimination_20261030/CLOCK.jsonl) records checks before stages and checkpoints after them. [REPRODUCE.md](../results/cycle3_auxiliary_elimination_20261030/REPRODUCE.md) gives exact commands, dependencies, input separation, storage requirements and no-search rebuild limitations. [GENERATED_MANIFEST.json](../results/cycle3_auxiliary_elimination_20261030/GENERATED_MANIFEST.json) records ignored bulk SHA-256 and sizes. Delivery checks and commit/push status are recorded separately.

NEXT: Prove and benchmark sparse factorization of the N² forward trajectory clauses using oriented-three-cycle support, preserving complete-key projection on fresh N20 supplied-text plants.
