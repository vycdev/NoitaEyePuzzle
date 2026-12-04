# W315 — Decide the minimum fixed-hold support and check transfer to E5 (Codex worker, GPT-6.2 Sol, 2026-12-04T22:29:18Z–2026-12-04T23:41:23Z UTC)

## Result

The first eight suffixes require at least 54 read sites under the fixed-hold model. The sealed placement uses 60 sites.
E5 required 15 additional sites with that placement unchanged.
The all-nine minimum lies between 57 and 61 sites, leaving strict growth in the global optimum unresolved.
A receipt-write failure prevented retaining the original 59-site witness. The retained placements re-emit the tested suffixes exactly, with no plaintext recovered.

## Test as fixed before running

Fixed at 2026-12-04T22:30:04Z before loading either derived ciphertext file. The
first objective uses E1,W1,E2,W2,E3,W3,E4,W4 in natural order. The second adds E5.
In both objectives use only raw indices [2,end), reset the suffix clock and the
identity deck per panel, hold 66 fixed, emit then exchange with the hold then
advance each cycle one site. The only partition is 2+2+2+2+2+35+37. Count the
union of physical read sites across the chosen panels, summing over the seven
cycles. Do not assign plaintext names, score language or recover a cipher key.

Allowed inputs are the two named derived files, the W271 and W293 notes and named
source dependencies in the queue, the W293 decision and relaxations, and the W271
reconciled decision. Pin these three result receipts at
`800a158f32c45bfb5ca30b575d99b95e219d7b3302ab214c5d3a895ffff44211`,
`f0dd67433c9a6bda8b5d1df9a50ec5d5ba1e7d8987c3902628f697f3f8b0ab4c`
and `0b30a024274515a36e377f84077d49acaa87039bf55dfcf96747f105ae29b801`.
Reuse W293's literal JSON frame and its independent CSV inverse-address frame
with W251's JSON triangle parser. Compare all demanded ticks and ordered events,
the inherited frame digest and source pins. Every first-eight label has an odd
tick, so each two-cycle uses both sites regardless of pairing. The inherited
marginal floors are 20 on length 35 and 19 on length 37, giving 49 overall.
The sorted identity partition is a legal initial upper witness with at most
82 sites. Record its measured cost via the two emitters.

Start exact incumbent search at (10,20,19). Share the incumbent, marginal
exclusions, anchored support catalogs and their checked prefixes over all
allocations within one branch-and-bound per objective. Visit cap sums in
increasing order below the incumbent, taking length-35 caps in ascending order
for ties. The complete ceiling menu at a sum consists of the two inherited
marginal floors through their cycle lengths and the five forced pairs. Rotate
each long cycle so its earliest member is at origin zero, ranking by decreasing
modular demand count then numeric label. At each anchor enumerate exact
cardinality supports containing its demands. Smaller sets pad to a catalog
support. Apply the distinct-label and nonempty-domain tests and Hall matching
as sites are omitted. Save checked coverage in support-menu coordinates and
retain any uncovered intervals. Exhausted marginal catalogs with no supports
eliminate the relevant allocations. For surviving support pairs, solve one
matching from both cycles' non-anchor origins to distinct labels, keeping both
anchors fixed and unavailable to other origins. This tests all disjoint
completions without enumerating equivalent orders within each support.
Unmatched labels can form the five pairs in numeric order. A checked negative
requires complete coverage of the relevant catalogs and simultaneous matching
pairs, or a checked stronger certificate that covers the entire allocation.
Run a deterministic structural incumbent improvement after the first exact
allocation begins, and check every incumbent claimed in the receipt. The
heuristic supplies upper bounds only. Freeze the search ordering and CPU
partition before the first launch.

Allow 1,200 aggregate CPU seconds per objective, including independent
certificate checks and witness replay. A fixed current witness with a certified
global floor of the same cost proves the optimum. Sealed first-eight work
includes the earliest checked optimum witness encountered in the frozen
traversal if an optimum is settled. Before deriving or using any E5 demands,
write that seal, including the code and receipt hashes. Replay the frozen
first-eight placement on E5 unchanged, counting selectors already in the
first-eight support, new sites, and the full union. If the first optimum is
unresolved, label this as incumbent replay and grade no optimum-witness
prediction. Optimize the all-nine union in a separate branch-and-bound. A
checked all-nine floor above the first-eight checked upper bound suffices to
prove unavoidable transfer cost. An all-nine witness meeting a checked
first-eight floor proves equal minima. All other outcomes leave the reported
intervals or transfer loss unresolved. The E5 result is fresh within this
specific test of the fixed placement and partition. The two corpus source
hashes and published all-nine lengths and summaries were already known.

Qualify on tiny exact enumerations of anchored placements and coupled minimum
support, compared with an exhaustive permutation oracle that uses literal
modular residues. Check a full-size supplied compatible extension and a
deliberately conflicting suffix at the supplied budget; prove what the
conflict forces or show how much fixed-placement support it adds. Independently
check negative pruning and interval coverage, including a corrupted rejection
and missing coverage, and re-emit both Eye witnesses by literal physical moves
and the inverse-destination replay. The menu is an exact feasibility search
with no p-values. The controls are exhaustive truths, fixed physical tapes and
tampered proofs. A cap is UNKNOWN and carries only the last checked bounds.

The targeted searches in `notes/IDEAS.md` and `data/research-map.json` found
I2145-2 and the common-reset fixed-hold branch, with lower bounds from earlier
relaxations. W271 and W293 already excluded costs through 48. W293's two
replays closed the nine remaining length-35 anchors at ceiling 19 and found no
marginal to complement. W315 starts at 49 and asks for a full disjoint placement
and E5 transfer under an unchanged first-eight placement. No lower ceiling
is rerun as an Eye objective.

### Traversal and witness selection

Fixed at 2026-12-04T22:39:39Z before the target launch. The finite menu has 304
ceiling allocations, including the legal 82-site endpoint. The active menu is
the subset below the checked incumbent and at or above the checked floor. The
first eight spend up to 45 CPU seconds starting (10,20,19), beginning with
length 37 at 19 and alternating the incomplete catalogs by their prior advances.
Then each objective spends at most 110 CPU seconds improving its upper witness
with seeded fixed-cardinality support proposals and a weighted Hungarian
assignment. The seeds are 31520261204 and 31520261205. Every improvement is
replayed on both inputs. Afterward use six-CPU-second turns in the shared exact
search. Eleven turns out of twelve choose the lowest viable sum, and every
twelfth chooses the least visited viable allocation with the same sum and
cap tie order. Stop the search twelve CPU seconds before the combined cap to
allow receipt generation, replay bookkeeping and sealing. The first verified
witness to attain a later-certified optimum is the frozen optimum witness.
An improvement that has yet to meet a checked floor stays an incumbent.

The catalog orders optional sites by decreasing number of eliminated
label-origin edges, then ascending physical coordinate. Each rejection record
contains an omitted-site prefix and a Hall-deficient subset of origins. The
independent checker reconstructs domains by literal modular subtraction and
verifies the exact lexicographic interval. A completed support is a singleton
in that interval order. Chunks pause after 350,000 records, 250,000 survivors
or their CPU allowance. Receipts retain verified endpoints and per-chunk hashes
and record counts, so the exact proof records can be regenerated without
relying on a repeated timing cutoff. The joint search walks deterministic
96-by-96 tiles, recomputes each support neighborhood via literal omitted
residues, checks the Hall deficit of every rejection, and records the first
unvisited tile coordinate on a cap. No unverified interval counts toward the
floor.

### Follow-up — Stitch the lower evidence and regenerate proof fragments

Fixed at 2026-12-04T22:43:28Z before either objective finished. Use the same
two inputs and sealed objective receipts. Recompute the anchor menus, interval
endpoints, candidate counts and marginal coverage from the CSV inverse tape.
Independently count read sites by moving each card's recorded physical
address under the cycle permutation. Reconcile all incumbent costs, the
joint-pair test totals and the lower-bound implication across the full
ceiling grid. Regenerate up to four proof fragments per objective from their
record counts and starting ranks. Prioritize exhausted empty marginals, and
then any partial frontiers, with period ascending, cap and rank descending,
and the latest checked chunk first. Require byte-for-byte fragment agreement
and verify all included Hall sets again. Permit up to 5.5 CPU seconds per
objective within its remaining allowance. A mismatch invalidates the affected
bound or witness. Open intervals remain open.

### Follow-up — Does E5 fit the frozen read-bank shapes after reassignment?

Also fixed at 2026-12-04T22:43:28Z before generating any E5 demand. Use the two
long-cycle read banks of the sealed first-eight witness as coordinate
subsets. Permit any global reassignment of labels to the 72 long-cycle
origins, keeping the five pairs available for leftover labels. Compare the
first-eight graph and the all-nine graph, and verify any rejection by a
literal Hall neighborhood. If the full suffix fails, find the earliest
failing E5 prefix and independently replay a witness for the preceding prefix.
Enumerate every bank extension of zero, one and two sites in ascending count,
cycle and coordinate order, stopping at the first literal joint witness.
Only exhaustively checked lower tiers establish that many added sites are
necessary within the frozen shapes. Use the compatible and conflicting
full-size controls and allow at most three CPU seconds within the all-nine
budget. This is a fixed-shape experiment with arbitrary reassignment and
says nothing universal about different shapes.

At 2026-12-04T23:23:26Z the conflicting synthetic control was extended
with a linear prefix scan. Its first failing prefix must agree with the
binary search and the preceding prefix must have a literal replay.

A newly certified global exclusion or settled optimum in this exact menu
counts as SIGNAL in the scope of the declared model, as in W293. Verified
placements alone delimit the interval. Use UNCLEAR if the new search only
narrows an upper without a new floor, exact optimum or strict transfer loss.

The independent replay also includes a hand-built disjointness control, fixed
at 2026-12-04T22:46:52Z. On lengths 3 and 4, let six of nine labels have the
single odd ticks 1,3,5,7,9,11 and three labels demand ticks 0 through 7.
Both banks must have marginal completions at caps (1,2). There are only six
labels eligible for the seven long-cycle origins. Require zero joint
completions with a fully checked support-pair cover.

At 2026-12-04T22:49:03Z, before deriving E5's demands, the closeout replay
also fixed a projection check. Restrict every checked all-nine incumbent
to the first eight suffixes and count its sites with the independent
physical address replay. A smaller cost is a valid additional upper
bound for the first-eight objective. Record it separately and retain the
sealed placement as the only witness used for the prospective E5 replay.

Fixed at 2026-12-04T22:55:58Z. If a positive marginal catalog closes, reserve
one of the four regenerated fragments for the earliest positive fragment
of the smallest period and ceiling with such a catalog. Recover its first
support and match it independently using sets of shifted literal ticks.
Verify every claimed label and origin. This certifies a marginal witness
while leaving the joint decision to the complete two-cycle search.

Fixed at 2026-12-04T22:59:52Z. For a closed disjoint allocation with at
most 2,000 support pairs, prioritize regenerating its positive fragments
within the same closeout CPU allowance. Independently rebuild all edges from
explicit shifted tick sets. Check every pair for a shared anchor, the
distinct-label bound and, if needed, a separate Python matching. Require the
same classification totals as the native proof before claiming corroboration
through this additional route. A closeout cap leaves this extra replay open
and does not extend the objective or its certified interval.

## What was run

The original first-eight driver completed the search and saved all checked
support intervals. Its final JSON write failed on a NumPy integer before
writing the seal. Recovery was fixed at 2026-12-04T23:11:59Z before E5 access.
Rebuild the receipt from the original interval recipe, independently verify
the 34 closed pairs, and rerun the original deterministic incumbent sequence
only until its reported 59-site witness is reproduced or the remaining
allowance expires. Use the best independently replayed witness if the latter
happens. Charge the original search conservatively at 1,189 CPU seconds.
Allow the recovery no more than nine CPU seconds. The standalone regeneration
of all positive certificates reached its 3.5-second cap. At
2026-12-04T23:12:41Z the remaining recovery allowance was reserved for
regenerating the witness. The receipt retains the original traversal's
34 independently checked pair rejections and marks the extra replay open.
The all-nine launcher
converts NumPy integers at serialization, with the original qualified solver
and selection rules intact.

The first E5 launch stopped before computing a ninth demand because the
derived files store the panel key as `east5`. At 2026-12-04T23:14:34Z the
reader adapter was fixed to translate just that name to the already fixed
E5 reader. The raw indices, hold, reset, controls, solver and selection
remain those in the predeclared test. The first-eight seal predates both
E5 launch attempts.

Used the installed Python 3.12.15 environment with NumPy 2.5.4 and SciPy
1.18.1, and Apple Clang 21. The first qualification attempt stopped at an
inherited module-name collision before loading target data. The local fixture
module was renamed and the tiny controls were strengthened before qualification
and target launch. Code pins are in the qualification and both objective
receipts.

```sh
mkdir -p generated/work_W315 results/work/W315
export TMPDIR="$PWD/generated/work_W315"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
~/eyeloop/venv/bin/python -B scripts/work/W315/run.py controls
~/eyeloop/venv/bin/python -B scripts/work/W315/run.py eight
~/eyeloop/venv/bin/python -B scripts/work/W315/recover315.py eight
~/eyeloop/venv/bin/python -B scripts/work/W315/verify315.py eight
~/eyeloop/venv/bin/python -B scripts/work/W315/recover315.py nine  # stopped at panel-key lookup
~/eyeloop/venv/bin/python -B scripts/work/W315/run_nine315.py
~/eyeloop/venv/bin/python -B scripts/work/W315/verify315.py nine
~/eyeloop/venv/bin/python -B scripts/work/W315/fixed_banks.py
```

[Optimization driver](../../scripts/work/W315/run.py) ·
[Support catalog](../../scripts/work/W315/catalog.cpp) ·
[Independent interval checker](../../scripts/work/W315/audit.cpp) ·
[Disjoint matching](../../scripts/work/W315/pairs.cpp) ·
[Closeout verifier](../../scripts/work/W315/verify315.py) ·
[Fixed-bank transfer](../../scripts/work/W315/fixed_banks.py)

Pulling back the physical deck by the advance permutation raised to tick t
makes each update a swap with stationary hold 66. The emitted card determines
a unique normalized label u at tick t. If its cycle has length p
and its origin is o(u), the physical read has cycle coordinate
`(o(u) + t) mod p`. Every first-eight label has at least one odd tick.
Distinct origins 0 and 1 therefore force both sites on each two-cycle.

For a cycle of length p, an anchor at origin zero with d required
residues belongs to `(p-d) choose (k-d)` padded supports at ceiling k
when d is at most k. The earliest member rule leaves 48 possible anchors on
length 35 and 46 on length 37. Deleting a site removes edges in the
origin-to-label graph. A deficient Hall subset rejects that support and
all continuations that delete its prefix of sites. The verifier checks the
rejected interval and its neighborhood by literal modular subtraction.
Pairing the two complete catalogs, when needed, fixes both anchor labels and
matches all remaining 70 long-cycle origins to distinct labels. The ten
unused labels fill the five pairs. Thus a gap-free rejection covers the
stated allocation independently of the incumbent search.

## Results

The literal controls agreed on 84 tiny support catalogs and all 144 coupled
threshold decisions. Sixty-nine thresholds were feasible, with exact total
optima from five through seven sites. The explicit two-marginal fixture gave
four and six support choices, with zero disjoint completions across 24
checked pairs. Six pairs shared an anchor and 18 failed distinct-label
capacity. The proof checker rejected a missing tail, false Hall set,
duplicate record and truncated input. Joining two resumed chunks reproduced
the complete proof exactly.

The two compatible full-size plants retained 23 sites on E5 and both
replayed the full 1,018 events through the two emitters. For the two
conflicting plants the original 23-site placements needed 72 and 65 sites
after the append. Both had 20 labels individually too wide for either
long-cycle ceiling (6,7), with only ten slots on the five short cycles.
This certifies a conflict at the stated two caps even after arbitrary
reassignment. [Synthetic qualification](../../results/work/W315/qualification.json)

### First eight suffixes

The JSON row decoder with literal frame swaps and the CSV digit decoder with
inverse addresses agreed on all 906 events and all 82 label demand sets.
The sorted initial placement used 82 sites. The two emitters plus the
closeout physical inversion replayed the retained 60-site placement at
`(10,22,28)`. It was sealed at 2026-12-04T23:13:25Z before E5's demand sets
were built. The optimum was still open.

| Long cycle | Ceiling | Checked support masks | Marginal candidates |
| ---: | ---: | ---: | ---: |
| 35 | 20 | 246,525,228 | 0 |
| 35 | 21 | 308,071,586 | 17 |
| 37 | 19 | 307,012,488 | 0 |
| 37 | 20 | 515,349,844 | 0 |
| 37 | 21 | 750,500,190 | 0 |
| 37 | 22 | 951,186,550 | 2 |

The separate marginal floors give 10 + 21 + 22 = 53. The joint search
checked all 34 pairs of the 17 and two marginal candidates and rejected
each pair. Its native checker rebuilt the support neighborhoods through
literal omitted residues and validated every Hall rejection before terminal
exhaustion. The exact first-eight lower bound therefore rises to 54.
Coverage at total 54 remains open at `(10,21,23)` and `(10,22,22)`.
At length 37 and ceiling 23 the search certified 555,268,279 of
1,051,032,956 supports, with 34 of 46 anchors complete. At length 35 and
ceiling 22 it certified 7,898,090 of 333,801,766 supports, with 7 of 48
anchors complete. The receipts distinguish every checked prefix from its
uncovered suffix.

The original process verified a 59-site incumbent during traversal and
printed its cost, but the failed final write lost its cycle orders. The
budgeted deterministic replay reached 60 sites in 9,735 proposals, so
60 is the verified upper bound retained for the sealed experiment. The
serialization recovery also lost the original per-cell CPU totals and
the pair rejection breakdown. The standalone attempt to regenerate
all positive proof chunks at the 53-site frontier capped, so the pair
decision rests on the original traversal's inline literal checks. The independent
closeout stitched 1,966 proof intervals covering 3,658,715,349 anchor-coded
support masks across all visited caps, then replayed both retained placements.
[First-eight decision](../../results/work/W315/eight.json) ·
[Proof recipe](../../results/work/W315/eight_replay.json) ·
[Pre-E5 seal](../../results/work/W315/first_eight_seal.json)

### E5 on the sealed placement

The sealed 60-site assignment retained the same cycle orders. Its 112-event
E5 replay used the old bank at 89 events and used 15 new sites across the
remaining 23 events. Seven new sites were on the 35-cycle and eight on the
37-cycle. Literal re-emission agrees with both extractions when those sites
are permitted. The joint support of this placement is 75 sites. This
measures transfer of the sealed incumbent at its unchanged coordinates.

### All nine suffixes

The independent input constructions agreed on all 1,018 events. The
all-nine optimizer's best verified placement used 61 sites at
`(10,24,27)` after 195,645 Hungarian proposals and the separate exact
traversal. All retained placements independently replayed. Projecting
each all-nine incumbent onto the first eight suffixes found no cost
below the sealed 60-site upper bound.

| Long cycle | Ceiling | Checked support masks | Marginal candidates |
| ---: | ---: | ---: | ---: |
| 35 | 20 | 123,917,012 | 0 |
| 35 | 21 | 166,654,434 | 0 |
| 35 | 22 | 192,922,732 | 6 |
| 37 | 22 | 654,191,926 | 0 |
| 37 | 23 | 739,361,858 | 0 |
| 37 | 24 | 728,720,300 | 4,128 |

The only remaining 56-site allocation after the marginal checks was
`(10,22,24)`. Among its 24,768 support pairs, 1,016 reused an anchor and
23,752 failed the distinct-label or nonempty-origin check. Every failure
was checked through the native literal-neighborhood route. That gives a
57-site lower bound. At total 57, `(10,22,25)` and `(10,23,24)` remain open.
The 37-cycle ceiling-25 traversal checked 145,894,797 of 626,016,959
supports, with 25 of 46 anchors complete. The 35-cycle ceiling-23 traversal
checked 8,551,662 of 192,443,400, with 11 of 48 complete. Across all visited
all-nine caps the closeout stitched 1,910 checked intervals covering
2,888,730,082 anchor-coded support masks. It regenerated four binary
fragments byte for byte and verified one 22-site marginal with a separate
literal matching. [All-nine decision](../../results/work/W315/nine.json) ·
[Proof recipe](../../results/work/W315/nine_replay.json) ·
[Independent replay](../../results/work/W315/independent_replay.json)

The all-nine optimum lies between 57 and 61. The first-eight interval is
54–60, so the possible increase in the global optimum is zero through
seven sites. The two intervals overlap, leaving strict global transfer
loss unresolved.

### Transfer with reassigned labels and fixed bank shapes

With arbitrary label reassignment and the original 22- and 28-site bank
shapes, the first 22 E5 glyphs have a literal 928-event joint witness.
The 23rd glyph makes a Hall deficit of one, with 43 origins and 42
neighbors. With the full E5 suffix one Hall set has 47 origins and only
37 neighbors. The compatible synthetic extension passed and a linear
scan confirmed failure at the first glyph of the deliberately conflicting
extension. All 254 bank extensions of at most two sites, in tiers of
1, 22 and 231, failed on E5. Keeping the original shapes as subsets
therefore requires at least three new available sites even when the
whole cycle assignment is free. [Fixed-bank replay](../../results/work/W315/fixed_banks.json)

The conservative first-eight CPU charge including serialization recovery
and closeout was 1,197.75 seconds. The all-nine search used 1,188.02 CPU
seconds and 1,487.32 wall seconds. Its independent replay and fixed-bank
follow-up used another 2.34 CPU seconds, with room in the 1,200-second
allowance for the aborted panel lookup.

The eight compact receipts total 667,392 bytes. Temporary native binaries
and proof chunks were removed after closeout. The proof recipes retain
record counts and hashes for exact regeneration.

## Limits

The exclusions concern the fixed hold, identity reset, raw suffix framing
and specified cycle partition. Other placements inside the surviving
allocations remain possible. The E5 replay and shape test are conditional
on the sealed bank geometry. A flexible all-nine optimizer can reshape
both banks. The experiment supplies read-site costs and structural
witnesses. Plaintext, other partitions and other reset laws remain open.

## Next

- Resume the first-eight allocations `(10,21,23)` and `(10,22,22)` from the saved support prefixes. Regenerate the surviving catalog entries and require a checked joint completion or a gap-free rejection at total 54. Allow 25–40 aggregate CPU minutes.
- Resume the all-nine allocations `(10,22,25)` and `(10,23,24)` at total 57. Use the already exhausted first-eight allocations as monotone preprocessing and keep the original E5 witness sealed. Allow 30–45 aggregate CPU minutes.

WORK_SUMMARY id=W315 verdict=SIGNAL readable=no gate=none eye_data=yes minutes=72
