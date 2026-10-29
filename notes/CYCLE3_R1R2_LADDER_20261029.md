# Cycle3 R1/R2 ladder — October 29, 2026

**No readable plaintext was recovered by this run.** Both preregistered R1 orderings fail the pilot: **default 0/2, V1 0/2** key-consistent qualifying plants. All four searches time out without a key, so action recovery and held-out accuracy are unavailable rather than zero. The explicit pilot STOP prevents the main dose study, completion tiebreak and R2; none of their plants is generated. This bounded failure is UNKNOWN for model exclusion, with zero owner-recovery-gate credit and no Eye input access.

## Frozen scope and corrected criteria

Owner/orchestrator Tier1, conservative UTC start **2026-10-29T04:38:20Z**, hard cap 10,800 measured awake seconds including delivery. The Mac never sleeps; the controller charges the greater of UTC elapsed and monotonic elapsed plus its initial charge. Closeout research checkpoint: **584.082s**; final delivery checkpoints are in [CLOCK.jsonl](../results/cycle3_r1r2_ladder_20261029/CLOCK.jsonl). [Protocol](../results/cycle3_r1r2_ladder_20261029/PROTOCOL.json) SHA256 **`13e33c180d9bef778682c2593181f42cd31fdaf0e9f8fe078737d8319bc68fbd`**, frozen before either fresh plant at **2026-10-29T04:42:58.505104+00:00**. No solver, seed or success-rule changes follow the freeze.

The owner's new task corrects step 71's all-position98% stop: a plant must return a legal key re-encrypting every known character, recover at least 90% of used-letter actions exactly or by independently replay-checked single-action replacement equivalence on the known packet, and score at least 98% on determined held-out positions. At least 3/4 passes at a dose is a rung pass. The pilot instead needs at least 1/2 key-consistent plants with 90% action recovery under either ordering. All used-letter denominators are reported below; no partial search assignment earns action-recovery credit.

Deck determination is conditional on the selected readers/actions: reconstruct the initial-slot/card bindings forced by known characters and count continuation positions whose emitted card is in those bound labels. It does not claim global uniqueness across all unknown-action keys. A zero denominator never passes; invalid/incomplete continuations count uncovered positions wrong. Overall continuation accuracy and unseen deck entries would also be reported if a key existed. These definitions permit a correct solver to pass despite genuinely unseen deck entries.

Dose 200 is bodies 1/2 (98+102) with body 3's 117-character ciphertext-only continuation. Dose 400 is exactly bodies 1/2/3 plus the first 83 characters of body 4 (98+102+117+83); the unused 18 characters of body 4 are excluded, and body 5's 136 characters form the ciphertext-only continuation. This uses the explicitly allowed truncation, rather than changing 400 to 418. The native solver receives those known bodies and the continuation ciphertext, using only alphabet membership for unknown characters, as step 71 did.

Fresh trial namespace 15,000,000 is disjoint from steps 66–71. Pilot trials are 15000003 (1400), 15000006 (11940), one English Gutenberg 1400 and one Finnish 11940, without outcome-based resampling. Main and R2 trials are frozen but never generated. Unchanged step 68 `E.eyeVariant`, `P.makeKey`, source normalization, manufactured opening tree, nominal 12% edits, motif law and cycle3 key prior apply. Both full nine-body plants independently roundtrip **2,054 characters** before export; no unused body is exported to the native solver. [Plant and exact read receipts](../results/cycle3_r1r2_ladder_20261029/PILOT_PLANTS.json).

## Solver and finite verification

The preserved step 71 C++ card tracker supplies the physical transition **D_new[p]=D_old[(T_a(p)+1) mod83]**, initial-slot/card partial bijection, reset handling, reader constraints and legal identity/oriented3-cycle actions. Default order is unchanged chronological DFS, identity first then lexicographic oriented3-cycles. Numeric coordinates use S(p)=p+1 and phi(card0)=0 for supplied readers; the frozen, unrun R2 uses its first-used-reader=0 rotation quotient.

V1 propagates all reachable known-body prefixes until their first unknown action, without crossing any other unknown action. For each reachable first-use letter it enumerates legal actions, checks all reachable-prefix deck bindings, and selects the smallest surviving candidate set; ties prefer more bound slots and then the lowest letter. Cross-body prefix propagation is necessary to expose a choice of first-use variables; V1 is restricted to supplied readers. Value order, legal model and first-complete-packet-witness selection are unchanged. V1 probe work is counted separately from DFS nodes, because node counts are not comparable work units across the two orderings.

Both orderings agree with **64/64 independent tiny exhaustive checks** (32 packets, two orderings), including damaged SAT/UNSAT packets and physical replay of every returned witness. The finite oracle enumerates all legal identity/oriented3-cycle action pairs at N=5 with readers 0/2 and independently infers deck consistency. [Development receipt](../results/cycle3_r1r2_ladder_20261029/DEVELOPMENT.json). An initial 64-check receipt before instrumentation is preserved separately; final instrumentation-only rebuild passes the same controls. These checks validate small exactness, not full-size speed.

## Stage 1 pilot and mandatory stop

| Plant | Ordering | Status | Seconds | DFS nodes | Maximum packet events reached | Maximum action depth | Maximum bound deck entries | Used letters | Initial legal candidates per letter |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| en0_0 | default | UNKNOWN | 300.001000 | 340,331,520 | 48 | 17 | 37 | 25 | 181576–181576 |
| en0_0 | V1 | UNKNOWN | 300.006000 | 86 | 88 | 12 | 22 | 25 | 181576–181576 |
| fi0_0 | default | UNKNOWN | 300.001000 | 223,981,568 | 42 | 19 | 32 | 26 | 181333–181333 |
| fi0_0 | V1 | UNKNOWN | 300.000000 | 205 | 92 | 15 | 25 | 26 | 181333–181333 |

**Pilot pass counts: default 0/2; V1 0/2.** Median cap-time is **300.001000s** across the four solves (default **300.001000s**, V1 **300.003000s**). Total DFS nodes **564,313,379**, plus **55,068,928** V1 candidate-propagation probes. No first consistent key is reached. Maximum action depth counts simultaneously guessed actions, not proved or recovered letters; the number of certified recovered actions is unavailable for every timeout. Full per-letter first-use evaluation and candidate counts are in [sealed outputs](../results/cycle3_r1r2_ladder_20261029/PILOT_SEAL.json) and [evaluated results](../results/cycle3_r1r2_ladder_20261029/PILOT_RESULTS.json).

There are exactly **1+2*C(83,3)=183,763** raw first-use action choices. The table's legal-domain ranges exactly count which choices satisfy the supplied reader bank's no-double constraints before text propagation, independently for each letter. Default attempted-legal counts are a censored prefix of its lexicographic lists, so their averages are not unbiased branch-factor estimates. V1 records surviving candidate counts for completed probes, but its evaluation counts also include the final interrupted probe; ratios in the JSON are downward censored and conditional on visited states. Neither metric estimates an independent branching process or complete search-tree size. The initial legal branch factors are 181,576 for every English letter and 181,333 for every Finnish letter: 98.81% and 98.68% of the raw actions survive reader legality. The known text uses 25 English and 26 Finnish letters. Default event depth is a chronological offset; V1 event depth sums reachable known prefixes across reset bodies, so those depth columns measure different progress.

**Two-sentence diagnosis:** The chronological search repeatedly commits to almost indistinguishable early cycles before later repeated-card observations can reject them; V1 adds cross-body frontiers, but their immediate candidate sets still leave a very large search tree. Tractability would require propagating constraints through unknown repeated actions or grouping actions by their observed card-path effect, so whole classes of candidates can be eliminated without enumerating every physical cycle.

All four output files are SHA256-sealed before evaluation opens either fresh evaluator answer. Returned keys would be independently replayed; here none is returned. Answers and solver packets occupy separate directories within an isolated checkout, without OS access restrictions; this is not a formally blinded owner recovery gate. No heuristic or source is retuned from these answers.

## Stages 2–4 not run

| Stage | Result | Pass/accuracy/time |
| --- | --- | --- |
| R1 main 200 | NOT_RUN; 0 plants generated | no 3/4 count, action recovery or median time |
| R1 main 400 | NOT_RUN; 0 plants generated | no 3/4 count, action recovery or median time |
| Four main wrong-plaintext controls 400 | NOT_RUN | UNSAT 0 tested; timeout 0 tested, not a 0% false-accept estimate |
| R0 companion and completion tiebreak | NOT_RUN | before/after accuracy unavailable |
| R2 nothing supplied | NOT_RUN | R1 passing 400 prerequisite unmet |

The frozen tiebreak is an add-one conditional character trigram: English 1342+5186; Finnish 13691/13920/36190/7000/45046, excluding both plant books. No model is trained and no completion is selected after the pilot stop. The frozen completion method enumerates residual assignments when k!<=1,000,000; otherwise it uses beam 64 in ascending free-slot order, valid-decryption prefix scoring with a fixed invalid-tail penalty, and a deterministic deck tie-break. Only legal fully decoding final completions would count. A wrong-key random-completion score percentile is specified only if a consistent wrong-plaintext key exists; no such key is fabricated. [NOT_RUN receipt](../results/cycle3_r1r2_ladder_20261029/NOT_RUN.json).

## Preservation, power and delivery

Maximum concurrency is four single-thread native children plus a waiting Python controller; compile, source generation and finite-control stages are separate. Numerical/V8 pools are limited to 1. Child processes are waited/terminated in `finally`, with cap+10s external watchdogs. The executor's inherited background priority is preserved: an attempted own-process os.nice(10) call was sandbox-denied before setup/plant generation, and removed before freeze. A pre-freeze C++ name collision with `std::variant` was corrected and all final controls passed; neither development issue touched research inputs. No global installs, public fetches, outside-repository writes, unrelated-process intervention, persistent/system/power changes, game/saves/login access, private fixture/historical answer access, contact or external research posting occurs.

No Eye message or puzzle map is opened, searched, hashed or fitted. All nine existing public-book pins and every imported historical script are verified against their pins/baseline. AGENTS.md is unchanged and no Completed section is added. [Source/preservation audit](../results/cycle3_r1r2_ladder_20261029/SOURCE_AUDIT.json). New bulk answers, packets, native binary and logs remain ignored under this task's generated directory, with a [size/hash manifest](../results/cycle3_r1r2_ladder_20261029/GENERATED_MANIFEST.json). No helper process survives.

Pending idea rows are folded if present and deleted only after incorporation; the daily summary has five full plain-English sentences. The existing `fingerprint-catalogue` research-map node is updated with this bounded UNKNOWN rather than a new family exclusion. Required checks pass: research map build, all 11 map tests and staged artifact budget (16 results files, 104,987 new bytes). Research commit `372e2ac0` is pushed to origin main. The delivery checkpoint charges **774.156 measured awake seconds**, including that push; the small delivery-receipt commit and final local synchronization follow. Commit and push receipts are in CHECKS.json and DELIVERY.json. [Reproduction](../results/cycle3_r1r2_ladder_20261029/REPRODUCE.md).

NEXT: Develop cross-body action-domain propagation that groups ciphertext-equivalent first-use cycles, and validate it against exhaustive tiny synthetic cases before another full-size pilot.
