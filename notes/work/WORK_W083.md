# W083 — Test royal salutations against their matching closings (Codex worker, GPT-6.2 Sol, 2026-12-03T11:37:45Z–2026-12-03T11:51:01Z UTC)

## Result

Neither documented greeting and closing pair matched the Eye Messages under the shared chart.
All 288 placements failed at the greetings. Both supplied-chart plants recovered their declared placements and replayed all literal cells.
The individual normalized fields also had zero exact matches anywhere in the bodies. The role-word and fixed homophonic checks found zero joint matches.
The result is limited to these English literals and the tested symbol relationships. No Eye plaintext was recovered.

## Test as fixed before running

Frozen at 2026-12-03T11:39:28Z, before loading either derived ciphertext file.

- Sources are the two wording examples in [F2266-71](../gather/GATHER_2266.md) and its [audit](../check/CHECK_2266.md). The source is tertiary and the usages are optional. The queue's I2266-18 supplies a paired-field motivation. That idea itself concerns two participant slots.
- Use only `SIR MY BROTHER` → `YOUR GOOD BROTHER` (royal) and `MY GREAT AND GOOD FRIEND` → `YOUR GOOD FRIEND` (republican). Use uppercase ASCII, preserve each space as a symbol and collapse each same-letter run within each word. Both closings end at the last body cell. The public CSV supplies trigrams in natural order E1,W1,E2,W2,E3,W3,E4,W4,E5. Drop raw index 0 from each message before applying the two common zero-based greeting starts 0 and 2. Require two different bodies, assigned in order to royal and republican. Under this model the same plaintext symbol must map to the same glyph, and distinct symbols must map to distinct glyphs, across all four selected fields.
- Learn and lock one partial injective chart using both heads. Count a closing cell as predicted precisely when its plaintext symbol is already in that head chart, including spaces and repeated occurrences. Require at least five predicted cells and all predictions correct in each closing. Extend the chart to previously unseen symbols only to check exact consistency on all closing cells across both bodies. The matched menu has 2 × 9 × 8 = 144 joint placements. The crossed arm swaps the closings between the heads and repeats all 144 placements. No other templates, positions, key completion or body decoding.
- Each of 199 independent closing-shuffle packets keeps heads and nonclosing cells fixed. Within each body shuffle the shared suffix of length equal to the shorter closing, leaving the preceding cell of the longer closing fixed. This preserves the glyph histogram for both closing lengths in each body and uses one coherent packet for both arms. Use Python Random with seed 83226671. Rerun both whole menus on every packet. Score each arm by its number of surviving joint placements. The conservative inclusive tail for the observed matched count is (1 + number of shuffle packets whose larger arm count is at least the observed matched count) / 200.
- Two supplied-chart plant packets, one at each common start, must recover their declared distinct body assignment and replay all literal cells under the supplied chart. The plant chart will be withheld from the menu scan and used for grading. Independent replay will use pairwise equality of aligned cells instead of chart construction, and reconstruct the Eye sequences physically from the committed JSON rows. It must agree on every accepted placement and its predicted cells, in the real, crossed, plant and null menus.
- A matched joint witness with inclusive tail ≤.05 and successful independent replay gives a conditional crib lead. Zero matched witnesses closes these literal normalized pairs under the stated anchors and shared chart. Any other outcome is inconclusive unless it meets the lead rule. Plant or replay failure blocks grading. Read and exactly re-encrypt each selected literal witness. A supplied literal field by itself earns no readability flag.
- Targeted ledger and map searches found earlier [ENDFIELD2](../ENDFIELD2_20261126.md) shared-ending tests and the [archive greeting splay crib](../GREETING_SPLAY_CRIB_PREFLIGHT_20261016.md). ENDFIELD2 sought unnamed shared-ending patterns and the splay test used a different, opening-only literal. No prior run of this two-form common-chart test was located. Reuse the repository’s corpus conventions and read-only physical decoder; the prior crib routines implement different model constraints.

Plant construction fixed at 2026-12-03T11:39:56Z. Use nominal body lengths
98, 102, 117, 101, 136, 123, 118, 119, 113 and two independent permutations of
synthetic glyph IDs 0–82 under seeds 8322 and 8323. Plant the ordered fields
in E1/W1 at start 0 and E4/E5 at start 2, respectively. Generate random
interior cells while avoiding adjacent repeats, including fixed-field joins.
The chart is used to write the fields and verify the literal witness after
scanning. The synthetic middle carries no prose.

### Follow-up A — Shape and transcription checks

Fixed at 2026-12-03T11:43:20Z after the primary result and before running this
follow-up. Keep the four frozen literal strings. At their declared anchors,
test each field separately, allowing an independent chart per field. For a
literal of length L, compare the L-cell window without a gap, every
(L−1)-cell alignment with one literal cell omitted, and every (L+1)-cell
alignment with one ciphertext cell omitted. Keep the observed window
anchored at the declared head start or flush at the tail. Allow endpoint
omissions. On each alignment report both exact compatible partitions and
compatibility after erasing at most one more aligned cell from both sides,
with the remaining order fixed. Fit no chart. If no alignment survives,
this weaker test also rejects that literal at the stated anchors. This
models single-character errors, not a general edit or word-level model.

Separately, count exact within-field partition matches for each of the four
literal lengths at every within-body offset. This is a necessary-condition
diagnostic for shifting the fields, with no new paired placement or chart.
Zero means that shifting this intact field anywhere within a body cannot
rescue it under an injective substitution. Nonzero counts locate shapes only.
Give the exact searched-window denominators and replay every classification
using a first-occurrence signature in one route and pairwise equality in the
other. For the anchored check, require agreement on both exact and one-erasure
flags via intersection of conflict-pair endpoints versus direct deletion
and signature checks. Check synthetic injective relabellings of all four
literal fields and insertion, deletion and one-erasure fixtures at the first,
middle and last applicable cells. This is an exhaustive feasibility check,
with no statistical cutoff for the counts.

### Follow-up B — Closing specificity with viable heads

Fixed at 2026-12-03T11:43:20Z after the primary result and before running this
follow-up. The Eye shuffle tail is degenerate because Eye heads already fail.
Use 12 fresh synthetic packets made by the original plant generator with
seeds 834000 through 834011. For zero-based case k use common start 2(k mod 2),
royal body k mod 9 and republican body (k + 1 + k mod 7) mod 9. Repeat the
whole 288-placement menu on each base and three counter-controls: truly
crossed closings under the same chart (seed + 100), a one-symbol change to
the republican closing's unseen U using a fresh label outside the literal
chart, and an independent renaming of just the republican body by adding 1
modulo 83. Require each base to recover its sole matched placement, each
truly crossed control its sole crossed placement, split-U to reach and fail
full-pair consistency, and the independent renaming to fail shared-head
consistency even though its individual fields fit.

For each matched base, draw 199 independent structure-preserving closing
shuffles using seed 835083 for the sequence. In each final 15 cells, keep
the equality partition fixed and permute the names of equal-multiplicity
classes. Keep the preceding cell fixed and enforce a no-double join there.
This preserves both nested-closing histograms, all within-suffix equalities
and the no-double property. Keep the rest of the packet fixed and rerun both
arms over all placements. Compute the same inclusive max-arm tail. A useful
specificity check requires all 12 tails ≤.05 and the declared control stages.
Independently enumerate allowed suffix substitutions on the bodies of
each head-compatible placement to calculate the exact conditional tail
probability on each base, verifying the number of admissible permutations
against the factorial product with the boundary restriction. With the
two frozen templates only U is unnamed from both heads, so count accepted
royal/republican suffix orders by their assigned U label before intersecting
them. Require at most one placement/arm with positive combination count
per base for the exact union probability by this method. No Eye conclusion
will be drawn from planted heads.

### Follow-up C — Necessary condition for a shared homophonic reader

Fixed at 2026-12-03T11:46:04Z after the shape follow-up and before running
this check. More than one glyph may stand for the same letter. Keep one
necessary condition for a fixed decoding chart: every repeated glyph in the
four selected literal fields must demand the same plaintext symbol. Retain the
same templates, starts, closing anchors, body assignments and both 144-row
arms. For each placement count incompatible aligned cells by summing, over
glyphs, the group's size less its largest same-letter subset. This is the
minimum number of erasures required to remove observed one-way conflicts,
since glyph groups are disjoint. Replay with an independent pairwise conflict
test and a disjoint-clique certificate for the bound. Compare to the sum of
the corresponding per-body bounds, which allows independent readers between
bodies. Count the joint placements with zero deletions and at least five
closing cells per body whose glyph was seen in either head. This is a fixed
literal consistency filter. It learns no completion and decodes no Eye cells.

Use 199 shuffles of the unchanged Eye closing histograms, no-double joins
and within-suffix partitions as in Follow-up B, seed 836083, and report the
inclusive max-arm tail on the stronger zero-plus-five count. Zero compatible
placements closes this relaxed form at the fixed anchors. Positive counts
report feasibility under the one-way condition. This follow-up alone does
not meet the original common-injective-chart decision rule.

Calibrate with 16 fresh synthetic packets, seeds 836100–836115. For case k
use royal body k mod 9, republican body (k + 1 + k mod 7) mod 9 and common
start 2(floor(k/2) mod 2). Use the matched closings on even k and crossed
closings on odd k. A random disjoint triplet of glyphs encodes each letter
or space. Pick among its three glyphs independently on each head cell.
On a closing cell with an alias seen in either head, use a uniform such
seen alias with probability .75 and otherwise choose uniformly among all
three aliases. Make the synthetic filler no-double at all joins. Require
all 16 declared placements to satisfy the one-way condition, at least 14
to meet the five-cell prediction requirement in each closing, and at least
14 to violate the original injective-chart requirement. Independently
check the conflict bound against exhaustive erasure on tiny fixtures.

### Follow-up D — Keep only the repeated role word

Fixed at 2026-12-03T11:48:21Z before this check. The minimum paired-field
hypothesis is that the same literal role word appears in the opening and
flush closing even if every word before it varies. Use only BROTHER and
FRIEND, the final words shared by each frozen pair. In each role's body
look for a head copy anywhere wholly within the first 25 cells, the
latest possible greeting end under the original framing. The role word
must exactly equal the same body's suffix. Require two different bodies
and one shared injective chart on the two repeated words. There are
19 × 20 × 9 × 8 = 27,360 ordered role placements. Use equality
patterns and direct copies, with an independent compressed
first-occurrence replay and per-placement membership check on the Eye.
Zero joint role placements rejects the two-word condition at these
anchors. Read any placements as role-word evidence only.

Compare the joint count with 199 independent suffix shuffles, seed
837083. Shuffle the final six cells in each body, preserving the six-
and seven-cell glyph histograms and rejecting permutations that
introduce a double within the shuffled suffix or at its preceding
cell. Draw uniformly by rejection, with a cap of 1,024 per body per
packet. The inclusive tail is the rank of the Eye count against the
same menu in all shuffles. Retain the original anchored chart decision
in the primary test. This role-only check grades a weaker claim.

Check both original supplied-chart plants and two fresh plants with
role-only openings and flush ends, at prefix offsets (18, 19) and (1, 5),
ordered bodies (E2, W3) and (E3, W4), seeds 837100 and 837101. In the
fresh plants generate a shared random injective 83-glyph naming and
no-double filler with the same body lengths. Require all four true
role placements. As a sensitivity control, independently rename the
republican body in the two fresh plants by adding 1 modulo 83, keeping
both local literal copies while breaking their chart. Require rejection
of those declared joint placements.

## What was run

Each listed script took a UTC timestamp from `date -u` and ran under Python
3.9.6 with bytecode writes disabled. To reproduce a run from the repository root,
use `python3 -B scripts/work/W083/screen.py --utc "$(date -u '+%Y-%m-%dT%H:%M:%SZ')"`
and substitute the relevant script filename. The standard-library scripts ran
sequentially and wrote 41,018 bytes across five compact receipts.

| Run | Entry point | Start UTC | Elapsed |
| --- | --- | --- | ---: |
| Prescribed screen | [screen.py](../../scripts/work/W083/screen.py) | 11:41:06 | 1.535 s |
| Shape and transcription checks | [shape_followup.py](../../scripts/work/W083/shape_followup.py) | 11:44:08 | 0.767 s |
| Closing specificity | [closing_control.py](../../scripts/work/W083/closing_control.py) | 11:45:11 | 44.114 s |
| Fixed homophonic condition | [homophone_followup.py](../../scripts/work/W083/homophone_followup.py) | 11:47:05 | 53.787 s |
| Repeated role words | [role_followup.py](../../scripts/work/W083/role_followup.py) | 11:49:12 | 0.885 s |

The archived CSV has SHA-256
`5b29cbef844adecf90b8c77ee9f9a47b125c26d78c91017bce0d432a6d38a466`.
The physical JSON has SHA-256
`b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08`.
The read-only physical decoder agreed with all 1,036 CSV trigrams before
frame removal, leaving 1,027 body cells. Pairwise equality replay agreed with
the primary chart test on 58,176 placements across the Eye, plants and null
packets. [Independent replay](../../scripts/work/W083/replay.py)

## Results

### Prescribed test

| Test on the Eyes | Menu | Survivors |
| --- | ---: | ---: |
| Individual greetings, both starts | 36 | 0 |
| Individual flush closings | 18 | 0 |
| Matched joint placements | 144 | 0 |
| Crossed joint placements | 144 | 0 |
| Shuffled packets with either arm surviving | 199 packets, 288 placements each | 0 |

All 288 Eye rows stopped at individual greeting consistency, before the
combined chart or closing predictions. The inclusive shuffle tail was 1.000.
Holding the failed heads fixed made that null uninformative about the Eye
closings. The negative is an exact contradiction in the declared menu.

Both plants gave exactly one matched witness and zero crossed witnesses.
The matched witness in E1/W1 began at body cell 0 and the witness in E4/E5
began at body cell 2. In each, the combined head chart predicted 15 of 16
royal closing cells and 14 of 15 republican closing cells. The own-head
counts were 13 and 14. Each supplied chart exactly re-encrypted all 68 literal
cells. The witness strings read were the specified greetings and
`YOUR GOD BROTHER` and `YOUR GOD FRIEND`. There were no Eye witnesses to
read. [Primary receipt](../../results/work/W083/screen.json)

### Follow-ups

| Literal | Exact hits in all exact-width body windows | Anchored alignments compatible with up to one gap and one erasure |
| --- | ---: | ---: |
| `SIR MY BROTHER` | 0/910 | 0/540 |
| `MY GREAT AND GOD FRIEND` | 0/829 | 0/864 |
| `YOUR GOD BROTHER` | 0/892 | 0/306 |
| `YOUR GOD FRIEND` | 0/901 | 0/288 |
| Total | 0/3,532 | 0/1,998 |

The two shape implementations agreed on every row. All 56 synthetic fixtures
passed. Each zero applies even when that field gets its own injective chart.
[Shape receipt](../../results/work/W083/shape.json)

All 12 fresh matched plants and 12 truly crossed plants gave their declared
arm as the sole witness. All 12 split-U controls failed at full-pair
consistency and all 12 independently renamed controls failed at shared-head
consistency. No shuffle gave a witness in either arm across the 2,388
shape-preserving synthetic packets. Each Monte Carlo tail was .005. The exact
conditional probability was 1/1,219,276,800 on each base. The enumerator found
10,080 royal-body orders and 120,960 republican-body orders per base,
of which one pair satisfied both closures and the shared chart. This quantifies closing specificity
conditional on the planted heads and suffix patterns. The two chart
implementations agreed across 701,568 placements.
[Closing-control receipt](../../results/work/W083/closing_control.json)

The fixed homophonic check found zero compatible matched or crossed Eye
placements. Every matched placement required at least 15 erasures across
the 68 aligned cells under a shared reader. Giving each body a separate
reader still required at least eight erasures at start 0 and six at start 2.
The crossed minima were 17 and 16 under a shared reader, and eight and five
under separate readers. Applying the five-cell rule gave zero supported
Eye and shuffle placements and an inclusive tail of 1.000. All 16 genuine
homophonic plants passed with at least five predicted cells per closing,
and all 16 failed under injectivity. The bound also matched exhaustive
erasure on 341 tiny cases. [Homophone receipt](../../results/work/W083/homophones.json)

The role-only check gave zero local repeated-word copies and zero joint
placements out of 27,360. Zero of nine suffixes had the shape of BROTHER,
while seven had the shape of FRIEND. All four positive controls passed, and
both independently renamed controls lost their joint witness while retaining
the two local copies. The 199 no-double shuffle counts were all zero. Their
inclusive tail was 1.000 and the largest number of proposals needed for one
suffix was six, within the cap of 1,024.
[Role-word receipt](../../results/work/W083/roles.json)

## Limits

The Eye conclusion covers the two specified normalized English formulas,
their prescribed anchors, the position-independent symbol relations tested
here, and the precise shape and role-only extensions above. It leaves
different wording, Finnish forms, changing readers and arbitrary edits open.
The examples are documented optional forms. The synthetic probabilities
describe the declared conditioning on planted data. No fitted recovery or
recovery gate was run.

The work closed early after the necessary shape test exhausted every intact
window, the anchored error tolerance and role-word tests also failed, and
the homophonic alternative retained contradictions at both anchors. Further
work on this lead would require a new wording or encoder assumption.

## Next

A separate synthetic item could test whether these role words still
distinguish the correct closing under a specified position-dependent
reader. Fix the reader and matched wrong-closing controls before any
scoring. Estimated cost 60–90 minutes.

WORK_SUMMARY id=W083 verdict=NOTHING readable=no gate=none eye_data=yes minutes=13
