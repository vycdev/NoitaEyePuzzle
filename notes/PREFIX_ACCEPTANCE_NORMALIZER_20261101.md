# Step 813: prefix acceptance normalizers and positive source certificates

**PREFIX_NORMALIZER_THEOREM** for every WELL_FORMED packet of the owned
LPS812-v1 law, including its declared copy-order variant. If $C_f$ is the
permitted edit-child set and $S_f$ contains the children whose edits reach no
descendant fork in that child, then

\[
Z=\Pr(\mathrm{accept})=\prod_f\frac{|S_f|}{|C_f|}.
\]

This is an exact rational normalizer, not an existential support restatement
or a sufficient-only positivity criterion. Universal positivity is false:
committed812 B-zero is a legal **COUNTEREXAMPLE**, with $Z=0$. Positivity is
decidable by checking that every safe set is nonempty. Neither historical795
parameter provenance nor historical source equivalence is established:
both remain **UNVERIFIED**. No readable Eye text appeared; no Eye input was
read, hashed, reconstructed or fitted.

The numerical implementation passes its controls and independent rebuild.
There is one delivery chronology qualification: **CONTROL_ORDER_MISSED** for
the requested pre-outcome Git checkpoint. Recipes, controls, theorem and both
implementations were written and byte-sealed before outcomes, but the Git
commit was made at delivery. This is not retroactively called a pre-outcome
commit. The finite checks are corroboration with that chronology limitation;
the theorem rests on the proof below. No scientific failure was repaired or
replaced, and no outcome-dependent packet selection occurred.

## Exact scope, inputs and novelty

The only scientific inputs are the committed812 CONTRACT, PACKETS, DOMAIN,
ATTEMPTS and REBUILD, plus copied unchanged812 schema, observer, validator and
unchanged754 bootstrap. [INPUT_PINS.json](../results/prefix_acceptance_normalizer_20261101/INPUT_PINS.json)
records exact hashes/sizes. The812 report and recipe source supplied context.
AGENTS owner/input/artifact rules and the named IDEAS/map files were read.
The relevant step812 ledger rows assert existential support and packet-specific
normalizers; they propose structural positive-normalizer criteria as unbuilt.
No matching universal prefix factorization was found in those named records.
This task supplies it, rather than repeating the old17,820-history study.

No old795/802/806/809 scientific implementation or ignored historical input was
needed. No running811 or planned814 dependency, download, package installation,
source-population census or solver discovery occurred. All new files are this
note, the owned results directory and pending813. Shared IDEAS/README/AGENTS/map
and all812 files remain unchanged. No family points, recovered bits, recovery
gate credit,882/927 readiness, mechanics/lowering audit or provenance release
follows. The98% plus proven-equivalence owner gate is unchanged.

## Universal structural proof

Write $n_i$ for each body length, $L_{ij}$ for the prescribed exact LCP,
$O_i=\max_{j\ne i}L_{ij}$, $t_f$ for a fork coordinate, and $b>0$ for
the common edit block length. A fork edit writes coordinates
$[t_f+1,t_f+1+b)$, whose last integer coordinate is $t_f+b$.

**Tested cells.** The exact-LCP test for pair $i,j$ requires equality at
each $k<L_{ij}$, and requires inequality at $k=L_{ij}$ only when
$L_{ij}<\min(n_i,n_j)$. When the prescribed LCP is the shorter terminal
length, there is no inequality at that terminal coordinate. Every tested cell
of body $i$ therefore has coordinate at most $O_i$. Noise starts at
$O_i+1$; all permitted motif starts are strictly greater than $O_i$, offsets
are positive, and copies write forward. Thus **every** possible noise/motif
write is outside **every** tested prefix cell. This includes pair-dependent
LCPs, unequal body lengths, skipped shared positions and terminal leaves.
Overlaps and copy order cannot change this fact.

**Laminar paths and equalities.** A legal fork partitions an earlier child;
groups are therefore laminar, and fork coordinates strictly increase along a
path. If a pair first separates at fork $g$, any group containing just one
member is below a child of $g$, so its coordinate exceeds $t_g$. Before
separation, a fork containing either member contains both in the same child.
An edit at a fork with coordinate $a$ starts at $a+1$, so a fork below the
pair's separation cannot change a cell at or before $t_g$.

For a tested equality coordinate $k<t_g$, each applicable injection gives
both members the same tuple component, and every edit capable of reaching
$k$ writes the same token of the same whole edit word to both. Initially the
base symbol is shared by coordinate. Last-writer replacement preserves that
equality. If a pair never separates, every relevant group contains both or
neither, proving all equalities through its shorter terminal length. No
assumption that edits merely occur after *their own* forks substitutes for
this path argument.

**Splits and last writers.** At a separating fork $g$, the pre-edit injection
assigns different symbols to its different children. An edit can reach
$d=t_g$ only from a fork $f$ with $t_f<d\le t_f+b$. If that edit affects
either member of a pair separated at $g$, laminarity makes $f$ a strict
ancestor, selecting the child containing the **whole** group of $g$.
It therefore writes one identical word token to both sides. Every subsequent
edit that can reach $d$ also writes equally to both. Any edit that could
select just one side starts after $d$. Thus a destroyed split cannot be
restored. If no such ancestor edit is selected, the distinct fork components
survive at $d$. This resolves the final cells by their actual last writer,
including cases where a later ancestor edit erases the earlier ancestor edit.

Define

\[
S_f=\{c\in C_f:\text{there is no descendant }g\text{ with }
G_g\subseteq\operatorname{child}_f(c),\quad t_f<t_g\le t_f+b\}.
\]

All pre-split equalities hold automatically, and a split survives precisely
when no selected edit reaches it. Hence, for **every complete legal tape**,

\[
1_{\mathrm{accept}}=\prod_f1_{\{c_f\in S_f\}}.
\]

The inclusive endpoint matters. The D-boundary fixture has $t_g=t_f+b=2$:
using a strict upper inequality incorrectly declares the destructive child safe.

**Weight-preserving elimination.** Condition on the whole edit-child vector.
The indicator above is constant over all remaining draws. Sum whole normalized
distributions, retaining their dependencies until this constancy is proved:

* Each independent base coordinate sums to one; truncation shares that variable
  between bodies rather than producing independent body bases.
* The whole ordered injection tuple is uniform over $(A)_{k_f}$ distinct
  assignments. Its joint mass sums to one. Its components are never treated
  as independent symbols.
* Each whole supported edit word sums to one. Correlations between its tokens
  and its shared use on every body of the selected child are retained. No
  independent-token replacement is used.
* Conditional on the old symbol, a noise event has total mass
  $(1-p)+(A-1)p/(A-1)=1$. Erased choices still exist and are summed; they are
  not assigned the weight of a single KEEP representative.
* Sum motif size first with its uniform law, then the corresponding complete
  word and start choices. Each conditional distribution is normalized, even
  when supports differ by size. Copy order needs no probabilistic assumption.

All sums are finite rational sums. The remaining child choices are independent
uniform choices by the declared law. Therefore

\[
\sum_{(c_f)}\prod_f\frac{1}{|C_f|}\,1_{\{c_f\in S_f\}}
=\prod_f\frac{|S_f|}{|C_f|}.
\]

This proves exact equality to the **original owned ideal law** for all
WELL_FORMED packets in scope. It does not state a normalized output-probability
formula, finite-seed theorem, historical-parameter theorem, or a result for
nonlaminar trees, backward edits, body-dependent edit tokens, prefix-reaching
copies/noise, read-dependent writers, or a changed operation order.

## Constructive positive and universal zero certificates

If every $S_f\ne\varnothing$, select one safe child per fork. Choose base
all zero, injection tuple $(0,\ldots,k_f-1)$, every noise KEEP, the first
permitted motif size/whole word/starts, and the first whole edit word at each
fork. Every choice is legal by WELL_FORMEDness, and the indicator proof accepts
the complete tape. With $M=\max_i n_i$, $N$ noise sites, chosen motif $m$,
and its two start-support sizes $s_{m,1},s_{m,2}$, its exact positive mass is

\[
A^{-M}\prod_f(A)_{k_f}^{-1}(1-p)^N
\frac{1}{|\mathcal M||W_m|s_{m,1}s_{m,2}}
\prod_f\frac{1}{|C_f||W_f|}.
\]

This full-tape probability is an explicit rational lower bound on $Z$.
The cylinder fixing only those safe child choices has the stronger lower
bound $\prod_f|C_f|^{-1}$. Exact $Z$, cylinder bound and full-tape bound
are separate fields in RESULT; none is mislabeled as the others.

If some safe set is empty, exhibit that fork $f$, and for **every** permitted
child $c\in C_f$ a descendant $g$ in the forbidden interval plus a pair in
different children of $g$. Every full tape chooses one such $c$, forcing
equality at a required inequality. This finite structural certificate is
universal over base symbols, injections, correlated words, noise and motif
choices. It is not a capped solver or enumeration extrapolation.
An unavailable permitted-choice support is INVALID under the schema, rather
than a lawful zero distribution. UNKNOWN means no certificate was delivered;
it never means zero. This theorem decides every well-formed packet in scope,
while the three intentional reporting routes remain UNKNOWN.

The decision needs no exponential factor width. Precompute group bitmasks or
ancestry and inspect ancestor/descendant intervals: $O(F^2N+\sum_f|C_f|)$
elementary work for $N=9$, or $O(F^2N)$ bitmask tests, plus exact rational
arithmetic and certificate output. The simple corroboration implementation
loops over all permitted children and groups, costing
$O(F\sum_f|C_f|N)$, and deliberately enumerates the frozen retained domains.
Those exponential Cartesian-product costs belong to corroboration, not the
structural decision. Python and the written proof are trusted; this is not
proof-assistant certification.
These bounds are after WELL_FORMED validation; reading and validating literal
word/support entries adds their input size. Constructing an explicit full-tape
witness also costs its output size, including $M$ base symbols and every noise
event, even when coordinates/lengths have short integer encodings. Coordinate
comparisons and rational arithmetic carry their ordinary integer bit costs.

## Frozen geometries and honest replacement of impossible features

The proof before outcomes shows two requested shapes impossible: restoration
of an erased deeper split, and destruction of a pre-split equality by a legal
edit. Replacements were declared in PROTOCOL before the seal: successive
ancestor writes that erase the earlier writer while retaining split failure,
and gapped forks plus unequal terminal leaves preserving tested equalities.
Neither impossible shape is claimed as an observed successful fixture.
Here "erased edit" means its earlier contribution at a tested split cell, as
specified in the frozen control. Erasure of an edit's **entire block** is also
impossible: its first cell is at $t_f+1$, while every later overlapping edit
is below it in the tree and starts at least at $t_f+2$; sibling edits are
disjoint. This corollary is a scope clarification, not extra prospective
control credit or an added fixture.

A, B and B-zero are reused literally from committed812. New C is a three-level
binary chain at coordinates0/1/2. Its root destructive child covers both deeper
forks; its middle destructive child covers the last fork. Root and middle each
have one safe child out of two, while both deepest choices are safe: $Z=1/4$.
C-rootbad/C-middlebad each force a destructive choice; C-safe restricts both
ancestors to safe choices. C-correlated changes whole-word supports, including
a singleton root word, but has the same $Z=1/4$.

New D has forks at0/2. Block length1 cannot reach the deeper split, so Z=1;
block length2 reaches its endpoint and gives Z=1/2. D-bad and D-safe restrict
that root choice. D-terminal shortens body0 to3 while other unseparated
terminal bodies have length5; its shorter terminal LCP has no inequality test.
The deeper edit is restricted to the long singleton child so every interval
still fits. All expanded packets, literal word/child supports, local obligations
and analytic factors are frozen in PACKETS/DOMAIN/FIXTURES/MICRO_DOMAIN.

The retained nine-body assignment law enumerates only base coordinates which
can occur in tested pre-edit cells, **all whole** fork injections, and **all
whole** edit-child/word choices. Other base coordinates, noise and all motif
draws are summed to one by the proof. Potentially invisible entries in retained
tuples stay present with their real uniform mass. Canonical completion creates
a full tape for observation; its full-tape probability is **not** substituted
for the marginal assignment weight.

| Packet | Retained assignments | Accepted | Exact Z | Safe-child cylinder lower bound |
|---|---:|---:|---:|---:|
| A | 36 | 36 | 1 | 1/2 |
| B | 1,944 | 972 | 1/2 | 1/2 |
| B-zero | 972 | 0 | 0 | — |
| C-all | 2,048 | 512 | 1/4 | 1/8 |
| C-rootbad | 1,024 | 0 | 0 | — |
| C-middlebad | 1,024 | 0 | 0 | — |
| C-safe | 512 | 512 | 1 | 1/2 |
| C-correlated | 1,024 | 256 | 1/4 | 1/8 |
| D-short | 512 | 512 | 1 | 1/4 |
| D-boundary | 512 | 256 | 1/2 | 1/4 |
| D-bad | 256 | 0 | 0 | — |
| D-safe | 256 | 256 | 1 | 1/2 |
| D-terminal | 256 | 128 | 1/2 | 1/2 |
| Total counts, no pooled probability | **10,376** | **3,440** | — | — |

Every row's total retained mass is exactly1 and every assignment has its frozen
weight $1/N_{\rm row}$. Thus the displayed row count ratios equal row Z
**because of the weight-preserving marginal proof**, not because arbitrary
canonical-history frequencies are probabilities. There is no source-population
or packet-mixture interpretation of the pooled counts.

Nine complete positive packet witnesses pass the unchanged812 separate validator,
including legality and all36 exact LCPs. Example full-tape lower bounds are
19683/128000000000 for C-all, 19683/64000000000 for C-correlated, and1/93312 for
D-boundary. RESULT contains every complete tape, output and rational bound.
The four zero packets have the universal all-permitted-child certificates
described above. The17 reporting fixtures comprise9 POSITIVE,4 ZERO,3 UNKNOWN
(unassessed/cap/missing), and1 INVALID.

Two explicitly **local operator** micro-domains independently enumerate entire
tapes, including Bernoulli KEEP/replace weights and jointly selected edit words.
They are not claimed to be nine-body packets:

| Local domain | Complete tapes | Marginal assignments | Complete mass | Marginal mass | Exact Z, both sums |
|---|---:|---:|---:|---:|---:|
| M1:2 bodies,3 sites, binary fork, p=1/3 | 512 | 64 | 1 | 1 | 1 |
| M2:3 bodies,4 sites, nested forks, p=2/5 | 4,096 | 1,024 | 1 | 1 | 1/2 |

Their full and marginalized distributions on the tested prefix signatures agree
exactly, not only their total normalizers. Forward and separately written
backward implementations reproduce the rational sums and distribution hashes.
The unique frozen science domain is10,376 retained assignments plus4,608 full
local tapes; no expansion or favorable replacement occurred. Rehearsal, pilot
main, pilot backward, production and production rebuild each traverse the same
domain; there are51,880 retained-assignment visits,23,040 full local-tape visits
and5,440 marginal local visits over those five passes.

## Controls, sensitivity and independent reconstruction

[SEAL.json](../results/prefix_acceptance_normalizer_20261101/SEAL.json) pins25
files at09:19:23 UTC, before numerical outcomes. It includes protocol, literal
recipes,24 controls, forward projection, backward reconstruction, renderer/parser,
separate validator and runtime controller. All remain byte-identical after seal.
The initial recipe write was09:14:29. There were no pre-pilot repairs/reseals.
The missing pre-outcome Git commit is explicitly qualified above; local seal
chronology is not represented as Git chronology.

The integrated rehearsal completes before the timed pilot: actual packet ->
last-writer prefix factors -> weighted sum/certificate -> JSON decision ->
renderer/parser -> separate algebra/full-tape validator. All24 controls and17
fixtures pass. Controls isolate terminal boundary, inclusive interval endpoint,
an erased ancestor writer, an executed edit-before-injection order mutation,
duplicate injection, unsupported correlated-word hybrid, false independent
split factors, nonunit marginal mass, unavailable child support, illegal noise
replacement, output tampering, ZERO/UNKNOWN/cap/missing routes and report
status/weight/zero-certificate tampering. Tampered rows pass through JSON and
the lossless renderer/parser before rejection.

The C-all false-independence control multiplies split-avoidance marginals and
gets1/8 instead of1/4: one root choice controls two descendant splits, so those
events cannot be independently factored. The valid factorization is by whole
independent edit-child variables. The erased-writer control resolves body0/site2
to middle edit1, token0, value0, rather than root edit0's value1; acceptance stays
false. Moving edits before injections accepts an actually rejected B-zero tape.

Legal companions and no-change controls are separate: omitting pre-split equality
tests has no effect on legal tapes by the theorem; altered whole-word supports,
suffix copy order and legal noise p likewise preserve Z. Unsupported word hybrids
and repeated injection values are detected as **local tape-law faults**, with
no claim of normalizer sensitivity. Full-tape/output tampering separately exposes
violated equalities. These distinctions are retained in the final report labels.

The planted scientific fault changes the safe interval to
$t_g<t_f+b$, dropping its endpoint. Over the **exact frozen domain** it
misclassifies640 assignments:256 D-boundary,256 D-bad and128 D-terminal.
Faulty Z is1 for all three, versus correct1/2,0,1/2. The label
DETECTED_AT_FROZEN_DOMAIN and counts survive the final JSON/text/parser route.
No late control is credited as prospective sensitivity.

Cold main-module imports take0.025860 CPU seconds; the complete cold process
launches and bootstrap overhead are included in RUNTIME's inclusive totals.
Rehearsal takes8.372486, complete main domain
7.717001 and independent pilot rebuild17.594276. The factor-two pilot forecast,
including previous preparation and a20-CPU delivery reserve, is105.383465 seconds
against600. Pilot PASS authorizes production. No instrument-weak/too-slow stop,
failed production check, failed numerical attempt, domain shrinkage or repair
occurred. ATTEMPTS retains an empty failure/repair list; the separate delivery
chronology deviation remains visible in DELIVERY_INTEGRITY.

Production compares the theorem projection, explicit last-writer prefix factors
and separate literal812 forward observer on every retained assignment. The final
rebuild starts in empty generated storage, imports neither main engine, projected
evaluator, forward observer nor its enumerator, and uses a flat Cartesian product
with backward full-cell resolution. Shared literal schema, formats, control harness
and separate validator are trusted infrastructure. It reconstructs all semantic
objects and report bytes **before opening main RESULT**, then compares them.

All10,376 assignment-record bytes, semantic objects, pretty JSON and rendered
report bytes agree. The result JSON SHA256 is
837f916783c5e98cc8279ec69c8e3d0f009d1f1880d957c948c57d69051f565a;
the report SHA256 is
6e50a6cd2544edee2ce68691523fe49834df5e8e73cddabfb6791a297312051b.
This finite agreement corroborates the quantified theorem; it does not replace
its proof or authenticate historical parameters.

## Runtime and delivery

Start09:07:57 UTC; awake hard deadline12:07:57; science cutoff11:37:57 retained
30 minutes for delivery. Science/rebuild finish09:21:32.798 UTC. Clocks are
checked and checkpointed at every stage. Science, preparation, cold launches,
controllers and collected children total **60.691542 inclusive CPU seconds**.
Delivery CPU is recorded separately in DELIVERY_RUNTIME.jsonl and remains far
inside600. No sleep/power/event logs were inspected.

The absolute owner Python uses -I -S -B and the byte-identical unchanged754
bootstrap, non-login pipes, entry markers, faulthandler, disabled inherited alarms,
one serial worker and one-thread libraries. The own-handle SIGINT test exits23
and is collected before science. Every subsequent child, including both full
passes and the rebuild, is collected; no helper remains. No startup stall or
relaunch, process inventory, unrelated-process intervention, system/power change,
global install, game/Steam/login, external post or contact occurred.

Bulk ledgers are ignored and pinned with sizes, hashes and exact regeneration
instructions in BULK_MANIFEST/REPRODUCE. The mandated staged artifact-budget
check is run; no shared research-map build is run. Only owned files are committed
and pushed, with low-thread Git and automatic maintenance/gc disabled for the
commands. No other lane is written.

## Ranked unbuilt follow-ups

1. Build a rejection-free sampler for positive LPS812 packets by restricting each
   edit to its certified safe children; prove the exact conditional full-tape law
   and independently check tiny weighted cases. No output-probability shortcut.
2. Independently formalize the laminar last-writer proof and terminal exception
   in a small proof-checking model, including a complete schema implication audit.
3. Change only the law to permit body-dependent edit offsets; derive a bounded
   factor-elimination theorem, retaining whole edit words and injection tuples.
4. Change only the motif-start restriction to allow a declared prefix overlap;
   identify the first correlations that invalidate the present elimination.
5. Prove a schema-level safe-child availability criterion from tree geometry
   before choosing packet supports, with explicit impossible-support diagnostics.

None is started. Historical795 provenance and the mechanics/lowering audit and927
remain deferred; this is not another unchanged provenance retry.
