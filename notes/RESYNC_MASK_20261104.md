# Resynchronizing windows and the E1/W1 mask — step 997, lane 2

No readable Eye text appeared. 80 members/160 screen plants produced 21 pilot passers. All 84 selected gate plaintexts were exact, but 1 member failed its null certificate and 2 Finnish fallback members lose strict book-ID freshness credit. The result is 18 credited once-only Eye searches over 5,594,532 complete keys, plus 2 uncredited empty calls. All 20 actual domains are empty; no cipher SIGNAL or Tier2 promotion.

The run starts 2026-11-04T02:47:01+00:00. At this close checkpoint it uses 118.28 measured awake minutes. Recorded stage execution is 15.42 minutes; the conservative two-worker machine bound including ten minutes reserved for closeout is 256.56 minutes, below 300. The machine is stipulated never to sleep; no power/event logs were inspected. Exact clocks/status checks are CLOCK.jsonl/LONGJOB_STATUS.jsonl; ACCOUNTING997.json distinguishes the upper bound from stage execution. Every stage has before/checkpoint clock records. No helper research process remains running; the unrelated joint long job was only queried through its required status command.

## Pins and scope

PINS997.json records initial HEAD 08bd60a4536c812603a5848ea828dbc12dd2188c, exact reused 996/959 code hashes, the 933 frame SHA 92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f from metadata before access, and owned paths. SOURCE_INVENTORY997.json initially audits 506 committed public source manifests including 994, which 996 omitted. SOURCE_ALL_IDS997/SOURCE_ID_AUDIT997 add a conservative check of numeric dictionary keys and all integer IDs, including unused candidate reservations. LOWER_B_BASELINE997 refreshes this after rebasing 508 manifest files. All original source/code receipts remain intact.

The actual packet was read once under the pushed LAWS997 freeze, authenticated against the raw b91075cf... pin, and framed by dropping each c0 into nine bodies of 98,102,117,101,136,123,118,119,113 symbols. The cached frame was reused only for authorized searches, null certificates, byte recount and archival receipts. No private fixture or historical answer content was opened or hashed, and no scratch search occurred. All-nine structural facts were already exposed; no held-out-message claim is made.

## What the laws actually say

FC_k is c[t]=F(t,p[t-k..t]) with a common reset clock and fixed padding. Clockless FC omits t. A progressive label clock is rho^t G(window), with one permutation rho on 83 labels. An arbitrary time-dependent group clock need not have a constant transport for the same offset, so the single-generator power law is not claimed for that larger class.

SY_k is a deterministic Mealy transducer emitted before transition: every input word of length k sends every state to the same state. Equal k-letter histories therefore give equal next pre-output states. After startup it is clockless FC_k. A separate public clock gives a clocked extension; a free-running clock included inside the hidden state would violate the all-state synchronization definition.

If plaintext edits occur at D, output differences lie in the union of[d,d+k]. This is an UPPER support bound conditioned on known edits. It does not impose a minimum disagreement run beyond 1, or make ciphertext re-agreement prove plaintext re-agreement. Injectivity in the newest letter fixes the first fork when resets agree; it does not identify later plaintext. A jointly injective full window into 83 labels is impossible for A27/A30 when k>=1. Coordinatewise injectivity is weaker and possible, but needs an isolated-edit premise to infer an exact k+1 burst.

MASK_COUNTEREXAMPLE997 is a supplied synthetic progressive FC3 counterexample: c[t]=(3 t+sum of the last 4 plaintext letters) mod 83. Starting from p0[t]=10, a fixed inverse recurrence creates p1 with 1,002 of 1,027 characters different, including differences long after the ciphertext re-agrees. Both streams occupy all 83 labels and have no adjacent doubles, and their ciphertext equality mask has exactly the two 4-tick bursts. Each individual window coordinate is injective. This earns no recovery credit and uses no Eye packet. It proves that even the stronger injectivity property does not make the two-edit plaintext skeleton necessary.

### Frozen Eye verdicts, k0..3

| Family/clock condition | Verdict | Exact witness/limit |
|---|---|---|
| Arbitrary-clock FC_k, k0..3, ciphertext-only burst law | LAW_HOLDS_NECESSARY_ONLY / LAWS_POWERLESS | Minimum run 1; no reverse plaintext conclusion. |
| SY_k, k1..3, ciphertext-only burst law | LAW_HOLDS_NECESSARY_ONLY / LAWS_POWERLESS | Same limit; no general family exclusion. |
| Clockless memoryless FC0/SY0 | LAW_FAILS / excluded for A27 and A30 |83 occupied output labels exceed 27/30 deterministic one-letter outputs. |
| Clockless FC/SY AND interpreting a selected passage as the same plaintext | LAW_FAILS, k0..3 | E1[65]=25 vs E2[77]=0,13 positions inside the selected copy. Equal windows/states would require equal output. |
| Progressive rho^tG AND the copied-plaintext interpretation | LAW_FAILS, k0..3 | E1[65]=25 -> E2[77]=0 and E3[71]=25 -> W4[83]=54 both have offset+12. One rho^12 cannot map 25 to both 0 and 54. |
| General time-varying/group clock beyond a homomorphism | No stronger tested exclusion | The weak necessary burst law holds; do not extrapolate the progressive result. |

The two progressive witness edges are 13 and 9 positions inside their blocks. They survive ignoring the first 3 characters, so preceding context equality is unnecessary for this certificate. INTERIOR_WITNESS997 extracts this from the sealed original receipt without reopening a law scan. The full graph has 515 edges and an 81-label component with cycle-error gcd 1, also incompatible with a legal permutation cycle. A sound graph rejection or constructive permutation witness is used; unresolved component packing would remain UNKNOWN.

Crucially, isomorphic ciphertext does not prove identical plaintext. These failures reject the stated copy interpretation, not every FC/SY cipher. The literal-copy detector branch also selects low-literal-agreement passages, so its failure is not an independent cipher SIGNAL. Exact code, conditions and commit-before-input freeze are LAWS997.md/LAWS_FREEZE997.json/PUSHED_LAWS997.json; EYE_LAWS997.json retains all 36 same-clock pair run layouts and 18 nonzero-offset passages.

### Power and truth retention

| Cohort | n | Burst law pass | Clockless copy pass | Common-rho copy pass |
|---|---:|---:|---:|---:|
| Progressive FC3 plants |64|64|0|64|
| Clockless SY3 shift-register plants |64|64|64|64|
|996 ordinary arithmetic controls |64|64|0|0|
| Generic shared-shuffle near-class controls |64|64|0|0|
| Exact 944 delayed-reader T1/H2 controls |64|64|0|0|
| Certified block-preserving nulls |16|16|0|0|

The first 128 plants retain their applicable nontrivial theorem 100%. The initial generic near-class control did not require the safe bank geometry; the separate fresh 944 supplement uses the exact copied physical encoder, checks no doubles in 64/64 and 83-label occupancy in 63/64, and preserves the first receipt unchanged. These are finite conditional book/key-prior pass fractions, not universal rejection rates. Additional lower-bound controls verify 320/320 single-edit upper support bounds. No source or threshold was changed after seeing the framed law result.

## Skeletons and source construction

With common resets and newest-letter injectivity, E1/W1 plaintext positions 0..23 are equal and position 24 differs. Positions 25..48 remain unknown under the bare family. Under the ADDITIONAL isolated noncancelling two-edit hypothesis for k3, the source form is shared positions except 24 and 32, where both letters may vary. No letter names or words are recovered.

For the lower-bound source tests we predeclare canonical minimum support covers, rather than claim these are unique: k0 uses 24,25,26,27,32,33,34,35; k1 uses 24,26,32,34; k2 uses 24,25,32,33; k3 uses 24,32. These constructions are conditioned on the already published mask/reset tree, not on Eye glyph values, guessed words or fitted keys. Up to 32 source-only feasibility attempts are allowed before encryption; no encrypted plant is redrawn.

The 996 conditioning recipe and 933 reset tree are reused, with an explicit adaptation: to coexist with the mask opening, the 18 copied-passage topology is relocated after position 49 and uses 24-character passages with 3 preceding letters instead of 996's 34-character passages. This is a different synthetic source prior and must not be reported as an exact replication of the 996 source law. The space-triggered fallback uses 6 preceding letters, word-boundary copies, explicit variable letters 24/32 and spaces 27/35. Every used public window and synthetic edit is replayed separately. Joins/edits mean these are not untouched continuous prose.

## Members, pilots and gates

The 80 members contain 42 NEW_SCOPED definitions and 38 extensions against the pinned pre-experiment ledger. Arithmetic primitives and clock-rate variants are related; this is not a claim of 42 independent inventions. NOVELTY_COMPLETION997 corrects initial indirect/missing nearest references and provides actual baseline row quotations without changing any test. Every surviving family/bound in the finite menu has at least 8 members: FC0/1/2 eight each, FC3 sixteen, SY1/2/3 eight each; 16 nonuniform space-reset members cover the fallback. Clockless k0 is excluded before members.

All finite output naming is paid: primary/lower keys have `m=1..82, q=0..40, b=0..82` (279,046 keys,18.09 bits); the guarded space-clock keys have q0..82 (564,898 keys,19.11 bits). Fixed alphabet order, nonlinear circuits and public clock rates are part of each declared member, not freely fitted permutations. Each exact input-only census checks all 1,027 symbols and selects the smallest legal complete key. No crib, corpus lookup, language score or post-answer repair reaches the solver. Native codecs and a separate literal encoder agree on 512 full-size controls; 80 last-character mutants confirm final-symbol checking; tiny complete key neighborhoods and unchanged 996 census loops are checked.

The safe space-clock fallback is not uniform SY_k: a space-free constant word preserves a state difference forever. A four-letter word SPACE,a,SPACE,b synchronizes every state; the finite proof exhausts all 83^2 states for each of 8 members and extends to every key/start clock by translation. Independent successor-free jump banks make its previous-label guard uniquely decodable and prohibit adjacent doubles.

All 21 compatible members pass 2/2 sealed pilots. Gate output selection is sealed for the whole cohort before any answers are graded. Separation is procedural, with input-only solver invocations; no independent-human or OS blinding is claimed. The frozen rule is deliberately stronger than the owner 98%+equivalence rule: at least 3/4 EXACT plaintexts, independent full re-encryption and zero legal keys in every certified null. All 84 selected gate texts are exact (86,268 characters), so no residual equivalence argument is needed. However, FC0_POWER7 fails its null prerequisite: one plant occupies 82 labels, and the histogram-preserving null cannot certify 83. Its recovery remains 4/4 but the gate fails; no Eye call or retry follows.

Two Finnish fallback books,59796 and 76909, appeared in an older committed unused candidate list. No prior used-text/hash match was found in the audited metadata, but the strict baseline-ID rule is not met. FRESHNESS_QUALIFICATION997 withdraws owner-gate/search credit from SPACE_CLOCK_1 and 3, preserving their earlier reports. Their two actual calls were empty and were not repeated. Main members, English fallback members and the new lower-bound book pool pass the conservative audit.

The first lower-gate generation mistakenly started after a freeze push was rejected. It was interrupted in null certification after 32 partial plants, BEFORE ANY solver invocation or answer grading. Those files remain byte-pinned and uncredited. After rebasing, a separate fresh seed cohort under GATE_LOWER_B997 was successfully pushed before any replacement plant. Model, source recipe, solver, selection, budget and pilots were unchanged; no failed recovery gate was retried. LOWER_B_BASELINE997 audits 508 prior/concurrent public manifests before these replacement plants.

Gate source/structure diagnostics are reported without selection: the main 24 plants pass all occupancy/mask/copy/no-double checks,19 pass flatness; guarded-space 16 plants pass all occupancy/copy/no-double checks,13 pass the full mask and 15 flatness. The lower cohort's exact diagnostics are in FINAL_RECOUNT997.properties. Two-plant screening is finite compatibility, not a universal source-law guarantee.

| Member | Family | New/extension; nearest row | Screen | Gate exact / controls | Eye domain; keys |
|---|---|---|---|---|---|
| FC_SUM | FC3 | extension; IM31-PIPE_SUM | PASS | 4/4; GATE_PASS | 279,046; 0 |
| FC_ALT | FC3 | extension; IM31-PIPE_ALT | flatness | — | — |
| FC_END | FC3 | extension; IM31-PIPE_ENDPOINT | flatness,shifted_isomorphs | — | — |
| FC_SQUARE | FC3 | NEW_SCOPED; 764-DIELECTRIC_FIR32 | flatness | — | — |
| FC_CUBE | FC3 | NEW_SCOPED; 327 | flatness | — | — |
| FC_PRODUCT | FC3 | NEW_SCOPED; IM27-LAT | flatness | — | — |
| FC_TRIANGLE | FC3 | NEW_SCOPED; IM31-PIPE_SUM | flatness | — | — |
| FC_XOR | FC3 | NEW_SCOPED; IM28-LAGXOR | all_83_labels,flatness,full_E 1_W 1_mask | — | — |
| SY_SUM | SY3 | extension; IM31-PIPE_SUM | flatness,no_adjacent_doubles | — | — |
| SY_ALT | SY3 | extension; IM31-PIPE_ALT | flatness,no_adjacent_doubles | — | — |
| SY_END | SY3 | extension; IM31-PIPE_ENDPOINT | all_83_labels,flatness,no_adjacent_doubles | — | — |
| SY_SQUARE | SY3 | NEW_SCOPED; 764-DIELECTRIC_FIR32 | flatness,no_adjacent_doubles | — | — |
| SY_CUBE | SY3 | NEW_SCOPED; 327 | all_83_labels,flatness,no_adjacent_doubles | — | — |
| SY_PRODUCT | SY3 | NEW_SCOPED; IM27-LAT | flatness,no_adjacent_doubles | — | — |
| SY_TRIANGLE | SY3 | NEW_SCOPED; IM31-PIPE_SUM | flatness,no_adjacent_doubles | — | — |
| SY_XOR | SY3 | NEW_SCOPED; IM28-LAGXOR | flatness,full_E 1_W 1_mask,no_adjacent_doubles | — | — |
| FC_ROT1 | FC3 | NEW_SCOPED; 737-THREE_BANK_TURNSTILE | PASS | 4/4; GATE_PASS | 279,046; 0 |
| FC_ROT2 | FC3 | extension; 737-THREE_BANK_TURNSTILE | PASS | 4/4; GATE_PASS | 279,046; 0 |
| FC_ROT4 | FC3 | NEW_SCOPED; 737-THREE_BANK_TURNSTILE | flatness | — | — |
| FC_ROT5 | FC3 | extension; 737-THREE_BANK_TURNSTILE | PASS | 4/4; GATE_PASS | 279,046; 0 |
| FC_ROT7 | FC3 | NEW_SCOPED; 737-THREE_BANK_TURNSTILE | PASS | 4/4; GATE_PASS | 279,046; 0 |
| FC_ROT11 | FC3 | extension; 737-THREE_BANK_TURNSTILE | flatness,full_E 1_W 1_mask | — | — |
| FC_ROT13 | FC3 | NEW_SCOPED; 737-THREE_BANK_TURNSTILE | flatness | — | — |
| FC_ROT17 | FC3 | extension; 737-THREE_BANK_TURNSTILE | PASS | 4/4; GATE_PASS | 279,046; 0 |
| SPACE_0 | SPACE-A | NEW_SCOPED; IM16-AD | flatness,full_E 1_W 1_mask,shifted_isomorphs | — | — |
| SPACE_1 | SPACE-A | extension; IM16-AD | all_83_labels,flatness,full_E 1_W 1_mask,shifted_isomorphs | — | — |
| SPACE_2 | SPACE-A | NEW_SCOPED; IM16-AD | flatness,full_E 1_W 1_mask,shifted_isomorphs | — | — |
| SPACE_3 | SPACE-A | extension; IM16-AD | all_83_labels,flatness,full_E 1_W 1_mask,shifted_isomorphs | — | — |
| SPACE_4 | SPACE-A | NEW_SCOPED; IM16-AD | flatness,full_E 1_W 1_mask,shifted_isomorphs | — | — |
| SPACE_5 | SPACE-A | extension; IM16-AD | flatness,full_E 1_W 1_mask,shifted_isomorphs | — | — |
| SPACE_6 | SPACE-A | NEW_SCOPED; IM16-AD | flatness,full_E 1_W 1_mask,shifted_isomorphs | — | — |
| SPACE_7 | SPACE-A | extension; IM16-AD | flatness,full_E 1_W 1_mask,shifted_isomorphs | — | — |
| SPACE_CLOCK_0 | SPACE-B | NEW_SCOPED; IM31-PIPE_SUM | PASS | 4/4; GATE_PASS | 564,898; 0 |
| SPACE_CLOCK_1 | SPACE-B | extension; IM16-AD | PASS | 4/4; GATE_PASS | 564,898; 0 (uncredited) |
| SPACE_CLOCK_2 | SPACE-B | NEW_SCOPED; IM31-PIPE_SUM | full_E 1_W 1_mask | — | — |
| SPACE_CLOCK_3 | SPACE-B | extension; IM31-PIPE_SUM | PASS | 4/4; GATE_PASS | 564,898; 0 (uncredited) |
| SPACE_CLOCK_4 | SPACE-B | NEW_SCOPED; IM31-PIPE_SUM | full_E 1_W 1_mask | — | — |
| SPACE_CLOCK_5 | SPACE-B | extension; IM16-AD | full_E 1_W 1_mask,shifted_isomorphs | — | — |
| SPACE_CLOCK_6 | SPACE-B | NEW_SCOPED; IM31-PIPE_SUM | PASS | 4/4; GATE_PASS | 564,898; 0 |
| SPACE_CLOCK_7 | SPACE-B | extension; IM31-PIPE_SUM | flatness | — | — |
| FC0_POWER1 | FC0 | extension; 737-THREE_BANK_TURNSTILE | flatness | — | — |
| FC0_POWER2 | FC0 | extension; 737-THREE_BANK_TURNSTILE | PASS | 4/4; GATE_PASS | 279,046; 0 |
| FC0_POWER3 | FC0 | extension; 737-THREE_BANK_TURNSTILE | PASS | 4/4; GATE_PASS | 279,046; 0 |
| FC0_POWER4 | FC0 | extension; 737-THREE_BANK_TURNSTILE | PASS | 4/4; GATE_PASS | 279,046; 0 |
| FC0_POWER5 | FC0 | NEW_SCOPED; 737-THREE_BANK_TURNSTILE | flatness | — | — |
| FC0_POWER6 | FC0 | NEW_SCOPED; 737-THREE_BANK_TURNSTILE | shifted_isomorphs | — | — |
| FC0_POWER7 | FC0 | NEW_SCOPED; 737-THREE_BANK_TURNSTILE | PASS | 4/4; NULL_CONTROL_FAILED | — |
| FC0_POWER8 | FC0 | NEW_SCOPED; 737-THREE_BANK_TURNSTILE | flatness | — | — |
| FC1_POWER1 | FC1 | extension; IM31-PIPE_SUM | all_83_labels | — | — |
| FC1_POWER2 | FC1 | extension; IM31-PIPE_SUM | PASS | 4/4; GATE_PASS | 279,046; 0 |
| FC1_POWER3 | FC1 | extension; IM31-PIPE_SUM | flatness | — | — |
| FC1_POWER4 | FC1 | extension; IM31-PIPE_SUM | PASS | 4/4; GATE_PASS | 279,046; 0 |
| FC1_POWER5 | FC1 | NEW_SCOPED; IM31-PIPE_SUM | full_E 1_W 1_mask | — | — |
| FC1_POWER6 | FC1 | NEW_SCOPED; IM31-PIPE_SUM | flatness,shifted_isomorphs | — | — |
| FC1_POWER7 | FC1 | NEW_SCOPED; IM31-PIPE_SUM | PASS | 4/4; GATE_PASS | 279,046; 0 |
| FC1_POWER8 | FC1 | NEW_SCOPED; IM31-PIPE_SUM | full_E 1_W 1_mask,shifted_isomorphs | — | — |
| FC2_POWER1 | FC2 | extension; IM31-PIPE_SUM | PASS | 4/4; GATE_PASS | 279,046; 0 |
| FC2_POWER2 | FC2 | extension; IM31-PIPE_SUM | PASS | 4/4; GATE_PASS | 279,046; 0 |
| FC2_POWER3 | FC2 | extension; IM31-PIPE_SUM | flatness | — | — |
| FC2_POWER4 | FC2 | extension; IM31-PIPE_SUM | full_E 1_W 1_mask,shifted_isomorphs | — | — |
| FC2_POWER5 | FC2 | NEW_SCOPED; IM31-PIPE_SUM | shifted_isomorphs | — | — |
| FC2_POWER6 | FC2 | NEW_SCOPED; IM31-PIPE_SUM | PASS | 4/4; GATE_PASS | 279,046; 0 |
| FC2_POWER7 | FC2 | NEW_SCOPED; IM31-PIPE_SUM | PASS | 4/4; GATE_PASS | 279,046; 0 |
| FC2_POWER8 | FC2 | NEW_SCOPED; IM31-PIPE_SUM | flatness | — | — |
| SY1_POWER1 | SY1 | extension; IM31-PIPE_SUM | all_83_labels,flatness,no_adjacent_doubles | — | — |
| SY1_POWER2 | SY1 | extension; IM31-PIPE_SUM | all_83_labels,flatness,no_adjacent_doubles | — | — |
| SY1_POWER3 | SY1 | extension; IM31-PIPE_SUM | all_83_labels,flatness,no_adjacent_doubles | — | — |
| SY1_POWER4 | SY1 | extension; IM31-PIPE_SUM | all_83_labels,flatness,no_adjacent_doubles | — | — |
| SY1_POWER5 | SY1 | NEW_SCOPED; IM31-PIPE_SUM | all_83_labels,flatness,no_adjacent_doubles | — | — |
| SY1_POWER6 | SY1 | NEW_SCOPED; IM31-PIPE_SUM | all_83_labels,flatness,no_adjacent_doubles | — | — |
| SY1_POWER7 | SY1 | NEW_SCOPED; IM31-PIPE_SUM | all_83_labels,flatness,no_adjacent_doubles | — | — |
| SY1_POWER8 | SY1 | NEW_SCOPED; IM31-PIPE_SUM | all_83_labels,flatness,no_adjacent_doubles | — | — |
| SY2_POWER1 | SY2 | extension; IM31-PIPE_SUM | all_83_labels,flatness,no_adjacent_doubles | — | — |
| SY2_POWER2 | SY2 | extension; IM31-PIPE_SUM | all_83_labels,flatness,no_adjacent_doubles | — | — |
| SY2_POWER3 | SY2 | extension; IM31-PIPE_SUM | all_83_labels,flatness,no_adjacent_doubles | — | — |
| SY2_POWER4 | SY2 | extension; IM31-PIPE_SUM | flatness,full_E 1_W 1_mask,no_adjacent_doubles | — | — |
| SY2_POWER5 | SY2 | NEW_SCOPED; IM31-PIPE_SUM | flatness,no_adjacent_doubles | — | — |
| SY2_POWER6 | SY2 | NEW_SCOPED; IM31-PIPE_SUM | all_83_labels,flatness,no_adjacent_doubles | — | — |
| SY2_POWER7 | SY2 | NEW_SCOPED; IM31-PIPE_SUM | flatness,no_adjacent_doubles | — | — |
| SY2_POWER8 | SY2 | NEW_SCOPED; IM31-PIPE_SUM | flatness,no_adjacent_doubles | — | — |


## Once-only Eye searches and recount

Eighteen strictly qualified members received one complete Eye search, covering 5,594,532 keys. Including the two uncredited earlier fallback calls, there are 20 once-only domains and 6,724,328 keys, all with 0 legal keys. Before each actual search, four independently certified Eye-parent nulls were searched and sealed: 80 calls,0 legal keys. The 959/904/759 policy preserves histograms, forks, no doubles, detected isomorphs and borders; it does not promise to preserve the extra 49-tick mask. No output was rescored or actual search repeated.

FINAL_RECOUNT997 independently checks 351 completed whole-domain calls/117,383,082 keys,205 completed matched-null searches with 0 keys,592 development censuses/29,244 keys, and 943 actual census calls/117,412,326 keys total. One additional null attempt fails certification before search and is not counted as an empty domain. 352 sealed output files and 68 frozen source hashes verify. 32 aborted generation-only plants have 0 solver calls. Restoration smoke work rebuilds only known inputs/nulls and 7 sealed outputs, with 0 key searches or Eye law applications; it adds no gate credit.

No eligible search exceeds the local budget, so REQUEST_DRAFT_997, REQUEST_FB_DRAFT_997 and REQUEST_LOWER_B_DRAFT_997 contain no submitted request. Failed/qualified-out members are not silently put into a long job.

## Artifacts and operational limits

Compact exact census diagnostics live in CENSUS_MAIN/FALLBACK/LOWER/CONTROLS997. RESTORE_SPEC997 and rsync997_restore_artifacts.py regenerate known-source inputs and restore original output bytes, never invoke a key solver or reapply an Eye law. A three-cohort smoke replay plus one control reconstructs 7 outputs byte-for-byte; RESTORATION_CHECK997 records it. GENERATED_MANIFEST997 pins ignored corpora, original outputs, full certificates, libraries and restoration data. Public source URLs/IDs/hashes and all seeds are committed. Compiler/cache/log internals are ephemeral; binary hashes describe the actual original builds.

Use a fresh destination: `PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python scripts/rsync997_restore_artifacts.py --destination results/resync_mask_997_20261104/generated/reconstructed997 --download-missing`. This restores recorded data and deterministic nulls; it does not authorize a new Eye search. `scripts/rsync997_final_audit.py` recounts saved data in the pinned checkout. Existing one-call guards remain intact.

OPERATIONAL_QUALIFICATIONS997 also records initial filename discovery broader than the exact-path rule, relocated own bytecode, and the fact that standalone shell compiler invocations did not explicitly pin their internal TMPDIR. No guarantee is claimed about those transient compiler paths. Permanent task artifacts stay in owned repository paths. No global package was installed, and there was no game/login/contact, other-process intervention, settings change or power/event-log audit. Own commits do not edit IDEAS,README,AGENTS,the research map or any other step's files; concurrent changes arrived only through the required rebases. The shared-ledger handoff is notes/pending/step997_IDEAS_ROWS.md.

The general FC/SYfamilies remain open. Exact empty results cover only the declared finite encoders, alphabets, naming domains and 933 framing; the copied-source interpretation and progressive-clock law cannot be promoted to a universal cipher exclusion.

NEXT: Test nonlinear ciphertext-window resynchronizers whose decoder state is observable from a short ciphertext suffix, with fully paid naming.
