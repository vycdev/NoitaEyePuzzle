# W762 — Can a seeded clock drive the five unresolved spelling tables? (Claude Opus agent, claude-opus-5-5, 15:52–17:45 UTC)

## Result

I tested W738's five undecided three-spellings cells with the shared clock digit taken from the continuing
Park–Miller generator (R(3) or F(3) from each matched stop) plus a word: none, the eight W709 keywords, and every word
of period 1-12, then (follow-up) every period up to 24 and selected periods up to 120.
**All 252 frozen runs are excluded**, and so are all 264 follow-up runs for periods 13-108: each closes by explicit
GF(3) contradictions (tiny trees, at most 2,817 nodes in the frozen menu) that an independent program replays, so the
seeded clock does make these cells decidable, and the answer is no. Planted texts survive under their own clock and
are excluded under the other digit function, but random packets are excluded just as fast as the eyes, so this
closes the clock source without saying anything special about the eyes. Period 120 and W738's free clock (every
digit unknown) stay UNKNOWN at the node or time cap; other clock rules, machines and tables are untouched.

## Test as fixed before running

Fixed 2026-12-14 16:02 UTC, before any eye cell was run (the tiny controls had run; the planted controls were
running and finished, all passing, before the first eye run at 16:03).
Tier 1 exact necessary-condition test over a declared family; no fitted key, no plaintext search, no gate.
Spec: [W762 in the queue](IDEA_QUEUE.md) (batch 46). Builds on [W738](WORK_W738.md) (its five ternary cells stayed
UNKNOWN after 20-minute SAT solves with a free clock digit at every position), [W713](WORK_W713.md) (selector
equations, packet builder) and [W688](WORK_W688.md)/[W697](WORK_W697.md) (the extra end-of-loop draw, state 1914101305).

* **Machines and packets (unchanged from W738).** W713's `frames.py` (W701 rank reader) on `data/derived/messages.json`,
  re-checked against `trigrams.csv`, the W671 deal file and all pairwise opening lengths. Machine M U1: read slot r of
  card c, reject r=0, rank y=r-1, swap r with slot 0, rotate slots 1..82 left by r. c1 start (F3) from the deck B;
  c3 start (F2) with card 5 swapped to slot 0. The five cells are exactly W738's open ternary cells:
  D9 c3 (F2) j=1,2; D9 c1 (F3) j=1,2; D c1 (F3) j=1.
* **Family.** 27 letters x 3 tags + one spare spelling (a quartet holding all three tags, one repeated) = 82 ranks.
  Unknown grouping, binary selector L(letter), two tables H0,H1: letters -> GF(3), tag T(rank). For every panel and
  payload clock t>=2 (t counted from 0 at the first payload symbol, reset per panel):
  `T(y[t]) = k[t] + H_b(y[t-3+j])`, `b = L(y[t-j])`, with **k[t] = d[t] + w[t mod m] (mod 3)**.
  Different letters may share a profile (L,H0,H1).
* **Clock digits d.** From each matched stop, one Park–Miller draw per payload clock including t=0,1
  (s <- 16807 s mod p before each draw; d[t] uses the (t+1)-th draw), the same for every panel (W679: one common
  start). Digit R(3) = floor((2s + floor(p/2))/p) or F(3) = floor(3s/p). Stops: D9 cells use 1465118639 (D9 after nine
  draws); the D cell uses 278659395 (after 82) and 1914101305 (after one further R(1)). This gives 4 x 2 + 1 x 2 x 2 =
  **12 clock cells**.
* **Words w (menu).** Per clock cell: (i) literal streams first: w=0 and the eight W709 keywords (NOITA, SAMPO, LUMIKKI,
  SALAKIELI, KIRJOKANSI, TAIVAANNUPPI, KORTITRIIMUJA, EIVÄLTTÄMÄTTÄTIEDÄMITÄTULEE), w[i] = (Unicode code point of the
  i-th letter) mod 3, cyclic from t=0; (ii) **every** ternary word of period m=1..12 as m explicit unknown GF(3)
  columns (a common constant is absorbed into H, so period m covers 3^(m-1) words up to that constant; period m also
  covers every period dividing m). Menu: 12 clock cells x (9 literal + 12 period arms) = **252 runs**, covering
  8 literal keywords plus sum_m 3^(m-1) = 265,720 words per clock cell (3,188,640 word x clock settings, with overlaps
  between periods). Each period is reported separately.
* **Method (exact).** Depth-first branching on the selector bit of each rank in a fixed greedy static order (most
  frequent selector first; then the rank whose events touch most already-touched tag/table-input ranks), with exact
  incremental GF(3) elimination of all decided events over the unknowns T(82), H0(82), H1(82) and the m word columns.
  A node is closed only by a **linear contradiction** (the decided events imply 0 = nonzero); the combination of
  original events producing it is tracked and written as a certificate. The global symmetry (swap H0 and H1, flip every
  selector) fixes the first branched bit to 0. Rank-level selectors and tables are a relaxation of the letter-level
  family, so linear closure is sound. A **leaf** (every seen rank's selector decided, system consistent) is decided
  exactly: the affine solution set projected on (T,H0,H1) is enumerated when its dimension is <= 14 and tested for the
  grouping (every profile class (L,H0,H1) balanced in tags except exactly one class with counts (n+1,n,n), n>=1; ranks
  never seen in any event are wildcards). Dimension > 14 = UNKNOWN leaf.
* **Independent check.** A separate pure-Python replay (`checkcert.py`, no code shared with the C++ search) verifies
  every certificate: each listed event's selector is decided on its path, the GF(3) combination cancels every unknown
  (T, H_b, word columns) and leaves a nonzero constant. It then checks that the closed paths are prefix-free with Kraft
  measure exactly 1/2 (a complete cover of the symmetry-reduced selector space). A surviving leaf's witness is replayed
  by direct event equations (one word value per residue) and an independent grouping count; witnesses are kept in
  memory only.
* **Caps.** 5,000,000 nodes and 1,800 s per run (one single-threaded traversal), at most two processes at once.
* **Success/failure rule.** A run is EXCLUDED only if the tree closes with no surviving or UNKNOWN leaf and the
  certificate replay passes with a complete cover. A leaf passing the grouping check means the family is not excluded
  for that clock and word: then report exactly what the system forces (which ranks' tags/selectors are determined)
  and decode only what is forced; nothing is fitted. Caps, UNKNOWN leaves or failed replays are UNKNOWN. Verdict
  NOTHING if all 252 runs are EXCLUDED; UNCLEAR if any is UNKNOWN; SIGNAL only for readable forced text.
* **Controls (must pass before the eye cells are read).** (a) Tiny exhaustive packets (4 and 7 ranks, both lags,
  periods 1..3, random and planted, period columns and literal words): brute force straight from the family
  definition (W738's grouping enumerator, every selector, both tables, every word) must agree with every decided
  status, and every exclusion's certificates must replay. (b) Ten full-size EN27 Kalevala plants (letter-level
  selector and two tables, spare twin, hidden period m_true in {1,2,3,4,5,7,9,12}, all five cells, both lags, all
  three stops, both digit functions, physical round trip through the machine): the true period and the true literal
  word must not be excluded (witness replayed); the other digit function at the true period and a period not divisible
  by m_true are expected excluded, with certificates replayed (power, reported). (c) Structure-matched random packets
  (uniform ranks with the eyes' panel lengths and shared openings copied, no adjacent repeat) on every cell and clock at
  periods 1 and 12: exclusion rate reported, to show whether any exclusion is generic.
* **Scope.** Exclusion covers only this family with these clock streams and words, on these five seeded U1 paths.
  It says nothing about arbitrary clocks (W738's free digit stays UNKNOWN), other tables, machines or homophones.

### Follow-up 1 — longer words and the free clock

Fixed 2026-12-14 16:06 UTC, after the 252-run main result (all EXCLUDED) and after probing tree growth on one
random structure-matched packet only (periods 20-136), before any eye run beyond period 12. Same family, five cells,
12 clock cells, caps (5,000,000 nodes, 1,800 s per run), certificate replay and rule; the solver's column limit is
raised from 320 to 384 (word periods up to 138), nothing else changes.
* **Periods.** Per clock cell, ascending: every m = 13..24 (with the main run: every word of length <= 24), then
  m = 27, 30, 36, 40, 48, 60, 72, 84, 96, 108, 120 (each also covers every period dividing it). A clock cell's ascent
  stops at its first period that is not EXCLUDED; later periods in that clock cell are reported as not run.
* **Free clock.** Period m = longest payload (134 for c3, 136 for c1): every clock has its own unknown word value,
  so the digit stream is absorbed and the run is exactly W738's open ternary cell (without W738's oversized-class
  and partner rules); run once per machine cell, same cap. A cap is UNKNOWN.
* **Controls first.** Two more EN27 plants with hidden periods 24 and 60 (true period must not be excluded; the
  other digit function at the true period is expected excluded, certificates replayed); the ten earlier plants are
  re-run on the rebuilt solver and must give the same statuses.
* **Budget.** Stop launching new runs at 17:20 UTC; anything not finished is reported as not run.

## What was run

All work in a private folder, then copied to `scripts/work/W762/` and `results/work/W762/`. Windows 11, Python 3.12
(numpy only in the tiny brute force), clang++ 21 (`-O3 -std=c++17`), Node.js 24 (already installed). W713's
`frames.py`/`controls.py` and W701's `w701lib.py` were used unchanged from origin/main (read from an exported
mirror of the exact paths); W738's `w738lib.groupings` supplies the brute-force grouping enumerator.

```sh
d=scripts/work/W762; clang++ -O3 -std=c++17 $d/w762.cpp -o $d/w762.exe
python -X utf8 $d/tiny.py 120          # (a) brute force vs search, certificates replayed  -> tiny_out.json
python -X utf8 $d/plants.py 12 plants2_out.json   # (b) 12 EN27 plants (first 10 = plants_out.json)
python -X utf8 $d/nulls.py 2           # (c) 48 structure-matched random packets           -> nulls_out.json
python -X utf8 $d/eye.py               # main: 252 eye runs, Python replay                 -> eye_out.json
python -X utf8 $d/validate_node.py     # Node replay vs Python replay, tamper tests        -> validate_node_out.json
W762_CHECKER=node python -X utf8 $d/eye_long.py   # Follow-up 1                         -> eye_long_out.json
```

* `w762.cpp`: the branch search. Bit-sliced GF(3) rows over the word columns (first), T, H0, H1, each carrying the
  GF(3) combination of original events that produced it; a contradiction row is the certificate. `w762lib.py`:
  packets, events (payload clock t), digit streams, static order, driver. `checkcert.py` (Python) and
  `checkcert.mjs` (Node.js) are the two independent certificate replays; neither shares code with the search.
* The main run used the Python replay. In Follow-up 1 the Python replay took about 7.5 minutes per run at period 108
  (1.8 million certificates), which would have pushed half the declared periods past the 17:20 cut-off. At 16:20 the
  run was stopped (its own processes killed, verified) and replaced by the Node.js replay, after checking it against
  the Python replay on 61 eye certificate files (96,317 certificates: identical counts and complete covers; both
  replays reject all 61 files with one flipped coefficient and all 61 with one certificate removed). The restarted
  run recomputed every period from scratch (the search is deterministic; node counts before and after the restart
  agree wherever both exist). A second restart at 16:33 only moved the five free-clock runs after the period ascent
  (they spent their time enumerating leaves and would have starved the ascent); the one free-clock run finished
  before that restart (D9 c3 j=2: node cap at 52.7 s) is reported below.
* Witnesses (plants only) were replayed and dropped; nothing from any eye run was decoded or retained, because no
  eye leaf was ever reached.

## Results

### Controls (all passed before the first eye run)

* **(a) Tiny exhaustive, 240 decisions** (120 packets of 4 or 7 ranks, both lags, periods 1-3, one third planted;
  each as period columns and as the literal word). Brute force from the family definition: 0 disagreements. The
  search excluded 75 (all infeasible by brute force; all 108 certificates replayed, complete covers), found 126
  verified-feasible (SAT) and left 39 feasible 7-rank packets UNKNOWN at a leaf above the enumeration limit. It never
  excluded a feasible packet.
* **(b) Twelve full-size EN27 plants** (12,216 Kalevala characters, all five cells, both lags, all three stops, both
  digit functions, hidden periods 1, 2, 3, 4, 5, 7, 9, 12, 12, 7, 24, 60; 6-14 of the 82 ranks unseen per plant).
  True clock and period: never excluded (5 SAT with the witness replayed by direct event equations and a separate
  grouping count, 7 UNKNOWN at a leaf whose free dimension exceeds 14 because rare letters leave ranks partly
  unseen); the true literal word gives the same statuses. Other digit function at the true period: **12/12 excluded**
  (at 1-5 nodes, certificates replayed). Period not divisible by the true one: 10/11 excluded; the exception (plant
  762107) has the constant hidden word [1,1], which every period contains, so it is not a failure. The first ten plants
  gave identical statuses on the rebuilt (wider) solver.
* **(c) Structure-matched random packets.** 48 packets (uniform ranks, the eyes' panel lengths, shared openings
  copied) on every cell and clock at w=0 and period 12: **48/48 excluded**, 32,328 certificates replayed; median /
  maximum nodes 171 / 407 (w=0) and 2,003 / 7,763 (period 12). So exclusion is the generic outcome for any packet
  that was not produced by the rule; the test discriminates the clock (b) rather than anything special in the eyes.

### Main run on the eyes (frozen test): 252 / 252 EXCLUDED

Every run closed by linear contradictions alone (no leaf was ever reached), 131,160 nodes and 65,706 closed
branches in all, every certificate replayed by `checkcert.py` with a complete cover (Kraft measure 1/2).

| Arm (12 clock cells each) | EXCLUDED | max nodes | max depth | certificates replayed |
|---|---:|---:|---:|---:|
| w = 0 | 12 | 241 | 10 | 875 |
| NOITA | 12 | 311 | 10 | 993 |
| SAMPO | 12 | 243 | 11 | 1,009 |
| LUMIKKI | 12 | 633 | 11 | 985 |
| SALAKIELI | 12 | 237 | 10 | 937 |
| KIRJOKANSI | 12 | 205 | 10 | 805 |
| TAIVAANNUPPI | 12 | 323 | 10 | 906 |
| KORTITRIIMUJA | 12 | 239 | 10 | 882 |
| EIVÄLTTÄMÄTTÄTIEDÄMITÄTULEE | 12 | 229 | 9 | 798 |
| period 1 | 12 | 241 | 10 | 875 |
| period 2 | 12 | 257 | 11 | 1,177 |
| period 3 | 12 | 451 | 10 | 1,895 |
| period 4 | 12 | 467 | 11 | 2,392 |
| period 5 | 12 | 1,093 | 11 | 3,471 |
| period 6 | 12 | 1,259 | 11 | 4,065 |
| period 7 | 12 | 1,369 | 12 | 5,414 |
| period 8 | 12 | 1,219 | 12 | 5,240 |
| period 9 | 12 | 1,827 | 12 | 7,637 |
| period 10 | 12 | 2,135 | 12 | 7,266 |
| period 11 | 12 | 2,163 | 12 | 9,697 |
| period 12 | 12 | 2,817 | 12 | 8,387 |

Period 1 reproduces w=0 exactly (same nodes and closures), as the absorbed constant requires. Per clock cell the
21 arms took 8,559-14,347 nodes. The trees are the same size as for random packets (control c): a contradiction
appears once about 10-12 selector bits are decided. So with the clock digit tied to the continuing generator plus
any word of length up to 12 (or any of the eight keywords), no letter grouping, selector and pair of tables
reproduces the nine panels on any of the five paths. This answers the queue's question: the seeded clock does make
W738's ternary cells decidable, and the answer is no.

### Follow-up 1 — longer words: periods 13-108 EXCLUDED, period 120 UNKNOWN (cap)

| Period | clock cells | EXCLUDED | max nodes | max depth | certificates replayed |
|---:|---:|---:|---:|---:|---:|
| 13 | 12 | 12 | 2,859 | 12 | 11,840 |
| 14 | 12 | 12 | 3,259 | 13 | 14,466 |
| 15 | 12 | 12 | 3,511 | 13 | 16,290 |
| 16 | 12 | 12 | 4,221 | 13 | 18,716 |
| 17 | 12 | 12 | 4,675 | 13 | 20,528 |
| 18 | 12 | 12 | 5,303 | 13 | 23,849 |
| 19 | 12 | 12 | 5,431 | 14 | 25,412 |
| 20 | 12 | 12 | 6,465 | 13 | 27,788 |
| 21 | 12 | 12 | 6,843 | 14 | 32,641 |
| 22 | 12 | 12 | 7,495 | 14 | 34,387 |
| 23 | 12 | 12 | 7,733 | 14 | 40,488 |
| 24 | 12 | 12 | 9,343 | 15 | 22,229 |
| 27 | 12 | 12 | 11,135 | 15 | 59,683 |
| 30 | 12 | 12 | 14,115 | 15 | 67,046 |
| 36 | 12 | 12 | 24,369 | 16 | 131,751 |
| 40 | 12 | 12 | 35,397 | 16 | 177,175 |
| 48 | 12 | 12 | 66,153 | 17 | 373,607 |
| 60 | 12 | 12 | 163,585 | 18 | 889,993 |
| 72 | 12 | 12 | 388,489 | 20 | 2,080,760 |
| 84 | 12 | 12 | 749,457 | 21 | 3,869,751 |
| 96 | 12 | 12 | 1,899,443 | 22 | 8,964,135 |
| 108 | 12 | 12 | 3,567,705 | 23 | 18,631,475 |
| 120 | 12 | 0 (node cap 12/12) | 5,000,001 | 35 | - |

264 of 276 runs EXCLUDED (71,067,756 nodes; 35,534,010 certificates replayed by the Node.js replay, every cover
complete); all 12 period-120 runs hit the 5,000,000-node cap and are UNKNOWN. Node counts of the 44 runs that also
finished before the 16:20 restart are identical. With the main run, **every word of period <= 24 is excluded on every
path and clock**, and so is every word whose period divides 27, 30, 36, 40, 48, 60, 72, 84, 96 or 108 (for example
28, 32, 42, 54). The R(3) and F(3) streams give nearly equal tree sizes from period 60 on: with periods that long,
most clocks have their own word value and the generator digits are almost absorbed. One random packet probed before
the follow-up behaved the same way (period 90 closed at 685,941 nodes, 120 capped).

### Follow-up 1 — free clock (W738's own question): UNKNOWN

| Cell | period | status | nodes | closed by contradiction | leaves (all consistent) | leaves failing grouping | leaves above dim 14 |
|---|---:|---|---:|---:|---:|---:|---:|
| D9 c3 (F2) j=1 | 134 | time cap (1,801 s) | 4,717,568 | 0 | 2,358,752 | 1,097 | 2,357,655 |
| D9 c3 (F2) j=2 | 134 | node cap (37 s) | 5,000,001 | 0 | 2,499,966 | 0 | 2,499,966 |
| D9 c1 (F3) j=1 | 136 | time cap (1,806 s) | 3,846,144 | 0 | 1,923,039 | 983 | 1,922,056 |
| D9 c1 (F3) j=2 | 136 | not run (17:20 cut-off) | | | | | |
| D c1 (F3) j=1 | 136 | not run (17:20 cut-off) | | | | | |

With a free digit at every clock, the rank-level linear system never becomes contradictory (0 closures in 13.6
million nodes): every selector assignment is a consistent leaf, and almost every leaf has more than 14 free
dimensions. The seeded clock is what makes the frozen menu decidable; without it this method has no purchase, which is
why W738's SAT solves stalled. The free-clock cells stay UNKNOWN.

## Limits

* Scope: only W738's family (27 letters x 3 spellings + one spare, one binary selector of the letter j back, two
  tables of the letter 3-j back, a tag shared by all panels at each clock) on the five seeded U1 paths, with the clock
  digit equal to R(3) or F(3) of the continuing Park–Miller draws (one draw per payload clock, from t=0, the same for
  every panel) from the three matched stops, plus the listed words. Other digit rules (more than one draw per symbol,
  draws counted across panels, other stops, offsets, other moduli), other machines, laws and homophone layouts are
  untouched.
* The exclusions rest on explicit GF(3) contradictions, each replayed by a separate program (Python for the main
  run, Node.js for Follow-up 1, the two checked against each other), plus the exact table-swap symmetry that fixes the
  first branched selector. They use a rank-level relaxation (each rank's selector and tables free), so they hold a
  fortiori for the letter-level family; the grouping rule was never needed. No SAT solver was used.
* The exclusion is generic: every structure-matched random packet is excluded just as fast, so it says the clock
  source is wrong for these paths, not that the eyes carry special structure. Natural-text plants under a wrong
  clock fail at the first branch (repeated rank trigrams), the eyes only after ~10 branches, like random packets.
* The free clock (W738's own open question, every clock digit unknown) stays UNKNOWN: three of five cells were run and all capped with zero linear
  closures; two were not run by the declared 17:20 cut-off. Periods 109-133 other than divisors of 108 were not run.
* Positive plants with rare letters often end at an over-dimension leaf (UNKNOWN, not excluded); this weakens the
  leaf check as a SAT finder but not any exclusion, since no eye run reached a leaf.

## Next

1. W738's free clock needs letter-level pruning: linear closure never fires there (0 of 13.6 million nodes), so
   add W738's oversized-class and partner rules at inner nodes, or a SAT run with a self-written RUP proof checker,
   before trying it again (about 90 minutes; outcome uncertain).
2. Run the same certified search on W713's other capped two-table cells and on the binary cells with a seeded clock,
   if a different clock source (e.g. one draw per glyph across all panels in reading order) is proposed (about
   30 minutes per clock rule).

WORK_SUMMARY id=W762 verdict=NOTHING readable=no gate=none eye_data=yes minutes=113
