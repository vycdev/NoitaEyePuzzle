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
rows*, not of the question.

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

The row (`notes/IDEAS.md` line 2722, folded from the 2228 pending file) says, verbatim:

> A reciprocal or small-coordinate state alphabet (Porta-type pairing, bipartite coordinates) forces
> a two-class partition of the 83 labels that every aligned window map preserves, as the worked
> isolog produced ADFGLNORTX versus BCHKLMPSVZ.

> No 2-colouring satisfies all 246 aligned pairs unless the generator has such a pairing; if one
> exists it is unique up to the swap.

Cost column, verbatim: `1.5 h`. The gather row adds the operative recipe: "Enumerate 2-colourings
against the published alignments with a bipartite check, using known-copy positives and count-matched
shuffles."

### I2230-2, quoted

The second struck row (`notes/IDEAS.md` line 46088) says, verbatim:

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
  closures: 4 triangles and 3 four-cycles." The triangles and four-cycles are in the
  **window-coordinate closure/merge graph** — vertices are windows or coordinate closures, an edge is
  a same-offset merge — not the 83 labels.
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
scoring ledger, not a pair list". No pair list is printed, so no edge set exists; the arm is
**BLOCKED_INPUT** until the traversal's aligned positions are exported. Nothing is converted to
246, 281 or anything else.

The three units are not interchangeable. 246 is unique aligned pairs after the 23 endpoint drops;
250 is independent equalities in the 651-class derivation; 336 is a traversal-led scoring ledger.
The register states no conversion among them, and this note makes none.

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
  `χ(a) = χ(b)` everywhere — always satisfiable, so it is not tested by a bipartite check. The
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
  it a SAT result is not interpretable. Cost: `K` shuffles plus `K` solves.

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
the sealed arm-A colouring. Arm C does not run while its pair list is unprinted. Stop at the first of:
both arm-A statistics returned; a predeclared per-arm wall cap; the pilot fails. A cap is UNKNOWN,
not a negative. No re-run after seeing the arm-A verdict, no tuning on the observed panel, no repair
loop; an implementation bug returns to the pilot and re-freezes.

### Inputs, by frozen file name

| input | role | provenance |
|---|---|---|
| `data/derived/messages.json` | the nine label sequences | SHA-256 `b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08`, as pinned in `scripts/rapid_fire_marathon_2_20261025.py`; not re-hashed here |
| `results/fixsize_2041_20261128/STAGE0.json` | the 18 windows, bodies, starts, widths, forks and the 246 alignment coordinates | fact 176 |
| `results/eyegeom_1279_20261110/EYE_GEOMETRY.json` | the 250 equalities, S3 selected branch only (never combine with U) | fact 46 |
| `results/readorder_2116_20261130/STAGE2.json` | the 336 traversal ledger, if a pair list is exported | fact 187 |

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
- **Arm C blocked:** nothing about the eyes; the missing input is named above.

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

**Check.** Every quoted id was re-read at its own row: C07 at `notes/IDEAS.md` line 23685 and
`RAPID_FIRE_MARATHON_2_20261025.md` line 47; I2228-3 at line 2722; I2230-2 at line 46088; the 2306
verdicts at `AUDIT_2306_counts.md` lines 74–89 and 219–220; facts 9, 34, 43, 46, 57, 71, 151, 176
and 187 at their own entries. The C07 script lines and the STAGE0 header were checked in place. No
count was recomputed, and no formula was evaluated.

## Five-line close

1. **Graph verdict:** different graphs — C07 is the c1/body16 adjacency graph, I2228-3 is the 246
   aligned-pair relabelling graph, same 83-label vertex set; the closure lapses.
2. **Unit arms:** 246 unique pairs (runnable, primary), 250 equalities (same-class constraints,
   jointly informative only), 336 aligned pairs (a scoring ledger with no printed pair list);
   nothing converted.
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
