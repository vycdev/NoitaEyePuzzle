# SHAREDNAME1741 · Can one naming make the copy windows digit moves?

**No shared glyph naming fits the three tested groups**, conditional on the
literal-copy premises. All three give exact UNSAT on the 18 S3 windows, the
12-window step 1251 backbone, and the selected 26-run step 1267 repair.
No readable text appeared.

| Group | Individual Eye shapes fit | Plants accepted | Generic accepted | Shape nulls accepted | 18 / 12 / 26 joint |
|---|---:|---:|---:|---:|---|
| G2S · independent digit permutations, 432 actions | 17/18 | 10/10 | 0/10 | 0/10 | UNSAT / UNSAT / UNSAT |
| G3 · affine on the base-5 label set, 250 actions | 18/18 | 10/10 | 0/10 | 0/10 | UNSAT / UNSAT / UNSAT |
| Mod 125 · identity and reflection, 2 actions | 0/18 | 10/10 | 0/10 | 0/10 | UNSAT / UNSAT / UNSAT |

Each arrow joins two glyphs whose named sites must lie in the same group
orbit. Thus a connected arrow component occupies one orbit under any common
bijection. All three Eye branches contain an 81-glyph component. The largest
orbits are 27, 25 and 2, respectively. The 47, 6 and 2 element cycle types
also give individual-window proofs. In G2S, window 8 has a seven-vertex
open path and every element cycle has length at most six. In mod 125,
each window has an open path of at least three vertices. G3 passes all
individual shapes and fails the shared constraint. [Per-window shape counts](../results/sharedname_1741_20261124/SHAPES.json) · [Joint proofs](../results/sharedname_1741_20261124/EYE.json)

G2S has singleton core **8** (E4→W4). The deletion solver also proved
**15, 16** (both W4→E5) incompatible together. G3 has core **0, 4**
(E1→E2 and W1→E2), with a 30-glyph component. Mod 125 has singleton
core **0**. Each window of a two-window core fits alone. Removing any
one of the full 18 windows leaves all three arms UNSAT. The disjoint
window pairs **0, 4** and **5, 6** give independent certificates of this
robustness with components of 30 and 34 glyphs.

The closest earlier joint test used affine maps over the 83-element field.
The new groups preserve the truncated set of base-5 triples. Stage 0 replayed
step 1740's input receipt byte for byte, including the 18 arrow lists and 12
backbone IDs. All three supplied random-naming checks accepted their valid
maps and rejected a version with two targets exchanged.
[Stage 0](../results/sharedname_1741_20261124/STAGE0.json)

The pilots preserve the message coordinates and window overlaps, with 440
arrows per packet counted within windows. Plants use group-generated glyphs
and a supplied naming to check consistency. The ten generic packets use the
step 1740 30-symbol source and floor readers with uniform full moves. The
independent shape nulls retain each window's paths and cycles and draw separate
glyph names per window. Both controls use hidden naming. The generic acceptance
limit was 2/10 per arm. [Protocol](../results/sharedname_1741_20261124/PROTOCOL.json) · [Pilot](../results/sharedname_1741_20261124/PILOT.json)

The first Eye launch stopped before any solve. Step 1267 attaches an enclosing
closure map to each explicit repaired run. After a pushed replay correction,
the report-only branch used the 439 direct arrows from the 26 explicit runs.
Each is contained in the corresponding pinned closure map. The branch uses
the single selected two-cell repair. [Replay correction](../results/sharedname_1741_20261124/REPAIR_REPLAY.json)

The guarded worker reached 1,500 CPU seconds during optional G3 core
reduction. The resumed pass kept the six settled verdicts, verified a direct
G3 core and completed mod 125 with the same solver. Two auxiliary G2S
deletion calls were unresolved. All nine branch verdicts and all 54
single-window deletions from the full case are exact.
[Resume receipt](../results/sharedname_1741_20261124/CORE_RESUME.json)

The audit replayed 90 pilot arm decisions, checked 13,292 SAT-witness arrows,
and compared path packing against 11,985 exhaustive reduced cases. Start
was 20:00:54 UTC. The audit finished at 2,339.8 awake seconds under the
9,000-second cap. Recorded stages and audit used about 1,591 CPU seconds,
including the guard limit. Temporary task files were removed.
[Audit](../results/sharedname_1741_20261124/AUDIT.json) · [Clock](../results/sharedname_1741_20261124/CLOCK.jsonl)

**Lanes 1–2** can drop these three move groups from the corresponding
literal-copy branches, even with free glyph naming. The recovery gate still
applies to a future decoder. [Reproduction](../results/sharedname_1741_20261124/REPRODUCE.md)
