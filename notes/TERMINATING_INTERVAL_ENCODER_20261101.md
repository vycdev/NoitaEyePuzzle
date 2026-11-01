# Exact terminating interval encoder with forbidden repeats — step816

**ENCODER_COMPLETE construction; CONTROL_ORDER_MISSED validation protocol.** The
construction has an in-band prefix-free body code, causal variable-rate emission
before EOF, and finite exact termination. No readable Eye text appeared
or was sought. This is a synthetic constructive proposal, not Eye evidence,
plaintext recovery, a new cipher cohort, family-weight movement or gate credit.
The98%-plus-proven-equivalence recovery gate is unchanged.

Start **2026-11-01T09:47:26Z**; science finished10:00:35.439378Z, well before
the12:17:26Z science cutoff and12:47:26Z hard deadline. The final30minutes
remain reserved for delivery. One serial worker and one-thread settings were
used. Sources, algorithms and all control/finite recipes were Git-committed at
**09:57:50Z**, commit`70fe5fdae01c8f4471ea6a2df997fffdc5c02e4c`, before
scientific outcomes. Stage clocks/checkpoints and compact receipts are under
[results/terminating_interval_encoder_20261101](../results/terminating_interval_encoder_20261101/).

The final delivery audit identified a mandatory integration gap: the22fault
controls pass through `B.assess -> controls.render -> B.parse_control`, while
production uses `A/B.summarize -> A/B.render -> compare816`. The separate
control report does not demonstrate sensitivity of the actual production
formatter/decision pipeline. This was discovered AFTER pilot and production;
the required order cannot be restored retrospectively. **No fully controlled
protocol-completion claim is made.** The mathematical construction and raw
finite observations below remain valid in their stated scope. AUDIT_FINAL.json
supersedes the raw machine ENCODER_COMPLETE flags as the final protocol status;
all original decisions, failed-scope evidence and source files are preserved.

## Scope and novelty

The exact named Marathon43 note, its protocol M43-02, IDEAS A32 and keyword
mixed-radix rows, research-map scope/related entries and owner authorization
were inspected read-only. A32 already used exact base5 cylinders and source
CDFs, with nine UNKNOWN endings and no clean termination. The keyword route
already used82 digits and a previous-label exclusion map. Neither the base
conversion nor the no-repeat mapping is new here. The constructive addition
is the complete causal interval-refinement rule together with a shortest
contained-cylinder EOF rule, an exact inverse, and an all-finite-word proof.
A32 remains closed as tested. Step813's qualified theorem was not rerun or
regraded. No old arithmetic implementation, corpus, ignored historical input,
Eye array, historical answer or private fixture was accessed.

## Complete mathematical construction

Fix a source alphabet0..a-1, with EOF=a and q=a+1. Each source symbol and EOF
has independent rational probability1/q. Start at I=[0,1). On symbol s replace
[L,U) by [L+(U-L)s/q,L+(U-L)(s+1)/q). A source word contains no EOF; append
exactly one EOF even to the empty word. Every interval is left closed and
right open. There is no empirical CDF, inferred length, rounding or padding.

A base82 digit string of length m and integer value k denotes the cylinder
C(k,m)=[k/82^m,(k+1)/82^m). Leading zeros count toward m. Before EOF, after
each source refinement, emit the maximal base82 prefix shared by every point
of I. At depth r this prefix exists exactly when
floor(82^r L)=ceil(82^r U)-1. Emit only digits extending those already emitted.
The implementations use generators over source iterators, not a whole-message
buffer: both emit label0 after reading binary00000, before asking for a sixth
symbol or discovering EOF. Emission has arbitrary delay and variable rate;
there is no one-output-per-input, finite-state or bounded-delay claim.

After EOF, select the smallest m>=0 such that k=ceil(82^m L) obeys
(k+1)/82^m<=U. Choose that least k, and emit the remaining digits of its
exactly-m-digit representation. No special label is reserved for EOF.
The canonical terminal cylinder itself certifies stopping.

For a word of length n the EOF leaf has width1/Q, Q=q^(n+1). If82^m>=2Q,
ceil(82^m L)+1<=82^m L+2<=82^m U, so a contained cylinder exists. Hence the
search terminates for every finite source, including empty words and exact
endpoint alignments. Equality at the upper endpoint is legal because that
point belongs to neither half-open cylinder nor leaf. Exact lower equality
is also legal. A point equal to U belongs to the next interval, not this one;
1 belongs to no represented interval. No floating comparison enters coding.

The declared output order is0..82. A public fixed virtual previous register
p=82 costs **zero transmitted seed labels and zero variable seed bits**.
It is a protocol constant, not a free fitted first label. Map digit d to d
when d<p and to d+1 otherwise, then store the emitted label as p. The inverse
rejects c=p or c outside0..82, and takes c when c<p, otherwise c-1. Thus each
digit has exactly one legal label and every legal label has one digit; no
adjacent output labels can repeat. Alphabet a/order/initial register are known
protocol parameters. No per-body source/output length or external EOF is used.
Changing alphabets midstream would require additional protocol framing.

The supplied-key decoder incrementally inverts this map and forms the growing
digit cylinder J. It decodes a source symbol only when all of J lies in one
child of the current source interval, then refines and repeats. It stops at
EOF and requires that the consumed digits are precisely the shortest,
leftmost terminal cylinder of the recovered leaf. Unfinished bodies are
INCOMPLETE; noncanonical padding/trailing digits are rejected as single bodies.
A mutation may instead encode a different valid source: binary empty has
code[55], while[19] is the valid code of source[0]. The latter is not invalid.

Distinct finite words have disjoint EOF leaves: their first differing source
symbol or EOF chooses disjoint half-open children. Their chosen cylinders
therefore cannot overlap or be nested. Base82 cylinders nest exactly when
their digit strings have a prefix relation, so the canonical code is
prefix-free and injective. The decoder always follows the correct child.
At the final cylinder it reaches EOF; reaching EOF earlier would give a
shorter contained cylinder, contradicting the chosen m. Canonical verification
gives exact re-encoding. The exclusion map is a bijection of rooted trees, so
all these properties pass to label strings for each known initial register.
There is no missing inverse or termination lemma under exact arithmetic.

Source-prefix intervals nest. Every terminal cylinder of every extension lies
inside the prefix interval, so it extends every pre-EOF common digit prefix.
The exclusion map preserves this guarantee when the reset/order agree. This
is the precise common-output-prefix result; it does not promise equal lengths
or aligned symbol positions. It also does NOT assert that this emitted prefix
is the longest common prefix of all future canonical terminal codes.

**Proof correction:** the frozen protocol's additional density/maximality
argument is false and is withdrawn. A terminated EOF leaf cannot be refined
into more legal EOF leaves: for example, no legal leaf is contained in the
open interval(.70,.71), which lies strictly inside binary immediate EOF leaf
[2/3,1). The algorithm still emits exactly the maximal digit prefix common
to every POINT of its current interval; that interval-based statement follows
directly from the floor/ceil test. All finite-extension final codes extend
that prefix by cylinder containment. This weaker, precise guarantee is all
that the construction needs. No longest-prefix theorem over canonical terminal
codes is claimed. The density error affects neither finite termination,
injection, prefix freedom, exact inverse nor the no-double proof, and no
implementation or output changes. The original frozen protocol is preserved
as historical evidence; this correction and AUDIT_FINAL.json take precedence.

Independently reset bodies are uniquely concatenable because each body code
is prefix-free, but their boundary labels can repeat: two binary empty bodies
give[55,55]. The separately implemented carried-register concatenation resets
arithmetic on EOF while retaining p; it is uniquely decoded sequentially and
forbids boundary doubles as well. Its initial public register still costs no
wire label. The two conventions are explicitly distinguished in the receipts.

## Copied blocks, flatness and remaining explanatory limits

Equal copied plaintext blocks at different interval states do not automatically
give output blocks of equal length or a fixed label bijection. A legal binary
block0 emits no digit at reset: [0,1/3) crosses many base82 cells. After history
0000 the interval is[0,1/81), still emitting none; the next0 makes
[0,1/243) and emits digit0. The same one-symbol block therefore emits0 versus1
digits. All declared copied-block fixtures and this counterexample are kept;
there is no transport theorem or selective removal of inconvenient cases.

If digits were ideal iid uniform over82, the label map would give the Markov
transition law uniform over every label except the last; uniform over83 is a
stationary distribution. The fixed initial seed is not stationary. The actual
rational-source canonical digit law is not asserted iid or flat. No natural
text frequency theorem, fitted output histogram or statistical family comparison
was run. Using83 arbitrary names supplies **no mod101 explanation**. This
construction deliberately does not satisfy the entire Eye fingerprint by design.

## Frozen finite checks and raw observations

[PROTOCOL.md](../results/terminating_interval_encoder_20261101/PROTOCOL.md) and
[spec816.py](../results/terminating_interval_encoder_20261101/spec816.py) froze
all binary words of lengths0..8, all ternary0..5, and16 deterministic fixtures
each for27 and30 symbols. Fixtures include empty/singleton,128-symbol runs
and alternation, complete alphabets, shared-prefix and copied-block pairs.
One label order plus pi(c)=(17c+9)%83 and pi(c)=82-c were used. Renamings
transform the entire rule/seed and are covariance controls, not extra mechanisms.

|Source alphabet|Words|Source symbols|Labels|Body length range|Digits flushed at EOF|Maximum retained bits|
|---|---:|---:|---:|---:|---:|---:|
|2|511|3,586|1,397|1–3|932|20|
|3|364|1,641|807|1–3|525|20|
|27|16|737|579|1–98|31|624|
|30|16|752|607|1–101|31|643|

The table covers every fixed source under identity naming; other names have
identical lengths. Total907 words,2,721 named rows,22,869 source-prefix state
records and10,170 retained transmitted labels per full catalogue. All cases
decode and re-encode exactly. All589,833 unordered within-alphabet/name pairs
have **zero collisions and zero proper-prefix relations**. No missing/capped
row, semantic production discrepancy or excluded fixture exists. The complete empty
relation lists and comparison counts are retained in each decision.

A uses Fraction refinement and sequential rational containment. B is separately
written with integer q-adic cells, explicit allowed-label lists, cross products
and integer cylinder ranks; it imports no A code. The exact-domain pilot ran
both implementations, not a smaller favorable sample. Production B reconstructed
all outputs in a new nonexistent directory before opening production A outputs.
Only after B exited/was collected did the comparison open both. Complete
semantic objects and all bytes agree for CATALOGUE.json(4,201,719bytes),
DECISION.json(4,270) and REPORT.md(151): **4,206,140 bytes** per comparison.
This includes every interval, cumulative emitted prefix, selected cylinder,
code length, source, decode, label and final register. Both pilot and production
comparisons pass; full files remain ignored with sizes/hashes/regeneration.

Before pilot, a single-fixture encode->interval/refinement->termination->mapping
->decode->replay->JSON->control decision->control Markdown->control parser
->independent validator path detected **22/22 planted faults**. It did not
exercise the production summarizer/formatter or whole-domain injected-fault
report path, so it supplies no full-pipeline sensitivity credit. The fixture
faults cover floor/ceil boundary errors,
open lower/closed upper/crossed upper bounds, reversed digits, lost leading
zeros, wrong exclusion rank, dropped terminal digit/EOF, source/law/length
tampering, empty collision, shared-prefix corruption, false copied-block
transport, range/doubles, missing/count loss, cap-as-exact and report/decision
tampering. Six malformed/incomplete bodies are separately rejected by both
decoders. The different-valid-source terminal mutation is correctly accepted
as its new source. Both before-EOF iterator probes pass. Zero pre-pilot
repairs, startup stalls or relaunches occurred. The late integration-scope
failure is CONTROL_ORDER_MISSED and stops the controlled finite-verification
claim; no second production attempt or retrospective clean regrading was run.

## Exact costs and resource limits

For every individual source, exact cost is m output labels; its rational-law
ideal length is(n+1)log_82(q). EOF costs log_82(q), and cylinder rounding costs
log_82(82^m/q^(n+1)). Universally,
0<=m-(n+1)log_82(q)<1+log_82(2), about1.1573labels. Relative to n ordinary
symbols under that same law, total overhead is log_82(q) plus that rounding.
The exact integer powers/counts for all finite cases are in DECISION/CATALOGUE;
[COSTS.json](../results/terminating_interval_encoder_20261101/COSTS.json) supplies
decimal displays only. Observed rounding ranges are.00557–1.00557(binary),
.05624–1.11248(ternary),.16986–.92603(27), and.22074–.86960(30).
The source-symbol-only uniform-a reference instead has additional source-law
penalty n*log_82((a+1)/a); it must not silently replace this stopped law.

The physical EOF flush m-|E(word)| carries delayed source information too;
it is not pure overhead. It contains1–3digits in the small exhaustive sets,
1–2 in each larger-alphabet fixture set. Across names5,613digits emitted before
EOF and4,557 at EOF. No initial seed label, delimiter or length field is omitted
from these counts; public fixed protocol parameters are declared above.

Finite guards were prospective:128source symbols,102digits/body,2048-bit
retained integers,18,000labels/catalogue and100,000 across encodes/replays and
controls. Analytic total bound86,248labels passes; observed max101digits and
643retained bits. For Q=q^(n+1), selected scale N<164Q; here Q<=31^129, so
even Q*N cross-products stay below164Q^2<2^2048. Universal exact algorithms
have no finite guard, fixed-precision or bounded-memory promise.

The pilot A/B/comparison consumed24.820084 inclusive CPU seconds. The frozen
factor-two gate forecast339.593986seconds, including prior CPU, setup/tails,
another full A/B pass and delivery allowance, below600. Measured supervised
CPU through science49.295005seconds; delivery copying/manifests added.384442s.
All10/10 supervised children through that delivery were collected; a separate
initial own-handle SIGTERM forwarding/readiness/collection check passed. Final
delivery accounting is in DELIVERY_FINAL.json. A conservative30second preparation
charge,60second delivery/Git allowance and1second per launcher tail keep the
inclusive total far below600. Standard-library Python only; no installation,
compiler, process inventory, unrelated-process intervention or settings changes.

One delivery-only manifest issue was caught before final commit: the first
manifest sampled its own still-open delivery log. The original manifest is
retained; the final sealer hashes closed logs and all bulk, explicitly excluding
its own small live log. No encoder, fixture, result, control or scientific
decision was changed. The historical source pins and shared ledger/map stayed
untouched. All task/cache/temp writes stayed in this repository.

## Ranked unbuilt follow-ups

These are proposals only; none starts in this run. Rank reflects direct value
to the construction, not an Eye posterior or authorization for actual inputs.

1. Freeze and test fault sensitivity through the actual full-catalogue production
   decision/report/parser path before any fresh pilot or finite verification.
2. Prove a source-state condition for copied-block output transport, with a
   finite exact counterexample catalogue when the condition fails.
3. Derive the digit/label occupancy law of this exact stopped rational source,
   including initial-state and canonical-termination bias, without natural text.
4. Construct a bounded-memory renormalized implementation with a proof that it
   emits exactly the same canonical strings, including delayed carries.
5. Characterize worst-case pre-EOF delay and source prefixes that straddle one
   base82 boundary for arbitrarily long continuations.
6. Design an authenticated alphabet-switch frame retaining unique in-band
   parsing and carried-register no-double boundaries, with all costs charged.
7. Analyze insertion/deletion resynchronization and error propagation for the
   canonical cylinder code under carried versus reset label registers.

The single preferred next task is item1, requiring new direction. No Eye run,
recovery search, theorem813 regrade, family score or additional finite science
follows from this construction or the protocol-limited finite observations.
