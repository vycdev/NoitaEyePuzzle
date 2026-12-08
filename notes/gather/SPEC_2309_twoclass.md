# Specification: the panel's two-class test — is the closure void, and what would a run on the aligned pairs be?

Lane 3, step 2309. Clock: `date -u` start **2026-12-08 11:04:52 UTC**; close recorded at the foot.
**Record-only.** No network fetch, no test, no formula evaluated, no arithmetic at 83, 1,027, the
window lengths or the panel counts, no research code written or run, no Eye input read or hashed.
The only repository script executed was the mandated artifact-budget gate
(`scripts/check_artifact_budget.py`, metadata only), after the record was written; no research,
solver or verification tool was run.
Counts: **0 new sources, 0 information items, 2 ideas** (I2309-1, I2309-2).
The commit read at the start was `a83ee1bac2a96b37e2ff9f74c1f184d3727a780e` ("Step 2307 continuation 4").
Receipts: `results/gather_2309_20261208/` (`graph_compare.tsv`, `units_2309.tsv`, `spec.tsv`,
`rank_repair.tsv`).

Read: `notes/gather/SYNTHESIS_windows_sets.md` (M14, M15, M18, C1–C13, L7, L12 and the ranked
prose), `notes/gather/AUDIT_2306_counts.md` and its four receipts, the `notes/IDEAS.md` rows named
below, `notes/EYE_FACTS.md` facts 9, 34, 43, 46, 57, 71, 151, 176 and 187, and the journal's strike
and result entries for steps 767–770, 1058, 1248, 2228, 2230 and 2306. The planner's journal lines
for 2228 and 2230 are not stored as a separate file in this clone; their verdicts and deciding
entries survive in the 2306 audit's table, which is what is quoted here. Nothing was opened from
`scratch/`, no private fixture or historical answer was read or hashed, and no file belonging to
lane 1 or to a running step was edited or cited.

Two committed files outside the named list were opened read-only, only to name the arm inputs and
the C07 edge rule that the C07 row does not print: the C07 lines of
`scripts/rapid_fire_marathon_2_20261025.py` and the window header of
`results/fixsize_2041_20261128/STAGE0.json`. Neither is an Eye input, and neither was executed.

## Answer

The two statements in step 2306 can both be true because they are about different things. The
closure sentence is false: the 2306 audit records the 2228 strike's reason as "two-class test = C07,
already run", but C07 ran on the **within-record adjacency graph**, where two labels are joined when
they occur consecutively in a body, while I2228-3 asks about the **cross-window aligned-pair graph**,
where two labels are joined when they sit at the two ends of one of the 246 copy alignments. The
vertex set is the same (the 83 labels); the edge rule, the unit and the quantifier are not. So the
2228 and 2230 strikes do not close the panel test, and 2306's caveat is correct: the panel two-class
question is **open and unrun**. 2306's headline "no accepted support left" is true of *support
rows for the label-colouring predicate*, not of the question; one accepted row on the same 246 pairs
does exist — `I2298-4`, a window-phase equality system with windows as vertices, recorded in the
fifth session below — and it is unrun.

The record also contains no odd cycle on the aligned-pair graph. What it prints are triangles and a
square on other graphs: fact 9's four triangles and three four-cycles are in the window-coordinate
closure graph; facts 34 and 71's square is a four-arrow commuting square of move maps; fact 16's
"38→8 and 62→8" is a functional collision, not an odd cycle; fact 151's 240 cycles are return
cycles on the lag-two rails. C07's odd cycles are adjacency triangles. The aligned-pair graph's
cycle structure is simply not recorded.

There is a second specification defect, found while writing the test: the 246 pairs carry signed
clock offsets of both parities (fact 176 prints them), so a two-face state machine does **not** force
one uniform cross-class relation on every pair. It forces χ(a) ≠ χ(b) at odd offsets and χ(a) = χ(b)
at even offsets. I2228-3's uniform "every aligned map sends one class to the other" is therefore the
right test for a class-swapping **label inventory**, not for the two-face machine; the two-face
machine needs a parity-constrained (signed) 2-colouring. The specification below keeps both
predicates separate and evaluates neither.

## Five-line summary

1. **What was done:** compared C07's graph with I2228-3's and I2230-2's predicates on the same 83
   labels, searched the accepted record for an odd cycle on the aligned-pair graph, and wrote the
   panel test in full without evaluating it.
2. **What the record says:** C07 is the c1/body16 adjacency graph (odd cycles [1,66,18,1] and
   [8,81,15,8]); I2228-3 is the 246-pair relabelling graph; I2230-2 is a third, statistical
   predicate on the same pair list. Same vertex set, three different edge rules.
3. **The verdict:** different graphs, so the 2228/2230 closure does not stand and 2306's caveat is
   right; no accepted odd cycle exists on the aligned-pair graph, so the panel test is open and
   unrun.
4. **The specification:** a signed two-colouring (uniform-cross arm, parity arm, equality arm) with
   a planted two-colourable pilot and a matched shuffle null; only the 246 arm is runnable from the
   printed record, the 250 arm is a same-class constraint set, and the 336 arm is a scoring ledger
   with no printed pair list.
5. **What lane 1 must decide:** whether to reinstate I2228-3's evidence or open a new panel row, and
   to fix I2230-2's pointer, which is wrong twice (C07 is adjacency; I2230-2's own predicate is not
   I2228-3's).

## Stage 1 — graph identification

**Verdict, written before stage 2: DIFFERENT GRAPHS.** The closure does not stand. C07 and I2228-3
share the vertex set (the 83 labels) and nothing else; the edge rule, the frame, the unit and the
predicate differ. The 2228 strike's stated reason, as the 2306 audit records it ("two-class test =
C07, already run"; the synthesis glosses it "struck at 2228 as already covered by the C07
two-colouring"), is therefore a category error; the 2230 strike inherits it, and 2306's caveat ("the
row that closed the two-class test as 'already covered' points at a run on a different graph") is
correct. The panel test is open and unrun.

### C07, quoted

The row (`notes/IDEAS.md`, the 2026-10-25 rapid-fire table, and its fuller copy in
`notes/RAPID_FIRE_MARATHON_2_20261025.md`) says, verbatim:

> I'd test a two-sided state machine: every emission crosses between two disjoint faces, with 41
> states on one face and 42 on the other.

and, as its test and result:

> BFS two-colouring of c1/body16 transition graph; odd-cycle witness. Alternating83-label and
> triangle controls.

> **NOTHING**: 2 frames;0 bipartite graphs;odd-cycle lengths [3, 3].

The row prints no vertex set. The step's committed script supplies the operative definition, quoted
here from `scripts/rapid_fire_marathon_2_20261025.py`:

```
def bipartite(vectors):
    g=collections.defaultdict(set)
    for v in vectors:
        for a,b in zip(v,v[1:]):g[a].add(b);g[b].add(a)
...
rows=[{'frame':f,'bipartite':bipartite([v[f:] for v in eye()])[0],
       'odd_cycle':bipartite([v[f:] for v in eye()])[1]} for f in [1,16]]
```

`eye()` returns the nine messages' label sequences. So C07's graph is: **V** = the labels incident to
at least one within-body adjacency in the nine bodies (isolated labels have no edge and are not
vertices); **E** = the unordered pair of each two consecutive labels within a body, after dropping
1 leading character (`frame 1`, c1) or 16 (`frame 16`, body16), pooled over all nine bodies; one
undirected graph per frame. The receipt's witnesses are `[1,66,18,1]` (frame 1) and `[8,81,15,8]`
(frame 16). An edge is an adjacency event inside one record.

### I2228-3, quoted

The row (`notes/IDEAS.md`, id `I2228-3`, folded from the 2228 pending file) says, verbatim:

> A reciprocal or small-coordinate state alphabet (Porta-type pairing, bipartite coordinates) forces
> a two-class partition of the 83 labels that every aligned window map preserves, as the worked
> isolog produced ADFGLNORTX versus BCHKLMPSVZ.

**Wording defect, recorded before using the row.** The IDEAS copy says "preserves"; the gather row
from which it was folded says "with every aligned window map **sending one class to the other**"
(`GATHER_2228.md`, row `I2228-3`). The row's own prediction — "No 2-colouring satisfies all 246
aligned pairs" — is non-vacuous only under the swap reading: if every map *preserves* class, the
constant colouring satisfies all pairs and the prediction is trivially false. The isolog's two
alphabets are a row-coordinate class and a column-coordinate class, and a digraph moves one to the
other, so the swap reading is also the one the isolog supports. The nearest *historical colour*
device (`F2284-16`, the 1174 devise read by composing words from same-colour letters) is the
opposite, a preserve rule; the choice is therefore recorded rather than resolved (fifth session,
item 49). This specification uses uniform-cross (swap) as the operative predicate and records the
wording defect for lane 1 (see the pending recommendation).

> No 2-colouring satisfies all 246 aligned pairs unless the generator has such a pairing; if one
> exists it is unique up to the swap.

Cost column, verbatim: `1.5 h`. The gather row adds the operative recipe: "Enumerate 2-colourings
against the published alignments with a bipartite check, using known-copy positives and count-matched
shuffles."

### I2230-2, quoted

The second struck row (`notes/IDEAS.md`, id `I2230-2`; its own print reads "| I2230-2 · Two-class adjacency |") says, verbatim:

> The founding trick and later checks are "same type consecutive"; a two-colour deck predicts a
> bipartition of the alphabet respected by every aligned window

> No two-class assignment fits all 18 windows' repeated-label positions better than count-matched
> shuffles

> Bipartite check over the published aligned pairs, with known-copy positives

This is not I2228-3's predicate: it is a **statistical comparison** ("better than count-matched
shuffles") over "repeated-label positions", it says "respected by" without saying preserved or
swapped, and its hypothesis uses the adjacency phrase "same type consecutive". It is a third
predicate on the same pair list, not a restatement of either C07 or I2228-3.

### The comparison

| item | C07 | I2228-3 | I2230-2 |
|---|---|---|---|
| vertex set | labels incident to at least one within-body adjacency | "the 83 labels" | "the alphabet" |
| edge rule | consecutive labels within a body, pooled over nine bodies | the two labels at the ends of each of the 246 cross-window copy alignments | repeated-label positions of the 18 windows, compared statistically |
| unit | adjacency event (within one record) | aligned pair (between two records) | repeated-label position |
| frame | `frame 1` and `frame 16`, one graph each | the 18-window panel, one pair list | the 18 windows |
| predicate | is the adjacency graph bipartite? | is there χ with χ(a) ≠ χ(b) on every pair? | does any two-class assignment beat count-matched shuffles? |
| odd cycle on record | `[1,66,18,1]`, `[8,81,15,8]` | none | none |

Same vertex set; three different edge rules and two different quantifiers. C07 cannot close
I2228-3, and I2228-3 cannot close I2230-2 either.

### The odd-cycle search on the accepted record

- **fact 9** (steps 767–770, confirmed at 1058): "Same-offset geometric merging reduces 18 windows
  to 12; coordinate closures reduce 69 to seven (four triangles, three four-cycles)." The source note
  spells the object out: "Same-pair/same-offset interval merging yields 12 windows and 7 coordinate
  closures: 4 triangles and 3 four-cycles", and the same note prints "18 passages = 12 merged windows
  + 6 restarts; uncapped closures 69, merged closures 7". A closure is a cycle of coordinate
  identifications built from same-offset merges; its vertices are merged coordinate classes
  (positions), not the 83 labels. The four triangles and three four-cycles therefore live on a
  position/coordinate graph, which is a third object again.
- **fact 34** and **fact 71**: fact 71's "9/12 failed/defined squares in 18 retained windows" and
  fact 34's four-arrow certificate (`F(33)=15`, `G(15)=77`, `G(33)=19`, `F(19)=65`, so
  `F(G(33))=65 != 77=G(F(33))`) are **squares in the move-map composition diagram**: the arrows are
  copy maps on labels, and a square is two different composites of the same two maps. It is an even
  object (four corners); read as undirected label arrows the four edges form a path, not a closed
  cycle. Either way it reports noncommutation, not an odd cycle of the aligned-pair graph.
- **fact 16**: "overlapping clauses 10/11 demand both 38→8 and 62→8 in the same map." This is a
  functional collision (two sources, one target) in the partial map, not an odd cycle. Read as
  undirected pair edges it is the path 38–8–62, which is bipartite.
- **fact 151**: "240 distinct directed cycles in the two lag-two rails: 2/21/96 loops/two-cycles/
  three-cycles on the even rail and 3/24/94 on the odd rail." These are **return cycles of a
  directed step accumulator**, not cycles of the aligned-pair graph.
- **C07** itself: the two length-3 cycles are in the **adjacency graph**, not the pair graph.
- **`I2240-27`** (kept, rank 15): the overlapping-pair **commutativity** test on maps built from
  the same aligned cells (`f∘g = g∘f`). It is cycle-shaped but a **square**, not an odd cycle, and
  it is unrun; fact 34 partially covers it for maximal survivor sets. Fifth session, item 47.
- **step 662** (found in the continuation read): the DICE parity-lock reading
  (`notes/DICE_PARITY_LOCK_20261030.md`) builds one label graph from a single c1 pass, "each
  remaining edge joins positions t,t+1 and therefore opposite fixed label parities", after deleting
  the 11 C11 labels, and reports **24 vertex-disjoint odd cycles** with `label: "LOCK_ABSENT"`
  (`results/dice_parity_lock_20261030/EYE_RECEIPT.json`: `vertices` 83, `edges` 784, `packing` 24
  triples, `packing_references`). That is the **adjacency graph** again — the same family as C07,
  with more cycles — not the 246 copy alignments. Step 699's red team
  (`notes/DICE_PARITY_LOCK_REDTEAM_20261030.md`) adds that the receipt's cycles are "declared"
  and the edge set is "INHERITED_NOT_RECOMPUTABLE_FROM_RECEIPT".

No accepted row records an odd cycle, or any cycle census, on the aligned-pair graph. What is
missing is exactly three things: (i) the 246-pair label edge list (the coordinates exist in
`results/fixsize_2041_20261128/STAGE0.json`, but no row prints the label pairs); (ii) a stated rule
for equal-label pairs (loop or non-edge); and (iii) a bipartite/cycle verdict on that list. Those
three are what stage 3 freezes.

## Stage 2 — the panel graph, from accepted rows only

### Vertices and edges

**V** is the label inventory of the 18 windows, a subset of the 83 observed labels. The record does
not print |V|; the run's first mechanical step reads it from the frozen message file at the 246
alignment endpoints. This note does not compute it.

**Arm A (the primary edge set): the 246 unique aligned pairs.** Source row: fact 176 ("The fact 166
spans give 281 pair occurrences and 246 unique alignments across 18 windows. All 246 follow their
fact 106 opening forks. The signed offsets are −25, −2, −1, +1, +3, +5, +9, +10, +12 and +40").
Coordinates: `results/fixsize_2041_20261128/STAGE0.json`. Each alignment is a pair of glyph
positions `(body, clock)` and `(body', clock')`; its **relabelling edge** is the unordered pair
`{value(body, clock), value(body', clock')}`. The edge carries the window's signed clock offset, and
therefore a parity. Equal-label pairs (`a = a`) are **loops** under the literal reading; rule R1
below drops them as non-edges and records them separately, because I2228-3 is about relabelling
maps, not identity coincidences.

**Arm B: the 250 independent equalities** of fact 46 ("the selected two-cell repaired copies add250
independent equalities, leaving651"; input `results/eyegeom_1279_20261110/EYE_GEOMETRY.json`). These
are **same-class** constraints, not relabelling pairs. Alone they are trivially satisfiable (put
each connected component in one class). Their informative form is the conjunction with arm A: each
250-equality joins two labels that arm A's colouring must place in the same class. No conversion is
made; the 250 stay equalities and the 246 stay differences.

**Arm C: the 336 "aligned pairs"** of fact 187 ("the published traversal led by 336 aligned pairs
and all 20 matched shuffles abstained"; "supplies direct evidence at 281 additional positions in
seven bodies"; input `results/readorder_2116_20261130/STAGE2.json`). The 2306 register calls this "a
scoring ledger, not a pair list". No pair list is printed in any row, so no edge set exists in the
record; the arm is **EXPORT_GATED**, not input-blocked: the receipt prints per-body `copy_indices`
clock pairs for the canonical order, non-empty for seven of the nine bodies and empty for two — the
same seven-body split fact 187 states (correction recorded below). Nothing is converted to
246, 281 or anything else.

The three units are not interchangeable. 246 is unique aligned pairs after the 23 endpoint drops;
250 is independent equalities in the 651-class derivation; 336 is a traversal-led scoring ledger.
The register states no conversion among them, and this note makes none.

### The phase dual: the same pairs with windows as vertices

`I2298-4` (kept, rank 66) reads the same 246 pairs as a **window-phase system**: "a pair at distance
`d` requires the same label at the same offset", satisfiable iff the windows are one repeated passage
under a declared rule, and falsified by a single pair otherwise. Its vertices are windows/phases, not
labels; its constraints are same-label equalities, not class differences. It is therefore the dual of
arm A on the same edge list — a fourth reading, not a fourth unit — and it does not decide a label
colouring. Its own row gives cost `2` (hours), although the synthesis's Stage 5 prose calls it
uncosted (fifth session, item 33). The specification keeps it as prior art for S2's body-phase
variable and as a separate family-closure test.

### What a two-colouring would mean under each leading family

- **Two-face state machine.** The 83 labels are read as states, split into two faces (41 on one, 42
  on the other), and every emission crosses faces. Two copies at clocks `t` and `t'` are related by
  `|t'−t|` emissions, so the face relation is **parity-dependent**: an odd offset relates opposite
  faces (`χ(a) ≠ χ(b)`), an even offset relates the same face (`χ(a) = χ(b)`). The correct test is
  a signed 2-colouring (parity DSU), not a plain bipartite test. I2228-3's uniform cross-class rule
  is *not* this test unless every pair has an odd offset, which fact 176's mixed offsets contradict.
  If the nine bodies do not share a reset face, each body contributes an unknown phase `φ_b` and the
  constraint becomes `χ(a) ⊕ χ(b) ⊕ φ_b ⊕ φ_b' = parity(d)`; the arm must then solve for the label
  colours and the body phases jointly (a signed DSU over labels plus body nodes). The common-reset
  premise is a frozen choice, not an assumption to hide.
- **Binary class carried by a deck.** The class is a card property (e.g. 41/42). If the two copies
  are the same card in a different state, the aligned map **preserves** class and predicts
  `χ(a) = χ(b)` everywhere. Trivially satisfiable by a constant colouring, but a *non-trivial*
  split exists iff the graph has at least two connected components (`c(G) >= 2`), and it is then
  not unique; `F2284-16`'s 1174 devise composes words from same-colour letters, so this is the
  reading with a published analogue. It is not tested by a bipartite check; it is tested by the
  component count (fifth session, item 49). The
  cross-class reading tests a stronger claim: every copy is exactly one class-changing action apart.
  A bipartite result would support that stronger claim only, not the plain deck-class family.
- **Two-class label inventory.** The split is intrinsic to the 83 glyphs (shape, coordinate or a
  declared label property). Every aligned relabelling must swap the classes, giving the uniform
  predicate `χ(a) ≠ χ(b)` for every pair. An odd cycle refutes the inventory; a bipartite result
  gives a candidate split, unique only per connected component.

## Stage 3 — the specification (nothing evaluated)

**Name:** TWOCLASS-2309. **Question:** for a frozen arm and a frozen edge rule, does there exist a
class map `χ: V → {0,1}` satisfying the arm's constraints on every edge?

### Statistics and costs

| id | statistic | formula (unevaluated) | cost beside it |
|---|---|---|---|
| S1a | uniform-cross satisfiability | `SAT( ∧_{e={a,b}∈E} (χ(a) ≠ χ(b)) )` | encode O(\|E\|), 2-SAT O(\|V\|+\|E\|) |
| S1b | uniform-cross witness | shortest odd cycle from a BFS non-tree edge; label list | O(\|V\|+\|E\|) |
| S2 | parity (signed) satisfiability | `SAT( ∧_{e} (χ(a) ⊕ χ(b) = parity(e)) )` | parity DSU O(\|E\| α(\|V\|)) |
| S2w | parity witness | a cycle whose XOR of edge parities is 1; label and offset list | O(\|V\|+\|E\|) |
| S3 | uniqueness | number of colourings = `2^{c(G)}` under S1a, `2^{c(G)}` under S2 if satisfiable; `c(G)` = component count | O(\|V\|+\|E\|) |
| S4 | identity-pair census | `# { e ∈ E : a = b }` under rule R2 | O(\|E\|) |
| S5 | arm-B consistency | for each 250-equality `{a,b}`, check `χ(a) = χ(b)` under the arm-A colouring; report violations | O(\|E_B\|) |

No value of any formula is computed here. "Unique up to swap" is true only when `c(G) = 1`; for
`c(G) > 1` the colouring has `2^{c(G)}` variants (a formula, not a count).

**Prior art, distinguished.** `I2298-4` is the record's kept satisfiability test on the same 246
pairs, but it asks whether the pairs are consistent *as literal copies* (window phases), not whether
a label class map exists. Its S2 relative is also the body-phase `φ_b` in the parity row: both solve
for a phase, but `I2298-4` constrains offsets while S2 constrains label colours. A result on any one
of the three is not a result on the other two, and the specification never substitutes one for
another.

### Edge rules (frozen before any run)

- **R1 (primary):** a pair with `a = b` is a **non-edge**; the equal-label pairs are reported by S4.
- **R2 (diagnostic):** a pair with `a = b` is a **loop**; the uniform-cross predicate is then
  trivially UNSAT if any identity pair exists. R2 is reported, never used to claim a cipher result.
- **R3 (parity):** each edge carries the sign of its window's clock offset; S2 uses that sign, not
  a uniform cross-class rule.

### Matched nulls

- **N1 (planted two-colourable window set):** the same 18 windows' bodies, starts, widths and
  offsets, the same label inventory, the same opening tree, and a planted class map `χ*`; labels are
  assigned so every aligned pair satisfies the chosen predicate (uniform-cross for S1, parity for
  S2) and no adjacent output labels are equal. Run the same statistic; require SAT and recovery of
  `χ*` up to a per-component swap. Cost: `K` generations plus `K` solves; generation dominates.
- **N2 (label-permutation invariance):** apply a random permutation `π` of the 83 labels to the
  message labels only, not to the coordinates, and rerun. The verdict and the witness structure must
  be identical under `π`; a mismatch is an implementation failure. This is an invariance control,
  not a significance null. Cost: one extra solve.
- **N3 (alignment shuffle, the negative null):** keep the labels and the window geometry but replace
  the 246 pairings with random position pairs of the same window pair and offset; the graph should
  be UNSAT under S1a in at least a predeclared fraction of draws. This is the power control; without
  it a SAT result is not interpretable. Cost: `K` shuffles plus `K` solves. Because `I2301-3`
  argues the eighteen windows may be one repeat family rather than eighteen independent trials, N3
  is a detection-power control only; the panel verdict is SAT/UNSAT, never a p-value.

### Pilot design (must pass before any main run)

Generate `K` planted N1 cases and `K` N3 draws with the same size and length profile. `K` and the
fractions are predeclared integers, not chosen after seeing the Eye verdict. Pass rule (formulas,
not evaluations): planted SAT in at least `K−1`; `χ*` recovered up to swap in at least `K−1`;
shuffle UNSAT in at least the predeclared fraction; N2 identical in `K/K`. If the pilot fails, the
result is **UNPOWERED** and the Eye run does not start. Suggested but not fixed here: `K = 200`,
shuffle bar 19/20. The pilot itself is a synthetic computation on generated windows, not an Eye
read; it is the part that would have to separate a planted two-colourable case from the null at this
size.

### Main run and stopping rule

Run arm A once under R1/S1a and R3/S2, seal the output, then read it. Arm B is one S5 check against
the sealed arm-A colouring. Arm C does not run until its pair list is exported from the receipt (the
coordinates exist for seven bodies, so this is a mechanical export). Stop at the first of:
both arm-A statistics returned; a predeclared per-arm wall cap; the pilot fails. A cap is UNKNOWN,
not a negative. No re-run after seeing the arm-A verdict, no tuning on the observed panel, no repair
loop; an implementation bug returns to the pilot and re-freezes.

### Inputs, by frozen file name

| input | role | provenance |
|---|---|---|
| `data/derived/messages.json` | the nine label sequences | SHA-256 `b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08`, as pinned in `scripts/rapid_fire_marathon_2_20261025.py`; not re-hashed here |
| `results/fixsize_2041_20261128/STAGE0.json` | the 18 windows, bodies, starts, widths, forks and the 246 alignment coordinates | fact 176 |
| `results/eyegeom_1279_20261110/EYE_GEOMETRY.json` | the 250 equalities, S3 selected branch only (never combine with U) | fact 46 |
| `results/readorder_2116_20261130/STAGE2.json` | the 336 traversal ledger; per-body `copy_indices` clock pairs exist for seven bodies | fact 187 |

### Cost of pilot and main

The pilot is dominated by generating `K` planted window sets with the same opening tree and no
adjacent repeats; each solve is linear in the edge count. Estimate: **1–3 hours on one worker** for
`K = 200`, depending on how much of the frozen generator is reused. The main arm-A run is one signed
2-colouring plus one uniform 2-colouring over the 246 pairs: **seconds**, but exporting and verifying
the 246 label pairs from the two frozen files is **30–60 minutes**. Arm B adds one linear check
(minutes). Total, pilot included: **2–4 hours, one worker, two processes at most**. These are
estimates, not arithmetic on any forbidden count.

### What a pass and a fail would each settle

- **S1a SAT (uniform-cross):** a class-swapping label inventory consistent with all 246 pairs
  exists. It is a necessary condition for that inventory and for the stronger "one class-changing
  action per copy" deck version. It is **not** evidence for any family, gives no values, no key and
  no reading, and is unique only if `c(G) = 1`.
- **S1a UNSAT (odd cycle):** no uniform class-swapping inventory fits the panel, conditional on the
  246 pairs being genuine copies and on R1. It refutes the two-class **form** of the inventory and
  the stronger deck version; it does **not** refute a non-two-class version of the same families.
- **S2 SAT/UNSAT:** the two-face state-machine verdict. UNSAT is a frustrated signed cycle, i.e. the
  panel cannot be the face-parity trace of any two-face machine under the 246 copy premise. It does
  not refute the machine in general (the copies may not be literal, or the labels may not be states).
- **S5 contradiction:** the 246 and 250 units cannot be jointly satisfied; a unit/bookkeeping
  finding, not a cipher finding.
- **UNPOWERED:** nothing about the eyes; the test is too weak at this size.
- **Arm C export-gated:** nothing about the eyes; the coordinates sit in the receipt, unprinted in
  the record (seven bodies).

## Stage 4 — the ranked-table repair (in `SYNTHESIS_windows_sets.md` only)

Read commit `a83ee1bac2a96b37e2ff9f74c1f184d3727a780e`. The 2306 delta
(`results/gather_2306_20261208/ranking_delta.tsv`) names thirteen ranks as struck or merged. The
repair keeps the provenance table intact and changes only the live ranked prose and summary item 5:

| rank | id | action | pointer to the deciding entry |
|---|---|---|---|
| 17 | I2234-8 | dropped | 2234 result, 2026-12-01 23:16: the 1/21 floor follows arithmetically from F2234-35 |
| 18 | I2291-5 | dropped | 2291 result, 2026-12-08 00:08: a rule for judging a reading (method note) |
| 19 | I2291-1 | dropped | 2291 result: incoherent; numbers flip 24/20 vs 20/18 |
| 31 | I2228-3 | dropped from the runnable list; question now specified here | 2228 result, 2026-12-01 20:47: struck "as already covered by C07"; C07 is the adjacency graph, so the strike's reason is void (this note, stage 1) |
| 39 | I2237-1 | dropped | 2237 result, 2026-12-02 01:39: fact 83 killed this statistic's width use |
| 43 | I2240-3 | **redirected to rank 61, I2240-21** | 2240 result, 2026-12-02 03:36: merged; the triangulation null subsumes it |
| 48 | I2301-10 | **redirected to rank 57, I2301-3** | 2301 result, 2026-12-08 07:56: merged; family count, not occurrences |
| 51 | I2228-5 | dropped | 2228 result: already covered; community loop count 4,320 and our closure counts |
| 55 | I2234-3 | **redirected to rank 56, I2234-7** | 2234 result, 2026-12-01 23:16: merged; the max-over-offsets scan is the stronger statement |
| 63 | I2291-3 | dropped | 2291 result: a rule for judging a reading (method note) |
| 65 | I2291-6 | dropped | 2291 result: a rule for judging a reading (method note; the row says so itself) |
| 67 | I2255-6 | dropped | 2255 result, 2026-12-02 13:48: Fine–Wilf applies to words, not a constraint system of relabelled windows |
| 70 | I2291-7 | dropped | 2291 result: no referent (predicts a third-family fork rate that F2291-26 says does not exist) |

Edits made in `SYNTHESIS_windows_sets.md`: the stage-5 sentence that listed the thirteen ranks now
reports the ten drops and the three redirects with the pointers above; summary item 5 now records
the repair as done, not as a to-do. The 2303 `ranking.tsv` and the 2306 `ranking_delta.tsv` are not
edited; the 2306 audit's own item 5 remains a to-do in its own file, and this section is the done
record. Nothing else in the synthesis was changed.

## Stage 5 — pending rows, recommendation and audit

`notes/pending/step2309_IDEAS_ROWS.md` carries at most two rows (I2309-1, I2309-2) and one clearly
marked recommendation. Each row follows a `grep -i` of `notes/IDEAS.md`; the grep results and the
nearest rows are recorded in the pending file. The recommendation is for lane 1 only: only the
planner rules on a strike. It asks lane 1 to reinstate I2228-3's evidence or open the panel test as a
new row, and to fix I2230-2's pointer, which is wrong twice.

**Check.** Every quoted id was re-read at its own row: C07 in the 2026-10-25 rapid-fire table (`C07`, "two-sided state machine") and in `RAPID_FIRE_MARATHON_2_20261025.md`; `I2228-3` ("reciprocal or small-coordinate state alphabet"); `I2230-2` ("Two-class adjacency"); the 2306 verdicts (`I2228-3` "two-class test = C07, already run"; `I2230-2` "same C07 test as I2228-3"); facts 9, 34, 43, 46, 57, 71, 151, 176 and 187 at their own entries. The C07 script lines and the STAGE0 header were checked in place. No
count was recomputed, and no formula was evaluated. (The first session cited `notes/IDEAS.md` by line
number in two places; the lane's standing rule asks for id plus a verbatim phrase instead, and the
citations above now follow it — a citation-style correction only, no claim changed.)

## Five-line close

1. **Graph verdict:** different graphs — C07 is the c1/body16 adjacency graph, I2228-3 is the 246
   aligned-pair relabelling graph, same 83-label vertex set; the closure lapses.
2. **Unit arms:** 246 unique pairs (runnable, primary), 250 equalities (same-class constraints,
   jointly informative only), 336 aligned pairs (a scoring ledger with no printed pair list, though
   the receipt's clock pairs exist for seven bodies); nothing converted.
3. **Specification:** uniform-cross 2-SAT, parity DSU and equality checks, with a planted
   two-colourable pilot, a label-permutation invariance control and a shuffle null; pilot 1–3 h,
   main seconds plus 30–60 min of export, total 2–4 h on one worker.
4. **Stage 4:** ten struck ranks dropped (17, 18, 19, 31, 39, 51, 63, 65, 67, 70) and three
   redirected (43→61, 48→57, 55→56) in the synthesis, with deciding-entry pointers; item 5 records
   it as done.
5. **Lane 1 must decide:** reinstate I2228-3's evidence or open a panel row, and fix I2230-2's
   pointer. Nothing readable appeared and nothing was run.

Close `date -u`: **2026-12-08 11:31:00 UTC** (26 minutes of the two-hour limit; early close, no
reading floor).

## Continuation session — sources, information, ideas (record-only)

The first session closed early, as the step's own instruction permits. This session kept reading the
named places the first pass had not quoted, then the lane's not-yet-visited list and the most
promising references met so far. Same rules: nothing run, nothing fitted, no count recomputed, no
Eye input opened or hashed, no network. Everything below is local committed record.

### Sources (0 counted; local record only)

| source | what was read | why it bears on the two-class question |
|---|---|---|
| `notes/gather/SYNTHESIS_windows_sets.md` | Stage 3 (C1–C13), Stage 4 (L1–L18; L6 and L18 in full), Stage 6 (I2303-1…-4), the repaired Stage 5 sentence and summary item 5 | L6 is the synthesis's own statement of the unowned panel question; C2 and C7–C10 bound what a two-colouring could and could not settle |
| `results/gather_2306_20261208/counts_units.tsv` | the four count rows (336, 281, 246, 250) with generation rule and conversion flag | fixes what each unit is and what it is not |
| `results/gather_2306_20261208/registries.tsv` | the our-18 row; the C3, C7 and C10 verdict rows | says the synthesis prints no coordinate table; separates reconciliation C7 from the IDEAS row C07 |
| `results/gather_2306_20261208/acceptance.tsv` | rows `I2228-3`, `I2228-5`, `I2228-1`, `I2230-2`, `F2228-10` | the strikes and the kept carriers, with their deciding entries |
| `notes/IDEAS.md` | C07's full row; `I2228-3`; `I2228-5`; `I2230-2`; `I2136-3`; `I2135-3`; `I2139-3`; `814/U1`; A57, A63, A64; the 41/42 chart and rail rows; the two-class shared-shuffle family rows | every other two-class, two-colour, bipartition and 41+42 row the instruction named |
| `notes/gather/GATHER_2228.md` | `F2228-6`, `F2228-10`, `F2228-14`, `F2228-15`, and the `I2228-3` idea row | the provenance of the two-class predicate and its "About 1–2 hours" cost |
| `notes/gather/GATHER_2136.md` | `F2136-18`, `F2136-19`, and the `I2136-3` idea row | the closest existing row: a per-body glyph bipartition under a free cut |
| `notes/EYE_FACTS.md` | facts 23, 45, 46, 57, 113, 141, 144, 176, 187 | the only 41+42 split exclusion, the cross-clock equalities, the 250's branch dependence, the signed-offset cycle score, the row-bit 41/42 test, the trimmed-pair counts |
| `results/fixsize_2041_20261128/STAGE0.json` | the 18 window records (bodies, fork, width, starts, clocks_since_fork, clock_offset), `unique_pairs`, `equal_clock_pairs`, `equal_phase_pairs`, `offset_counts` | the arm-A geometry; no glyph labels are printed |
| `results/readorder_2116_20261130/STAGE2.json` | `supported_order`, the per-body `copy_indices` and `A_indices`, the order board | arm C's coordinates |
| `results/eyegeom_1279_20261110/EYE_GEOMETRY.json` | the per-selection `windows` (`i`, `j`, `n`, `offset`, `s`, `t`), the 47 map rows, the count fields | arm B's derivation source |

### Information (record observations, not counted items)

1. **The synthesis already says the question is unowned.** L6, verbatim: "not whether a two-class
   split exists at all (L6, I2228-3 — struck at 2228, so the limit now rests on a struck row: C07's
   two-colouring ran on the c1/body16 graph, not on the 246 pairs, and the panel-level question is
   unowned)". So the "no accepted support left" headline and the caveat are not rivals: the same
   file records the panel question as unowned, in the limits table, in its post-2306 correction.
2. **The record's only 41+42 split exclusion is conditional and explicitly non-transferable.** Fact
   23: under the coherent S3 fresh-run copy hypothesis the 1247 arrow union "conditionally
   excluding a 41+42 invariant split and common cyclic-power moves", but the entry is headed
   "Historical conditional result, superseded as a live backbone constraint" and states "Do not
   transfer its 78/rank77 numbers or exclusions after changing the copy premises". It cannot answer
   the 246-pair question, and the panel test does not inherit its exclusion.
3. **The other 41/42 is a row split, not a label split.** Fact 141 tested "bit splits 41/42, 70/13
   and 80/3" as glyph-selected rows; the test was unpowered, the Eye checks stayed closed, and 0
   accepts / 0 refutations / 160 caps were recorded. Different object from a two-class label
   inventory; the record keeps them apart and so does this note.
4. **The only signed-offset cycle statistic on record is mod-83 closure, not parity.** Fact 113
   counted "mixed-window triangles and squares whose signed offsets sum to zero mod 83". Since 83 is
   odd, a zero sum mod 83 fixes no parity, so this score cannot witness a frustrated signed cycle;
   that is exactly the object S2w would look for. The same entry reports the test missed its power
   bar (0/20 and 2/20 L1249 against 16/20, 0/20 free) and left the Eye score closed.
5. **Equal labels across clocks are common, so loops are not vacuous.** Fact 45: the public Eyes give
   "59 cross-clock common glyphs at 46 clocks, 47 at 38 clocks after removing E1 and W1 entirely",
   with no copy premise. Under the literal reading of an alignment, an equal-label pair is therefore
   an expected event, which is why edge rule R1 (drop loops, report them by S4) is the primary rule
   and why S4 is a real measurement rather than a formality.
6. **The 250 equalities are branch-conditional and move with the repair.** Facts 46 and 57: the 250
   come from "the selected repaired S3 source branch"; all 940 minimum S3 repairs intersect to "724
   classes/641 tied pairs" and class membership "depends on the branch at 111 positions". Arm B is
   therefore a check inside one selected branch, not a branch-free fact — a limitation the spec's S5
   inherits and states.
7. **The 246 edges are a mechanical export, not a missing input.** `STAGE0.json` prints, per window,
   the body pair, the fork, the width, the two starts, the clocks since the fork and the clock
   offset, plus `unique_pairs`, `equal_clock_pairs: []`, `equal_phase_pairs: 0` and `offset_counts`;
   it prints no glyph labels. The label edge is read from `data/derived/messages.json` at the printed
   clocks. The file-level `equal_clock_pairs: []` confirms fact 176's "zero pairs share a clock or a
   phase modulo 83" without recomputation.
8. **Arm C is export-gated, not blocked.** `STAGE2.json` prints per-body `copy_indices` as clock
   pairs for the canonical order, non-empty for seven bodies and empty for two — the same seven-body
   split fact 187 states ("281 additional positions in seven bodies"). The lists are coordinates,
   not labels, and no row prints them; exporting them is mechanical, and the 336 ledger remains a
   different object from the 246 panel.
9. **Arm B is export-gated the same way.** `EYE_GEOMETRY.json` prints per-selection windows as
   `i, j, n, offset, s, t` and 47 map rows, with the class counts; it prints no explicit
   equality-pair list. The 250 is derived from the selected branch's maps, so the equality list is
   an export, not a missing file.
10. **I2228-3's predicate is an analogy to a bipartite-table cipher, and the classical tell is a
    different observable.** `F2228-14`'s worked isolog puts "ADFGLNORTX in the row coordinate
    position and BCHKLMPSVZ in the column coordinate position"; `F2228-10` lists three bipartite
    forms and says the sliding-coordinate form's tell is the row and column frequency distributions
    ("would soon manifest themselves … and simplify the problem greatly"). A 2-colouring of the 246
    pairs tests a label inventory; the classical diagnostic for the sliding form is a coordinate
    distribution, which no row measures on the panel.
11. **A per-body bipartition is already an idea, on a different pair set.** `I2136-3` ("One of two
    common glyph bipartitions separates every aligned pair in a body under a prepared riffle and
    cut") is UNTESTED at 3–4 h, from `F2136-19`'s deck-wide classification (heart/spade versus
    red/black) with the class choice fixed per body under a free cut. Its within-body disjoint pairs
    are not the 246 cross-window pairs, but its per-body class choice is the same unknown phase
    `φ_b` the two-face arm needs, so the two rows share a bookkeeping problem, not a test.
12. **"Two-class" names at least four different objects in this ledger.** A label inventory
    (`I2228-3`); a deck class carried by cards (`814/U1`, "Specify one finite two-class
    shared-shuffle family", recorded UNBUILT at 45 min); a within-body pair classification
    (`I2136-3`); and a row-bit split (fact 141). `A57`, `A63` and `A64` add binary glyph
    bipartitions carrying Bacon/UTF-8/integer codes. None of these is the panel test, and a verdict
    on one does not transfer to another.
13. **Naming hazard: `C7` and `C07` are different records.** This synthesis's contradiction `C7`
    ("later SAT re-run shows the obstruction is coordinate injection, not chord algebra") differs
    from the IDEAS row `C07` ("two-sided state machine") only by a leading zero, and the 2306 audit's
    "two-class test = C07" means the IDEAS row. Any fold should keep the two ids visibly distinct.
14. **The effective-trial count is contested, which bounds what the panel test may claim.** C2
    (I2228-1 against I2240-21, I2240-12, I2234-7, I2234-14) and limits L7 and L12 leave the number
    of independent trials open. That is why the specification's shuffle null must be count-matched
    and why a SAT/UNSAT verdict is safe to read while a significance claim from the same panel would
    not be.
15. **The four counts are printed with their units and no crosswalk.** `counts_units.tsv` gives 336
    "a scoring ledger, not a pair list", 281 with "yes -> 246 unique alignments, stated in the same
    sentence", 246 as "target of the stated 281 and 269 conversions", and 250 with "no (250 vs the
    panel's 246 is not reconciled)". Fact 144 adds 365 raw and 269 trimmed pairs on the same object —
    a fourth count, outside the three arms and not converted here.

16. **A second odd-cycle record exists, and it is on the adjacency graph too.** Step 662 (the DICE
    parity lock) read one c1 pass as a single label graph of 83 vertices and 784 edges, "each
    remaining edge joins positions t,t+1 and therefore opposite fixed label parities", after
    deleting the 11 C11 labels; it reports U=82, OCT in [24,50] and "an independent packing of 24
    vertex-disjoint odd cycles", frozen `LOCK_ABSENT`
    (`notes/DICE_PARITY_LOCK_20261030.md`; `results/dice_parity_lock_20261030/EYE_RECEIPT.json`
    prints `vertices` 83, `edges` 784, 24 `packing` triples, `packing_references` and
    `label: "LOCK_ABSENT"`, `exact: false`). As a two-colouring statement it is C07's predicate on
    a deleted version of the same graph family, with far more cycles than C07's two triangles, and
    it is still not the 246 copy alignments.
17. **Even those 24 cycles are inherited declarations, not a rebuildable edge set.** Step 699's
    red team: the receipt's "24 odd, simple, vertex-disjoint cycle declarations and reference
    ranges are independently checkable", but "the corresponding position-to-label arrays and full
    edge set are absent", so each declared edge, U=82 and the full-graph colouring are
    `INHERITED_NOT_RECOMPUTABLE_FROM_RECEIPT`, and "the graph made from the declared cycles is only
    a witness subgraph, never the full Eye graph"
    (`notes/DICE_PARITY_LOCK_REDTEAM_20261030.md`). Any panel odd-cycle claim must carry its own
    edge list in the same way.
18. **The record's one parity-style colouring is uniform, not mixed.** Step 662's edges all join t
    with t+1, so every edge offset is 1 and the uniform-cross and parity predicates coincide there.
    The parity arm (S2) over fact 176's ten mixed-sign offsets has no precedent anywhere in the
    record; fact 113's mod-83 signed-closure score (item 4) is the nearest relative and is not a
    parity product.
19. **Fixed bipartitions have been tested for readability and came out empty.** The A-row menu
    tested complete nonconstant glyph bipartitions under fixed codecs with whole-menu nulls: A57
    (Bacon five-bit) "NOTHING … 1,200 readings x2 corpora, max −7.620519, 146/199 exceedances,
    p=.735"; A63 (UTF-8 bits) "NOTHING … 960 readings x2 corpora"; A64 (Elias integer codes)
    "NOTHING … 360 decoders x2 corpora"; A59 (the devlog five-bit alphabet) "NOTHING … 454
    letters/35 zero UNKNOWN/41 invalid". These bound the *inventory plus codec* reading of a
    two-class split, not the copy-preservation predicate — a passing panel colouring would still
    say nothing about readability, which is why the pass/fail text below says so.

20. **I2228-3's two copies disagree on preserve versus swap.** The IDEAS sentence says "every aligned
    window map preserves"; the gather row says "sending one class to the other". Only the swap
    reading makes the row's prediction ("No 2-colouring satisfies all 246 aligned pairs") non-vacuous,
    and only the swap reading matches the isolog's row/column alphabets. Recorded in stage 1 before
    the predicate is used; lane 1 should fix the wording when the row is reinstated.
21. **The 78-glyph component is the equality/role graph, not the relabelling graph.** Fact 170:
    "the 246 repaired aligned pairs force 78 glyphs to share one role"; fact 171: "any property
    preserved by copying is constant on the 78-glyph component and the five singletons". That
    decomposition belongs to the literal-copy (equality) reading of the pairs. I2228-3's predicate
    reads the same 246 pairs as relabelling maps between *different* labels, so its component count
    is a different quantity; the 78+5 split neither confirms nor refutes I2309-2's connectivity
    prediction, and it is not used here as if it did.

22. **The trial count is a family count, not an occurrence count.** `I2301-3` ("Repeat families, not
    occurrences") and limits L7/L12 say the panel's evidence weight is the number of window families,
    not the number of pairs; the row prints "published shape 145 short repeats against 151 expected
    and 34 long repeats against 8" as the comparison it wants. That is why the specification's
    negative null is a power control and the verdict is SAT/UNSAT rather than a significance claim.

### Ideas

No new idea row. The step's cap is two and both are written (`I2309-1`, `I2309-2` in
`notes/pending/step2309_IDEAS_ROWS.md`). Two observations above came close and are recorded as
information instead: the sliding-coordinate frequency tell (item 10) is a different observable from
a 2-colouring and would need its own measurement before it could be a prediction, and the per-body
phase (item 11) is already inside the specification's two-face arm rather than a separate row.

### Corrections made in this session

- Arm C's status changed from **BLOCKED_INPUT** to **EXPORT_GATED**: the coordinates do exist in
  `STAGE2.json` (seven bodies), so the arm's block is a printing/export step, not a missing file.
  Stage 2, stage 3 (inputs table, main run, verdict list) and close item 2 were edited to match.
- Two `notes/IDEAS.md` citations by line number were replaced by id plus a verbatim phrase, per the
  lane's standing citation rule; no claim changed.

### Stage 4 check (continuation)

The repair table was re-verified against `acceptance.tsv` column `verdict`: the ten dropped ranks name
struck rows (`I2234-8`, `I2291-5`, `I2291-1`, `I2228-3`, `I2237-1`, `I2228-5`, `I2291-3`, `I2291-6`,
`I2255-6`, `I2291-7` — all `struck`), the three merged ones carry their absorbent row
(`I2240-3` -> `I2240-21`, `I2301-10` -> `I2301-3`, `I2234-3` -> `I2234-7`), and all three targets are
`kept`. `ranking_delta.tsv` gives rank 57 `I2301-3` the note "now the sole kept carrier of the
family-count unit question (absorbs I2301-10)"; ranks 56 and 61 carry no unit change. `SYNTHESIS_windows_sets.md`
was not touched in this session; its Stage 5 sentence and summary item 5 were changed only by the
first session (commit `3ae7c04`), and this note's stage 4 section is the done record. The 2303
`ranking.tsv` and 2306 `ranking_delta.tsv` remain unedited.

### Reading close

Reading stopped at `date -u` **2026-12-08 11:58 UTC**. The named places not quoted in the first
session, the lane's not-yet-visited list (empty: "Every territory is read out and no outside corner
remains on a named property") and the promising references met so far were all read. The step's own
rule — "No reading floor applies to this step: stop when the specification and the repair are
complete" — governs, and the lane's standing rule forbids padding a specification sitting, so the
continuation's 110-minute mark was not filled by re-opening already-summarised sources. That is the
same choice step 2306 recorded in its own note.

Counts for the whole step: **0 sources, 0 information items, 2 ideas** (`I2309-1`, `I2309-2`).
Nothing readable appeared; nothing was run.

Close `date -u`: **2026-12-08 12:03 UTC** (59 minutes of the two-hour limit; both the specification
and the repair complete, no reading floor).

## Third session — verification pass (record-only)

This session did not re-open any source already summarised above. It audited the record against
itself, fixed two internal inconsistencies and added one corroborating quote. Clock in
`date -u` **2026-12-08 12:06 UTC**.

### Negatives first

- **The four receipts were checked against the note and two disagreed.** `units_2309.tsv` gave arm C
  the status `BLOCKED_INPUT` and `spec.tsv` gave `main_armC` the cost `BLOCKED_INPUT`, while the
  continuation had corrected both to **EXPORT_GATED** (the per-body `copy_indices` clock pairs do
  exist in `STAGE2.json` for seven bodies; the block is a printing step, not a missing file).
  Both receipts now read `EXPORT_GATED`; no other field changed, and no count was recomputed.
- **The pending file still cited `notes/IDEAS.md` by line number**, which the lane's standing rule
  forbids and which the note itself corrected in two places. The four citations
  (`1262b`, `I2237-1`, `661-definition`, `1741-G3`, `1263`) are now id plus verbatim phrase; the
  line numbers had already drifted by two lines since the first session wrote them, which is the
  reason for the rule.

### One new observation

23. **The synthesis states the verdict itself, in its merged-claims table, not only in its limits.**
M15, verbatim: "A two-class split is a finite algebraic test over the 246 pairs — **but both of its
test rows are struck** … The question therefore has no accepted test row; it is neither run nor
answered for the 246 pairs". This is stronger corroboration than the L6 limits line quoted in the
continuation: it is the same file's own summary claim, already carrying the caveat, so 2306's
headline "no accepted support left" was about support rows and the synthesis had said so. Two
neighbouring merged claims carry their own struck-row repairs of the same kind (M14's I2300-4
struck at 2300, M18's I2255-6 struck at 2255), both already marked in the table and neither
touched by this step's stage-4 repair, which is confined to the ranked prose and summary item 5.

### Stage 4 check, third pass

`SYNTHESIS_windows_sets.md` was read at its current commit and is unchanged since `3ae7c04ee`; the
repair sentence still lists the ten drops and the three redirects with their pointers, and summary
item 5 still reads as done. `ranking.tsv` and `ranking_delta.tsv` remain unedited. Nothing else in
the synthesis changed.

### Close

Whole-step counts stand: **0 sources, 0 information items, 2 ideas**. Nothing readable appeared;
nothing was run; no formula evaluated; no Eye input opened, read or hashed; no network; no lane-1
file edited. The only repository script executed was the mandated artifact-budget gate.

Close `date -u`: **2026-12-08 12:21 UTC** (77 minutes of the two-hour limit; early close permitted
and taken, since the specification and the repair were already complete and nothing remained that
was not padding).

## Fourth session — the strike's own words (record-only)

Clock in `date -u` **2026-12-08 12:13 UTC**. This session read only sources not yet in this note:
the journal's 2228, 2230, 767–770, 1058 and 1248 result entries (the planner's own record, not the
2306 audit's paraphrase), fact 43, and the lane's `~/eyeloop/RESEARCH_STATE.md`. No source already
summarised above was re-opened, nothing was run, no count recomputed, no Eye input opened.

### Sources (0 counted; local record only)

| source | what was read | why it bears on the two-class question |
|---|---|---|
| `~/eyeloop/journal.md`, Iteration 2228 result (2026-12-01 20:47) | the strike paragraph for `I2228-3` and `I2228-5` | the strike's own wording, not the audit's |
| `~/eyeloop/journal.md`, Iteration 2230 result (2026-12-01 21:23) | the strike paragraph for `I2230-2` | the second strike's own wording |
| `~/eyeloop/journal.md`, Iterations 767, 768, 769, 770 results (2026-10-31) | the closure counts, the restart reading and its withdrawal | fact 9's provenance and the merged-union caveat |
| `~/eyeloop/journal.md`, Iteration 1058 result (2026-11-05) | the recount (18 maps, 69 raw closures, 7 merged) and the conflicting merged unions | whether a merged closure is a valid relabelling |
| `~/eyeloop/journal.md`, Iteration 1248 result (2026-11-10) | the no-double control rates and the return-spectrum negative | how weak the pilot's no-double condition is |
| `notes/EYE_FACTS.md` fact 43 (POSTDIV1272) | the post-divergence same-position agreement counts | the nearest literal-copy measurement on the panel |
| `notes/gather/GATHER_2230.md` | row `I2230-2` and its sources `F2230-2`, `F2230-7` | I2230-2's own unit and cost |
| `~/eyeloop/RESEARCH_STATE.md` | the not-yet-visited list and the sweep dates | why no new territory was open to read |

### Information (record observations, not counted items)

24. **The strike rationale is now quoted from the planner, and it is exactly the category error
    stage 1 names.** Iteration 2228's result says, verbatim: "**I2228-3** is struck as already
    covered: a two-class partition of the 83 labels is the C07 two-colouring test in notes/IDEAS.md,
    whose result was "0 bipartite graphs; odd-cycle lengths [3,3]"". Iteration 2230's result says,
    verbatim: "I2230-2 is struck as already covered: "a two-colour deck predicts a bipartition of
    the alphabet respected by every aligned window" is the C07 two-colouring test recorded as
    I2228-3 and struck there for the same reason (0 bipartite graphs, odd-cycle lengths [3,3])".
    Both sentences equate a **label partition under the 246 copy alignments** with C07's
    **within-body adjacency** test and cite C07's odd-cycle lengths as the deciding evidence. The
    verdict in stage 1 therefore rests on the planner's own words; the 2306 audit's paraphrase is
    corroboration, not the source. No claim changes.
25. **Fact 9's seven closures are a merge that is itself contested as a relabelling.** Iteration
    1058 recounts "18 maps, 69 raw closures, 7 merged" and adds that "the three same-offset merged
    unions (maps 8/9, 10-13, 14-16) have conflicting arrows (2, 5, 2), so merged windows are not
    valid merged relabellings". Fact 9's triangles and four-cycles are therefore closures of a
    coordinate merge whose relabelling validity is already doubted — a second reason, besides being
    on the wrong graph, not to read them as evidence about the 246-pair colouring. The
    specification's arm A stays on the 246 unique pairs and does not use the merged unions.
26. **Iterations 767–770 record the same merge question from the restart side.** 770's result keeps
    `MERGED_UNRESOLVED` and finds that merged windows fail first on most blocks; 1058 says the
    conflicting unions "echo 767-770 (MERGED_UNRESOLVED, K0 restart edges), not a new
    plaintext-difference reading". This is the record's own statement that the merged-window object
    is unresolved; the panel test's S1b must therefore never quote a merged-window cycle as a
    witness on the 246 graph.
27. **The pilot's no-double condition is a legality check, not a discriminator.** Iteration 1248
    found that "plain random moves give zero doubles in 235/4,096 EN and 371/4,096 FI packets (about
    6-9%) despite a mean of about 11", so a generated window set with no adjacent equal labels is
    cheap to produce and does not make N1 hard. The discriminating conditions in the pilot are
    therefore χ* satisfaction and its recovery up to swap, not the no-double condition, which only
    keeps the plant legal. This is a clarification of N1's wording, not a change to the frozen
    statistic.
28. **Fact 43 is the record's nearest post-window copy-agreement measurement, and it does not touch
    the 246 graph.** POSTDIV1272 counts literal agreements after each pair's shared opening:
    "H8 **13/288**, H16 **29/576**, H32 **64/1152**, and shorter-end **98/3611** over all36 pairs",
    with deduplicated **6/40, 12/80, 23/160, 28/473** and primary 12/80, against "Requested1/82 H16
    expectations are7.024 raw/0.976 dedup". Those are agreements inside post-divergence windows on
    the 36 pairs, not relabelling edges of the 246-pair panel, so they neither confirm nor refute a
    two-colouring; they do show that literal copy agreement is measured on a different object, which
    is why the specification's pass/fail text conditions every verdict on the 246 pairs being
    genuine copies.
29. **The card-protocol literature gives the deck-class reading no precedent.** Iteration 2230's
    result: "no published protocol advances a hidden 83-card deck by one public letter at a time."
    The two-class **label inventory** (I2228-3's predicate) keeps its published analogue in the
    isolog's row/column alphabets; the "binary class carried by a deck" reading has none in the
    protocol literature read at 2230. This supports the specification's statement that a passing
    uniform-cross colouring is necessary for the inventory reading and not evidence for the deck
    reading.
30. **No new territory was open.** `~/eyeloop/RESEARCH_STATE.md` (2026-12-08 11:53 UTC) says "Every
    territory is read out and no outside corner remains on a named property", with lane 3's next
    delta sweep not before 2026-12-11 06:58 UTC. That is why this session read the journal and the
    one remaining named fact rather than opening a new subject.
31. **I2230-2's own gather row is a third graph, and it says so.** `notes/gather/GATHER_2230.md`
    row `I2230-2` (sources `F2230-2`, `F2230-7`) reads: "The founding trick distinguishes two cyclic
    patterns by an adjacency predicate, and every later check is "same type consecutive". If some
    eye windows are such patterns, the *positions* of the repeated labels inside a window should
    respect a two-class adjacency rule." Its prediction is the statistical comparison already
    quoted, and its cost is "About 1–2 hours". So I2230-2's unit is a **position of a repeated label
    inside one window** under a within-window adjacency predicate — neither C07's pooled body
    adjacency nor I2228-3's cross-window relabelling edge. The 2230 strike's sentence ("is the C07
    two-colouring test recorded as I2228-3") collapses three objects; the gather row shows the
    collapse was in the strike, not in the row.

### Effect on the specification

None of stages 1–3 changes. The direct quotes (item 24) strengthen stage 1 without altering its
verdict; items 25–26 add a second reason to keep arm A on the 246 unique pairs; item 27 clarifies
N1's wording without moving a statistic; item 28 states a limit the pass/fail text already carries;
items 29 and 31 support the deck-class caveat already written and show I2230-2's own unit is a third
object. Stage 4's repair is unchanged (the synthesis was not touched in this session). Nothing was
run.

### Close

Whole-step counts stand: **0 sources, 0 counted information items, 2 ideas**. The 31 numbered
record observations are local-record reading, not counted information items. Nothing readable
appeared, nothing was fitted, and no Eye input was opened or hashed.

Close `date -u`: **2026-12-08 12:21 UTC**.

## Fifth session — the kept phase row (record-only)

Clock in `date -u` **2026-12-08 12:22 UTC**. Read only sources not already summarised above: the
synthesis's Stage 1 pass history and Stage 5 ranked prose, `GATHER_2298.md` rows `I2298-4` and
`F2298-30`, `GATHER_2295.md` rows `I2295-2` and `I2295-4`, the three redirect rows in
`GATHER_2301.md`, `GATHER_2240.md` and `GATHER_2234.md`, `EYE_FACTS.md` facts 137 and 172 and the
unnumbered 1247 prose-control paragraph, the `I2298-4` / `I2228-3` / `I2230-2` rows of
`acceptance.tsv`, and the journal's Iteration 2306 result and Iteration 2309 plan. Nothing was run,
no count recomputed, no Eye input opened or hashed, no network.

### Sources (0 counted; local record only)

| source | what was read | why it bears on the two-class question |
|---|---|---|
| `notes/gather/SYNTHESIS_windows_sets.md` | Stage 1 pass history; Stage 5's ranked prose and its closing list | shows when the two-class rows entered the screen and that a kept phase row (`I2298-4`) is ranked |
| `notes/gather/GATHER_2298.md` | `I2298-4` (full row), `F2298-30` (the K4 precedent), the Stage 0 held-list line for `I2298-4` | the record's own kept satisfiability test on the 246 pairs |
| `notes/gather/GATHER_2295.md` | `I2295-2` (the six-pair distance-28 anchor) and `I2295-4` (the no-repeat window rule) | the two anchors `I2298-4` would close by contradiction |
| `notes/gather/GATHER_2301.md`, `GATHER_2240.md`, `GATHER_2234.md` | rows `I2301-3`, `I2240-21`, `I2234-7` | verify the three stage-4 redirect targets at their own rows |
| `notes/EYE_FACTS.md` | fact 137 (FRESHANGLE, the 41-column clock), fact 172 (TIESIZE), the unnumbered 1247 prose-control paragraph | the other 41/42 objects and the tie-graph size fact |
| `results/gather_2306_20261208/acceptance.tsv` | rows `I2298-4`, `I2228-3`, `I2230-2` | row status: kept versus struck, with the deciding entry |
| `notes/gather/GATHER_2284.md`, `GATHER_2237.md`, `GATHER_2264.md` | `F2284-16` (the 1174 two-colour devise), `F2237-55` (the two-class occupancy law) and the m=1 application, `I2264-1` (the mute/read two-class model) | the closest published two-colour reading rule; a closed two-class expectation at N=83; one more object under the name |
| `~/eyeloop/journal.md` | Iteration 2306 result (defects paragraph) and Iteration 2309 plan (stages) | the planner's own statement that the closure is void, and the ownership sentence for stage 4 |

### Information (record observations, not counted items)

32. **A kept row already owns the 246 pairs' satisfiability, with a different vertex set.**
    `I2298-4` is `kept`, rank 66, "no strike or merge on record at its own review"
    (`acceptance.tsv`). It proposes "a plaintext-free phase-contradiction close on the 246 aligned
    pairs": under a declared window rule, "a pair at distance `d` requires the same label at the
    same offset", so either the system is satisfiable and the windows are one repeated passage, or
    one pair falsifies the rule family. Its vertices are **windows/phases**, its constraints are
    same-label **equalities**, and its outcome is a statement about the literal-copy premise. It is
    the **phase dual** of arm A on the same edge list. It does not decide I2228-3's label
    colouring: a pair set can be phase-inconsistent and still admit a two-class relabelling map, and
    a phase-consistent set can admit one too. So the precise statement is: **no accepted
    label-colouring row; one accepted window-phase row exists, is unrun, and is the ranked table's
    own "most decisive item"**.

33. **The synthesis and its ranking both call that row uncosted, but its gather row gives a cost.**
    Stage 5 says "The most decisive item on the list is `I2298-4` … and it has no stated cost, so it
    cannot be scheduled as it stands"; amended at step 2315, the same row is priced at 2 h by its own
    gather row, so it can be scheduled, and the quoted "cannot be scheduled" clause is superseded.
    `results/gather_2303_20261208/ranking.tsv` rank 66 agrees
    (`cost_minutes` = "unstated", `cost_basis` = "row gives no cost"). `GATHER_2298.md` row
    `I2298-4`'s cost cell reads: "2 (equations over published positions; no key, no search)". A
    booking error at the ranking stage; not repaired here, because stage 4's edit is confined to the
    named ranks and summary item 5. It is worth a lane-1 pointer because the "cannot be scheduled"
    conclusion is what keeps the most decisive structural test out of the queue.

34. **The phase system is a copy-premise test, not a class test.** `I2298-4`'s satisfiability needs
    literal same-label agreement at the offset; the record already holds the literal-copy premise
    refuted pairwise (M2: windows 8/9, 12/13 and clauses 10/11 conflict). Its likely outcome is
    therefore falsification of the rule family, which says nothing about whether a class map χ
    exists. That is why the specification keeps S2 (label colouring with parity) separate from
    `I2298-4`'s window-phase equality system even though both use the 246 edges. `F2298-30`'s K4
    precedent is the same shape: "two cribs at fixed positions gave contradictory equations at the
    same phase for every period to 26", a period exclusion, not a label inventory.

35. **The two-class rows entered the screen late and as singletons.** Stage 1's pass history: the
    fourth pass "added the two-colour bipartition row (`I2230-2`)", the fifth "added the three
    published bipartite forms (`F2228-10`)", while `I2228-3` came in with the earlier window
    vocabulary. The two-class evidence was never accumulated as a family, which is consistent with
    the strike being bookkeeping rather than a measurement, and is a reason a reinstatement or a new
    row is the right repair rather than a re-run.

36. **A 41/42 split also names a control-law generator and a clock modulus.** The unnumbered 1247
    prose-control paragraph lists "a 41+42 split" among the C1 generator families ("support
    2/3/5/10, powers of an 83-cycle, affine maps, a 41+42 split, or uniform involutions"), and
    `EYE_FACTS.md` fact 137 (FRESHANGLE 1903) tested "one shared 41-column clock with non-adjacent
    reader columns and one spare" and it failed (71 glyphs, 167 residual clashes, 14.73rd
    percentile, lower-tail p = .1605). Neither is a 41/42 label inventory; with fact 141's row-bit
    split and fact 23's conditional 1247 exclusion, the "41" in the record names at least four
    different objects. Item 12's taxonomy gains two entries.

37. **The tie-size fact measures the equality component's size, not the relabelling graph's
    component count.** Fact 172 (TIESIZE 2034): "The Eye largest component fell in the central 90%
    of every keyed arm", best complete endpoint AUC 0.6797, no size bracket. A large equality
    component is thus unremarkable; it says nothing about how many connected components the 246
    relabelling edges have, which is `I2309-2`'s prediction.

38. **The three redirect targets exist and are null/counting rows.** `I2301-3` ("count repeats as
    families", cost 2), `I2240-21` ("triangulate the null", 2–3 h) and `I2234-7` ("scan statistic,
    the maximum over all body-pair offsets", 3 h) are all `kept`. The redirect therefore preserves
    each question at a different unit or null level, and none of the three is a structural pair
    test; the stage-4 pointers are correct.

39. **No new territory was open.** The lane's `~/eyeloop/RESEARCH_STATE.md` still says every
    territory is read out; this session therefore read only the row-level references the new
    observations needed.

40. **2306's own committed correction says the same thing, in its own words.** The synthesis's
    Corrections item 2: "C07's tested object, however, is the c1/body16 transition graph …, not the
    246 aligned pairs, so the panel-level two-colouring question is unowned rather than answered.
    Restoring it needs one fresh accepted row naming the 246 pairs." Item 4: "L6 is left standing on
    I2228-3 with the strike marked, because nothing kept carries the two-colouring point." So the
    "headline" and the caveat are both in the same corrections block: the headline summarizes
    support rows, the correction states the open question. `I2298-4` names the 246 pairs but carries
    a phase predicate, so the restore condition — a row naming the pairs — is necessary but not
    sufficient; the new row must name the **colouring** predicate.

41. **The planner's 2309 plan and the executing prompt agree on stage 4 and differ on file
    ownership.** The plan says "It writes only a new note and its own receipts: it does not edit the
    synthesis, the docket, the ledger or any pending file another step owns", but its own stage 4
    says "finish 2306's ranked-table repair", and the prompt repeats that order for
    `SYNTHESIS_windows_sets.md`. The later, explicit instruction governs; the repair is confined to
    the ranked prose and summary item 5, and no in-flight step owns the synthesis. Recorded so the
    edit is not read as a lane violation.

42. **The journal states the void closure itself.** Iteration 2306's result: "I2228-3's strike rests
    on a misreading, I2230-2's strike inherits it, and the ledger's closure of the 246-pair
    two-class question is void rather than settled", and it quotes the closing line it calls
    mis-shaped: "the panel's two-class test has no accepted support left in this registry … reads as
    closed when the finding is the opposite: the test was never run on the panel graph." Its 2309
    plan asks "was the two-class test ever run on the graph the panel actually supplies — and if
    not, what precisely would that test be, on which unit, against which null, at what cost?" This
    session's stage-1 verdict matches the planner's own defect note; no claim is new. The same
    paragraph records the ranked list as unrepaired with item 5 as a to-do — exactly what stage 4
    closed.

43. **The existing relabelling null is strongly length-dependent, so the pilot must match per
    length.** `I2240-21`'s own row: "relabelled pairs expect order 100 at `L = 25` and under 1 at
    `L = 34`". The specification's N1/N3 already say "same size and length profile"; this row is the
    quantitative reason a single pooled count over the 25–34 range would be misleading, and it
    argues for reporting the pilot and the panel per length band rather than as one number. No
    value is computed here.

44. **The panel's geometry is itself selected, so N3 is conditional on it and the pilot needs a
    selector-matched variant.** `I2234-14`: "The eighteen windows' match counts are
    winner's-curse-inflated" (proportional bias a function of power, reaching ~60% at low power);
    `I2301-17`: after family withholding "the surviving count is too small to place an interval …
    so the correct outcome is 'undecidable at this power'". N3 keeps the observed window geometry
    and shuffles only the pairings, which is the right power control for a fixed geometry but not a
    null for how the geometry was found. A selector-matched null (re-run the detector on shuffled
    labels and keep whatever windows it finds) is the stronger negative control; the
    specification should state that its verdict is conditional on the 18-window selection, and the
    pilot should either add that variant or record the limitation. No test is run and no count is
    computed here.

45. **A published analogue says a pairing certificate of this kind is strong yet value-free.**
    `F2301-31`: "15 pairs pass 20/20 only with direction known (free direction 13/20, a fail) …
    passing sets recover 1–2.5 of 10 values ('certifies the pairing, not the values')". That is the
    expectation to state beside a passing two-colouring: even a unique-up-to-swap split would
    certify a pairing of classes, not letters, and the record's own nearest analogue recovered only
    a fraction of values. `I2301-7` (kept) already proposes the value-stability test on the 246
    pairs — "in how many *independent* pairs [each correspondence] recurs" — a second kept row that
    uses the same edge list for a different question, so "no accepted support" is only ever about
    the colouring predicate. Supports the pass text's "no values, no key and no reading"; adds no
    measured claim.

46. **Containment would change what an edge means, and a kept row already proposes the test.**
    `I2301-14` (kept, rank 26): "The matched windows may be excerpts, not parallel passages", and
    the containment test asks "whether the shorter text appears *in order* inside a longer attested
    one". If a large share of the 246 pairs is contained rather than symmetrically aligned, the pair
    set counts as "a much smaller number of once-written passages" (C12's reading), and a two-colouring
    over all 246 edges would be pooling excerpt relations with parallel ones. The specification's
    arm A is therefore conditional on the pair set being the recorded 246 as one object; the kept
    containment test is the row that would decide whether that premise holds. No test is run here.

47. **A third kept row uses the same cells for a map-level square test, which a colouring cannot
    see.** `I2240-27` (kept, rank 15, 45–60 min, "stored windows only, no solver"): for each pair
    of recorded alignments sharing a span, recover the induced bijections `f` and `g` from the
    aligned cells and check `f∘g = g∘f`; "partly already covered: EYE_FACTS 34 settles
    noncommutation for the maximal survivor sets by a different certificate, so this idea's residue
    is only the overlapping-pair version, which no recorded step computes". That is a square
    condition on label maps built from the same alignments — still not an odd cycle, but the nearest
    cycle-shaped accepted test. It also marks a scope limit of the specification: S1a/S2 are
    pair-local constraints and cannot detect a noncommuting composition; a map-level variant would be
    a separate, stronger test, and the specification does not pretend to absorb it.

48. **The lane's own state file already carries the question as open and unrun.** `RESEARCH_STATE.md`
    (2026-12-08 12:28 UTC) lists "2309 (in flight) writes the panel two-class test's definition,
    null, pilot design and cost — the one test the record wrongly marks closed", and in the
    2307-docket line: "The two-class question is carried as **open and unrun**, not closed." So the
    planner's live state agrees with stage 1; this note is the specification the state file points
    at, not a revision of it. (The state file's docket mention is quoted as state, not as a read of
    the docket, which is out of bounds for this step.)

49. **The closest published two-colour device reads by *same* colour, not by swap.** `F2284-16`
    (Flabémont–Beaupré 1174): "La devise est formée de lettres alternativement rouges et noires, et,
    pour en lire les deux premiers mots, il faut les composer chacun de lettres de même couleur" —
    a devise that "requires a colour rule to read", with words composed from letters of the same
    colour. That is a **preserve** rule, not a cross rule. The consequence for I2228-3 is
    substantive, not cosmetic: under preserve on the 246 edges, every connected component must be
    monochromatic, so a **non-trivial** split exists iff `c(G) ≥ 2`, and the split is then never
    unique (any grouping of components works). Uniqueness up to swap belongs only to the swap
    reading. So the two readings are two different tests on the same graph — swap is an odd-cycle
    test, preserve is a component-count-plus-nontriviality test (`I2309-2`'s prediction is exactly
    its prerequisite) — and the record's nearest analogue supports the *preserve* one. Lane 1
    should choose the predicate deliberately rather than silently "fixing" the wording.

50. **A closed two-class occupancy expectation exists at N=83, but the record only used it at
    m=1.** `F2237-55` gives `E[Y_n] = N − m(1−α)^n − (N−m)(1−β)^n` and the full inclusion–exclusion
    law for a two-risk-class population; `GATHER_2237` applies it with N=83, m=1 to show occupancy
    separates flat from one-skewed-label. A 41/42-class version (m=41 or 42) would be a cheap
    arithmetic test of whether the observed distinct-label count is compatible with a strongly
    separated class, but it would test *class size*, not a colouring, and the record's flat histogram
    already disfavours strong separation. Recorded as a reference for a future occupancy test, not
    as an idea row (the step's cap of two is used, and it predicts flatness rather than a
    two-colouring property).

51. **"Two-class" also names mute-versus-read, and that row was not audited by 2306.**
    `I2264-1` (2–3 h, synthetic only): "Fit a two-class model in which a subset of labels is mute
    (never emitted as a spoken segment) and the rest are read". That is a class of *emission
    behaviour*, not a colouring of the 246 pairs; it is a further distinct object for item 12's
    taxonomy. It is not in `acceptance.tsv`, which audited only the 184 ids cited by the synthesis,
    so its status is not recorded here — it is not struck, not kept by this step, and it neither
    supports nor closes the panel question.

### Effect on the specification

- **Stage 1:** verdict unchanged (C07 adjacency versus the 246-pair relabelling graph), and no odd
  cycle on the aligned-pair graph is recorded. The "no accepted support left" sentence is now
  qualified in the Answer: no accepted **label-colouring** row; the kept `I2298-4` is an accepted
  **window-phase** row on the same pairs.
- **Stage 2:** a new subsection states the phase dual, so the specification cannot be read as if
  arm A were the only reading of the 246 edges.
- **Stage 3:** a prior-art paragraph distinguishes `I2298-4`, S2's body phase and the label
  colouring; none substitutes for another.
- **Stage 4:** unchanged; the three redirect rows were verified at their own gather rows.
- **Pilot reporting:** item 43 adds that the per-length bands (25–34) must be reported
  separately, because the record's own relabelling null varies by orders of magnitude across that
  range; no statistic changes. Item 44 adds that N3 is conditional on the observed geometry and a
  selector-matched null variant should be added or its absence stated. Item 46 adds that arm A is
  conditional on the 246 being parallel pairs; the kept containment test `I2301-14` is what would
  decide whether excerpt relations are being pooled with parallel ones. Item 47 records that a
  map-level commutativity variant (`I2240-27`, kept) is a stronger, separate test that S1a/S2 do
  not cover. Item 49 makes the preserve reading a real test (`c(G) >= 2`) rather than a vacuous
  one, so the spec's swap default is a choice, not a correction; item 50 records the two-class
  occupancy law as a future class-size check.

### Corrections

- The Answer's sentence about 2306's headline now carries the `I2298-4` qualification; the note's
  first four sessions did not mention that kept row.
- Stage 5's "no stated cost" for `I2298-4` is recorded as a booking error (item 33); the synthesis
  itself is not edited beyond the mandated stage-4 repair.

### Close

Whole-step counts stand: **0 sources, 0 counted information items, 2 ideas**. The 51 numbered
record observations are local-record reading, not counted information items. Nothing readable
appeared; nothing was fitted; no Eye input was opened or hashed.

Close `date -u`: **2026-12-08 12:50 UTC** (108 minutes of the two-hour limit; the specification and
the repair were complete, and the continuation's reading window was used on the kept-row check).

## Sixth session — continuation check (record-only, no new reading)

Clock: reopened **2026-12-08 12:50 UTC**, closed **12:54 UTC**. The fifth session had already spent
the continuation's reading window (108 minutes from 11:04), so this sitting only verified what was
committed and recorded the state of the ignored scratch; no source was opened.

**Checked, all present and committed:**

- `notes/gather/SPEC_2309_twoclass.md` (this file) — stages 1–5, five-line summary, close.
- `results/gather_2309_20261208/` — all four receipts present, `rank_repair.tsv` matching the
  synthesis item 5 text.
- `notes/pending/step2309_IDEAS_ROWS.md` — I2309-1, I2309-2, the grep record and the
  planner-only recommendation.
- `notes/gather/SYNTHESIS_windows_sets.md` — the ten ranks (17, 18, 19, 31, 39, 51, 63, 65, 67, 70)
  are gone from the prose-ranked list with item 5 naming them, and the three redirects
  (43→61 `I2240-21`, 48→57 `I2301-3`, 55→56 `I2234-7`) are in place with deciding entries.
  The stage-4 repair is a shipped change, not a to-do.

**Lane's not-yet-visited list.** `~/eyeloop/RESEARCH_STATE.md` (2026-12-08 12:28 UTC) still reads
"Every territory is read out and no outside corner remains on a named property"; the next lane-3
delta sweep is not due before **2026-12-11 06:58 UTC**. There is therefore no unvisited source on
this lane's list for 2309 to read, which is why the note closes with 0 new sources.

**No new observation, no change to any earlier text.** The graph verdict (different graphs; C07 is
the within-body adjacency graph, I2228-3 is the 246-pair relabelling graph), the unit arms
(246 runnable, 250 same-class constraints, 336 a scoring ledger), the specification and its cost
remain as written; nothing was re-evaluated and no count was recomputed.

**Scratch.** This step wrote no generated files of its own; `generated/` holds 1.8 GiB from earlier
steps (`g38r1411` 315 M largest), all untouched, plus two untracked directories from other steps
(`gather2245c`, `oa1347`) left in place because they are not this step's to delete.

## Seventh session — continuation close (record-only, no new reading)

Clock: reopened **2026-12-08 12:55 UTC**, closed **12:58 UTC**. The continuation's reading window
(110 minutes from 11:04) had already elapsed at 12:54 UTC, and the sixth session had verified the
lane's not-yet-visited list was empty, so this sitting opened no source and added no observation.

**Verified once more, without re-reading:** `notes/gather/SPEC_2309_twoclass.md` (stages 1–5),
`results/gather_2309_20261208/` (four receipts), `notes/pending/step2309_IDEAS_ROWS.md`
(I2309-1, I2309-2, the grep record, the planner-only recommendation), and the stage-4 repair in
`notes/gather/SYNTHESIS_windows_sets.md` at commit `3ae7c04ee` (ten drops, three redirects
43→61, 48→57, 55→56; summary item 5 reads as done). `git status` shows no tracked change and only
two untracked `generated/` directories belonging to other steps.

Whole-step counts stand: **0 sources, 0 information items, 2 ideas**. No readable text appeared;
nothing was fitted, evaluated or recomputed; no Eye input was opened or hashed.
