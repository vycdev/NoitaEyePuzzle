# Nine-branch memory and a separate checksum wrapper, October 23, 2026

**One width-four rule can reproduce all nine branches' equality masks using
whole English words, but the resulting text is word salad.** The early E1/W1
pattern still needs only two letter changes eight positions apart. This is a
joint existence witness, not readable Eye plaintext or a numeric cipher fit.

**Two terminal labels suffice for any individual checksum, but the declared
wrapper fails the real endings and cannot independently tune the trie sum.**
Its exact ending prediction matches **0/9** messages. Private terminal repairs
at fixed individual sums cannot provide a separate batch checksum control.

## Scope and fixed choices

The owner/orchestrator authorized directions 9 and 8, in that order, as one
bounded Tier 1 task. It began at **17:14:24 UTC**, with a **20:14:24 UTC** research
cap. One worker used the initially clean `main` checkout at
`1b746f0ef26b0ca9e1e1ca83eb99c9759b3c2c5a`; there were no subagents or concurrent
implementers. The [protocol](../results/nine_branch_memory_checksum_20261023/PROTOCOL.json)
was written before constructing the witness or inspecting real endings.

All nine messages were already exposed. The memory input is exactly the 36
same-position equality masks and lengths in the retained
[profile](../results/divergence_text_hunt_20261023/PROFILES.json). Index zero in
that part means original **c1**, after removing the marker; the conventional
fifteen-symbol header remains included. The later checksum check uses the
original fixed endpoints of `data/derived/messages.json`, `messages.<name>.values`:
full-message sums **include c0**, whereas the prefix trie omits it. No endpoint,
header, alphabet, direction or marker convention is selected by the outcome.
There is no ninth-message holdout or new significance claim.

Exact owned paths and input allowlists are in the protocol. No unknown key or
keystream is fitted; no Eye decryption, original-key recovery, gate change or
gate credit is attempted. The private fixture and historical truth packets are
not opened, searched or hashed. No game process, Steam login, login-dependent
download, external contact or post is authorized. A public OR-Tools installation
is isolated under the task's ignored `generated/deps/` directory.

The [script](../scripts/nine_branch_memory_checksum.py) records the finite
construction and completion algorithms. Compact controls, witness, ending and
manifest receipts live under
`results/nine_branch_memory_checksum_20261023/`. Generated dependencies and the
preserved failed-control source stay ignored.

## 1. One common width-four rule

The inventory is exactly `ABCDEFGHIJKLMNOPQRSTUVWXYZ `, with A=0 through Z=25
and SPACE=26. Before each message, all negative-index plaintext values are zero.
There is one current-letter output per plaintext character, left to right:

```text
q_i[t] = (p_i[t] + p_i[t-1] + p_i[t-2] + p_i[t-3]) mod 83
c_i[t] = (k[t] + q_i[t]) mod 83
```

The same fixed public rule and common stream apply to every branch. No stream
values are inferred: all equality constraints cancel k[t], and the synthetic
witness sets **k[t]=0 at every position**. Thus the witness itself is a fully
specified time-homogeneous four-symbol encoder, with no fitted clock. Its inverse
subtracts the previous three decoded values modulo 83, rejecting a result outside
0..26. Current-letter injectivity follows because distinct current ranks differ
by less than 83. With a common reset, the longest common plaintext prefix therefore
equals the longest common output prefix.

Opposite rank changes can cancel inside overlapping windows. For example, +1
at t=2 and -1 at t=3 change only output positions 2 and 6, despite both edits
affecting four windows. This is the prior cancellation mechanism, not the already
rejected Boolean union of disturbance intervals.

### Necessary joint conditions and propagation

For each pair define plaintext-rank differences d_ij[t]=p_i[t]-p_j[t] and
output differences D_ij[t]=q_i[t]-q_j[t] in F83. They must obey:

```text
D_ij[t] = d_ij[t]+d_ij[t-1]+d_ij[t-2]+d_ij[t-3]  (mod 83)
D_ij[t]-D_ij[t-1] = d_ij[t]-d_ij[t-4]             (mod 83)
D_ij[t]+D_jk[t] = D_ik[t]                        (mod 83)
d_ij[t]+d_jk[t] = d_ik[t]                        (as integers)
-26 <= d_ij[t] <= 26;  d_ij[t]=0 before the common reset
```

Every recorded equal position requires D=0; **every recorded different position
requires D!=0**. If i=j and j=k in output, i=k must also hold. If exactly two
branches agree, the third has the same nonzero difference from those two. If
all three differ, their two nonzero differences must also have a nonzero sum.
For more branches, every cycle of differences sums to zero. Merely checking
transitivity or assigning independent pairwise difference sequences is insufficient:
the same nine legal plaintext streams must realize all cycles and windows.

The program enforces those conditions through shared p_i[t] and q_i[t] variables,
not 36 independently selected pair witnesses. It imposes all 36 masks through
each shorter message's last position. The opening propagation is:

| Fork depth after c0 | Branches separating there | Number of pair constraints |
| --- | --- | ---: |
| 2 | E1/W1/E2 versus the other six | 18 |
| 5 | W2, W3, and E3/E4/W4/E5 | 9 |
| 9 | E3 versus E4/W4/E5 | 3 |
| 20 | E4, W4 and E5 | 3 |
| 24 | E1, W1 and E2 | 3 |

In particular, the three current plaintext ranks at each three-way fork must
be distinct because their preceding histories coincide. The thirteen-position
E1/W1 rejoin [36,49) requires zero four-rank differences at every position;
successive equalities require d[t]=d[t-4] for t=37..48. This **does not alone
require identical plaintext**. The two-edit witness preference additionally
requires d=0 before 49 except at 24 and 32. The E2 branch must agree in rolling
sum with both E1 and W1 at 45 and 48, while satisfying all its other inequalities.
The six-branch group is constrained in precisely the same joint solve, including
every later isolated E4/E5 equality and every comparison with W2/E3/W3/W4.

### Controls before the real-mask construction

The [control receipt](../results/nine_branch_memory_checksum_20261023/MEMORY_CONTROLS.json)
compares the solver with exhaustive enumeration of all **512** triples of
three-symbol binary plaintexts. It agrees on all **125** transitive three-column
mask sequences: **88 possible, 37 impossible**. It rejects a separately planted
nontransitive triple and replays a truth-known nine-stream example made from
ordinary words under one nonzero public stream. These establish implementation
capability, not recovery of any hidden key. The binary bound is a control of the
general finite-domain implementation; it is not an exclusion for EN27.

The first control invocation found a CP-SAT API restriction on a sum passed
directly to `add_modulo_equality`. An auxiliary integer constrained to that exact
sum repaired the encoding before the control suite passed and before any witness
construction. The unchanged family, original source hash and preserved ignored
source are recorded in the
[correction receipt](../results/nine_branch_memory_checksum_20261023/IMPLEMENTATION_CORRECTION.json).

Joint cycle consistency by itself is vacuous on valid equality partitions;
we do not sell it as a new cipher discriminator. Here the task is completed by
an explicit common set of bounded alphabet values and whole words, with a full
replay, rather than by treating that elementary condition as evidence.

### A single nine-branch word witness

The first declared construction stage succeeds in **171.66 seconds**, using
**934 ordinary source-literal words** and the preferred two-edit condition.
The cached larger vocabulary and rank-only fallback are **not run**. The
[complete witness](../results/nine_branch_memory_checksum_20261023/MEMORY_WITNESS.json)
contains all nine full strings, the solver receipt and every pair's plaintext
edit positions. A separate streaming encoder with a deque, rather than the
solver's modulo constraints, verifies **3,851/3,851** pair-position constraints
across **36 pairs**, **8,700** triple-position identities and all **1,027**
plaintext characters' round trips. All word boundaries are genuine separators;
there are no cut words, terminal spaces, silently deleted characters or padding.

The full synthetic strings are retained compactly in that receipt. These opening
examples make both the relationship and the linguistic limitation visible:

```text
E1: SET IS GREEN ART ZERO NEAT LET AS HOT AS AGO DID ZOO ...
W1: SET IS GREEN ART ZERO NEST LET AN HOT AS AGO DID RYE ...
E2: SET IS GREEN ART ZERO NEED I LAUGH TENT HERE COOK WITH ...
E4: SEA IN ALSO RULE YOUNG MUG HOG BAT ZERO ...
W4: SEA IN ALSO RULE YOU RIGHT OR DRUM ZIP ...
E5: SEA IN ALSO RULE YOUR PET PIE PICK ZERO ...
```

The ellipses above are display abbreviations, not encoded characters; the
receipt preserves every complete string. E1/W1 changes **A to S** at 24
(`NEAT/NEST`) and **S to N** at 32 (`AS/AN`) and is otherwise identical through
48. Each edit changes exactly its next four outputs, producing the observed
four-different/four-equal/four-different/thirteen-equal sequence. Over the full
98-position comparison the witness has **45 plaintext differences**, so the
two-edit description is confined to the early span.

E2 is not merely another close spelling variant: it differs from E1 at **64/98**
positions and from W1 at **73/102**. Its rejoin with both at 45 uses equal rank
sums for `GO D` and `RE C` (49); the three-way equality at 48 uses `DID ` and
`COOK` (40). At 80, E1/E2 agree in sum while W1 differs; at 81, W1/E2 agree
while E1 differs, exactly as recorded. These asymmetric rejoins are satisfied
by one set of plaintexts, not independently selected pair constructions.

For the other trio, the current letters at fork 20 are N, SPACE and R inside
`YOUNG`, `YOU RIGHT` and `YOUR`. E4/E5 has **79/113** plaintext differences,
E4/W4 **89/118**, and W4/E5 **80/113**. Even an equal output need not mean equal
current letters or history: E4/E5 at 24 uses `G MU` and ` PET`, both rank-sum
64; at 28 it uses `G HO` and ` PIE`, both 53. Their required isolated mismatches
at 27 and 40 remain mismatches. The W2/E3/W3 branches and every cross-group
comparison are also included in the full replay.

**These are ordinary words arranged unnaturally, not natural messages.** All
nine complete strings were read. Phrases such as `SEA ITS JAR GO TRY ROUND`
and `A I A A YET A` are overt word salad. The construction establishes that
one short-memory cancellation rule survives the joint masks, including the
third branches; it does not establish a plausible source text or author intent.
Its k=0 outputs use **70** labels and contain **118 adjacent doubles**. The rule
does not guarantee no doubles, and this witness does not reproduce the real
83-label inventory. Those properties were explicitly outside this mask task.

## 2. Terminal checksum completion

The separate wrapper starts from an externally bounded carrier in labels 0..82,
already avoiding adjacent doubles. Its first label is metadata used in the full
sum and omitted from the trie. The wrapper does not operate the inner cipher.
It appends exactly two labels, x,y, with x different from the last carrier label
and y different from x. Decoding removes exactly those two labels after checking
the fixed rule; record boundaries are required.

The declared candidate targets full-record sum zero for **every** message and
chooses the **lexicographically first** legal pair. Neither target nor canonical
choice is fitted to the real endings. This deterministic choice makes a boundary
prediction beyond the already known checksum observations.

### Two labels are necessary and sufficient

One label offers at most 82 legal choices after excluding the preceding label,
so it cannot realize all 101 required residues. For two labels and any residue r,
the unconstrained number of ordered pairs with x+y=r modulo 101 is at least 65.
For 0<=r<=63, the two possible integer sums r and r+101 contribute exactly 65
pairs. For 64<=r<=100, the ordinary triangular count is between 65 and 83.
Forbidding x=previous removes at most one pair; forbidding x=y removes at most
one more. At least **63 legal pairs remain for every residue and predecessor**.
Thus two is the minimal fixed terminal cost: **two labels per message, eighteen
per nine-message batch**. No payload label is lost or changed.

The lexicographic rule also forces **x<=20**. For r=1..82, x=0 works unless
the preceding label is zero; x=1 or 2 then works. For r=83..100 the first
candidate is x=r-82<=18, or its successor if that equals the predecessor.
For r=0, x=19,y=82 works, or x=20,y=81 if 19 is forbidden. An ordinary cipher
has no reason to force this small penultimate-label range or the exact pair
determined by the preceding sum.

### The trie checksum is not an independent suffix degree of freedom

Let S_i be full-record sums, M the sum of their omitted leading markers, T the
marker-stripped prefix-trie edge sum, and m_e the number of bodies traversing
edge e. Set H=sum_e (m_e-1)*label(e), the shared-edge excess. Counting each edge
once and counting it in every message give the exact identity:

```text
T = sum_i S_i - M - H.
```

If terminal additions lie on private paths, they do not change H. For fixed
individual target residues tau_i, every such wrapper must therefore give

```text
T_new = sum_i tau_i - M - H  (mod 101).
```

Changing the order, canonical representative or even the number of private
terminal labels cannot tune T while retaining the individual sums. With uniform
zero targets, a zero trie is possible **if and only if M+H=0 modulo 101**.
This condition precedes any endpoint check. Appending on private paths preserves
the full opening tree, but that same privacy creates the dependency.

### Complete synthetic controls and fixed real endings

The [wrapper controls](../results/nine_branch_memory_checksum_20261023/WRAPPER_CONTROLS.json)
independently enumerate every ordered label pair for all **83 x 101 = 8,383**
predecessor/residue cases. Every case has **63..82** legal pairs, and the
closed-form completion agrees with exhaustive lexicographic selection in every
case. There are **500** additional random target/carrier round trips. Synthetic
nine-branch carriers have exactly the 2/5/9/20/24 opening tree; appending two
labels preserves all 36 prefix comparisons and increases the trie from 900 to
918 edges. A deliberately engineered control with M+H=0 closes both kinds of
sum, while an incompatible control closes every individual sum and has trie
residue 100. The engineering adjusts public control metadata only; it is not
an allowed repair to a real message or to the declared candidate.

The [real-ending receipt](../results/nine_branch_memory_checksum_20261023/REAL_ENDINGS.json)
then checks the original endpoints, without a boundary scan:

| Message | Actual last two labels | Predicted canonical pair | Full sum mod 101 |
| --- | --- | --- | ---: |
| E1 | 43, 48 | 9, 82 | 0 |
| W1 | 34, 18 | 0, 69 | 84 |
| E2 | 38, 34 | 0, 65 | 7 |
| W2 | 60, 16 | 0, 23 | 53 |
| E3 | 8, 24 | 0, 32 | 0 |
| W3 | 54, 70 | 0, 22 | 1 |
| E4 | 78, 19 | 0, 65 | 32 |
| W4 | 40, 30 | 1, 82 | 88 |
| E5 | 24, 41 | 0, 65 | 0 |

Exact agreement is **0/9**, including **0/3** among the already known zero-sum
messages. The penultimate-label bound passes only E3, so **8/9** violate even
that weaker prediction. No alternative pair convention, target or suffix length
is selected after observing these failures. Six nonzero sums also directly
contradict the declared common zero-target policy.

The original trie remains exactly **918 edges, sum 37,774, residue zero**.
Its marker sum is **M=476** and shared-edge excess **H=4,233**. Thus
M+H=4,709=63 modulo 101. With all individual targets zero, **any** private suffix
completion would force trie residue **38**, not zero. Cropping exactly two
labels from each fixed end leaves 900 edges and the same H; it does not change
the opening tree. The actual canonical rewrapping confirms the predicted 38.

If one selects only E1/E3/E5 because their published sums are zero and leaves
the other six untouched, any replacement terminal pairs with those same sums
automatically preserve the zero trie. The receipt verifies that fact, explicitly
as a **retrospective diagnostic, not a common encoder rule**. It explains why
the three zero sums and trie zero cannot be treated as independent successes
for a suffix-repair story. Assigning targets or check-bearing roles to particular
messages after seeing them would add the arbitrary repairs the task forbids.
The declared wrapper is therefore **discarded as an Eye explanation**. The
general two-label completion format remains mathematically viable; other
independently motivated boundary mechanisms have not been excluded.

### Earlier construction overlap

The overlap check found the October 8
[joint deck construction](../scripts/joint_deck_cipher.py) and its
[protocol](../results/joint_deck_construction_v1/PROTOCOL.json), which already use
two checksum labels, select zero targets for indices 0/4/8, and search batches
until the trie closes. Its deck core was subsequently rejected under its frozen
27-rank assumptions. This corrects the next-directions note's overly broad
statement that no exact reversible completion-wrapper work had been located.
The new results here are the minimal universal completion proof, the exact
shared-edge dependency and a fixed canonical ending prediction checked on all
nine messages. The old construction is neither rerun nor retuned, and its
historical receipts remain unchanged. No first-discovery claim is made.

## Limits and completion

These are two separate structural questions. A mask witness does not establish
the real numeric labels, cross-time label identities, no neighbouring repeats,
frequency flatness, a checksum mechanism or author intent. A universally valid
terminal completion format does not show that the Eyes use it. No part of this
work supplies unknown-original-key calibration or permission to bypass the
retained gate.

The scientific work and result inspection finished by **17:40:03 UTC**, before
the three-hour cap; only the first word-construction stage was needed. This is
not a claim that three hours elapsed. No further cipher or source experiment
is started to fill the unused budget. All 20 scientific functions in the final
script are AST-identical to the successful executed source v2; subsequent source
edits add manifests and concise replay output only. Both the API-failure source
and successful execution source are archived ignored and hashed.

The [replay](../results/nine_branch_memory_checksum_20261023/REPLAY.json) and
[documentation checks](../results/nine_branch_memory_checksum_20261023/CHECKS.json)
pass. The research-map build retains **220 nodes** and all **11 map tests** pass;
there is no Tier 2 promotion or new map node. All local documentation links,
the five full plain-English summary sentences, Python compilation and all 16
named manifest hashes pass. The
[dependency manifest](../results/nine_branch_memory_checksum_20261023/DEPENDENCIES.json)
covers **5,651 public installed files / 196,649,177 bytes**, with its exact
965,990-byte ignored per-file hash manifest and pinned distribution versions.
No RECORD path escapes the declared dependency root. The
[run manifest](../results/nine_branch_memory_checksum_20261023/MANIFEST.json)
records exact inputs, seeds, phase commands and a reproduction command using
a fresh ignored output directory; historical receipts are never overwritten.
Acquisition hashes retain the exact working-copy bytes. For tracked files the
manifest also records canonical Git-blob hashes: the existing profile has a
CRLF working copy and an LF Git blob.
The byte check verifies that line endings are their only difference; no historical
input is normalized or edited, and all parsed masks and numbers are unchanged.
The staged artifact-budget check passes with **10 compact result files**; the
largest is **54,167 bytes**, and no generated dependency or source body is staged.
An in-progress correction JSON was normalized to LF before its final manifest
was computed; its prior bytes and the earlier metadata manifest are retained
ignored with hashes. This changes no scientific result or historical receipt.

The single best next proposed task remains for the owner to obtain the artist's
original altar inscription or an independently labelled editable source. That
is an evidence request, not authorization for this agent to contact anyone.
This run stops after the final documentation checks, staged artifact-budget
check, commit and push; later research requires new owner/orchestrator direction.
