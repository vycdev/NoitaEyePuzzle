# Forbidden-repeat register memory between bodies — step824

**REGISTER_MEMORY_THEOREM / CARRIED_REWARD_REDUCTION.** No readable Eye text
appeared or was sought. This is a synthetic proof and complete frozen finite
validation, with zero family points, actual recovered bits or unknown-key
recovery credit. Native stationary reward flatness, native aggregate rewards
and physical histogram concentration remain **UNKNOWN**; step823's native
aggregate computation remains **NOT_RUN**. The recovery gate is unchanged and unused.

The [paper-first proof](../results/interval_register_memory_20261101/PROOF.md),
[protocol](../results/interval_register_memory_20261101/PROTOCOL.json), both
implementations, production renderer/parser and independent consumer were
committed as **d4a25e5e**, November1 at12:19:21UTC, before any outcomes.
[Source pins and runtime](../results/interval_register_memory_20261101/DELIVERY.json)
retain the original freeze ID/UTC through any rebase. No scientific repair,
regrading, reseal or automatic relaunch occurred. Both implementations were
written by one executor; this is implementation diversity, not a second-person
audit or a formal proof-assistant certificate.

## Exact all-length theorem

For N>=3, digit d in0..N-2 and incoming label p, T_d(p)=d if d<p, else d+1.
The image is the adjacent pair{d,d+1}. Repeating d exchanges the two points;
any different next digit maps both to one point. Thus a nonempty digit string
retains incoming-register dependence **exactly when it is constant**. An empty
digit string is the identity. A source word of length zero is different: it
has a nonempty EOF-flushed canonical code.

Let d^r be the maximal initial run in a code of length m. Incoming registers
on the same side of the threshold p<=d emit identical labels. Registers on
opposite sides emit different labels at precisely the first r positions; the
first changed digit and all later labels agree. Their complete count rewards
agree if r is even. If r is odd, they differ by one count transferred between
d and d+1. Consequently count L1 distance is at most2, Linfinity at most1,
and normalized count L1 at most2/m, even if all m ciphertext positions differ.

State forgetting synchronizes a common digit suffix. It does not erase earlier
ciphertext or plaintext, and gives no transport guarantee for arbitrary copied
source text, whose arithmetic histories can yield different digits and lengths.
For N3, digits0,1 end at2 for every incoming state, but incoming2 emits0,2 and
incoming0 emits1,2. Final synchronization therefore does not imply flat rewards.
The historical copied-source0-versus1 emission-length witness is preserved
without replay.

## A strict reduction of carried kernel and reward dependence

For a whole incoming-independent body code D, let c_d^o,c_d^e be the masses
of constant codes on d with odd/even length, beta_d=c_d^e-c_d^o, and h_d the
mass of codes with first digit d and odd maximal initial run. Let v_t be the
mass of nonconstant codes synchronizing to t, and H be the expected count
vector from incoming82. Then

```
K[p,:] = v + sum_d (c_d^o e_{T_d(p)} + c_d^e e_{T_d^2(p)})
G[p,:] = H + sum_{d>=p} h_d (e_{d+1}-e_d)
(e_d-e_{d+1}) K = beta_d (e_d-e_{d+1})
```

This reduces the incoming-dependent kernel/reward statistics to O(N) scalars;
all within-body digit correlations remain intact. H still requires later-digit
reward aggregation, h only initial-run parity, and v synchronized final states.
The proof supplies a nested-prefix-ray expression for h and an exact finite
rational-orbit expression for constant-code masses. Those native expressions
were **not evaluated** here. This is more than renaming the original word sum:
the incoming dependence has a diagonal finite description and a certified
initialization bound that needs no enumeration.

The unchanged source law is P(w)=(a+1)^(-|w|-1), EOF included, canonical
shortest-leftmost base82 code, leading zeros retained, arithmetic reset per
body, label register carried. Stopped source intervals are disjoint, so their
contained code cylinders are prefix-free. Constant strings on one digit are
prefix-comparable: **at most one source word can have any constant code on
each digit**. With q=a+1 this proves c_d<=1/q and |beta_d|<=1/q.

For any B bodies, two initial registers p<s have exact expected count difference

```
sum_{d=p}^{s-1} h_d (sum_{i=0}^{B-1} beta_d^i) (e_{d+1}-e_d).
```

The L1 norm is at most **2q/(q-1)** for every B; Linfinity is at most q/(q-1).
The same bounds compare any initial mixture with a stationary start. Dividing
by the common expected emitted length B*L gives at most2q/((q-1)B*L) in L1.
For native a27/a30 the symbolic bounds are56/27 and31/15 total expected counts,
respectively, independent of B. These are expectation bounds, not sample
histogram guarantees or body-first expected fractions.

The stationary register distribution is unique. Adjacent contrasts have
eigenvalues beta_d, and a common-body coupling gives total variation at most
q^(1-B) after B>=1 bodies. Writing k=K[82,:], its cumulative stationary mass
has the finite formula F_pi(j)=sum_{t<=j}k_t/(1-beta_j). Stationary rewards are
H+sum_d h_d F_pi(d)(e_{d+1}-e_d). These expressions do **not** make that vector
uniform; native H,h,v remain unevaluated. This settles initial-state memory
and finite-B expected-count sensitivity, while leaving stationary reward
evaluation and physical histogram concentration open. It does not change
the source law to natural text or supply an Eye inference.

## Complete frozen catalogues and infinite-law bounds

Every incoming register was present. Each of the four complete catalogues
contains the same **17,683 rows**, covering1,903 digit/source cases.

|Domain|Exact scope|Rows per catalogue|
|---|---|---:|
|Universal|N3/4/5, all digit strings lengths0..5, every incoming register|8,470|
|Stopped|N83, a2 words0..5 and a3 words0..3, every incoming register|8,549|
|Recipes|8 literal N83 digit recipes, lengths0..32, all registers|664|

Across the1,903 cases there are4 empty digit cases,64 retaining nonempty
cases,1,835 forgetting cases and1,514 cases with incoming-dependent complete
count rewards. The longest initial run is32. These counts corroborate the
proof on the declared finite domains and do not establish universality by census.

|Stopped law|Source words / register rows|Retained mass|Exact omitted mass R|Omitted expected reward bound T|Finite expected length|
|---|---:|---|---|---|---|
|a2, lengths0..5|63 /5,229|665/729|64/729|64/81|817/729|
|a3, lengths0..3|40 /3,320|175/256|81/256|81/32|111/128|

For q<=41, code length M<=|w|+1. Thus R=(a/q)^(D+1) and
T=R*(D+2+a) enclose the infinite law, including EOF flush. Each omitted
kernel/statistic mass is at most R; each omitted reward coordinate at most T.
The omitted incoming-dependent reward contrast has L1 at most2R, a stronger
bound than2T. Finite K is substochastic and finite rewards are unnormalized;
no truncation was conditioned to mass1. Exact finite K/G, h/beta/v/H and full
83-coordinate count differences for B1/2/5 are in
[FINAL.json](../results/interval_register_memory_20261101/FINAL.json).
Small a2/a3 laws do not determine a27/a30. No native word enumeration or Monte
Carlo occurred.

## Controls, cold pilot and full report consumption

The real path is source/digit weights -> all emitted physical labels/final
state -> incoming-memory and count summaries -> exact kernel/reward/tail
identities -> decision -> production renderer -> parser -> independent consumer.
The observer constructs the allowed-label list at every emission. Its q-adic
rank encoder, enumeration, summation, decisions and renderer do not import
the primary implementation or tables. Wire serialization/hash helpers alone
are shared. All control routes preceded the pilot.

|Frozen fault group|Final-consumer result|
|---|---|
|Wrong exclusion endpoint; dropped empty-string register; wrong run parity; omitted EOF reward|4/4 rejected|
|Constant called synchronized; first change called retaining; carry replaced by reset|3/3 rejected|
|Independent-digit factorization assertion/false kernel statistic; renormalized truncation; forgetting promoted to flatness|3/3 rejected|
|Dropped row; suppressed discrepancy; altered report; wrong source weight; invalid tail; false finite-B reward|6/6 rejected|
|Baseline; legal whole relabelling; valid wider reward bound|3/3 PASS|

These include downstream semantic integration faults. In particular the
factorization route injects a false kernel statistic and prohibited decision;
it is not a separate factorized encoder or a population-power calculation.
Legal relabelling and a valid wider bound earn no sensitivity credit. A
suppressed-discrepancy route keeps an apparently successful old summary/report,
but the final independent consumer rejects its changed complete physical rows.

The full cold pilot independently rebuilt and sealed A/B before comparison,
then rejected four additional false retaining, forgetting, reward and flatness
objects. Its measured inclusive supervisor/worker CPU was10.622843seconds.
The frozen factor2 inclusive forecast was206.616169CPU seconds, below600.
The main run and empty independent rebuild then matched **all3,752,849 bytes**
of the complete semantic and rendered-report streams, with consumer PASS and
the same four repeated cold faults rejected. No successful-row selection,
missing-row imputation or cap-as-exact claim was used.

[Controls](../results/interval_register_memory_20261101/CONTROLS.json),
[pilot](../results/interval_register_memory_20261101/PILOT.json),
[actual report](../results/interval_register_memory_20261101/REPORT.txt) and
[bulk manifest](../results/interval_register_memory_20261101/BULK_MANIFEST.json)
retain all outcomes. The four ignored catalogues/reports total15,011,396bytes;
[regeneration](../results/interval_register_memory_20261101/REPRODUCE.md) is exact.

## Runtime, preservation and delivery

Start12:10:32UTC; science completed12:21:24UTC, within the three-hour awake
limit and before the final30-minute delivery reserve. Checkpoints record each
stage. One serial scientific worker, one-thread libraries, unchanged absolute
boot754, non-login pipes, entry markers/faulthandler, disabled inherited alarms
and task-local temp/cache were used. Own-handle SIGTERM forwarding/collection
was rehearsed. All8 supervised own workers were collected, including the
expected rehearsal exit-15; no grandchildren, startup stalls or relaunches.

There were **82,528 inclusive physical rows**:70,732 from four full catalogues
and11,796 from controls, below the prospective90,000bound and100,000cap.
Measured supervisor/worker CPU is24.555292seconds; adding60preparation and90
delivery allowances gives **174.555292 conservative inclusive CPU seconds**,
below600. Delivery check subprocesses are separately awaited and recorded in
[DELIVERY_CHECKS.json](../results/interval_register_memory_20261101/DELIVERY_CHECKS.json)
within that90second allowance. Zero scientific failures, repairs, rejected
production rows, missing rows or capped rows occurred; the expected interrupted
rehearsal remains in RUNTIME.json. No helper remains running.

No Eye input was read, hashed, reconstructed or fitted. No private fixture,
historical answer, game/Steam data, login, download/install, contact, external
research post, unrelated process intervention, system/power setting or event
log access occurred. All new files/temp/cache stayed repository-local.
Historical scientific paths are read-only. Step821 remains capped42..52,
step822 PILOT_TOO_SLOW, and step823 native aggregate NOT_RUN. Lane1 updates the
shared brief/ledger/map and folds any ready pending rows without replay or
waiting for825/826. AGENTS.md receives no new Completed section.

Normal map build PASS (231nodes,7routes,67scoped exclusions),11/11normal
tests PASS, and staged artifact budget PASS. The three check children were
collected, consuming1.872231CPU seconds within the delivery allowance.
No pending IDEAS_ROWS files were present at intake or first delivery check.
The first push was rejected by concurrent step826 delivery. A clean rebase
mapped the original freeze d4a25e5e to21a1736b and original results f6a5d11d
to e4e2c3f1; all8frozen proof/source pins remain byte-identical. The newly ready
826handoff was folded into IDEAS and removed from pending, administratively
only, without replay, waiting for825 or regrading822's PILOT_TOO_SLOW.

## Ranked unbuilt follow-ups — none started

1. Derive certified source-prefix aggregation of reference rewards H for native
   a27/a30 using this reduction, with a proof-first resource bound.60min.
2. Evaluate the proved finite rational-orbit formula for constant-code masses,
   independently checking native beta values without enumerating words.30min.
3. Bound odd-initial-run masses h through nested code-prefix rays, preserving
   EOF and complete-body correlations.45min.
4. Derive a compact exact/interval representation for synchronized final-state
   masses v, without claiming that first-output masses determine them.45min.
5. Prove a Markov-additive physical histogram concentration bound using the
   geometric source lengths and register coupling, separate from expectation.60min.
6. Characterize exactly which stopped source laws yield uniform stationary
   rewards in the finite H/h/beta/v equations, before any new numerical trial.45min.

NEXT: Derive certified source-prefix aggregation of native reference rewards H,
preserving whole-body correlations and proving the resource bound first.
