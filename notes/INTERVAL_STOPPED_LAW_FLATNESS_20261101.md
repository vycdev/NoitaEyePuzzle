# Exact interval code: the stopped law does not justify universal flatness — step823

**STOPPED_LAW_THEOREM / CERTIFIED_DISTRIBUTION_BOUNDS /
SCOPED_NONUNIFORMITY/AGGREGATE_UNKNOWN.** No readable Eye text appeared or was
sought. Under the unchanged stopped source law, independent reset bodies are
provably nonuniform in aggregate for a=2 and3. For a=27 and30, first-output
nonuniformity is proved and certified numerically; length-biased aggregate
flatness and carried-register histogram flatness remain **UNKNOWN**. Native
aggregate numerical evaluation was prospectively **NOT_RUN**, before outcomes.
These are synthetic construction results, with zero family points, actual
recovered bits, unknown-key recovery credit or Eye-run permission.

The [paper-first proof](../results/interval_stopped_law_flatness_20261101/PROOF.md),
[protocol](../results/interval_stopped_law_flatness_20261101/PROTOCOL.json) and
entire production/control instrument were committed as `e0b50f34` at
11:30:00 UTC, before numerical outcomes. The
[exact final objects](../results/interval_stopped_law_flatness_20261101/FINAL.json),
[production report](../results/interval_stopped_law_flatness_20261101/REPORT.txt),
[controls](../results/interval_stopped_law_flatness_20261101/CONTROLS.json) and
[accounting/source pins](../results/interval_stopped_law_flatness_20261101/DELIVERY.json)
are authoritative receipts. No scientific repair or reseal was needed.

## What is proved

Keep q=a+1, source symbols0..a-1, EOF=a and P(w)=q^(-|w|-1).
Use the shortest-leftmost contained base82 cylinder, retain leading zeros,
allow equality at both containment boundaries, exclude the upper real point,
and start the exclusion register at82. Every body, including empty, has at
least one digit. Every reported count includes the terminal EOF flush.

Five different measures are kept separate: first-output mass; expected counts
per reset body; length-biased share E[count]/E[M]; body-first share
E[count/M]; and carried-register many-body expectations. Uniform continuous
points, randomized resets and averaging over global output names are different
laws and supply no physical flatness theorem here.

For q<=41, the canonical output length satisfies 1<=M<=N+1: a base82
cylinder exists by depth N+1 because82^(N+1)>=2q^(N+1).
After complete source lengths0..D, the exact omitted probability and a proved
omitted expected-length bound are

`R=(a/q)^(D+1)`, `T=R*(D+2+a)`.

If finite unnormalized label counts are C_j and finite expected length is S,
then the infinite length-biased share lies in
`[C_j/(S+T), (C_j+T)/(S+T)]`. First-output and body-first shares add at most
R to their finite masses. These are enclosing bounds on the infinite law;
the finite law is never silently conditioned on its retained probability.

There is an analytic aggregate counterexample before enumeration. Empty binary
has mass1/3 and code[55], while E[M]<=3, so label55's length-biased share is
at least1/9, greater than1/83. Empty ternary similarly gives label62 at least
1/16. This refutes a universal exact reset aggregate-flatness law. Neither
counterexample settles native aggregate near-flatness.

For a=27 and30, empty emits digit/first-label80 with mass1/28 or1/31, each
greater than1/82. First label82 always has zero mass under fixed reset.
Thus neither first digits nor first labels are uniform. This does not imply
the same conclusion for all later counts combined.

## Complete finite microdomains, with infinite tail intervals

|a; complete source lengths|Rows|Retained probability|Omitted probability R|Omitted length bound T|
|---|---:|---|---|---|
|2;0..8|511|19171/19683|512/19683|2048/6561|
|3;0..5|364|3367/4096|729/4096|3645/2048|

|a; selected analytic witness|Finite expected count|Infinite length-biased share interval|Body-first share interval|
|---|---|---|---|
|2; label55|6583/19683|[6583/31269,12727/31269] = [0.210528,0.407017]|[39419/118098,42491/118098] = [0.333782,0.359794]|
|3; label62|131/512|[1048/12063,8338/12063] = [0.086877,0.691205]|[3107/12288,2647/6144] = [0.252848,0.430827]|

Both infinite aggregate intervals exclude1/83. Binary expected total length is
in[25637/19683,10423/6561]; ternary is in[2751/2048,12063/4096].
All83 labels,82 digits, first masses, count totals and body-first shares are
in FINAL.json; no missing or zero-count labels are dropped. The numerical
intervals can be wide and are not estimates of sharp extrema.

## Native first-output certificate, without exponential word enumeration

The prospective tree assigns an entire continuing source prefix's mass once
its interval lies in a single first-digit cell. Otherwise it refines its
source and EOF children, classifying EOF by exact canonical coding. Only
prefix intervals containing a base82 boundary strictly inside remain active;
at most81 survive at any depth. At depth K, residual mass U is exactly the
sum of active prefix masses, bounded by81/q^K. Assigned mass plus U equals1
in exact rational arithmetic. Every first-digit mass is enclosed by its
assigned mass plus[0,U]. This does not assign any later-digit rewards.

K=5 and tolerance1/100000 were frozen in advance, with no depth escalation.

|a|Expanded nodes per implementation|Surviving prefixes|Exact U|First-digit80 certified interval|
|---|---:|---:|---|---|
|27|7001|70|5/1229312 =0.00000406732|[1/28,43909/1229312] = [0.035714286,0.035718353]|
|30|7937|71|71/28629151 =0.00000247999|[1/31,923592/28629151] = [0.032258065,0.032260545]|

Both certificates meet tolerance. This is a polynomial first-output bound,
not an infinite aggregate computation. Native later rewards cannot be read
off an assigned first cell: descendants have different output lengths,
digits and exclusion-register paths. No certified later-reward aggregation
with an honest factor2 resource forecast was available. Native aggregate
evaluation was therefore declared NOT_RUN in the pre-outcome proof/protocol.
This is a scoped implementation/theorem limitation, not a hardness result.

For carried bodies the new source word, and hence its digit string, is
independent of incoming register because bodies are independent draws and
arithmetic resets. Let K be the exact body final-register kernel and G its
expected count reward. Expected counts over B bodies are
`sum(i=0..B-1) delta82*K^i*G`, with expected total length `B*E[M]`.
This justified formula distinguishes finite initial bias from a stationary
expectation. No uniform stationary reward, mixing, concentration or actual
histogram flatness theorem is asserted; no native K was numerically fitted.

## Controls, pilot and independent complete rebuild

A uses Fraction interval refinements and endpoint containment. B uses integer
q-adic ranks/cross-products and explicit allowed-label lists. Both independently
enumerate the complete finite weighted domain and the native first-output
trees; their summarizers, decisions and renderers are separate. Only the JSON
wire convention and budget meter are shared. This is implementation diversity
by one executor, not a second-person audit or a formal proof assistant result.

The actual path is weighted source -> canonical digits -> exclusion register
and carried two-body witness -> counts/masses -> rigorous tail intervals ->
normalized estimand -> decision -> production report -> parser -> independent
consumer. All20 control routes preceded the pilot. Controls reuse immutable
unaffected rows; post-encoder field faults are integration controls rather
than claims of testing every possible algorithm mutant.

|Isolated planted fault group|Actual final consumer|
|---|---|
|Wrong q/EOF weight; renormalized truncation; omitted empty; leading zero|4/4 rejected|
|Upper-boundary canonicality; randomized reset; carry replaced by reset|3/3 rejected|
|Digit-flatness promoted to label-flatness; expectation/ratio confusion|2/2 rejected|
|Missing count row; missing mass row; negative tail; invalid tail; cap called exact|5/5 rejected|
|Suppressed discrepancy; altered final estimate; altered rendered report|3/3 rejected|
|Unchanged baseline; legal whole relabelling; valid wide intervals|3/3 PASS|

The two legal companions are NO_CHANGE in validity and earn no sensitivity
or precision credit. Wide intervals weaken the numerical conclusion to
UNKNOWN. The suppressed-discrepancy route retains the old apparently successful
summary/report; the independent consumer detects the changed weighted rows.
The altered-estimate route is rejected by its enclosing-interval check, and
the altered report by the actual saved-text parser/consumer.

The cold pilot traversed the full finite domain and both complete native
trees in both expressions. It rejected a planted false-flatness decision
through the final consumer. Its separate unary q2 geometric toy, with known
reward N+1 and total expectation2, verified exact omitted probability1/32
and omitted reward7/32 at D4. PilotCPU was2.699133s inclusive; its remaining
factor2 forecast130.12276s plus all prior/preparation charge was below600.

Production A and B used separate empty storage. B read no A output before
sealing. All875 finite rows and all rational aggregates/intervals were rebuilt;
semantic.json334860bytes, native_first.json8980bytes and report.txt6850bytes
are byte-identical, **350690bytes** total. The actual final independent
consumer returns PASS. Bulk remains ignored with committed size/hash and
regeneration [manifest](../results/interval_stopped_law_flatness_20261101/BULK_MANIFEST.json).

## Runtime and preservation

Start11:22:45 UTC; freeze11:30:00; controls11:30:37; pilot11:30:49;
A seal11:31:31; B seal11:31:35; comparison11:31:42. Every stage completed
inside its allotted window; science took under9awake minutes, leaving the
entire final30-minute delivery reserve. [Checkpoints](../results/interval_stopped_law_flatness_20261101/CHECKPOINTS.md)
and [runtime ledger](../results/interval_stopped_law_flatness_20261101/RUNTIME.json)
record UTC, CPU, state counts and collection.

Exactly one serial scientific child, one-thread libraries and unchanged
absolute boot754 were used, with entry markers/faulthandler, disabled inherited
alarms, non-login pipes and task-local temp/cache. The own-handle SIGTERM
forwarding rehearsal collected the expected exit-15. All6/6 supervised children
were collected; no startup stalls, relaunches, failed scientific attempts,
remaining helpers or process inventory/intervention. The total expanded-state
count is84298<95000 prospective envelope<100000 cap. Arithmetic uses exact
integers/rationals; native depth5 also bounds the relevant cross-products below
64bits, well inside the4096-bit guard. No cap was labelled exact.

Measured inclusive child+supervisor CPU is33.965335s. Adding conservative
30s preparation and90s delivery/Git allowances yields153.965335s<600.
The small delivery helper is covered by that allowance. No compiler, installs,
downloads, external language data or historical catalogue were used. Historical
scientific files and all other lane outputs remained read-only; no shared
IDEAS/README/AGENTS/map edit or map build. Lane1 receives only pending823.

The known copied-block0-versus1 output-length failure and lack of mod101
explanation are retained without rerun. No actual Eye read/hash/reconstruction/
fit, private fixture/historical answer, natural source, copied-block rescue,
fitted null, family-odds update, decoder/gate, game/Steam/login/contact/external
research post, other-process intervention, settings or power/event-log access.
The owner98%-plus-proven-equivalence recovery gate is unchanged and unused.

## Ranked unbuilt agent-only ideas — start none

|Rank|Task|Limit|
|---|---|---|
|1|Develop certified later-digit count-reward aggregation for a=27,30 under this unchanged stopped law.|Proof first; no Eye input or law change.|
|2|Derive an exact finite-state/rational representation of the native first-output masses.|Exploit rational grid boundaries; retain canonical EOF effects.|
|3|Determine whether the carried body kernel has uniform stationary count rewards.|Separate stationary rewards, initial bias and histogram convergence.|
|4|Sharpen the omitted expected-length certificate using exact integer logarithmic cylinder bounds.|No output-size-selected horizon or renormalization.|
|5|Characterize alphabets for which reset length-biased flatness can be analytically refuted by a single EOF atom.|Do not extrapolate microdomains to native alphabets.|
|6|Give checkable compressed certificates for interval-tree first-output assignments.|Keep source law and half-open canonicality fixed.|

NEXT: Develop certified later-digit count-reward aggregation for a=27,30 under the unchanged stopped source law.
