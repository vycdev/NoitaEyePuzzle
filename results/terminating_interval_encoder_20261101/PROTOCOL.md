# Step816: exact terminating interval encoder, frozen contract v1

Start 2026-11-01T09:47:26Z. Hard deadline12:47:26Z; science stops by12:17:26Z.
Stage limits: construction55min, freeze25min, controls/pilot25min, finite40min.
One serial worker, one-thread libraries, inclusive CPU<=600s. No Eye inputs,
corpora, fitted laws, old arithmetic implementation or historical answers.
Only this task's note/results/pending816 are owned. No subagents.

## Literal encoder contract

Protocol parameter a>=2 fixes source symbols0..a-1 and EOF=a. Every symbol,
including EOF, has probability1/q, q=a+1. This is a fixed rational law, not a
language CDF. Source words cannot contain EOF. Initial arithmetic interval is
[0,1). Refine [L,U) on symbol s to
[L+(U-L)s/q,L+(U-L)(s+1)/q). Always refine before emitting. All intervals
are left closed, right open; 1 is never a represented point.

For each non-EOF prefix, emit exactly the newly determined base82 digits of
the smallest base82 cylinder containing its entire interval. More explicitly,
at depth r, all points share integer prefix floor(82^r L) iff that integer
equals ceil(82^r U)-1. Emit the maximal such prefix, retaining leading zeros.
Maintain the interval exactly; no rounding, fixed precision or rate constraint.

On EOF, choose the smallest m>=0 for which k=ceil(82^m L) satisfies
(k+1)/82^m<=U. Choose that least k and emit its exactly m base82 digits,
after the digits already emitted. No terminal label is reserved: termination
is certified by cylinder inclusion. The EOF refinement is compulsory even for
the empty source. Arbitrary zero padding, truncation and midpoint decoding are
forbidden. A finite source of length n has leaf width q^(-(n+1)); choosing
82^m>=2q^(n+1) always suffices. Thus termination is universal, including
endpoint cases. There is no external source length or output-length field.

One fixed output order is0..82. The public initial previous-label register is
82, a fixed protocol constant: zero transmitted seed labels, zero variable
seed bits. At previous p, rank d in0..81 maps to label d if d<p, otherwise
d+1. Inverse rank is c if c<p, otherwise c-1, after rejecting c=p and values
outside0..82. Two renamings pi(c)=(17c+9)%83 and pi(c)=82-c rename the WHOLE
rule, including the virtual seed and exclusion order. They are covariance
controls, not two extra mechanisms. No initial output label is silently free.

Decoder, with known a/order/initial p, incrementally inverts labels and forms
the digit cylinder J. Beginning at arithmetic [0,1), consume a source symbol
only when ALL of J is contained in one child interval. Continue refining until
ambiguous or EOF. On EOF, require the consumed digit string to equal the
canonical shortest/leftmost cylinder of that leaf. Otherwise reject. At the
end of a supplied finite body, unfinished decoding is INCOMPLETE, not exact.
Trailing digits after the first EOF are rejected as a single body. A terminal
mutation may be a different valid source, which must not be called invalid.

EOF leaves of distinct finite words are disjoint. Selected cylinders lie in
their leaves; two selected cylinders cannot be nested, hence the canonical
digit code is prefix-free. The exclusion map is a bijection of rooted trees,
so the label code is also prefix-free for each initial p. Decoder containment
never selects the wrong child; at the canonical final cylinder it reaches EOF.
It cannot reach EOF earlier, since an earlier cylinder in that leaf would
contradict minimal m. This proves injection, exact inversion/re-encoding and
unique in-band stopping for EVERY finite word, not only the finite fixtures.

Within a body no two adjacent labels are equal. Independent reset bodies are
prefix-free and uniquely concatenable, but a reset can cause a boundary double.
The implemented carried-state concatenation variant resets arithmetic at each
EOF and retains previous output p; it has unique sequential decoding and no
doubles across boundaries too. Both conventions are tested separately; no
reset-boundary no-double claim is made. Known a and order are protocol metadata,
not fitted or transmitted per body; switching a requires external framing.

Nested source intervals have nested common digit prefixes. Every terminal
cylinder of an extension lies inside the prefix interval, so it extends every
digit emitted before EOF. The same holds after the common tree map. Thus equal
source prefixes under identical resets emit exactly the same cumulative prefix
at each prefix boundary, regardless of future suffixes. This is a genuine
causal variable-rate encoder: e.g. binary00000 emits a digit before EOF. Delay
is not bounded uniformly; no one-output-per-source-symbol, finite-state,
bounded-precision or fixed-length claim is made. Maximality over all finite
extensions follows because EOF leaves are dense in each source-prefix interval:
every open subinterval contains a sufficiently small q-adic EOF leaf.

Copied blocks at different interval states need not emit equal-length outputs,
let alone fixed relabelings. Explicit witness: binary block0 emits no digit
at reset, but emits digit0 after history0000 (width changes from1/81 to1/243,
crossing the base82 threshold). Both histories are legal. No transport theorem
is asserted. Arbitrary output names explain no mod101 property.

With ideal iid uniform base82 digits, this exclusion map produces a Markov
chain uniform over the82 labels other than the last; uniform over83 is a
stationary label law. The initial fixed seed is not stationary. Our finite
canonical codes under the rational source are NOT asserted iid or flat.
No natural-text flatness theorem or empirical statistical comparison is sought.

## Frozen finite domain and prospective caps

spec816.py fixes all recipes: binary lengths0..8 (511), ternary0..5 (364),
16 explicit deterministic fixtures each for a27 and a30 (32). Total907 words,
three names each=2721 rows, no fitted lengths. Fixtures include empty,
singletons,128-symbol runs/alternation, whole alphabets, common-prefix and
copied-block pairs. Maximum source length128. All cases are mandatory.
Each catalogue has <=18000 transmitted labels; the pilot/production/independent
rebuild plus controls together have <=100000. Each body<=102 digits and all
retained exact integers<=2048bits. Universal mathematical encoder has no caps;
these are finite-run guards. Exhaustive pairs within each(a,name) group must
show zero code collisions and proper prefix relations; every source prefix
must preserve emitted digits. Every row retains all source intervals, emitted
prefixes, EOF interval, cylinder, source/decoded word, labels, final registers,
length and exact rational precision. No censored row can count as exact.

A uses Fraction refinement; B independently uses integer q-adic intervals,
cross multiplication and cylinder ranks. B imports no A code. Both render
complete deterministic catalogue/decision/report bytes. Independent production
B rebuilds in newly empty storage BEFORE opening production A outputs.

## Frozen integrated controls and pilot gate

Before production, run actual source->refinement->termination->mapping->decode
->replay->JSON->decision->Markdown->parser->B validator. controls816.py fixes
isolated boundary (strict lower, closed upper, crossing endpoint), reversed
digits, omitted leading zero, inverse exclusion rank, dropped terminal digit,
omitted EOF, source metadata, length metadata, empty collision, common-prefix
claim, out-of-range/double, missing row, cap-as-exact, report and decision faults.
The binary00000 fixture has canonical digits[0,19]; binary empty digit55 can
be changed to19, a DIFFERENT valid source0. That case must be accepted as0
and fail comparison to the original empty source, not be labeled invalid.
All required faults must be detected through the final rendered/parsed report.
Control changes before pilot require new version+commit, preserving v1/failure;
any failed production check ends the claim. No outcome-driven domain changes.

Pilot runs the exact whole907-word domain, all names, exact arithmetic and B
reconstruction. Gate: all sensitivities pass; all semantic/report bytes agree;
2*(CPU spent + pilot A+B cost + another A+B cost +60s delivery/cold allowance)
<=600, enough awake time remains before science stop, precision/output caps pass.
Stop with FAILED_CONTROL or INSTRUMENT_WEAK/PILOT_TOO_SLOW otherwise.

Runtime: unchanged boot754 via absolute Python -I -S -B, task entry marker,
faulthandler, disabled inherited alarms and task-local TMP/cache. Own-handle
SIGTERM forwarding/readiness/collection is tested before science. Every child
is waited before replacement; startup<=1CPU after90wall is STARTUP_STALL,
at most2 collected relaunches. No process inventory or unrelated intervention.

Results are constructive Tier1 only: no Eye evidence, readable Eye plaintext,
gate credit, family weights or recovered bits. A32 stays historically closed;
step813 is not rerun or regraded. Delivery ranks>=5 unbuilt follow-ups, starts
none, writes pending816, checks staged artifact budget, commits/pushes own files.
