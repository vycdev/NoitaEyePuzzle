# Three-joker Solitaire83 and affine-isomorph audit, October 23, 2026

**No readable Finnish or English appeared.** All 192 declared literal settings
finished, covering 1,728 message trials. None supplied a complete valid message;
all 115 declared ranked strings were read. The repeat argument strongly rejects
an independent uniform-mask explanation, but does **not** exclude every
plaintext-independent additive stream. The affine impossibility can be derived
independently **conditional on the selected alignments being equal plaintext
actions**; ciphertext equality patterns do not establish that premise.

This owner/orchestrator-authorized Tier 1 run began at **10:19:59 UTC**, with a
13:19:59 UTC cap. The finite tasks finished before that cap; no three-hour elapsed
claim is made. No unknown per-letter-key recovery, Eye plaintext guessing,
original-key gate change or credit, Steam login, login-dependent download or
external posting occurred. All nine messages were already exposed. The exact
canonical input was opened by the new code only after its literal declaration
and public controls. This is neither a blind test nor a new held-out validation.

## Sources and bounded scope

- Divides By Zero's **May 10, 2026, 04:05** proposal is at literal newline
  **97761–97762**, rather than the surrounding altar discussion's line 97744,
  in the [pinned cryptography thread][proposal]. It specifies three jokers and
  four 20-card suits, but supplies no joker moves, cuts, output map, key schedule
  or successful trial. At 04:14, Lymm asks how such a positional stream could
  generate the observed isomorphs. Our four algorithms below are explicit
  constructions for this screen, not algorithms attributed to that post.
- [Schneier's original Solitaire disclosure][solitaire], version 1.2, explains
  the two-joker generator, passphrase cuts, additive stream, and standard use of
  the term **output feedback**. Its output feedback means feedback inside an
  autonomous keystream generator; it does not itself mean feeding plaintext or
  ciphertext back into the deck. The latter modifications are named explicitly
  below. The published 54-card vectors had already passed in the earlier local
  implementation; this run independently checks the new 80+3 core instead of
  claiming an official 83-card test vector exists.
- FrobtheBuilder's [entry 3 at the requested commit][frob] claims impossibility
  for AGL(1,83) and C83:C41. The pinned repository tree contains only the report,
  README and class-XGAK solver package; it does **not** publish entry 3's
  equations, exact nine-span packet, enumeration code or certificates.
- The [community isomorph data][patterns] explicitly supplies the tail phrases
  used for the reconstruction below. [Noiteyes' affine report][other-report]
  and [source][other-source] supply a useful contrasting, smaller witness-span
  packet; they were read, not executed. Its [diagnostic packet][diag] supplies
  an additional transparent two-point contradiction and trimming sensitivity.

[Local input pins](../results/solitaire83_and_affine_audit_20261023/LOCAL_INPUTS.json),
[source pins](../results/solitaire83_and_affine_audit_20261023/SOURCES.json),
the [scope](../results/solitaire83_and_affine_audit_20261023/SCOPE.json), and the
[generated-file manifest](../results/solitaire83_and_affine_audit_20261023/MANIFEST.json)
preserve exact paths, source bytes, dependencies and regeneration commands.
One worker used this checkout; no concurrent agent or separate worktree was
needed. No private fixture or broad scratch/results/raw/truth search occurred.

The overlap check used the existing ledger/map, the earlier two-joker
`tier1_solitaire83_cyclic.py`, and the October 23 literal sweep. Those earlier
Solitaire83 adapters have **81 ordinary cards and two jokers**. Changing that
core to **80 ordinary cards and three jokers**, with the declared output channels
and feedback rules, is the substantive difference here. Neither this nor the
earlier finite menus excludes unspecified Solitaire adaptations.

## 1. What zero adjacent repeats says

Let `c[t] = p[t] + k[t] (mod 83)`. A repeat requires
`k[t]-k[t-1] = p[t-1]-p[t] (mod 83)`. For fixed plaintext and mutually
independent uniform masks at every position **and across messages**, each
transition repeats with probability `1/83`. The repeat indicators are independent:
initial masks and consecutive mask differences are an invertible change of
variables over the field. Thus the exact requested numbers are

```
E[repeats] = 1027/83 = 12.373493975903614
P(no repeats) = (82/83)^1027 = 0.000003923065216567432
```

That is about **one in 254,903** under this specified model. It is a probability
of the observation under a null, not a posterior probability that Solitaire is
   wrong. The [receipt](../results/solitaire83_and_affine_audit_20261023/REPEATS.json)
rechecks all nine lengths, 1,036 symbols, 1,027 within-message transitions and
zero repeats without joining message boundaries.

There are three important qualifications.

1. **Shared keystream resets create dependence.** If the same iid uniform mask
   stream is reset for each message, the expectation is still 1027/83, but the
   product above is not its zero-repeat probability. At time t, let d[t] count
   distinct plaintext differences across the messages present at that time.
   A single shared mask difference has d[t] forbidden values, so the exact
   probability is `product_t (1-d[t]/83)`. With the canonical numerical labels,
   d[t] equals the count of distinct ciphertext differences, since all are shifted
   by the same mask difference. Here there are **876** such distinct constraints
   across **136** time steps, giving **0.000015618600792901463**, about one in
   64,026, for this different iid-stream model. The
   [exact fraction and per-time counts](../results/solitaire83_and_affine_audit_20261023/REPEAT_REUSE.json)
   are retained. Nonces, phase offsets or other label orders require their own
   model; these numbers cannot be transferred silently.
2. **Markers and selection matter.** The 1,027 count includes nine c0-to-c1
   boundaries. If c0 is external metadata, c1-onward has **1,018** internal
   transitions; the independent-mask expectation is **12.265060240963855** and
   its zero-repeat probability is **0.00000437525820361495**. The
   [framing receipt](../results/solitaire83_and_affine_audit_20261023/FRAMING_REPEATS.json)
   retains exact values. The repository already addresses shared-prefix
   sensitivity: dropping the first 51 symbols leaves **568** transitions and
   still zero repeats; its independent-83 expectation is **6.843373493975903**,
   with probability **0.0010230849223871507**. The historical per-message
   frequency-preserving permutation test has mean **6.5502**, and add-one
   lower-tail p **7/5001 = 0.0013997200559888023**. That existing test was not
   rerun. Its lag-family adjustment is a different question; none of these
   probabilities is a newly selected family-wide cipher rejection.
3. **Plaintext independence is not iid uniformity.** A deterministic deck stream
   is correlated, its distribution depends on the initial-key ensemble, and
   three rejected jokers leave only 80 possible ordinary draw values. An exact
   probability for every Solitaire variant does not follow from uniform output
   frequencies or the phrase “independent of plaintext.” For an explicit
   counterexample, let plaintext indices be `0..m-1`, m=27 or 30, and choose
   `k[t]=U+m*t mod83` independently of the plaintext. Every mask has a uniform
   marginal if U is uniform, but `c[t]-c[t-1]=m+p[t]-p[t-1]` lies between 1 and
   `2m-1<83`: **no text can create an adjacent repeat**. All 27²+30² = **1,629**
   pairs were checked. This is a counterexample to the universal objection,
   not a proposed Eye solution or a new literal-key trial.

**Verdict:** ordinary random-looking additive Solitaire is under substantial
pressure from the no-double structure. Every plaintext-independent additive
variant is **not** effectively ruled out. Rejection/remapping, correlated
increments and message-dependent updates survive that broad objection; each
still needs a reversible definition and its own structural checks.

### Why naïve redraw is not an algorithm yet

With previous output zero and raw masks 0 then1, plaintext zero rejects its
first candidate and emits1. Plaintext one accepts its first candidate and also
emits1. The receiver sees the same symbol but cannot know the plaintext or draw
cursor. A redraw rule must transmit its rejection counts or supply an injective
mapping the receiver can reproduce. We tested the latter, without adding any
unobserved side channel. Ordinary joker-output rejection is different: the
receiver can recognize the joker independently of plaintext.

## 2. Four literal, reversible 80+3 constructions

The reference implementation is
[solitaire83_and_affine_audit.py](../scripts/solitaire83_and_affine_audit.py).
The following core and keying apply to **all four** variants.

- The top-to-bottom factory deck is physical cards **1..83**. Four suits have
  ranks 1..20 in fixed suit order 0..3, with value `rank+20*suit` (1..80).
  Distinct jokers A/B/C are physical IDs **81/82/83**. Every joker has count
  value **82**, deliberately making a joker-bottom count cut a no-op.
- In each round move A one, B two, C three positions downward, **in that order**.
  Each unit move of a bottom joker inserts it immediately below the top card;
  repeated unit moves define all wrapping cases.
- Triple-cut by exchanging the packet above the **first** joker and the packet
  below the **last** joker, enclosing **all three** jokers in the middle packet.
  Then count-cut the bottom card's count from the top, putting that packet just
  above the unchanged bottom card.
- Read the top card's count n, and inspect zero-based `deck[n]`, the card after
  the n counted cards. Do not remove it. If it is any joker, perform another
  whole round. An ordinary value v in 1..80 gives mask **k=v-1**. A cap of 1,000
  rounds per ordinary draw produces UNKNOWN, never a substituted draw.
- Key by starting in factory order, then, for **each literal uppercase key
  letter including repetitions**, perform one round without reading output and
  an extra bottom-preserving count cut A=1 through Z=26. No final joker placement,
  omitted characters, hash shuffle, independent offset or extra key is supplied.
  The empty key performs zero keying rounds.

Each plaintext letter has declared index p. The carrier has 82 numeric slots;
only the first **27 or30** are valid ordinary text. There is no new 83-character
plaintext inventory. With previous wire label r:

| Variant | Emission and inverse | Extra post-output deck operation |
| --- | --- | --- |
| `gap` | `q=(p+k)%82; c=(r+1+q)%83`; inverse `p=((c-r-1)%83-k)%82`, reject c=r | none |
| `skip` | `q=(p+k)%82; c=q+[q>=r]`; inverse `p=(c-[c>r]-k)%82`, reject c=r | none |
| `gap_cipher_feedback` | same gap channel | count-cut by numeric c, in 0..82 |
| `gap_plain_feedback` | same gap channel | count-cut by p+1, in 1..82 |

Set r=c after every event. For the feedback variants the extra cut occurs after
the accepted output and before the next round, including during decryption.
Both gap and skip are bijections from the 82 carrier slots to all wire labels
other than r. The first two keep the deck stream plaintext-independent while
the outer encoding depends on the previous ciphertext. The last two additionally
feed the stated message value back into the deck. Feedback alone, without a
nonhold rule, would not guarantee zero doubles.

These four examples do not exhaust surviving modifications. They also do not
automatically explain the Eye frequency distribution, arbitrary offset isomorphs,
modulo-101 observations, or an initialization clue.

### Public controls and shared-prefix/rejoin comparison

The [controls](../results/solitaire83_and_affine_audit_20261023/CONTROLS.json)
precede actual-input access. They pass **2,000** independent round-oracle
comparisons on 100 public random decks, **747** joker boundary checks,
**13,280** exhaustive 82-slot channel-bijection checks, and **1,152** known-key
round trips, including empty text, all 82 numeric slots, English and Finnish
literal fixtures. Encryption/decryption deck traces agree. The independent
oracle uses direct multi-position joker splices rather than unit moves. These
are implementation controls, **zero unknown-original-key recoveries**.

Two public messages share the 29-letter opening `THE EYES RETURN TO THE WORLD `,
then respectively `ABCD THE ABCD` and `BCDA THE BCDA`, and the same 114-letter
suffix. This is a constructed illustration, not text fitted to the Eyes.

| Variant | Matching output spans, zero-based half-open | Matching deck states |
| --- | --- | --- |
| gap | [0,29), [32,38), [41,156) | throughout |
| skip | [0,29), [34,38), [42,156) | throughout |
| gap with ciphertext cut | [0,29), [80,81), [109,110) | [0,29) only |
| gap with plaintext cut | [0,29) only | [0,29) only |

All four reproduce the common opening under a common reset/key. Gap and skip
also supply explicit divergence/rejoin examples. In gap, equal-sum edited blocks
restore the running predecessor while the autonomous deck stays synchronized;
under common subsequent plaintext the restored outputs then agree. This is not
evidence that the Eye mismatches have equal-sum plaintext. The feedback variants
do not give a sustained rejoin in this fixture; a negative example is not a
universal prohibition. A common same-phase gap stream gives only a fixed modular
translation between different predecessors. Cross-offset identical words need
not be isomorphic because different keystream phases need not match.

For comparison, the actual E1/W1 differing blocks [25,29) and [33,37) have a
[29,33) rejoin between them and [37,50) afterward. E1/W1/E2 share [1,25), while
E4/W4/E5 share [1,21). The synthetic example demonstrates compatibility of the
first two mechanisms with that *kind* of shape; it neither recovers the actual
letters nor authenticates equal plaintext/decks in any observed rejoin.

### Frozen real-message literal trials

The [protocol](../results/solitaire83_and_affine_audit_20261023/PROTOCOL.json)
declares every setting before the controls and input access.

- Factory deck with an empty key; literal **ABADMAGICCARDTRICK**; the complete
  keyed alphabet **ABDMGICRTKEFHJLNOPQSUVWXYZ** used as a key; and existing starter
  lore keys **NOITA, SAMPO, KALEVALA, LOUHI**. A third altar use keys the deck
  with the original phrase while using its mixed plaintext order. The lore words
  are taken from the previously recorded starter list, not selected from output.
- Exact ordinary plaintext orders: English `ABCDEFGHIJKLMNOPQRSTUVWXYZ ` and
  Finnish `ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ `, with SPACE last. The mixed order
  deduplicates the phrase then appends the unused letters, the three extra Finnish
  letters if present, and SPACE. No case folding, text repair or punctuation.
- All reads are canonical forward with an identical keyed-deck reset per message.
  `full`: decode c0 onward, virtual previous label0. `c0_metadata`: ignore c0,
  reset at c1 with previous0, and process all 15 header events into the body.
  `body16`: cold reset at c16 with previous=c15. The metadata frame does **not**
  seed the predecessor with the differing c0: this is necessary to permit common
  post-marker openings under these channels. It is an assumption, not an inferred
  nonce rule.

There are **8 key uses ×4 variants ×2 alphabets ×3 frames =192 settings**, or
**32 variant/key-use pairs**, each with nine original-message trials. All **1,728**
numeric decodings replay exactly, including reserved carrier slots. No cap or
unsupported c=r event occurred. **Zero decoded strings are complete ordinary
plaintext**, so numeric replay is not ordinary-text success. Reserved numeric
values determine updates exactly, including plaintext-index cuts, but stay
UNKNOWN when displayed; nothing is guessed or filled.

For each variant/key use the best three distinct full strings under a fixed
small English/Finnish n-gram viewing priority and the longest-valid-run output
were read, along with every complete valid text (there were none). All **115**
selected strings were read in place, with UNKNOWN retained. The longest valid
fragment is **11** slots; no sustained passage appeared. See
[scalar trial receipts](../results/solitaire83_and_affine_audit_20261023/TRIALS.json)
and the [inspection receipt](../results/solitaire83_and_affine_audit_20261023/INSPECTION.json).
No key, score, output order or algorithm was tuned after inspection.

## 3. Affine equations, independent result and exact premises

Write h(c) for the unknown **injective** coordinate of ciphertext label c in
the shared initial deck. Do not identify h(c) with its displayed number. For
aligned spans assumed to use **the same plaintext actions in the same order**,
the discrepancy between the two incoming affine deck states is constant along
the span. Therefore every aligned pair u→v must satisfy

```
h(v) = a[j]*h(u) + b[j]  (mod 83),  a[j] != 0
h(u) != h(v) whenever u and v are distinct labels.
```

There is a separate a[j], b[j] for each partial correspondence. For C83:C41,
restrict a[j] to the **41 nonzero quadratic residues**; for AGL(1,83), allow
all **82 nonzero field elements**. These are relative-state slopes, **not
plaintext-letter actions**. No reset deck, plaintext or per-letter action key
was recovered or sought.

For fixed slopes this is homogeneous linear algebra over F83 in h and the
intercepts. Gaussian elimination gives each coordinate as a linear expression
in free variables. If two distinct labels have identical expressions, they
are equal in **every** solution and the slope branch is impossible. Rejecting
every branch is a sound impossibility proof. A branch without a forced merge
would be **UNKNOWN**, not a certified injective embedding; finite-field unions
of collision hyperplanes require more care than testing each forced equality.

### Explicit reconstruction of the unpublished nine-map packet

The natural nine-map reconstruction from the pinned public data is:

| Public set | Original zero-based, half-open occurrences | Pairwise maps |
| --- | --- | ---: |
| `isomorph_set_2` | E4[68,98), W4[71,101), E5[69,99) | 3 |
| `isomorph_set_2m` | E3[64,89), E4[73,98), W4[76,101), E5[74,99) | 6 |

This uses precisely messages 5,7,8,9 in canonical E1/W1/E2/W2/E3/W3/E4/W4/E5
order. Every published string matches the canonical values. The separately
checked set S writes one zero as `~`; its explicit tilde→0 alias is recorded,
and that set is **not** part of the nine-map proof. The initial strict ASCII32
comparison caught that alias before the affine packet was accepted; no cipher
output, key or result was repaired.

The report's number of maps and named messages support this reconstruction as
an inference; they do **not** authenticate it as FrobtheBuilder's original
packet. The original equations/certificate remain unpublished. Moreover, these
nine pairings are heavily overlapping, not nine independent plaintext facts.

The [single-phrase slope enumeration](../results/solitaire83_and_affine_audit_20261023/AFFINE_SLOPES.json)
tests E4→W4 and E4→E5 from set2, with free intercepts and unknown h:

- **1,681/1,681** quadratic-residue slope pairs force a coordinate collision.
  Thus this one 30-symbol phrase already conditionally excludes C83:C41.
- Of **6,724** full-affine slope pairs, **6,720** force a collision. Only
  `(4,24), (42,30), (45,7), (52,32)` avoid that necessary contradiction.
  These four are not certified embeddings and not recovered keys.
- Adding E3→E4 from set2m rejects **all 82 extensions of each**, 328 further
  slope checks. No injective common coordinate system remains. This establishes
  the conditional AGL(1,83) result without needing an unknown plaintext/key
  recovery or a language model.

The independent checker and its exact equation pairs are
[affine_isomorph_slopes.py](../scripts/affine_isomorph_slopes.py) and
[affine_isomorph_system.py](../scripts/affine_isomorph_system.py). Public positive
controls use shuffled labels and known affine coordinates; the true supplied
slopes are not rejected. Negative controls force distinct labels to merge.
Separately, all **6,806** affine maps were enumerated for the fixed-point and
cycle-type lemmas, with histogram 82 having no fixed point, 6,723 having one,
and the identity fixing all 83. These are mathematical controls, not gate credit.

The complete nine-map system and its trim-five sensitivity are both impossible.
The full system exhausts **7,380** slope branches; trimming five symbols off both
ends of each occurrence exhausts **165,312**. Both end with zero unpruned leaves.
The [system receipt](../results/solitaire83_and_affine_audit_20261023/AFFINE_SYSTEM.json)
also records the four-minute leave-out sensitivity: all **nine single removals**
and **eight double removals** completed with contradictions; double removal
`[1,2]` was capped after 237,180 branches and is UNKNOWN, with **27** double
removals unvisited. Including full and trim5, **19/47** planned systems completed,
one was capped and 27 unexecuted. Only completed zero-survivor cases count as
proofs. This is an independent
reconstruction, not a claim to possess the unpublished original 46 runs.

### A small certificate, and why it needs the correspondence premise

There is also a coordinate-free certificate in the **different, expanded**
diagnostic packet. After trimming five symbols from both ends, its two
E4→W4 maps D01 and D25 give:

```
D01: E4[73,97)  -> W4[76,100)
D25: E4[87,103) -> W4[90,106)
both: 3->22 and 7->6
but:  67->73 in D01, 67->14 in D25
```

Two affine maps agreeing at two distinct coordinates have the same slope and
intercept. They cannot then disagree at label67 while h(73) and h(14) are
distinct. [Exact positions and maps](../results/solitaire83_and_affine_audit_20261023/AFFINE.json)
make this checkable without trusting enumeration or assuming numerical labels
are field coordinates. This lemma works over any field, but it requires both
**expanded** aligned spans to be equal plaintext actions. It must not be
silently transferred to the smaller nine-map packet or used to close F101.
Maximal isomorph endpoints can overrun actual common text; trimming a fixed
number of positions does not prove that they do not.

Noiteyes' contrasting affine result uses a **different** packet: witness-depth
two cores from an earlier window finder, with two E1/W1 excursions cut away.
Its published cut packet has **22 blocks  / 122 distinct aligned pairs  / 60
labels** and reports 2,050 retained slope assignments, null-space dimension 8,
and only two gauge labels pinned. Its code stops after 50 retained assignments
per first-slope partition, so 2,050 is a reporting ceiling, not an exhaustive
count of injective embeddings. Its null-basis nonmerge test alone also does not
certify a full injective embedding. We did not execute that source or seek those
coordinate assignments. Crucially, its listed cores contain **no E3 bridge and
no E4/W4/E5 tail around positions 68..101** used in this proof. Hence its sparse
non-refutation and our stronger packet's conditional contradiction do not
conflict. Neither source establishes the plaintext identities from ciphertext
patterns alone.

### Does this close the October 17 affine window?

**Not unconditionally, and not the entire requested family.** It closes the
F83 affine model **if** the selected public tail alignments really are identical
plaintext action sequences, with one common initial label-coordinate system,
affine position updates, one emitted symbol per action, and consistent reading
and update conventions. This applies to October 17's prospective **c0 external
metadata, c1 first action, all 15 header actions retained, common reset deck,
forward apply-then-read at the top** framing. It permits an arbitrary unknown
initial deck; no fixed numerical-label assumption is hidden in the proof.

Treating c0 as an extra affine action also preserves the necessary relation
between same-word spans. An arbitrary nonce-selected reset permutation outside
the common affine orbit, context-dependent actions, inserted/skipped events,
state-dependent reading conventions, or false plaintext correspondences need
not satisfy these equations. A ciphertext rejoin or matching equality pattern
is insufficient to assert the same action sequence. The existing
[shared-prefix scope review](../results/affine_shared_prefix_scope_review_v1/SCOPE_REVIEW.md)
already gives explicit counterexamples to that inference.

The F83 slope enumeration does **not** test October 17's **F101 with 83 occupied
labels and 18 holes**. The expanded two-point certificate would apply there only
under its own stronger span premises and a common coordinate model without
state-dependent skipping; we do not promote that extra assumption to a new
F101 exclusion. The original **0/4 exact-original-key gate**, its reset-key
ambiguity, timeout outcomes and zero released Eye recovery runs remain exactly
as recorded in the [October 17 window summary](AFFINE_WINDOW_SUMMARY_20261017.md).

## Receipts, corrections and stopping point

The primary Solitaire script's declared SHA-256 remains unchanged after its
controls/trials. Full slope rows are ignored; their compact receipt pins the
1,124,621-byte bulk output. The original executed slope script is preserved in
generated source, because its final output routing was subsequently adjusted
to keep that bulk file under `generated/`; no slope search was rerun for this
formatting change. The strict tilde alias preflight and the output-routing
adjustment are implementation/provenance corrections, not result regrading.

The manifest records the Python standard-library-only commands and public
seeds. Required research-map generation, map tests, staged artifact-budget and
documentation checks accompany the closing commit. No generated transcripts,
downloaded source dumps, binaries or archives are staged. Stop after commit and
push; further research needs new owner/orchestrator direction.

**Best next task:** audit the provenance and defensible plaintext-action
boundaries of the E3/E4/W4/E5 tail correspondence packet on public controls,
without fitting any Eye key. This targets the premise on which the conditional
affine exclusion depends, instead of reopening the stopped recovery campaign.

[proposal]: https://github.com/lamia-zamia/Noita_eyes/blob/6dfd9022505e73b46e5481450cea65f2b9b0ef7f/corpus/threads/silm%C3%A4-cryptography-817530812454010910.md#L97761
[solitaire]: https://www.schneier.com/academic/solitaire/
[frob]: https://github.com/FrobtheBuilder/eye-cipher-field-notes/blob/1b6da7c70d7e3d960c65451413366d4cc53e1a27/index.html
[patterns]: https://github.com/lamia-zamia/Noita_eyes/blob/6dfd9022505e73b46e5481450cea65f2b9b0ef7f/corpus/files/1448923684629647472_isomorph_data.py
[other-report]: https://github.com/allthemalware/noiteyes/blob/45d064942f6b1bf13dffb3529cac3fc0f2d3ff2f/data/affinefit_report.json
[other-source]: https://github.com/allthemalware/noiteyes/blob/45d064942f6b1bf13dffb3529cac3fc0f2d3ff2f/tools/affinefit.py
[diag]: https://github.com/allthemalware/noiteyes/blob/45d064942f6b1bf13dffb3529cac3fc0f2d3ff2f/data/isomorphs_diag.json
