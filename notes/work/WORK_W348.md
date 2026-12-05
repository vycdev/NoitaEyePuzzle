# W348 — Check whether native row resets allow a 30-site fixed hold (Codex worker, GPT-6.2 Sol, 2026-12-05T02:17:48Z–2026-12-05T03:01:50Z UTC)

## Result

Both native row-reset laws fail the shared 30-site limit across the nine Eye Messages.
Each law exhausted all 546 padded allocations, with an independent sparse-matching replay.
The checked minimum lies at 58–62 sites for full deck resets and 58–61 for clock-only resets.
The lowest unresolved splits and anonymous witnesses leave the exact minima and plaintext open.

## Test as fixed before running

Fixed at 2026-12-05T02:19:23Z, before opening either derived Eye file. The
input allowlist is `data/derived/messages.json`, `data/derived/trigrams.csv`,
the named W315 note and all-nine decision, and the W293/W271 framing,
geometry and W315 catalog dependencies under `scripts/work/`. W315's
all-nine body-reset floor and upper bound are archived comparisons only.
Targeted searches found I2145-2's shared-label capacity idea and the
common-deck fixed-hold branch, with the most recent exact work in W315.
That work uses the body clock. This test changes the tape at physical
row-pair starts. Other prior native row-pair trials used different ciphers.

Read the nine panels in E1,W1,E2,W2,E3,W3,E4,W4,E5 order. Keep raw
indices [2,end), identity reset at each body start, fixed hold 66 and a
single shared cycle partition of lengths 2+2+2+2+2+35+37. An event reads
a nonhold site, exchanges that card with the hold, then advances each
cycle one site. Use canonical physical row-pair boundaries, taking the
first retained cell of every pair as tick zero. Test exactly two laws.
Full reset restores the identity deck and initial hold at each boundary.
Clock reset sets the phase of the base permutation to zero while retaining
the stationary-frame exchanges and held card. Operationally, at the end
of a row of length L, apply the inverse L-step advance to the physical
deck before the next row. Both laws preserve fixed physical read-site
addresses and use one support across all panels.

Reconstruct row-pair grouping by the JSON pupil rows using W293/W271's
triangles and independently from the CSV indexes, digits and pair numbers.
Check the native up/down coordinate order against the JSON memberships.
Check every wire event in a stationary-frame literal deck and in an
inverse card-location tape. An emitted held card is an immediate
contradiction for every allocation. Otherwise, when residue set T for
an anonymous label is placed at origin o of a cycle of length p, its
required read sites are the translated residues (o+T) mod p.

Pad smaller supports to a total of 30. The menu is five indistinguishable
short cycles whose padded widths are described by counts of 0, 1 or 2,
and two integer long-cycle ceilings with the remaining sum. A one-site
short bank rotates to {0}, and its two origin domains require the even
or odd residue respectively. An origin on a zero-site cycle accepts only
an empty demand set. This gives 21 short profiles and 546 padded allocations.
First reject impossible allocations via simultaneous capacity for those
short domains and the two long-cycle label pools. For each long cycle
also require a possible anchor, the member of largest residue count
with numeric-label tie break, at origin zero. Test a relaxed Hall
matching of other origins to later labels, allowing an edge if the
anchor's demands union the candidate's translated demands fits the
ceiling. Recheck rejected capacities and anchor neighborhoods via explicit
sets and independent matching. These stages are necessary conditions.

For any remaining allocation, reuse the W315 anchored support catalog
and independent interval audit. Omit only anchors proved impossible by
the preceding condition. Use one shared deterministic search per law,
visiting active allocations in ascending long-cap pair then short-profile
order, with six CPU-second turns shared across cached catalogs. Build
exact-cardinality banks containing the anchor demands. For surviving bank
pairs, enforce one disjoint allocation over all origins and include the
short-cycle parity domains in the same matching when the short ceiling
is below ten. In the ten-site case the other ten labels can occupy any
of the five pairs. Visit bank pairs in catalog order. A checked negative
requires every padded declaration to have an immediate, capacity, Hall
or exhaustive support-pair certificate. A feasible result needs the whole
all-nine wire emitted exactly by independent physical replay on the native
coordinates at no more than 30 distinct sites. A cap leaves its
uncovered allocation UNKNOWN. Allow at most 1,350 aggregate CPU seconds
per law including qualification, certificate checks and replay. No
plaintext naming, language scoring, significance claims or recovery gate.

Before Eye access, qualify both laws against brute-force physical cycle
orders on tiny tapes, with exact support threshold comparisons including
nontrivial short-cycle parity. Construct eight supplied-key full-size
plants, four per reset law, with nine ragged panels per plant, a bank of
at most 30 sites and both even- and odd-length row ends. Verify every
event, including all seams, both ways. Test an impossible 66 at a full
reset, and at a clock reset insert a wire cell equal to the held card to
test the separate carry rule. Mutate a certificate and check rejection.
The legal plants, impossible wire and exhaustive tiny controls qualify the
mechanics for this exact finite decision.

Either a checked all-nine cap-30 witness or checked exclusion of the
complete two-law cap-30 menu counts as a scoped structural SIGNAL.
If there is no witness and any law remains open, use UNCLEAR.

### Follow-up — Can either reset beat the archived body-reset floor?

Fixed at 2026-12-05T02:25:55Z after the cap-30 result and before any
larger-cap target. First independently reconstruct the normalized Eye
positions through card-release links and the row indices from the
coordinate-checked tape. Build the short and long domain matrices
directly and use SciPy sparse maximum bipartite matching to decide their
capacity. For every cap-30 capacity survivor, rebuild each anchored
origin matrix using literal modular sets and run the same independent
matching. Require agreement with both main receipts and demonstrate on
the tiny and full-size controls that matching keeps true allocations.

Counter-hypothesis: the row reset could require more than 30 sites but
still need fewer than the 57 already proved for the original body clock.
Keep the same two reset laws and physical framing. Verify the cap-30
premise that every nonhold label has an odd tick and none is
unseen. A short cycle with a single site needs one origin that accepts
only even demands, so both law menus have exactly ten short sites at
every cap. Independently re-emit the archived W315 61-site placement
under its original body reset and keep the cycles fixed as the first
row-reset upper witness. Reuse W315's deterministic Hungarian proposal
routine for up to 90 CPU seconds per law with seeds 34820261206 (full)
and 34820261207 (clock), counting only strict improvements checked by
direct physical replay and the independent inverse on every Eye cell.
The anonymous proposals establish upper bounds only.

Search the long-cycle splits through a total of 56, or below the best
checked witness if that is lower. Start from the cap-30 proof and retain
new simultaneous capacity and anchored exclusions. Cache the exact
support catalogs and checked disjoint bank pairs across all ceilings
within each law. Visit the lowest unresolved total first, and within it
the lowest period-35 ceiling first. Every twelfth turn may visit the
least advanced allocation at the same unresolved total. Alternate the
two unfinished catalogs by number of turns, taking period 35 first at
ties, with up to six CPU seconds per turn. Prune only from covered negative
menus and propagate to lower ceilings monotonically. An empty complete
catalog is a marginal exclusion. Complete nonempty catalogs require
disjoint-origin matching. Regenerate and independently audit up to four
bounded proof fragments in each law, prioritizing the first positive
fragment at the smallest period and cap, then complete empty marginals,
then open frontiers. Retain the exact counts, hashes, candidates and
coverage intervals in compact receipts or the named ignored recipe.

A replayed witness at most 56 proves a reduction relative to the archived
body-reset floor. Certified exhaustion to 56 closes that reduction, and
an open split at or below 56 leaves it UNKNOWN. Report new lower bounds
and verified upper bounds independently. Charge both the original work
and its qualification against each 1,350-second ceiling, reserve the
last 20 CPU seconds of that total for proof regeneration and closeout,
and keep anonymous cycle origins throughout.

### Follow-up — A direct proof from translated demand shapes

Fixed at 2026-12-05T02:30:24Z before computing shape multiplicities or
panel subsets. If a length-p cycle uses a bank of size k, each member
with exactly k demanded residues must translate to that entire bank.
Such members must share one cyclic translation class. A width-k
capacity is therefore the count of labels with fewer than k residues
plus the largest class among labels with exactly k. Compare this bound
with p. The two long cycles also need 72 distinct labels whose demand
width is at most the larger of their two caps when the retained row ticks
are smaller than both periods. Determine the minimum cost of five short
cycles from the counts of unseen, even-only, odd-only and two-parity
labels, allowing these labels to be reused in the long relaxation.

Use the fixed hold, the two original row-reset laws and the original
coordinates. Test the padded long splits under that relaxed short cost.
Show the all-nine obstruction through these counts if they suffice.
Repeat the same necessary bound on every one of the 511 nonempty
subsets of whole panels, with a shared allocation within each subset.
Report how many subsets of each size have a proof and the smallest
certified subset size under this bound. A subset without a certificate
remains ungraded for exact feasibility. Independently validate the
cyclic gap diagnostic against literal translations and the support
capacity against exhaustive banks on tiny prime and composite cycles.
Complete only within the unused CPU budget of each law.

### Follow-up — Close the remaining interval if the archived comparison settles early

Fixed at 2026-12-05T02:35:51Z. If a law certifies exhaustion through 56,
has an upper witness above the checked floor and has at least 90 CPU
seconds left, continue to the first checked optimum or the same
1,350-second cap. Test the lowest previously unexamined split as in the
preceding search, bounded by the best row-reset witness. Resume only
checked catalog intervals from the prior receipt and restore positive
supports by regenerating and rechecking their original proof fragments.
Do not repeat the proposal search. Any newly closed floor or checked
witness narrows the interval. Any active split at the cap remains
UNKNOWN. Reserve closeout time and at least three CPU seconds for the
direct shape proof.

The full-reset comparison completed its search through 56 and wrote its
proof recipe, then stopped because a NumPy integer could not be serialized
in the compact receipt. Recovery was fixed at 2026-12-05T02:37:50Z. Use
the saved recipe, verify every anchor and covered endpoint independently,
and regenerate the final positive or empty proof fragment where
applicable. Require complete empty catalogs at period 35/cap 22 and
period 37/cap 23 before restoring the reported floor of 57. Replay the
original seed only until a law-checked witness at most 62 is regenerated
or the original proposal allowance expires. Keep the cheapest physically
replayed replacement. Charge the first process by its conservative
wall-time upper bound through 2026-12-05T02:37:50Z. The clock comparison
uses the original test with NumPy receipt scalars converted at the
serialization boundary.

## What was run

Ran the control and Eye modes of [run.py](../../scripts/work/W348/run.py)
with the installed Python 3.12.15, NumPy 2.5.4 and SciPy 1.18.1.
The [physical replay](../../scripts/work/W348/physical.py) and the
[allocation checks](../../scripts/work/W348/allocation.py) share the fixed
framing. The qualified native producer and interval auditor are W315's.
The input and source pins are in the receipts and all writes stayed in
W348's designated paths. The original Eye modes used no native support
census after their capacity and anchor checks exhausted the menu.

```sh
export TMPDIR="$PWD/generated/work_W348"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
~/eyeloop/venv/bin/python -B scripts/work/W348/run.py controls
~/eyeloop/venv/bin/python -B scripts/work/W348/run.py eyes
~/eyeloop/venv/bin/python -B scripts/work/W348/depth/search.py full
~/eyeloop/venv/bin/python -B scripts/work/W348/depth/search.py clock
~/eyeloop/venv/bin/python -B scripts/work/W348/depth/recover_full.py
~/eyeloop/venv/bin/python -B scripts/work/W348/depth/resume.py full
~/eyeloop/venv/bin/python -B scripts/work/W348/depth/resume.py clock
~/eyeloop/venv/bin/python -B scripts/work/W348/depth/shapes.py full
~/eyeloop/venv/bin/python -B scripts/work/W348/depth/shapes.py clock
```

Qualification used 27.303 CPU seconds. The cap-30 Eye screens used
1.198 seconds for full reset and 1.218 for clock reset, plus their shared
framing. The first follow-up command stopped at a module-name collision
before loading any target input. The corrected launcher imported the
exact local driver file with the same search settings.

## Results

### Cap 30

The two geometry reads agreed at all 1,018 retained glyphs across
43 native row pairs and 34 within-body seams. The first pair in each
panel contained 24 retained glyphs, and the longest pair contained 26.
The unchanged body-only trace matched the W315 receipt. Neither law
asked to emit its current hold at an Eye seam.

The tiny oracle checked 124,320 physical cycle orders over 16 tapes and
agreed on all 144 feasibility decisions. The eight full-size legal
packets replayed 7,088 glyphs through both physical engines and used all
27 supplied sites per packet. Both impossible seam fixtures were rejected
under their specified law and replayed under the other law. A corrupted
Hall certificate was rejected. [Qualification](../../results/work/W348/qualification.json)

| Reset law | Padded allocations | Shared-label and parity exclusions | Additional anchored exclusions | Open |
|---|---:|---:|---:|---:|
| Full deck and hold | 546 | 544 | 2 | 0 |
| Cycle phase only | 546 | 544 | 2 | 0 |

Every label had at least one odd tick under both laws, forcing both
sites on each of the five short cycles. The only simultaneous-capacity
survivors had 35/37-cycle caps (8,12) and (12,8), using the ten short
sites. In each split the width-eight cycle fails for every anchor and
every rotation. [Full reset](../../results/work/W348/full.json) ·
[Clock reset](../../results/work/W348/clock.json)

The independent release-link reader and sparse matcher reproduced all
1,092 classifications. On the width-eight 35-cycle, the anchor-width
check rejected 44 of 48 ranks for full reset and 42 of 48 for clock reset.
Sparse matching rejected the other four and six. On the width-eight
37-cycle the corresponding counts were 44 of 46 and 42 of 46, leaving
two and four to the matcher. The width and anchor filters kept the
planted allocations in all 16 fresh replay controls.
[Full replay](../../results/work/W348/full_independent.json) ·
[Clock replay](../../results/work/W348/clock_independent.json)

### Comparison with W315

The archived W315 cycle placement re-emitted all 1,018 body-only glyphs
using 61 sites. The same cycles under either row reset replayed using
all 82 nonhold sites. Hungarian proposals with the row-specific demands
gave checked upper witnesses at 62 sites for full reset and 61 sites for
clock reset. The best replayed splits used (24,28) and (25,26) sites on
the long cycles, plus ten on the short ones.

| Reset law | Checked 35-cycle cap-22 supports | Checked 37-cycle cap-23 supports | Marginal survivors at those caps | Joint floor before continuation |
|---|---:|---:|---:|---:|
| Full deck and hold | 273,767,048 | 902,386,418 | 0 | 57 |
| Cycle phase only | 331,469,060 | 1,125,189,234 | 0 | 57 |

Each marginal excludes its listed ceiling and all lower ceilings.
The ten short sites and the two marginal floors of 23 and 24 exclude
every total through 56, including any reduction below W315's archived
lower bound. The full-reset receipt was restored by stitching its saved
intervals, regenerating the two decisive terminal fragments byte for
byte and replaying the 62-site witness after 22,312 deterministic
proposals. The clock run considered 183,998 upper-bound proposals and
independently regenerated four catalog fragments. The full comparison
was charged 449 wall seconds for the failed original write and 22.727
CPU seconds for the recovery. The clock comparison used 433.004 CPU
seconds over 447.292 wall seconds.
[Full comparison](../../results/work/W348/full_depth.json) ·
[Clock comparison](../../results/work/W348/clock_depth.json)

### Continuation above 56 sites

The full-reset continuation restored 109 positive proof fragments and
excluded the only 57-site split, (23,24). Its complete 35- and 37-cycle
catalogs had 4,373 and 277 banks. The disjoint check rejected all
1,211,321 pairs. At total 58, (23,25) had 108,403,200 of
1,416,012,384 pairs checked and (24,24) had 62,085,631 of 214,367,994
support masks checked on the 35-cycle. The full-reset interval is
58–62 sites. [Full continuation](../../results/work/W348/full_resume.json)

The clock-reset continuation restored 122 positive proof fragments and
excluded (23,24), checking all 558,144 pairs of its 3,672 and 152 banks.
At total 58, (23,25) had 62,364,096 of 1,243,992,816 pairs checked and
(24,24) had 54,714,333 of 251,697,750 support masks checked on the
35-cycle. The clock-reset interval is 58–61 sites.
[Clock continuation](../../results/work/W348/clock_resume.json)

Each continuation regenerated four proof fragments and independently
matched a surviving marginal bank from each fragment. Total charged
CPU time including qualification, comparison, continuation and the
shape proof was 1,328.985 seconds for full reset and 1,328.880 for clock
reset. Their continuation searches reached the assigned search window,
with the remaining allowance reserved for proof replay and closeout.
The 15 compact receipts total 649,764 bytes.
[Full comparison recipe](../../results/work/W348/full_depth_recipe.json) ·
[Clock comparison recipe](../../results/work/W348/clock_depth_recipe.json) ·
[Full continuation recipe](../../results/work/W348/full_resume_recipe.json) ·
[Clock continuation recipe](../../results/work/W348/clock_resume_recipe.json)

### Short certificate for the cap-30 result

The five short cycles account for ten sites. Both long cycles together
must hold 72 distinct labels. For each law, the 72nd smallest count of
demanded residues is 12, so at least one long cycle needs at least 12
sites and the other has at most eight under cap 30. A bank of eight
sites can hold at most one class of eight-residue labels. For full reset
there are 26 labels with fewer than eight residues and 12 distinct
classes of size one at width eight, which bounds occupancy by 27.
For clock reset the corresponding counts are 31 and nine, bounding
occupancy by 32. Both fall short of the smaller long cycle's 35 origins.

The direct calculation evaluated all 511 nonempty subsets per law.
For full reset, the all-nine set and the eight panels obtained by
omitting E1 were certified at cap 30. For clock reset, the certificate
required all nine panels. The other subsets were unresolved by this
particular bound. The shape calculation passed 508 cyclic translation
checks, 1,920 exhaustive tiny banks and 84 exhaustive short-cycle
parity cases. [Full shapes](../../results/work/W348/full_shapes.json) ·
[Clock shapes](../../results/work/W348/clock_shapes.json)

## Limits

The exclusions apply to hold 66, the shared partition 2+2+2+2+2+35+37,
the identity body reset, the two phase rules and the native pair order
on raw indices [2,end). The placements are anonymous read addresses.
The test leaves plaintext, letter naming and other reset laws open.

## Next

- Group the complete long-cycle banks by their eligible-label sets and
  check the union capacity once per distinct pair of sets. Resume the
  lowest open joint allocations from their checked prefixes and apply
  exact origin matching to the surviving bank pairs. Allow 20–40 aggregate
  CPU minutes per law.

WORK_SUMMARY id=W348 verdict=SIGNAL readable=no gate=none eye_data=yes minutes=44
