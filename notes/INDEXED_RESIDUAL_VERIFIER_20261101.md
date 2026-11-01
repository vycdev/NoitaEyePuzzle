# Indexed residual-run verifier — step807, lane3

**CONTROL_ORDER_MISSED.** A complete known-byte indexed validator and its bound
are proved; all frozen outputs independently agree. The control audit found that
the pre-pilot omission mutant also removed a retained forced classification, and
the left-extension mutant fell below threshold. Those confounded tests did not
isolate the required faults. Corrected supplementary tests reject, and the overall
qualification remains CONTROL_ORDER_MISSED. No readable Eye text appeared; no Eye
bytes were read or hashed, and no recovery credit is claimed.

The theorem covers the full known-byte validator. It removes804's explicit Q
scan from literal discovery AND provenance/context/forced-edge discovery. It does
not assert a universal subquadratic algorithm or O(K). [Specification](../results/indexed_residual_verifier_20261101/SPECIFICATION.md)
contains the enumeration, context and contraction proofs and prospective domain.

## Exact theorem and costs

Let P be total positions, B bodies, n=P+B indexed symbols including distinct
nonmatching separators, K qualifying maximal runs, E retained position edges,
V all forced blocks including isolates, and H labelled non-F links with original
position endpoints. A is encoded input size, W clipped written characters, Z
encoded output size, N=P+K+E+V+H, and U=E+sK untrimmed qualifying-run positions.
C counts actual cross-body occurrence pairs sharing T=L+s prefix bytes, including
zero-offset and left-extendible pairs. Body grouping skips same-body products;
short matches never become candidates. C0 counts enumerated zero-offset pairs.

The deterministic comparison/word-RAM bound is

    O(A log(A+2)+W+n log²(n+2)+C+U+N log(N+2)+Z).

Conservative storage is O(A+n log(n+2)+U+N+Z); candidate pairs are streamed.
Prefix-doubling comparison sorting costs n log² n, Kasai LCP is linear, and
sparse RMQ construction costs n log n. Each threshold bucket is grouped by body;
every visited body-group pair emits at least one of the C candidates. The left
byte test removes nonmaximal starts and LCP establishes right maximality without
crossing a separator. Unique original endpoint pairs prove soundness, completeness
and no duplicates for every positive/negative nonzero offset, including repetitive,
overlapping and empty-body inputs. Thresholding precedes trim from the ORIGINAL
left endpoint. No zero-offset edges enter the graph.

Every same-donor/equal-column segment is literal equality after authenticated
last-write reconstruction. Every forced or eligible context segment therefore
lies in a qualifying literal run. Scanning only U positions finds all such segments
in at most2U provenance tests. Alpha/beta come directly from the containing run;
the retained intersection is [max(segment start,run start+s),segment end).
Unknown tokens remain U; matching bytes never supply missing provenance. Forced
segments retain their own trim origin. All expanded endpoints, categories,
partitions, weights, loops/parallel incidences and singleton blocks are output.
Contraction paths lift/project exactly, proving the full weighted incidence
identity. M uses separate strict-overlap interval support, preserving804 semantics.

The candidate cost is discharged further by the exact identity

    C-C0 = sum(ell-T+1) = E-(L-1)K,
    C0 <= sum(i<j) min(n_i,n_j) <= (B-1)P/2.

Thus fixed B,s give O(A log A+W+n log² n+N log N+Z); variable B,s retain C0 and
U explicitly. No C term is silently renamed K. On two length-m bodies A^m/B^m
at fixed L,s, C=K=E=0, Q=m²-m, and singleton output has O(P log P) bytes: the
full proved bound is strictly o(Q). All-equal bodies expose quadratic C and E;
the expanded graph/output already requires quadratic work. This is a theorem
about a parameterized algorithm, separately from observed runtime. The slow
independent oracle still pays window/reverse-write/context-rescan costs and is
not included in the indexed validator bound. The optional withheld-byte completion
bounds from804 are not recomputed or claimed indexed here; UNKNOWN provenance
in this task leaves all literal bytes supplied. No source census is forecast.

## Controls, freeze and qualification

The final pre-pilot rehearsal exercised 19 fixtures,
17 rejected serialized mutants, a duplicate-key
parser test, 512 finalizer states and seven branches.
It included separator, zero-offset,23/24 and26/27 trim3 boundaries, matching and
unequal overwrite, unknown provenance, dropped isolate/link/weight/endpoint and
count loss. Supplied matched CONTEXT_SHORT/BREAK and SHARED_TWO/COORDINATE_BREAK
controls retain identical geometry: context M1 versus0 and largest4 versus2.
They demonstrate sensitivity, not population power.

Before the pilot, the draft bucket loop was strengthened to group by body; an
earlier proof and freeze are preserved in generated/development_v1. The entire
same-domain rehearsal was rerun and resealed, with actual comparison counters
added before the pilot. No failed scientific output or domain size was regraded.
The final frozen code is preserved byte-for-byte.

The later audit identified the two confounded controls described above. A fully
coherent residual omission now preserves all retained F runs, classifications,
partitions and weights: subset R/J/M/largest6/3/1/2 versus full14/7/2/2. It rejects
through JSON, consumer, finalizer, renderer and parser. An equal EFG interval of
length3 with matching preceding D also rejects, isolating left maximality without
falling below threshold. Original mutants and all original results remain stored.
The corrected checks were late; [CONTROL_ORDER_AUDIT.json](../results/indexed_residual_verifier_20261101/CONTROL_ORDER_AUDIT.json)
records this and propagates CONTROL_ORDER_MISSED through the actual report chain.
Valid listed intervals still certify only lower R/largest; no upper or exact
complete-graph claim follows from a subset, and J/M are only subset metrics.

## Frozen validation and independent empty rebuild

No sources were drawn. The inputs were exactly16 supplied801 natives and12 frozen
scaling cases k1/2/4/8/16/32 at L24,s0/3, authenticated through804's manifests.
All28 match the separate oracle in every run, context, category edge, forced
partition, isolate, incidence endpoint, expanded component, weight and count.
Native outputs also match the supplied801 certificates. The two UNKNOWN_RESIDUAL
metadata rows remain incomplete; their known-byte literal graphs are exact.
Overwrite append-only and periodic no24 limitations remain historical boundaries.

The complete binary instrument domain has63 strings of lengths0..5,3969 ordered
body pairs and six settings: **23814 evaluations**. The independent rebuild agrees
on the complete semantic stream. This is a complete tiny domain, not a population
sample. Main totals are K=33224,E=53608,
C=57514. Four deterministic adversarial shapes at m48/192 and
s0/3 add16 cases, including long equal strings and many subthreshold matches.

The empty rebuild invokes a distinct T-window enumeration, reverse-write
reconstruction, set expansion and BFS traversal, with zero index invocations.
It agrees on all28 supplied,16 adversarial and23814 binary outputs and reproduces
the rendered table byte-for-byte. Aggregate hashes retain full semantic equality;
bulk certificates and independently reconstructed semantic cores stay ignored.

|case|K|E|C|R|J|M|largest|metadata|
|---|---:|---:|---:|---:|---:|---:|---:|---|
|CONTEXT_SHORT_s0|1|27|7|54|27|1|2|complete|
|CONTEXT_SHORT_s3|1|24|1|48|24|1|2|complete|
|CONTEXT_BREAK_s0|0|0|3|0|0|0|0|complete|
|CONTEXT_BREAK_s3|0|0|0|0|0|0|0|complete|
|SHARED_TWO_s0|6|162|27|108|27|6|4|complete|
|SHARED_TWO_s3|6|144|6|96|24|6|4|complete|
|COORDINATE_BREAK_s0|2|54|11|108|54|2|2|complete|
|COORDINATE_BREAK_s3|2|48|2|96|48|2|2|complete|
|CLIPPED_CONTEXT_s0|1|27|7|54|27|1|2|complete|
|CLIPPED_CONTEXT_s3|1|24|1|48|24|1|2|complete|
|OVERWRITE_CONTEXT_s0|1|27|7|54|27|1|2|complete|
|OVERWRITE_CONTEXT_s3|1|24|1|48|24|1|2|complete|
|PERIODIC_BOUNDARY_s0|32|1013|292|80|1|32|80|complete|
|PERIODIC_BOUNDARY_s3|26|785|196|74|1|26|74|complete|
|UNKNOWN_RESIDUAL_s0|1|27|7|54|27|1|2|incomplete|
|UNKNOWN_RESIDUAL_s3|1|24|1|48|24|1|2|incomplete|
|k_1_s0|1|26|3|52|26|1|2|complete|
|k_1_s3|1|26|3|52|26|1|2|complete|
|k_2_s0|3|104|35|104|26|3|4|complete|
|k_2_s3|3|107|38|110|29|3|4|complete|
|k_4_s0|7|416|255|208|26|7|8|complete|
|k_4_s3|7|443|282|226|29|7|8|complete|
|k_8_s0|15|1664|1319|416|26|15|16|complete|
|k_8_s3|15|1811|1466|458|29|15|16|complete|
|k_16_s0|31|6656|5943|832|26|31|32|complete|
|k_16_s3|31|7331|6618|922|29|31|32|complete|
|k_32_s0|63|26624|25175|1664|26|63|64|complete|
|k_32_s3|63|29507|28058|1850|29|63|64|complete|


## Instrumented costs and runtime

Across44 supplied/adversarial cases: Q=9,818,271, n=27,442,
C=126,990, K=1,078, E=151,357, V=23,933,
H=148,052, U=152,947, Z=5,932,181 JSON bytes.
The index makes 456,925 actual rank-key ordering calls,
208,634 rank equality tests,
36,480 occurrence-key ordering calls,
54,112 LCP symbol comparisons and
125,807 preceding-byte comparisons. It makes
1,078 RMQ queries and 153,079 local
provenance tests. It skips 555,421 same-body pairs
arithmetically; C0=427. Every counter identity
and per-case loop bound is checked. See COUNTERS.json and ADVERSARIAL_TABLE.md.

Pilot k1/2, m48 adversarial representatives and384 fixed binary units agreed
with the oracle and rejected omission/separator/boundary/graph faults. A real
cold process used 0.137479 CPU seconds. The factor2 forecast was
486.440022 total CPU seconds, including60 before doubling for
delivery; the frozen600-second gate passed without resizing. The forecast was
conservative. These measured chain times include the independent oracle and do
not measure a speed ratio against804. Main used 32.586200 inclusive CPU
seconds; independent rebuild 14.540900; all completed scientific workers,
including repeated development rehearsals and supplemental audit, used
58.445863 CPU seconds. The timer and wait4 receipt count user+system seconds in
correct units. Delivery/final bookkeeping receipts are separately emitted.

Start07:27:00UTC, hard end10:27:00UTC, reserve09:57:00UTC. Stage clocks/checkpoints
are in CHECKPOINTS.jsonl. Each childless worker ran serially via unchanged754
absolute Python -I -S -B bootstrap, entry marker/faulthandler, non-login pipes,
task-local temp/cache and one-thread libraries. Own-handle interruption forwarding
and wait4 collection passed before pilot. All completed children were collected;
there were no stalls, caps, replacements or process inventories. No global
settings/software changes, game/Steam/login, private fixture/historical answer,
natural books, contact, external research post or other-process intervention.

## Preservation and five ranked unbuilt ideas

All inherited input/code pins and final frozen807 pins remain unchanged. Shared
IDEAS/README/AGENTS/map and other pending handoffs are untouched. Historical781
FAILED_CONTROL,793 CONTROL_ORDER_MISSED,796 FAILED_CONTROL and798 PILOT_TOO_SLOW
remain unchanged; production0/9652 and0/4096 remain UNKNOWN. No798 census,
family points, recovered bits, key fit, actual-message run or recovery gate is
authorized. Artifacts and reproduction instructions are task-local; hashes/sizes
and regeneration commands cover ignored bulk outputs.

These ideas are proposals only, ranked by practical value; none was started.

1. Independently reimplement this fixed-domain validator with a prospectively
   isolated coherent omission/left-maximality rehearsal, then repeat the same
   supplied cases.25min, plausibility.95, priority60*.95/25=2.28.
2. Replace prefix doubling/sparse RMQ with a linear-space suffix-tree or enhanced
   array implementation and prove the exact emitted/candidate costs.45min,.80,1.07.
3. Prove an island-intersection sweep that replaces U=E+sK provenance visits with
   emitted interval incidences when s is an unbounded input.45min,.75,1.00.
4. Characterize compressed interval/incidence output that preserves endpoint
   multiplicities and exact M without expanding quadratic E.60min,.65,.65.
5. Characterize jointly realizable unknown-byte completion graphs while retaining
   the existing no24 and protected-opening conditions.75min,.60,.48.

NEXT: Independently repeat the indexed validator on the same frozen synthetic domain with coherent omission and eligible left-maximality controls isolated before the pilot.
