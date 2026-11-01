# Restricted permutation-frame completion — step828, lane2

**RESTRICTED_FRAME_COMPLETION_COMPLETE.** Exact restricted counts, feasibility,
minimum-rank witnesses and zero certificates passed the complete synthetic tiny
domain,12 literal N83 single-frame recipes and4 supplied-context pairs. No
readable Eye text appeared or was sought. No Eye input was read, hashed,
reconstructed or fitted; no actual source bits, family points or recovery credit
are claimed. There is one workload-accounting erratum, detailed below; no frozen
scientific source or outcome was repaired.

Start **2026-11-01T12:57:05Z**, proof/algorithm/domain Git freeze **13:03:52Z**,
controls complete13:04:08Z, cold pilot comparison13:04:28Z, prospective budget gate
13:05:42Z, validation seal13:06:07Z, empty rebuild seal13:06:11Z and comparison
13:06:17Z. The3hour hard deadline is15:57:05Z; science stopped well before the
15:27:05Z cutoff reserving final30minutes. Every stage has UTC checkpoints.
[Original freeze](../results/restricted_frame_completion_20261101/ORIGINAL_FREEZE_COMMIT.txt)
is `babf62c9b245bb5d04eee4e6892f8e9112c356b5`; its raw commit object and source
blob/size/SHA256 pins preserve provenance through rebasing. No827/829 dependency
or ignored historical input was used.

The PF convention comes directly from marathon44's definition: lexicographic
permutations of0..N-1 with first relative coordinate nonzero, C=(N-1)(N-1)!,
k=floor(log2 C), retained ranks0..T-1 for T=2^k. Add the supplied entering
coordinate modulo N and apply the supplied global naming; carry the actual final
coordinate. At83, k=413. This run does not change the413bits/83labels rate,
external framing, global naming, reset or context costs. Step822 remains
**PILOT_TOO_SLOW**, and826's independently validated **BROAD** inventory test
remains a different, necessary-only test.

Normalize the literal crop and optional final physical label into fixed relative
slots. Conflicting slots, repeated fixed coordinates, illegal ranges and a fixed
first0 yield exact zero. The smallest legal completion is constructed greedily,
reserving every future fixed value and excluding0 at the first slot. Each greedy
choice leaves a bijection of free values and slots, so the resulting permutation
is lexicographically minimal. Restricted feasibility is exactly whether its
rank is below T. This proves a witness/zero criterion independently of counting.

For exact supported count, let b be permutation T-1. At each position i, while
the equal prefix b[0:i] remains possible, count q_i legal values smaller than
b_i that avoid used/future-fixed values and obey the current slot. If f_i slots
strictly after i are free, that branch contributes q_i*f_i!. Add one if b itself
satisfies all constraints. Unique first difference makes these branches disjoint
and exhaustive. No native permutation list or retained-rank list is traversed.
The zero certificate is either a local constraint contradiction or the minimum
broad completion with rank>=T. The count is a single integer, not an enumeration
of its potentially enormous support.

[Prospective proof and complexity](../results/restricted_frame_completion_20261101/PROOFS.md)
give O(N^2) primary and O(N^3) independent interval-counter array work. With
B=Theta(N log N) bits, schoolbook arithmetic gives a conservative polynomial
O(N^2 B^2) bit bound; repeated factorial construction is covered by its small
factor multiplications (O(B log N) each). Space is O(NB) bits for the primary
bound and O(NB+N^2 log N) for the recursive independent bound. The decimal count
costs O(B) output characters and one physical witness O(N log N) bits; retaining
all catalogue JSON is additional bulk storage. Feasibility alone does not imply
the exact count, and listing all supported permutations would have a separate,
potentially factorial output cost.

The independent native implementation works in the FULL permutation order:
admissible ranks shift by (N-1)!, and it intersects prefix intervals against the
exclusive threshold (N-1)!+T. Whole intervals are counted by fixed-slot factorials;
only one threshold-straddling interval per depth recurses. Its rank checker uses
inversion counts, and unrank uses the full factoradic order. The primary uses
the admissible-first-coordinate order and an inclusive upper-bound sum. The
physical schema, recipe generator and formatting are shared; the two arithmetic
algorithms and literal tiny enumerator are distinct implementations by one author,
not independent human review.

All entering coordinates for intersected frames are supplied. Frame j is anchored
to the physical name of supplied p_(j+1) BEFORE counts are multiplied. Existing
anchor/crop conflicts give zero. Every accepted combined witness checks its carry
and boundary inequality. Independent choices of unconstrained edges never supply
missing entering state. With these explicit anchors, products count the remaining
independent frame choices exactly; the product integer may require F*B bits.

The [frozen protocol](../results/restricted_frame_completion_20261101/PROTOCOL.md)
retains every crop start, every length0..N, every distinct-slot literal assignment,
and both no final anchor and every possible final anchor. Empty crop positions
are distinct. The independent precheck confirmed
(N+1)*sum_l (N-l+1)*N!/(N-l)! =124,645,3906. Translation covariance supplies the
other entering coordinates without multiplying the exhaustive catalogues.

|Complete single-frame domain|Queries/catalogue|Supported|Exact zero|Sum of supported counts|
|---|---:|---:|---:|---:|
|N3|124|59|65|80|
|N4|645|247|398|480|
|N5|3906|1050|2856|2688|
|Total|4675|1356|3319|3248|

The literal enumerator independently visits all150 permutations across N3/4/5,
filters the118 admissible permutations, and keeps the first4/16/64 respectively.
It includes unused ranks rather than enumerating only retained ones. Every tiny
query, including all zeros, agrees exactly on all four catalogues. Eight separate
bad-boundary/context/label/repeat/double/first-zero/last-slot-conflict fixtures
also reject on every catalogue.

There are **12/12 independently supported native single-frame count claims**,
with10 supported and2 zero, and **4/4 independently supported pair count claims**,
with2 supported and2 zero. None is left UNVALIDATED or UNKNOWN. Complete frames
at ranks0,1,T-1 have count1; complete frames at T and C-1 have count0 despite broad
inventory count1. Empty, prefix, suffix, internal and last-anchor cases use only
the prospective ranks0,1,T-1,T,C-1. The unanchored empty native frame has count
2^413. All remaining exact native integers and minimum-rank certificates are in
[the compact rebuild receipt](../results/restricted_frame_completion_20261101/REBUILD.json).
These16 literal recipes are not exhaustive native coverage or population power.

Before pilot, the full physical-input/normalization/count/witness/verdict/report/
parser/independent-consumer chain detected **12/12 faults**: wrong first domain,
rank-T off-by-one, rank-order change, dropped anchor, dropped crop slot, unchecked
carry, broad promoted to restricted, omitted zero, cap as exact, suppressed
discrepancy, altered report and altered count. Mutated files were re-sealed, so
stale hashes did not supply detections. Legal coordinate translation and global
naming were **NO_CHANGE**. Interruption forwarding terminated only its own child
and collected it before replacement. This is algebraic planted-effect sensitivity,
not family/population power. [Controls](../results/restricted_frame_completion_20261101/CONTROLS.json)
and the runtime receipt retain all routes.

Cold pilot A/B used the ENTIRE domain and separated retained from unused full
ranks. The prospective factor-two forecast was **301.766334CPU seconds<600**,
including the frozen preparation/delivery allowance. Validation A and independent
rebuild B repeated the same domain into previously absent storage. B sealed its
complete semantic/decision/report objects before the comparison opened A outputs.
All four catalogues match exactly: **1,390,672 semantic bytes+410,275 decision
bytes+410,300 report bytes=2,211,247 bytes** per catalogue, excluding the seal.
Every accepted witness independently ranks/unranks and exactly re-encrypts its
physical crop and anchor. There are **8,250 witness checks** including comparison
and controls;1372 per complete catalogue includes accepted components of rejected
pairs. No capped, missing or failed scientific case exists; no pre-pilot repair
or post-pilot scientific modification occurred.

Work accounting needs one explicit correction to the prospective charge. The
frozen control ID `TRANSLATION` starts with T, which invokes the literal tiny
enumerator on that existing control input in BOTH implementations:2 extra oracle
calls. The missing-zero mutation serializes23 rather than24 rows:1 fewer report
row. Thus4complete tiny catalogues still contribute exactly18,700 queries, while
all literal enumerator calls total18,702; physical single-frame solver calls total
18,872. The inclusive solver/oracle/additional-control-report charge is
**37,887**, one above the frozen37,886 accounting forecast and far below100,000.
This accounting erratum changes no recipe, scientific result, threshold or cap;
the frozen sources and original forecast are preserved.
[Work accounting](../results/restricted_frame_completion_20261101/WORK_ACCOUNTING.json).

Nine serial own workers were collected, including the expected interruption;
there were0worker descendants,0startup stalls and0relaunches. Measured supervised
CPU is **7.343961s**. The final [runtime receipt](../results/restricted_frame_completion_20261101/RUNTIME_SUMMARY.json)
adds measured administration plus120s non-supervised preparation/delivery allowance
and2s per launch, remaining below150 conservatively charged CPU seconds at the
delivery checkpoint. All libraries were pinned to one thread; no helper remains.
One initial historical-file read used a nonexistent filename and was corrected by
scoped filename discovery before any science; it is recorded in START.json.

Bulk stays ignored with a [size/hash manifest](../results/restricted_frame_completion_20261101/GENERATED_MANIFEST.json)
and [regeneration instructions](../results/restricted_frame_completion_20261101/REPRODUCE.md).
Only this note, task results and pending828 are owned. Shared ledger/README/map/
AGENTS and historical/other-clone paths remain untouched. Both the actual staged
delivery and a separate staged view including the original freeze pass artifact
checking; the latter covers27results files/108,796new bytes, largest13,911bytes.
There was no game/Steam/login, private fixture,
historical answer, package installation/download, contact/external research post,
unrelated-process action, system/power change or event-log audit. The98%-plus-
proven-equivalence gate is unchanged and unused. Supplied phase/context and global
naming remain unknown-model costs; a single all-distinct frame cannot establish
source equality. There is no new Eye prediction/test or natural-source probability.

Ranked unbuilt follow-ups, none started:

1. Derive exact restricted completion with a missing entering coordinate, retaining
   carry correlations and the global naming cost instead of multiplying edge counts.
2. Classify multi-frame retained-rank sequences with the same global equality
   partition, separating source ambiguity from coordinate naming.
3. Prove minimal rank-threshold rejection certificates for cropped frames and
   independently validate certificate minimality on complete tiny domains.
4. Develop a polynomial prefix-interval count for fixed neighboring physical
   context across several frames with all contexts explicitly supplied.
5. Analyze exactly which crop/last-anchor constraints remove the unused-rank region,
   without introducing a natural-source prior or an Eye test.
6. Specify a future prospective framing prediction with explicit external reset,
   source and naming provenance; run no actual-input experiment here.
