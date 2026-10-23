# Shared-shuffle categories: literal model and solver audit, October 23, 2026

**The mechanism works on public synthetic data and is compatible with the observed
rejoins, but those patterns do not identify the proposed categories.** The pinned
solver recovers the planted key, up to the declared position gauge, in six small
or medium controls with supplied full or partial plaintext. A 41-card prefix case
times out after ten minutes. The tool has no unknown-text
recovery mode. Its default anchoring can accept an impossible common-reset packet
while reporting zero pair-check errors; full anchoring rejects that packet.

This is the owner's bounded follow-up to scan tasks **1 and 4**, with the requested
structural comparison to task 3's packet. It is **Tier 1 preparation**, not a fresh
gate, family exclusion or plaintext discovery. No Eye key fitting, guessed Eye
plaintext, upstream `eyes` invocation, Steam access, login-dependent download,
external comment or post occurred. The original-key gate remains unchanged. All
nine messages were previously exposed; this is not a held-out test.

## Sources, scope and execution

- FrobtheBuilder [report](https://github.com/FrobtheBuilder/eye-cipher-field-notes/blob/1b6da7c70d7e3d960c65451413366d4cc53e1a27/index.html),
  [solver](https://github.com/FrobtheBuilder/eye-cipher-field-notes/blob/1b6da7c70d7e3d960c65451413366d4cc53e1a27/solver/xgak_sat.py)
  and [README](https://github.com/FrobtheBuilder/eye-cipher-field-notes/blob/1b6da7c70d7e3d960c65451413366d4cc53e1a27/solver/README.txt)
  pinned at **`1b6da7c70d7e3d960c65451413366d4cc53e1a27`**.
- The partition is transcribed from lamia-zamia's [audit, section 1B](https://github.com/lamia-zamia/Noita_eyes/blob/6dfd9022505e73b46e5481450cea65f2b9b0ef7f/docs/Research%20audit%20%E2%80%94%202026-10-02.md),
  pinned at `6dfd9022505e73b46e5481450cea65f2b9b0ef7f`. Its attribution to a
  community illustration is retained; the illustration/artwork was not authenticated here.
- [Plan and input allowlist](../results/class_xgak_20261023/PLAN.md),
  [source byte hashes](../results/class_xgak_20261023/SOURCE_MANIFEST.json), and
  [generated-file hashes](../results/class_xgak_20261023/GENERATED_MANIFEST.json).
  Repository baseline: `fb9f2686b83ecd26613f45be02e858e1eb3daedf`.

One worker used this checkout; no concurrent agent was started. Only the named
public source files and approved inputs were read. The structural program reads
`data/derived/messages.json`; the solver adapter does not. The adapter compiles
only upstream imports and the unmodified AST definitions `Pool`, `encode`,
`decode_sigma`, `check_full`, and `solve`. Embedded Eye/corpus assignments,
generators, CLI handlers and `run_eyes` are excluded from execution. This preserves
the audited constraints while keeping the executable solver input synthetic.

## 1. Literal model and public controls

For a deck permutation `D` of labels `0..N-1`, each plaintext letter `a` has an
injective read position `k[a]` and a class `g[a]`. Each class has a position
permutation `s[g]`. Read left to right, **read before updating**:

```
c[t] = D[k[a[t]]]
D_new[p] = D[s[g[a[t]]][p]]
```

Every message resets to the same `D0`, including messages used for withheld
predictions. There are no empty positions. The synthetic deck has 83 positions
and 83 labels. The first synthetic body output has index zero. In the real
structural comparison **c0 is external metadata: no read, shuffle or nonce-dependent
reset occurs there; the first cipher output is c1**. Original real indices are
retained everywhere below. This framing is an assumption, not a discovered rule.
An alternative treating c0 as a digit in one shared class could also give a common
post-marker deck; it was not fitted or tested as actual plaintext.

The decoder finds the unique `a` whose current `D[k[a]]` equals the ciphertext,
then applies that letter's class shuffle. Missing readouts raise an error. The
independent implementation is [class_xgak.py](../scripts/class_xgak.py); it does
not reuse the upstream generator, encoder or decoder.

| Variant | Red | Green | Blue | Sizes |
| --- | --- | --- | --- | --- |
| Q green | `MGICRTK` | `ABDEFHJLNOPQ` | `SUVWXYZ0123456789` | 7, 12, 17 |
| Q blue | `MGICRTK` | `ABDEFHJLNOP` | `SUVWXYZ0123456789Q` | 7, 11, 18 |

The exact control alphabet/order is `ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789`.
Texts are literal uppercase ASCII without spaces; nothing is folded, repaired or
discarded. **The source does not assign SPACE, Å, Ä, Ö or punctuation to classes,
settle case/normalization, or establish the actual language/alphabet.** It also
does not supply the read positions, shuffles, initial deck, or authenticated
marker interpretation. These 36-character controls do not authorize that alphabet
for an actual recovery. No missing character was assigned a class here.

### No adjacent repeats is an additional key restriction

For every allowed ordered pair `(a,b)`, the condition is exactly

```
s[g[a]][k[b]] != k[a].
```

The two outputs are `D[k[a]]` and `D[s[g[a]][k[b]]]`; deck injectivity proves the
equivalence for **every** incoming deck. Equivalently, the old position of the
emitted card must move outside the read set. Only the emitting class's read sites
are forbidden as images of the read set: this is weaker than moving every read
site outside it for every class. Arbitrary random shuffles need not obey it.

All 36² ordered pairs, including repeated plaintext letters, are allowed in these
controls. A legal permutation exists iff `N >= A + max(class_size)`: the read set
of size A must map outside the emitting class's read sites, and such a partial
bijection can be completed. The two controls require at least 53 or 54 positions;
83 satisfies both. The generator fills those allowed images first, then completes
the permutation, independently of upstream's inverse-permutation generator.

### Distinctive prediction and its limits

From the same incoming deck, changing a letter to a **different letter of the
same class** changes the current output, by injective read positions, and leaves
the entire next deck identical. With an identical suffix, exactly that one output
changes. More generally, equal class sequences keep the decks synchronized even
when several letters differ. If the decks are known to be equal at a position,
equal outputs imply equal letters there.

Changing to a different class with a **distinct** shuffle gives unequal next
decks. Applying an identical subsequent class sequence cannot merge them:
right-composition by a permutation is injective. But this does **not** forbid a
matching ciphertext suffix: different decks can agree on every read position
visited by that suffix. Different later class sequences can also compensate
through a permutation relation. Nominal classes could even have equal shuffles;
the model and solver do not require distinct class permutations.

The receipt includes a six-card legal example with distinct class shuffles,
unequal states and **20 identical subsequent outputs**, and a separate legal
example where `AB` and `BA` class histories restore equal decks. Thus a ciphertext
rejoin is not a state-equality certificate or a universal exclusion of
different-class divergence.

### Results and random partitions

Each Q variant used its published partition plus **20 equal-size random
partitions**, with public fixed seeds and the same three literal texts. Every
ordered letter replacement was checked in a fixed context, with full deck traces.

- **126/126 round trips** pass; **54,432/54,432** pair-legality checks pass,
  with a separate direct two-letter encryption check for every pair.
- Q green: **446** distinct same-class replacements and **814** different-class
  replacements per partition. Q blue: **458** and **802**, respectively.
  All **52,920** replacements over the 42 keys satisfy the stated deck prediction.
  Every different-class replacement in these random controls also changes a later
  output; the explicit counterexample above establishes why that is not universal.
- On the fixed texts' 105 distinct four-character substrings, there are 10,920
  ordered unequal pairs. Q green gives **342** equal-class-pattern pairs, versus
  random-partition mean **230.5**, range **118..566**. Q blue gives **312**, versus
  **232.8**, range **120..570**. Both published results lie inside the random
  controls' range. This is a descriptive artificial-text comparison, not a word
  corpus, selection-adjusted significance test, or support for the altar partition.

Exact keys, seeds, texts, counters and counterexamples are regenerable from the
script; compact output is [SYNTHETIC.json](../results/class_xgak_20261023/SYNTHETIC.json).

There is also an explicit original-key ambiguity: two six-card keys differ only
on an unread invariant orbit `{4,5}` and give the same outputs for **every**
plaintext word. Enumeration confirms all 2,047 words through length 10. One class
generator has cycle type `(2,2,1,1)`, the other `(2,2,2)`, so they are not related
by a position gauge. This demonstrates a limit of the unrestricted family, not
non-identifiability for the Eye data, which exposes all 83 labels. It does not
change the retained gate or count as recovering an alternative original key.

## 2. Real messages: structural comparison only

All spans below are **zero-based, half-open, original c positions**. Under the
declared common reset, equality of the post-marker opening inductively implies
equal letters and decks up to the first divergence. After that point, matching
outputs alone do not establish equal decks or letters.

The published openings reproduce exactly: E1/W1/E2 share **[1,25)**, and
E4/W4/E5 share **[1,21)**. They include the 15 header positions, leaving only
9 or 5 body positions. The first differing positions are respectively **c25**
and **c21**. Class membership of the differing letters is unknown.

| Pair | Exact equal runs after the common opening, through the shorter message |
| --- | --- |
| E1 / W1 | [29,33), **[37,50)**, [55,56), [86,87), [97,98) |
| E1 / E2 | [46,47), [49,50), [81,82) |
| W1 / E2 | [46,47), [49,50), [82,83) |
| E4 / W4 | [24,25), [63,64) |
| E4 / E5 | [25,28), [29,32), [35,36), [38,41), [42,43) |
| W4 / E5 | [22,23), [55,56), [58,59), [64,65), [72,73), [111,112) |

For E1/W1 the mismatch blocks **[25,29)** and **[33,37)** are separated by
[29,33), and followed by the 13-symbol [37,50) match. Equal class sequences across
each differing block allow this exactly. They are not inferred from it.

Isolated single-position mismatches, bounded immediately on both sides by equal
ciphertext, occur at **E4/E5 c28** (matches c25..27 and c29..31), **E4/E5 c41**
(matches c38..40 and c42), and **W4/E5 c21** (matches c20 and c22). The other three
pairs, and E4/W4, have none. These are compatible with same-class substitutions,
but could also be observations from unequal states. No pair differs at only one
position over its entire common-length body, so the stronger claim that a whole
pair consists of just one substitution is false. That does not contradict
multiple class-preserving substitutions or the general model.

### Sparse isomorph packet

The four exact packet spans all have consistent forward and inverse partial
label bijections. These are observed equality patterns, **not supplied plaintext**.

| Aligned spans | Length | Extra occurrences beyond distinct labels | All repeated-position pairs | Equal numerical-label offsets |
| --- | --- | --- | --- | --- |
| E4[68:102] / W4[71:105] | 34 | 7 | **8** | none |
| E4[68:98] / E5[69:99] | 30 | 5 | 5 | none |
| E5[66:99] / W4[68:101] | 33 | 5 | 5 | none |
| E3[86:109] / W1[55:78] | 23 | 3 | 3 | 17, 20 |

For the first span, seven is the number of extra occurrences; the symbol occurring
three times contributes three position pairs, giving eight pairs overall. These
counts distinguish dependent pairs from extra occurrences. Exact
first-span repeated pairs in E4 are `(68,86), (69,95), (70,98), (73,77), (84,97),
(90,94), (90,100), (94,100)`, mapped to W4 by adding 3. The East 3 bridge's repeated
pairs are E3 `(90,99), (101,108), (103,106)` against W1 `(59,68), (70,77), (72,75)`.
Only the last pair also preserves the numerical label, 17. All maps and all pairs
for the other spans are in [STRUCTURAL.json](../results/class_xgak_20261023/STRUCTURAL.json).

For any two incoming decks, identical subsequent plaintext gives a fixed
label-permutation relation between outputs: if `D_right = f o D_left`, common
right-composed shuffles preserve that relation. Hence a perfect isomorph is
compatible with the model, including unequal starting decks. Each packet map
extends to a full 83-label permutation, but **no common key or plaintext
correspondence was fitted**. This property is shared by many deck models and
does not select these three classes or either Q assignment. Singleton positions
do not add repeated-symbol evidence. No wider window mining or significance
claim was attempted.

**Verdict:** compatible divergence/rejoin patterns, no structural contradiction
found, and no striking class-specific signal. The evidence is uninformative about
the published partition and does not establish existence of one fitting all-nine
key. A different-class single edit followed by identical class actions cannot
restore the full state; the observed rejoining ciphertext does not prove such a
state restoration took place.

## 3. Pinned SAT tool: what its constraints and output actually establish

### Constraint audit

`encode` fixes `k[a]=a`, which is allowed by a position relabeling. It represents
each class shuffle as a full permutation using binary values channelled to
one-hot values and column at-most-one constraints. Its path variable satisfies
`P(t,d)=s[g[a[t]]][P(t+1,d-1)]`; equality/inequality with `a[t]` encodes the
observed ciphertext equality at that distance.

By default it covers distances through 16 and anchors only positions **0..16**
of each supplied message to a common injective starting card-position map.
`--long` adds longer repeat chains, not all cross-message constraints.
`--anchor-all` ties **every supplied position** to that common map; with complete
permutations this supplies an exact common-reset witness for the supplied text.
Our positive controls use `dmax=12`, `long=True`, `symbreak=True`, and
`anchor_all=True`, with CaDiCaL 1.5.3 via `python-sat 1.9.dev17` on Python 3.12.10,
Windows AMD64. No constraint code was patched.

There is **no global no-doubles axiom** and no requirement that nominal classes
be nonempty or have distinct shuffles. Observed distance-one inequalities
constrain only the letter pairs actually supplied. Known three-class inputs work;
unknown classes are implemented only for **two** classes, with letter zero fixed
to class zero to remove class-name symmetry. Unknown plaintext variables do not
exist. Empty plaintext lists cause the corresponding ciphertext to be discarded.
Static inspection also finds that the `eyes` CLI silently assigns a character
missing from `--classes` to the last class. With the published partition that
would invent an assignment for SPACE or Finnish diacritics. The independent
adapter instead requires explicit membership and never uses that parser.

CLI `synth` prints dimensions, timings, SAT/UNSAT and a within-message pair-error
count. It does not compare planted keys or export the reset deck. Static inspection
of `eyes` finds a consistency/impossibility summary and, optionally, a grouping;
it does not print a complete decoder or continuation. That handler was never run.
`check_full` checks all within-message equality pairs, but **not cross-message
reset consistency, exact numerical ciphertext, global no-double legality or
original-key equality**. Consequently its “zero wrong pairs” is weaker than the
full key/replay claim in the README/report.

### Gauge and independent evaluation

Declared before any solve, a bijection `h` from returned to planted positions must
satisfy, for every letter, position and named class:

```
h(k_returned[a]) = k_planted[a]
D_returned[p] = D_planted[h(p)]
h(s_returned[c][p]) = s_planted[c][h(p)]
```

Card labels and letter names remain fixed. Given class names remain fixed; the
unknown-two-class control separately permits a global exchange of class names.
The evaluator propagates these equations over both directions of every generator,
then checks every equation directly. It reconstructs a partial reset deck from
all supplied occurrences and detects both position/card collisions. Unconstrained
entries are reported explicitly; any deterministic completion is labelled
arbitrary. Such a completion is a witness, not recovered information.

The six positive controls below each determine every reset entry, match the
original key under this exact gauge, obey all-pairs no-doubles, reproduce every
training symbol, and predict **120/120** withheld symbols. This establishes the
returned witnesses' equivalence, not uniqueness among all keys that might fit.
The withheld messages and all public planted answers were generated before the
solve; no blinding, fresh calibration, or gate credit is claimed.

### Measured public synthetic results

Small: N=13, alphabet `MAGUSQ`, seven messages of length 65; intermediate: N=23,
alphabet `MGIABDSUV`, nine messages of length 95; medium scale supplement: N=41,
alphabet `MGICRABDEFSUVWX`, nine messages of length 105. All have three known
published classes. These are explicitly declared source-alphabet subsets for tool
controls. The additional two-class API control uses artificial `ACE|BDF`, **not**
an alternative proposed altar partition. Seeds and complete packets are public.
The SAT packets use uniform random letter indices, not natural-language excerpts
or the Eye shared-prefix geometry; they do not calibrate that actual information task.
“Partial” supplies only the first 20 letters per message and discards the remaining
text/ciphertext from constraints. Wall times include interpreter startup and encoding.

| Case | Supplied letters | Encoding / solve seconds | Wall seconds | Result and independent check |
| --- | --- | --- | --- | --- |
| Small, full | 455 | 1.124 / 0.057 | 1.555 | SAT; exact gauge key, 455/455 full outputs, 120/120 withheld |
| Small, partial | 140 | 0.193 / 0.034 | 0.525 | Same complete key equivalence; 455/455 and 120/120 |
| Small, none | 0 | 0.072 / 0.006 | 0.363 | Vacuous SAT; all 13 reset entries unknown; no recovery |
| Intermediate, full | 855 | 7.314 / 51.186 | 58.950 | SAT; exact gauge key, 855/855 full outputs, 120/120 withheld |
| Intermediate, partial | 180 | 0.351 / 7.838 | 8.524 | Same complete key equivalence; 855/855 and 120/120 |
| Intermediate, none | 0 | 0.083 / 0.007 | 0.394 | Vacuous SAT; all 23 reset entries unknown; no recovery |
| Medium 41, full | 945 | 18.848 / 374.615 | 394.263 | SAT; exact gauge key, 945/945 full outputs, 120/120 withheld |
| Medium 41, partial | 180 | 0.651 / 600-second cap | 600.996 | UNKNOWN(timeout); no key or withheld predictions |
| Medium 41, none | 0 | 0.107 / 0.008 | 0.445 | Vacuous SAT; all 41 reset entries unknown; no recovery |
| Small, full, unknown two classes | 455 | 2.199 / 0.504 | 3.131 | SAT; groups and exact gauge key, 455/455 and 120/120 |
| Small, unknown three classes | 455 requested | rejected before encoding | 0.372 | Explicit unsupported-mode error |
| Contradictory common reset | 6 | 0.080 / 0.006 | 0.405 | UNSAT: identical first plaintext letters have different first outputs |

The no-text witnesses fail key comparison and later replay. Their post-fit scores
using the evaluator's true plaintext are 37/455, 29/855 and 13/945 full-message
symbols, and 13/120, 5/120 and 5/120 withheld symbols, respectively. Those scores do not mean
the solver inferred any plaintext; the API had ignored the ciphertext entirely.
The small/intermediate/medium solve caps were 120/300/600 seconds and were not
increased. The scale supplement was declared before its public seed was generated;
it did not rerun earlier cases. The 41-card partial case's cap is a capability
limit, not UNSAT, a family exclusion or a fresh retained-gate attempt.

### Two concrete limits and the watchdog

1. **Opening-only anchoring is insufficient.** At the actual default `dmax=16`,
   give two messages the same 18 plaintext letters, all letter zero. Supply
   ciphertexts `0..17` and `0..16,18`. No deterministic common-reset encoder can
   produce different last symbols from identical text. Default anchoring nevertheless
   returns **SAT in 0.579 s**, and `check_full` reports **0/306** bad pairs. The
   independent evaluator finds the shared-reset collision at **message 1, t17**.
   Full anchoring returns **UNSAT in 17.436 s**. A reduced-distance version,
   `dmax=2` with identical plaintext `[0,1,2,3]` and ciphertexts `[0,1,2,3]` versus
   `[0,1,2,4]`, likewise returns SAT/0 bad pairs by default and UNSAT with full
   anchoring. This is a demonstrated limit of the printed exact-consistency claim,
   not evidence about the Eyes or an error in the local distance equations.
2. **Universal no-repeat legality is absent.** The supplied text `[0,0]` with
   ciphertext `[0,0]` returns SAT. It is a valid witness for the broader permutation
   equations but violates the all-pairs no-doubles model evaluated in Part 1.
   Positive controls were checked separately for all allowed pairs.

For the timeout control, independent N=83/A=36/three-class synthetic data supplies
9 messages of length 65. Encoding builds **184,112 variables and 21,393,897
clauses in 18.951 s**. The unmodified separate-process watchdog, set to **0.25 s
for solving**, terminates the worker with Windows exit code **3**; total wall time
is **19.811 s**, status **UNKNOWN(timeout)**. Its output rounds the cap to
`TIMEOUT after 0s`; that formatting does not mean no time limit was set.
The timer covers solving, not encoding. An outer process cap also exists. There
is no returned key, UNSAT verdict or exclusion credit for this case.

Full per-case witnesses, options, unknown entries, timing receipts and packets are
under [results/class_xgak_20261023](../results/class_xgak_20261023/).
[SOLVER_SUMMARY.json](../results/class_xgak_20261023/SOLVER_SUMMARY.json) records all
18 cases; [VERIFICATION.json](../results/class_xgak_20261023/VERIFICATION.json)
records saved-witness replay and direct gauge checks. Synthetic adversarial packets
are explicitly marked as having no planted fitting key.

## Full-size runtime and disposition

The pinned report/README limitations give **6.5 hours for one 83-card, 22-letter,
two-class full-known-text run with groups supplied**. The README's earlier results
table still says that run is ongoing; its limitations and the report carry the
completed figure. This is an attributed benchmark, not a locally verified exact
original-key result: the distributed check only compares equality pairs.

The local 41-card full-known-text result takes **6.6 minutes**, while its
20-letter-per-message case has no answer within ten minutes. Those results and
the 83-card watchdog case do not justify extrapolating
a solve time for nine full Eye messages, a 36-letter/three-class model, or unknown
plaintext. Constraint construction alone took about 19 seconds for 585 synthetic
outputs, but SAT runtime need not scale smoothly with output count. **A reliable
real-data recovery time cannot be estimated with this tool: ciphertext-only
recovery is not implemented.** Even the simpler published known-text case is
hours rather than seconds; 6.5 hours must not be presented as an Eye-decryption
estimate. The source separately reports unsolved unknown-group/prefix searches;
this audit does not reproduce or extend those campaigns.

No actual recovery is released. The useful outputs are an exact literal oracle,
the structural scope correction, successful public known-text controls, and
concrete tool limits. The single best independent next task is to verify the
**MAGICK, heart and mana ring transcriptions against original game artwork**
(scan task 2), which may constrain the proposed construction without another
arbitrary-permutation fit. Any later unknown-key Eye run still needs the retained
original-key gate, the exact actual information task, withheld predictions and
matched nulls. This bounded run ends after documentation checks, commit and push.

## Reproduction and artifact policy

From the repository root, PowerShell:

```powershell
python -m venv .venv
.venv/Scripts/python.exe -m pip install python-sat==1.9.dev17 six==1.17.0
.venv/Scripts/python.exe scripts/class_xgak_solver_audit.py fetch
python scripts/class_xgak.py synthetic --out results/class_xgak_20261023/SYNTHETIC.json
python scripts/class_xgak.py structural --out results/class_xgak_20261023/STRUCTURAL.json
.venv/Scripts/python.exe scripts/class_xgak_solver_audit.py run
.venv/Scripts/python.exe scripts/class_xgak_solver_audit.py verify
```

The named sources, literal packet seeds, options and dependency versions are fixed;
SAT wall times and returned gauge representatives can vary by environment. This
reproduction block is documentation, not authorization to start another campaign.
Downloaded source, the extracted executable library and process logs remain in
ignored `generated/` with a committed size/SHA-256 manifest. Only compact public
packets and receipts are committed. The final saved-witness evaluator was refreshed
without rerunning SAT after adversarial-packet annotations were clarified; original
measured solve settings and times are preserved. No historical artifacts were
moved, deleted, regraded or rewritten.
