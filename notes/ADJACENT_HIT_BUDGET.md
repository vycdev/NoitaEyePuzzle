# Future-card successor-hit budget

A new necessary bound can reject a partial initial-key assignment using known
cards in future ciphertext, before the causal frontier reaches them. The shared
budget is exact. On the frozen 83-card calibration, however, the new **joint**
budget rejected no states: all 75,218 future-filter rejections came from individual
displacement bounds. Both searches remain unknown after 100,000 visited nodes.
The filtered run cost 23.459976 seconds versus 7.294457 seconds for the baseline,
and reached at most 33 assigned cards versus 51. This is a proved pruning rule,
with an unsuccessful recovery/performance calibration.

## Count identity and budget

Restart immediately after an actual emission, using its exact current token
deck. The previous emitted card has relative coordinate1; the initial pointer
of this restarted frame is0. Assigned cards have known coordinates `x`, taken
from the current candidate's card-to-token assignments and that concrete deck.
Unknown-card coordinates are never supplied or guessed by this filter.

At pre-event index `i`, let `E_i(c)` count all future emissions of card `c`
strictly before `i`, and let `H_i(c)` count its successor hits at those events.
In a fixed position frame, emission moves the selected card one slot forward
and its successor one slot backward. Thus its coordinate is

```text
Y_i(c) = x_c + E_i(c) - H_i(c) mod N.
```

The previous emitted card `d` is one slot beyond the current pointer. Therefore
the current selector is

```text
p_i = 1+x_c-x_d+E_i(c)-E_i(d)-H_i(c)+H_i(d) mod N.
```

Each actual event hits exactly one successor distinct from its selected card.
Consequently all `H` counts are nonnegative and nondecreasing, their sum is
exactly `i`, and `H_i(c) <= i-E_i(c)`. For a subset of assigned cards, the sum
of their hit counts is at most `i`. Each future ciphertext event contributes to
`E`, including events whose pair coordinates are unknown and hence skipped.

A successor-hit card ends at relative slot0. Hitting it again at the next event
requires selecting rank `N-1`. If the global future rank prior excludes `N-1`,
no card can receive consecutive hits, so also `H_i(c) <= ceil(i/2)`. The code
uses this upper bound only under that global prior guard. An explicit
Q={0,82} control needs three hits of one card before event3 and would be falsely
rejected by an unconditional half-hit bound.

## Forced demands and current domains

For a known current/previous pair, set
`b=1+x_c-x_d+E_i(c)-E_i(d) modN`. Its current propagated selector domain `D`
comes from the existing exact search's rank equalities and two-gap propagation.
The filter supplies no true selector values. If `b` is in `D`, this pair has a
zero-cost relaxed correction and adds no demand. Otherwise compute the two
nearest cyclic correction distances:

```text
a = min((b-p) modN for p in D)     # demands H_i(c) >= a
z = min((p-b) modN for p in D)     # demands H_i(d) >= z.
```

At least one direction must be possible. A direction is removed when its
threshold exceeds that card's applicable hit upper bound. If neither remains,
the pair fails individually. If exactly one remains, it forces a lower bound
on that card. If both remain, the disjunction is relaxed by adding no demand.
This avoids solving a general weighted threshold-cover problem.

For frozen Q={0,33,...,58}, opposite distances for bases outside Q sum to33
or25. With the guarded half-hit bound and `i<=24`, both endpoint uppers sum
to at most24. Thus at most one direction can remain for those bases. Subset
domains increase their distances and retain this property. A base inside Q but
outside a narrowed domain can instead lie in a small internal hole: D=Q\{40}
and base40 give distances1 and1. The code explicitly preserves this ambiguous
case; a literal rank sequence [44,44,39] is retained by its control.

The maximum future pre-event index is frozen at24, meaning up to25 selectors
indexed0 through24. This convention permits at most24 earlier future hits.
For every inspected prefix maintain each card's maximum earlier forced demand,
`L(c)`. Monotonicity gives `H_i(c) >= L(c)`, so `sum L(c) > i` proves rejection.
These are lower bounds, not recovered hit histories or fitted state tables.

Every original message suffix has its own emission counters, demand map, and
hit budget. Multiple suffixes exposed at the same trie node may reuse exact
coordinates but cannot pool their hit demands. Two literal controls independently
require three hits on different cards by event5; pooling them would create the
false contradiction6>5. Ordinary root frontiers before a first emission are
skipped because they do not yet have a fixed slot1 predecessor.

## Strict joint proof and complete-key controls

The frozen ASCII negative control uses future ciphertext
`[u,v,d1,c1,c2,c3]`, with known coordinates

```text
x_previous=1, x_d1=66, x_c1=68, x_c2=70, x_c3=72.
```

Events3,4,5 each have base2. Downward correction2 is individually possible;
upward correction31 is impossible. This forces two hits on each of three
distinct cards: six hits before event5, exceeding the budget of five. Each
individual upper bound passes. The first-two-event assignment `x_u=0,x_v=33`
is physically valid, so a one-child compatibility test alone cannot reject it.
An analogous N11 Q={0,6,7,8} control checks all720 outside-card completions;
every completion fails the declared family.

The deterministic default includes:

- 1,400 ASCII gap/half-hit geometry cases;
- 150 literal post-emission states and3,750 emission/hit/coordinate events;
- the two strict joint controls, domain-hole control, separate-path controls,
  and the rankN-1 exception;
- 36 complete N4/N5/N6 searches checking10,368 literal physical initial keys.
  All accepted key sets and their original baseline solution order match.
  Controls include priors excluding0, rank1 permitted initially, ordinary free
  heads, and common-first head alternatives.

Two peers independently reviewed the count proof, bounds, and code. Certificates
remain conditional on their current propagated rank domains and partial frontier
coordinates. They are not reusable frozen-Q nogoods for unrelated search states.

## Bounded calibration

The one optional benchmark uses unchanged seed8305102, frozen Q, and the original
first eight streams: 914 training events,825 trie edges and122 conditional equality
columns. The ninth stream,113 events with20 shared prefix events and93 new events,
is absent from inference. Both runs use the same 100,000 visited-node cap,
MRV/occurrence/degree/card scores, ascending token candidates and solution limit1.
The necessary filter runs after settling assigned events and before choosing the
next card. It only rejects entire states and never ranks branches with truth.

| Quantity | Baseline | Future filter |
|---|---:|---:|
| Visited nodes | 100,000 | 100,000 |
| Wall seconds | 7.294457 | 23.459976 |
| Maximum assigned cards | 51 | 33 |
| Processed trie edges | 122,331 | 108,672 |
| Domain reductions | 96,472 | 69,299 |
| Branching states | 10,546 | 8,829 |
| Pruned states | 89,452 | 91,169 |
| Status | unknown | unknown |

Additional filter work comprises84,049 calls,331,602 frontier checks,507,041
future words,11,386,561 future events,1,268,289 known pairs and3,039,486 coordinate
queries. It updated forced thresholds445,116 times;75,218 states failed individual
future displacement bounds, zero failed the joint budget, and no ambiguous pair
occurred in this particular run. Three actual individual-rejection certificates
are saved and replayed. There is no key candidate or ninth-stream prediction.

Wall measurements were isolated sequential searches in one Python process,
baseline then filter. Setup precedes the search timers. Equal visited-node caps
do not make total work equal: the filtered run performs extra work and explores
a different traversal extent after omitting invalid branches. Its lower maximum
depth is not an exclusion or proof of worse completeness. No native search,
Eye attempt, budget extension, or timing-based tuning was performed.

```text
python scripts/adjacent_hit_budget.py
python scripts/adjacent_hit_budget.py --mode benchmark
python scripts/adjacent_hit_budget.py --replay-result results/adjacent_hit_budget_attempts.json
```

The default is deterministic standard-library proof/controls, about1.3 seconds
on this host. The explicit archive replay checks public fixture inputs, the three
saved partial-state certificates and candidate/unknown scope without rerunning
the searches or measurements. All files use LF. Optional timing preserves its
original ignored JSON record SHA rather than regenerating telemetry.

Source SHA256:
`dd8da0c38ef6db30cda671ed9a2c5a65efd2d7b17ce0f3d7c397e097cfb0b1cc`.
Default result SHA256:
`3cccbf6a6bf430d8d6188bc59cbf6861565415859678c1d63a4c17a4af56c856`.
Optional archive SHA256:
`4af1d1714cce681851645baa04b18c89a3cea285c52f136f5d592dc5a55a3582`.
