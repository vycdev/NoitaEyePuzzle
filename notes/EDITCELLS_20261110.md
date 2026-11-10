# EDITCELLS — step1267, lane3

**The exact necessary-closure minima are S3: 2 physical edit cells; U: 3.**
S3 has **940 optimal pairs, completely enumerated**. U enumeration is
**CAPPED at 5,000 triples**; its minimum 3 is proved, its full optimum list is not.
No readable Eye text appeared; no Eye decoder or puzzle-key fit ran.

| Fixed-background copy hypothesis | S3 | U |
|---|---:|---:|
| Candidate windows |18|29|
| Minimum edits; lower UNSAT bound |2;1|3;2|
| Selected edit cells `(body,pos)` |[[6, 70], [7, 83]]|[[4, 61], [6, 89], [7, 92]]|
| Independent copy equalities kept / full |250/252|346/349|
| Whole-window backbone equalities |228 (12 windows)|300 (16 windows)|
| Raw window-cell equalities kept / full |506/515|787/802|

Coordinates are zero-based, header stripped; bodies 6/7/8 are E4/W4/E5.
The pinned U is the 29-window union, not the 25-window discovery subset. The
252/349 counts are source-equality **rank increments over fixed background**,
not raw window offsets. Every S3 optimum keeps 250 and touches exactly two
of bodies 6–8; this is conditional geometry, not recovered changed letters.
The selected S3 branch maximizes retained rank, then pairs, raw window cells,
then lexicographic order. U uses that preference within its capped list only.

All candidate-window endpoints are optimization variables. An edited cell
removes every incident candidate equality, then every source equivalence,
implied run and aligned-state chart composition is rebuilt jointly. Background
opening/mask equalities remain fixed, even at selected cells. Each conflicting
primitive support is rebuilt before its physical-endpoint clause is posted.
The original 1251 checker and an independent flood-fill closure reproduce both
old 1257 witnesses with zero colliding rows. Six known-answer tiny contracts
match brute force including every optimum; 10 exact-copy C0nd plants have
minimum 0, and 10 shared-overlap 1–4-edit plants admit the planted optimum.
All 20 full-size controls are independently physically replayed (20,540 letters).
Negative supports replay independently; a second cardinality encoding and
one-worker CP-SAT confirm the lower bounds. [Proofs and full branches](../results/editcells_1267_20261110/REPAIRED_CONTRACT.json),
[model scope](../results/editcells_1267_20261110/LAW.md).

**Placement is unpowered; p is not computed.** Before location controls the
six statistics, tie policy and 20-per-arm-per-language pilot were frozen:
end proximity, distinct bodies, absolute offset spread, all in bodies 6–8, shared-opening
distance and same-offset concentration. Controls use two fresh-downloaded
public EN/FI plays, the same geometry and C0nd keys, with the Eye minimum count
of uniformly drawn eligible or boundary-trim edits. Fixed-background endpoints
are excluded from physical control mutations; no detection resampling occurs.
All 160 pilot optimizations finish exactly, but no statistic classifies at least
8/10 heldout packets in each arm and language in either layout. Therefore the
500-per-arm main is stopped by its power rule; no Bonferroni placement or claim
of random/concentrated actual blanks follows. [Frozen plan](../results/editcells_1267_20261110/PLACEMENT_PLAN.json),
[pilot counts](../results/editcells_1267_20261110/PLACEMENT_PILOT.json).

The machine hand-off lists every S3 optimum, the capped U list, and a full
jointly checked branch per layout: explicit runs, implied runs, partial maps,
fixed background and retained equalities. These are **necessary-only source
hypotheses**. Choose one branch; never combine their punctures, assume commuting
maps, authenticate a literal copy, or infer a complete legal key from survival.
The original 98% plus proven-equivalence recovery gate is unchanged and earns 0 credit.

A 24-hour, at-most-2-worker long-job request follows commit/push to finish U
enumeration; the program actually uses one worker. An own-child interruption
test preserves 5,000→5755→6057 completed sets across restart,
without duplicates, with atomic checkpoint/progress files. The extra test sets
stay ignored and are not silently substituted for the frozen 5,000-set hand-off.
Start 2026-11-10T17:56:52Z; all elapsed UTC charged against the 3-hour awake cap.
Owned bulk/cache stays local; historical pins and other-lane files are preserved.
[Reproduction](../results/editcells_1267_20261110/REPRODUCE.md).

NEXT: Add the 940 guarded S3 repair branches to a fresh synthetic solver benchmark and measure recovery gain.
