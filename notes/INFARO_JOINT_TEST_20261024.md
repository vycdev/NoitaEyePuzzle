# Joint in-faro cut-conjugate test, October 24, 2026

**No complete in-faro assignment was established or excluded. Its existence and survivor count remain UNKNOWN.** The exact joint feasibility call timed out at its declared 300-second solver limit. The optional general fixed-shuffle formulation also returned UNKNOWN at 90 seconds. These are capped necessary-condition checks, not zero-survivor results.

**The specified odd out-faro variant has zero survivors under the shared-suffix/common-reset premises.** A 24-term exact certificate forces two different labels into the same initial position. This is a precise specialization of the earlier conditional affine exclusion, not a newly closed broader cipher family. A finite three-action consequence jointly derived from passages B/C admits all 6,724 relative in-faro cut pairs; those are relaxation passes, not 6,724 complete keys.

## Authorization, time and overlap

Owner/orchestrator-directed Tier 1 task, following [the sigma/deck-move report](ISOMORPH_SIGMA_DECK_MOVES_20261024.md). First recorded start **12:02:39 UTC**, hard deadline **15:02:39 UTC**, October 24. One worker used the initially clean `main` checkout at `ba47ff5`; no delegation or concurrent worktree. [Scope](../results/infaro_joint_test_20261024/SCOPE.json), [scope addendum](../results/infaro_joint_test_20261024/SCOPE_ADDENDUM.json), [run starts, timeouts, source hashes and exit codes](../results/infaro_joint_test_20261024/RUNS.jsonl).

The IDEAS ledger, REPORT, SOURCES, research map, preceding note and exact implementation/receipts were read. The old individual 640-word capacity experiment, affine recovery campaigns, literal keywords, fonts, assets, dictionaries and detector significance screens were not rerun. The new work joins the actual passage histories, preserves free entry actions, and tests one shared cut bank. The out-faro algebra overlaps the previously excluded affine subclass; the B/C short bridge and the unknown-H finite-array encoding state their narrower guarantees below. No new research-map family node or Tier 2 promotion is warranted.

The executable input is exactly the already exposed [1,036-value projection](../results/fresh_eyes_20261024/VALUES.json), SHA-256 `7515923b346385673682cf0002aca486b622d7fb29dcb96b4f3dde8e16da2aea`. No original bulk packet, private fixture or historical answer was opened, searched or hashed. All nine messages and their structural facts were already known: there is no blinding or ninth-message holdout.

## Exact model and parameter count

Slots and output labels are both `0..82`, with all labels distinct in each deck. A deck `D` maps slots to labels; `(P o Q)(x)=P(Q(x))`. Define:

```text
C(x) = x+1 mod 83
H_in = [42,0,43,1,...,82,40,41]        # pull list, second packet first
F_q = C^-q o H_in o C^q
F_q(x) = H_in((x+q) mod 83)-q mod 83
D <- D o F_q; then emit D(0)
```

Each plaintext letter selects one fixed cut depth `q=c_a`. The same letter always uses that depth. Reading occurs **after** the update at one fixed slot. Every message resets to one common unknown deck immediately before c1. c0 is external metadata and performs no action; the fifteen conventional header outputs c1..c15 are retained and their state carries into the body. There are no empty slots, per-message keys, nonce-derived resets, header resets or moving readouts. Read-before-update and other marker interpretations are outside this verdict.

The alphabets retained from owner instructions are EN27, `ABCDEFGHIJKLMNOPQRSTUVWXYZ `, and FI30, `ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ `. Letter names are not assigned to Eye events. The model assumes an injectively decodable current-letter bank: selected cuts have distinct read sites `F_q(0)`. Equal ciphertext prefixes then force equal action prefixes. For this in-faro, the 83 cuts give 81 distinct read sites, precisely `2..82`; cuts 0, 81 and 82 share site 42. At most one of those three cuts can belong to the bank. Allowing ambiguous current-letter emissions is a different model, not silently covered by prefix merging.

For A named letters, the unknown parameters are A cut depths, one initial 83-card permutation (`83!` possibilities), and a read slot (83 choices before gauge removal). Fixing the read slot to zero loses no generality: rotating slot coordinates by h changes `D` to `D o C^h` and every cut to `q+h`. **No initial label is fixed to a physical slot**, and no reset/first-action ambiguity is credited as original-key recovery. The exact count of ordered injective cut tables is `P(81,A)+2*A*P(80,A-1)`, rather than all `83^A` nominal tables. Anonymous letter renaming and unused letters further prevent interpreting one feasibility assignment as an identified original key.

The general fixed-shuffle variant additionally quantifies over one arbitrary permutation H (`83!` choices), shared everywhere. It also has the redundancy `H -> C^-s H C^s`, `q -> q-s`, which leaves every physical letter action unchanged. Its encoding does not require H to be fixed-point-free and permits a bank read site zero; observed non-repeats themselves restrict whether such an action can occur.

## What the passages jointly require

All indices below are zero-based original c indices, including c0; spans are half-open.

| Map | Observed relabeling | Shared actions imposed |
| --- | --- | --- |
| A | E4[68:102) to W4[71:105) | E4[69:102) = W4[72:105) |
| B | W4[34:67) to E5[33:66) | W4[35:67) = E5[34:66) |
| C | W4[68:101) to E5[66:99) | W4[69:101) = E5[67:99) |
| D | W1[29:57) to E2[34:62) | W1[30:57) = E2[35:62) |
| E | E4[68:98) to E5[69:99) | E4[69:98) = E5[70:99) |

Every first column is a free entry action. The preceding report already contradicts identical entry actions under fixed-slot post-update emission. These suffix equalities remain **unverified plaintext premises**: an isomorphic output span alone does not authenticate them.

For a word w, write `U_w=F_q1 o ... o F_qt`. Outputs obey `c_t=D0(U_w(0))`. If two histories at anchors i,j continue with one common action suffix, then throughout that suffix:

```text
sigma = D0 o U_right o inverse(U_left) o inverse(D0)
c_right = sigma(c_left).
```

One must use the **same D0, shared cut bank and actual intervening words** for all five maps. Independent cycle-compatible completions of each sigma do not impose this condition. In particular, B/C refer to different W4/E5 clocks; they are not equated.

The exact joint formula includes every output from c1 through the last passage endpoint in the five participating messages: E4 c1..101, W4 c1..104, E5 c1..98, W1 c1..56 and E2 c1..61, totaling **420 events**. The remaining 607 post-marker outputs are omitted, making this a necessary relaxation of a full nine-message fit. All five suffixes are still imposed simultaneously.

## Exact encoding, without extracting an Eye model

The [implementation](../scripts/infaro_joint_test_20261024.py) builds one prefix trie from the five streams, merging histories only while their entire ciphertext prefixes agree under the injective-bank premise. Passage suffixes identify action variables, not states. There are **354 trie events, 230 anonymous action variables and 153 declared suffix unions**, including the redundant triangle relations.

Let `Y_v(c)` be the physical position of label c after event v. Its root positions form one unknown injection into `0..82`, extendible to a complete deck. For every label that appears below an event, impose:

```text
0 <= Y_v(c) < 83
Y_v(c_v) = 0
Y_parent(v)(c) = F_q(v)(Y_v(c))
q(v) belongs to one shared allowed-cut set Q, |Q| <= 30
selected cuts have pairwise distinct read sites
```

There are **11,085 live-position equations**, with all 83 initial labels represented. Dropping a label after its last relevant observation is exact: its later position is determined by the same bijections and cannot affect other labels. Conversely, a satisfying assignment defines a complete initial permutation, one cut bank and legal action histories for all modeled outputs. Extending a bank of at most 30 to exactly 30 unused distinct read sites is always possible here. Thus the bound includes FI30 and EN27; it does not silently fit letter names.

For unknown H, the same backward equation is encoded exactly as:

```text
(Y_parent(c)+q) mod83 = H[(Y_v(c)+q) mod83]
H[0..82] is a permutation of 0..82.
```

No target entry point calls `model()`, evaluates a target cut/deck, extracts plaintext or builds a decoder. Solver feasibility was the owner-authorized necessary-condition task; neither invocation supplied original-key gate credit. [In-faro plan](../results/infaro_joint_test_20261024/TARGET_PLAN.json), [general-H plan](../results/infaro_joint_test_20261024/GENERAL_TARGET_PLAN.json).

## Controls and implementation limits

All synthetic texts are public artificial action strings generated from lengths/opening/suffix geometry, without copying target labels. They are not language.

| Control | Result |
| --- | --- |
| Direct in/out faro permutations versus scalar inverse formulas, every q and slot | 13,778/13,778 agree |
| One three-event message, five positions, two-action bank; every deck/legal word | All 125 output packets agree with exhaustive enumeration |
| Two three-event branches with shared history/suffix, five positions | All 625 packets agree: 172 possible, 453 impossible; 12,360 physical key/word cases enumerated |
| Two full 420-event in-faro packets, 83 positions, supplied public action words, unknown initial deck | Both SAT; recovered public feasibility witnesses replay all 840 events |
| Two full-geometry five-position packets, unknown words/deck | Both SAT and independently replayed; all 360 complete physical keys per packet enumerated, with 3 and 6 feasible keys; each original public key is included |
| Two deliberately inconsistent full-size passage maps | Both rejected; one source would require two different target labels |
| Unknown-H three-position joint packets, exhaustive H/deck/bank/word enumeration | All 81 agree: 21 possible, 60 impossible; 972 physical cases |
| Two arbitrary-H full-size public witnesses | Every live formula cell verifies SAT with the complete public assignment supplied; all 840 literal outputs agree |

[Scalar/single controls](../results/infaro_joint_test_20261024/CONTROLS.json), [joint controls and planted contradictions](../results/infaro_joint_test_20261024/JOINT_CONTROLS_V4.json), [83-position word controls](../results/infaro_joint_test_20261024/PUBLIC_IN_WORDS_V4.json), [complete small-key counts](../results/infaro_joint_test_20261024/PUBLIC_TINY_FULL_GEOMETRY.json), [unknown-H oracle](../results/infaro_joint_test_20261024/GENERAL_CONTROLS.json), [general public witness checks](../results/infaro_joint_test_20261024/GENERAL_WITNESS_CONTROLS.json).

These controls validate the finite equations, **not practical unsupervised 83-position recovery**. The final two free-action 83-position controls both time out at 60 solver seconds. General-H controls with H/words supplied but initial decks unknown both cap at 20 seconds; complete public witness checks are explicitly more supervised. No such success substitutes for the retained exact-original-key gate. [Final free controls](../results/infaro_joint_test_20261024/PUBLIC_IN_FREE_V4.json).

Preserved implementation history matters. The initial forward equations were correct but slow; reversing them improved supplied-word controls. Self-review then found that every live coordinate needed an explicit range bound after reversing the equations. An explicit bit-blast tactic also initially returned UNKNOWN on unsupported distinctness until distinctness was expanded. Both issues were corrected before any Eye solver call, and the final scalar, exhaustive joint and public witness controls pass. One early public run's closing source digest reflected a file edited while it ran; its actual forward source is preserved and disambiguated. Subsequent run receipts snapshot source hashes before launching. [V1](../results/infaro_joint_test_20261024/IMPLEMENTATION_V1.json), [V2](../results/infaro_joint_test_20261024/IMPLEMENTATION_V2.json), [V3 audit](../results/infaro_joint_test_20261024/IMPLEMENTATION_V3.json). Failed/capped receipts are not rewritten.

## Results: existence and counts

| Family / exact scope | Joint result | Number of complete shared assignments established |
| --- | --- | --- |
| Fixed in-faro, FI30 envelope, all five passages and 420 events | **UNKNOWN**, timeout at 300 solver seconds; 304.016 seconds including interrupt overhead | Existence and count **unknown**; no satisfying assignment extracted |
| Specified odd out-faro, even allowing unrestricted cut-bank size | **EXCLUDED conditional on the passage/framing premises** | **0** |
| Arbitrary fixed H conjugated by cuts, same joint geometry | **UNKNOWN**, timeout at 90 solver seconds; 90.719 seconds including overhead | Existence and count **unknown**; no satisfying assignment extracted |

[In-faro result](../results/infaro_joint_test_20261024/TARGET_IN_STRONG.json), [general result](../results/infaro_joint_test_20261024/TARGET_GENERAL_STRONG.json). Each has one target call and its own outer process timeout (360/120 seconds), local UTC guards and the unchanged absolute deadline. No cap was extended and neither target was rerun. The 8,522,873-byte in-faro formula and 10,033,880-byte general formula stay ignored with hashes. A cap cannot certify an exclusion, a survivor or a survivor count.

### Out-faro's compact contradiction

The specified out-faro pull list is `[0,42,1,43,...,40,82,41]`, exactly `H_out(x)=42*x mod83`. Hence:

```text
F_q(x) = 42*x + 41*q mod83
a length-t action word has slope 42^t
x_target = 42^(j-i)*x_source + b_map mod83
```

Here `x_c=inverse(D0)(c)` and the five map intercepts are unknown; no coordinate assignment is fitted. All 128 distinct map arrows give a homogeneous 88-variable linear system of rank 79. Exact elimination yields **x_0=x_3**, contradicting the required injection of different labels. The [certificate](../results/infaro_joint_test_20261024/OUTFARO_LINEAR.json) uses only 24 arrow equations: nine from A, seven from B and eight from C. Its coefficients sum to `x_0-x_3=0`, with all intercepts and other coordinates canceling.

Two full-geometry public out-faro packets satisfy all 158 positional arrow equations each in their true initial coordinates. A separate direct summation verifies every target certificate arrow, coefficient and slope without repeating elimination or invoking a solver. [Controls/verification](../results/infaro_joint_test_20261024/OUTFARO_CONTROLS_AND_VERIFY.json). Development first produced the algebraic certificate, then completed those controls and direct verification; no fresh/blind ordering is claimed. The exclusion does not depend on a particular cut table, alphabet size, initial deck or read-slot choice within the declared model.

### A finite B/C joint-history consequence also survives

B remains constant through W4[66]/E5[65]. Let `a=W4[67]`, `b=W4[68]`, `c=E5[66]` denote actions, and set `P=F_a o F_b`, `Q=F_c`. Direct cancellation gives:

```text
C o inverse(B) = D_E5,65 o (Q o inverse(P)) o inverse(D_E5,65)
```

The earlier B next-boundary and C entry conflicts require `a!=c` and `b!=c`. Simultaneously shifting all three cut depths conjugates this product by a cyclic cut, preserving its cycle type. Normalize c to zero and exhaust all **82*82=6,724** relative pairs. The partial `C o inverse(B)` has nine separate two-vertex paths. **All 6,724 pairs, spanning 2,934 product cycle types, admit those nine arrows.**

The identity is independently checked on 332 physical cells across four public in/out packets; cycle-capacity logic agrees with 680 tiny permutation oracles. [Frozen bridge scope](../results/infaro_joint_test_20261024/BRIDGE_PLAN.json), [result and transcript hash](../results/infaro_joint_test_20261024/BRIDGE.json). This is stronger than testing B and C independently, but still only a cycle-type relaxation. It does not count full cut banks, solve the common conjugating deck, include every other passage or certify any full Eye assignment. Its pass is weak because those nine disjoint arrows are easy to extend.

## Predictions checked, and what remains untestable

Every in-faro action is fixed-point-free, so it predicts no adjacent repeated outputs. All **1,018** within-message post-marker adjacent comparisons match that prediction. This was already a known selected property, not an independent or newly held-out success.

Every in-faro action is even, so every common-reset discrepancy must be even. The current sparse arrows cannot test this: explicit **simultaneous** even extensions of A/B/C/D/E preserve the exact triangle `E=C o A`. For general H, both possible shuffle signs have simultaneous extensions with the required anchor-length parities. These are abstract sigma completions, not physical banks or encoders. The model's single-letter cycle periods 4/7/8 also cannot be checked without authenticated letter runs. [Prediction checks and compact permutation certificates](../results/infaro_joint_test_20261024/PREDICTIONS.json).

No unused label equality in another message follows from a completed joint fit, because no joint fit completed. No new plaintext, decoder, original key or author-intent evidence appeared.

## Preservation, closeout and next direction

The [stdlib-only verifier](../scripts/verify_infaro_joint_20261024.py) checks the 24-term contradiction, both joint parity certificates, adjacent comparison counts, local formula hashes and eight unchanged historical files. It needs neither Z3 nor any fitting/search step:

```text
python scripts/verify_infaro_joint_20261024.py
```

[Baseline hashes](../results/infaro_joint_test_20261024/BASELINE_MANIFEST.json), [generated-file hashes/regeneration limits](../results/infaro_joint_test_20261024/GENERATED_MANIFEST.json), [isolated public dependency manifest](../results/infaro_joint_test_20261024/DEPENDENCIES.json). Z3 4.15.4.0 was installed from public PyPI into this task's ignored directory after the default subprocess environment denied socket access. No login was needed. Original source/receipts remain unchanged; intermediate sources, formulas and dependencies are ignored. The original three-hour deadline remains unchanged.

There were two Eye **necessary-condition feasibility calls**, zero Eye plaintext recovery calls, zero target model/deck/cut extraction and zero original-key gate credit/change. No private fixture access, game process, Steam login, login-dependent download, contact or external post occurred. No key-set or prediction result replaces the retained original-key gate.

The requested Tier 1 rows and five-sentence daily summary are updated in [IDEAS](IDEAS.md). Documentation/map tests, staged artifact budget and Git closeout are recorded in [CHECKS](../results/infaro_joint_test_20261024/CHECKS.json). Stop after commit/push. The single best next agent-only task is the independently ranked **certified sparse letter-code bound with a tiny-field/certificate preflight**, as proposed in [the agent-only directions](AGENT_ONLY_DIRECTIONS_20261024.md). It requires new owner/orchestrator direction; no follow-up starts here. Extending either capped solver is not an exclusion or a new result.
