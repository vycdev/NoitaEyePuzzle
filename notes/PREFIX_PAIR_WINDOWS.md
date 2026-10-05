# Synchronous two-card window screen

The completed ASCII-rank menu supplied **no additional rank pruning** beyond
the two-one-card fixed point. All 47 windows remain locally feasible, as an
independent implementation confirmed. The unrestricted-rank menu is incomplete.
Neither outcome supplies a full deck, plaintext, or a new Eye exclusion.

## Declared mechanism and comparison

For an 83-card deck, emit `D[q]`, reverse physical positions `0..q`, and rotate
the whole deck right by one. An old position `z` moves to
`((q-z if z<=q else z)+1) % 83`. Both tracked cards must follow the same `q` at
each event and occupy distinct positions. An emission of a tracked card fixes
`q` to its position; any other emission excludes both tracked positions.

For each body, enumerate consecutive-occurrence intervals for each label.
Take pairs of intervals for distinct labels whose **enclosing span**, including
both endpoint emissions, is at most 12. Include nested, disjoint and interleaved
intervals, deduplicate `(body,start,end,pair)`, then sort lexicographically.
This selects 47 windows from the isolated first-eight projection: 914 labels
without initial markers. These bodies are extensively reused research data,
not a blind holdout. The ninth was not accessed.

The priors are `ALL83 = {0,...,82}` and `ASCII32 = {0,33,...,58}`. At body index
zero, keep the prior. Later, identical adjacent emissions require rank 1;
different adjacent emissions exclude it. Compute those domains on the full
body before slicing windows, so a window start does not reset that rule.

For each window, alternate the two exact one-card filters to a fixed point.
Run the exact synchronous pair filter on those **same final domains**. Count
additional cuts only when the unary baseline is nonempty. This compares the
strength of the pair constraint rather than attributing unary deductions to it.

Each window starts with arbitrary distinct positions, independently of other
windows. Other labels are anonymous non-emissions of the tracked pair. No
common initial deck, equality of guessed plaintext, repeated action-variable
constraint, or consistency between windows is enforced. This is a necessary
relaxation of the declared cipher, not a complete encoder/key solver.

## Actual result and independent audit

| Rank prior | Selected | Uncapped feasible | Transition-capped | Unprocessed | Extra rank cuts in finite cases |
|---|---:|---:|---:|---:|---:|
| ASCII32 | 47 | 47 | 0 | 0 | 0 |
| ALL83 | 47 | 13 | 28 | 6 | 0 |

The frozen limit was 2,000,000 transitions per pair window and 60 seconds per
prior process. ASCII32 finished in 9.79 seconds. ALL83 hit the process limit
after writing 41 records; 28 of those records themselves report UNKNOWN at
the transition cap. Capped outputs discard partial supports. No incomplete
window was continued, and the process was not restarted with a larger cap.

The [independent audit](../results/prefix_pair_eye_independent_v1/result.json)
re-enumerated all 47 windows and reconstructed the physical position
permutations, without importing the candidate solver. It reproduced all 47
ASCII32 unary fixed points, ordered initial-pair supports and event-rank
supports. For ALL83 it checked saved-row and cap accounting only; it did not
independently recompute uncapped supports or run the six unfinished cases.

The [STARTED record](../results/prefix_pair_eye_screen_v1/STARTED.json) pins
sources, input digest, settings and limits before input access. The
[completion receipt](../results/prefix_pair_eye_screen_v1/COMPLETION.json)
preserves both process outcomes. No language identification or complete key
was obtained. This result does not justify another identical screen with a
larger cap; a further test needs a new consistency constraint or demonstrated
capability gain.

## Capability established before the actual screen

- Producer controls cover 180 seeded tiny cases; a separate literal-deck
  oracle agrees on all 49 independent pair cases, including a physical plant.
  Cap controls require UNKNOWN and discarded supports.
- The unary implementation matches literal enumeration on 80 tiny cases.
  An initial 1,332-case comparison finds 162 strict pair improvements, but
  none has two occurrences of each tracked label. That limitation prompted
  a separate, freshly declared control menu.
- The new menu tests 10,508 tiny words with repeated tracked labels and finds
  4,384 strict improvements, with no caps or contradictions. A **post-run
  deterministic scope check** identifies 1,336 strict cases whose whole word
  equals the enclosing span of one consecutive-return interval per tracked
  label. This is a scope check, not a new trial or statistical significance.
- Corrected 83-card controls retain all planted positions and ranks in the
  first 12 selected windows for each prior, with no caps. All these selected
  windows fall in the repeated-rank prefix of the plant; they do not establish
  performance on its random tail or full-body recovery.

These controls show that the pair filter can add deductions in constructed
cases. They do not predict that it will add deductions on the Eye messages.

## Preserved repairs and limitations

The original window-design attempt used interval-union cardinality instead
of enclosing span. Its failed import attempt and subsequent completed
union-cardinality run remain in `results/prefix_pair_window_design_v1`.
The corrected run has a new directory and a regression checking that an
enclosing span of eight is rejected at a limit of four and accepted at eight.
Its frozen source still contains a stale union-cardinality docstring; the
code, menu and regression use enclosing span. The docstring erratum is also
recorded in the [independent review](../results/hold_controls_v2_independent_review/review.json).

The [driver source review](../results/prefix_pair_eye_driver_review_v1/review.json)
examined SHA `7a16b5e938dc91f61d098feb9fbeecbd28023f45b8be9b881678d6d64fae73f8`.
Before the first actual run, the driver was corrected to distinguish unary
from new pair contradictions, enforce the strictness-control counts and
scope witness, and pin the unary source digest. Scale receipts were also
bound to their source and solver digests. The actual STARTED record pins the
corrected driver SHA `9142e181b9536a9457c72b7ebb6a8a6f2c090eb8f5a259ae25ba77f406fa82eb`.
The earlier review is retained as a review of the pre-fix source.

Separately, corrected hold/cycle-assignment controls now require the exact
support-2 positive oracle and witness, distinguish the quantile bound 1 from
the four-heavy bound 4 and exact optimum 6 in the negative toy case, and agree
on 30 seeded small cases. A source-only independent review confirmed those
guards. These are abstract assignment controls, not a physical full-encoder
plant; scalability and an actual 82-label bound remain unresolved.

The [decision tree](../research-map.html#prefix-synchronous-pair-design)
separates these controls, completed local compatibility and capped unknowns.
