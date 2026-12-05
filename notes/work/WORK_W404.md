# W404 — Try the note-verbale formula at both ends of a panel (Codex worker, GPT-6.2 Sol, 2026-12-05T08:46:39Z–2026-12-05T09:11:29Z UTC)

## Result

Neither closing matched the prescribed diplomatic opening in any of the 55 eligible Eye placements. Every opening contradicted a fixed glyph-to-letter chart.
The original switched controls reproduced only 14 of 24 declared crossed hits. Fresh controls that ensured sufficient forecast opportunities separated linked, crossed and split-chart cases in all 24 cases.
Allowing both exact fragments to slide anywhere still required at least 15 erasures for the linked pair. Leaving the recipient unspecified also yielded no Eye match.
The result closes these literal cues under the tested reader and framing choices. It leaves other correspondence, wording and cipher mechanisms open. No Eye plaintext was recovered.

## Test as fixed before running

Frozen at 2026-12-05T08:48:09Z, before opening either derived carrier. The only
Eye inputs are `data/derived/trigrams.csv` and `data/derived/messages.json` in
natural order E1,W1,E2,W2,E3,W3,E4,W4,E5. Use the verified wording examples in
[F2266-71/72](../gather/GATHER_2266.md) and their [audit](../check/CHECK_2266.md).
They are typical formulas. I2266-18 motivates pairing fixed fields but does
not itself establish this head/tail pairing. Targeted searches of `IDEAS.md`
and the research map found no exact run of these literals. The closest
protocols are [W083](WORK_W083.md), with different greetings and closings,
and [ENDFIELD2](../ENDFIELD2_20261126.md), which tests unnamed shared endings.
Reuse the read-only row triangulator in `scripts/corpus.py`.

- Normalize the three literals with NFC, uppercase and removal of characters
  other than A–Z. Preserve repeated letters. The head is `PRESENTS ITS
  COMPLIMENTS TO THE MINISTRY` (35), the linked close is `ASSURING THE
  MINISTRY OF ITS HIGHEST CONSIDERATION` (44), and the crossed close is `TO
  OUR GREAT AND GOOD FRIEND` (23). The final 13 cells are the named forecast
  span in both arms (`CONSIDERATION`, and `AND GOOD FRIEND` at the same
  end-relative offsets). The crossed arm receives the same forecast rule.
- Use zero-based raw trigram indices. Start the head immediately after
  external 66 or at the first trigram of the second native row pair. End the last
  closing cell immediately before the final native row pair or at the actual
  panel end. Scan every nonoverlapping head/close combination in every panel
  in each arm, without treating any other row boundary as a deletion. Record
  the eligible denominator per arm and anchor. The ceiling is 72 total rows
  per packet. Adjacent spans are eligible.
- Carrier adapter correction recorded at 2026-12-05T08:52:56Z before
  scanning any literal alignment. The initial assertion expected 66 at raw
  index 0 and stopped. The physical replay, exact first two cells and the
  documented [W366 frame convention](WORK_W366.md) confirm that 66 is raw
  index 1 in every panel. Raw index 0 is the separately stripped physical
  trigram. The requested post-66 start is raw index 2. Plants preserve both
  carrier cells ahead of it. The physical row-pair anchors and the scoring
  rule retain their original definitions.
- Learn a partial inverse map from the head in each placement. Distinct
  glyphs can decode to the same letter. A repeated glyph must always decode
  to the same letter. Count tail positions whose glyph was seen in the head,
  including repeated occurrences, and how many agree. A hit requires a
  consistent head, at least ten such tail cells with one in the designated
  terminal span, and zero disagreements or new-glyph conflicts across both
  fields. First failure is head conflict, lack of opportunities, wrong
  forecasts, or a new-glyph conflict. Count literal injectivity as a nested
  diagnostic by requiring also that no letter uses two distinct glyphs.
  Both exact tails contain adjacent repeated letters, so the injection can
  only pass on a carrier that permits repeats. Verify it on two small
  supplied-chart fixtures with those repeats. Partial maps are checked only
  on the stated literals. Record compatibility between charts of any hits
  on different panels as a diagnostic of a stricter shared-packet reader.
- Generate 24 full-size no-double plants, using native pair sizes, the
  canonical glyph palette and the external 66. Case k (0–23) uses Python
  Random with seed 404226600 + k. Put linked fields in panel indexes k mod 9
  and (k + 1 + floor(k/9)) mod 9, with anchor indexes k mod 4 and
  3 − (k mod 4) respectively. Anchor indexes 0–3 correspond to (after frame,
  flush), (after frame, before last pair), (second pair, flush), (second pair,
  before last pair). Geometry fallback fixed at 2026-12-05T08:48:52Z, still
  before carrier access. If the assigned anchor cannot fit the linked
  spans, take the first eligible anchor in cyclic index order, starting at
  the assignment. Report actual coverage of all four types. Use one random
  partition of the sorted 83-label palette
  into four aliases for A–E and three for F–Z. The first alias of each
  letter is its primary alias. A head letter's first occurrence uses its
  primary alias. Each later head cell prefers the primary with probability
  .75. Each even-indexed tail cell prefers its primary alias. Otherwise,
  choose uniformly from the legal aliases, avoiding a repeated glyph and, at
  the first tail cell, an adjacent head glyph. Each unset cell uses the first
  legal choice in an independently drawn ordered sample of three glyphs,
  excluding its preceding glyph and any fixed next glyph. Record the full
  inverse chart, synthetic plaintext and per-occurrence alias choices, and
  verify exact full-panel re-encryption. No generated interior prose is
  expected. Require full observed palette and zero adjacent repeats.
- Make one matched negative packet per plant. In the 12 even cases put the
  crossed literal at both head-linked end anchors under the same chart. Use
  the original filler proposals in cells released by the shorter close. In
  the 12 odd cases keep linked wording and the same anchors but use a freshly
  shuffled chart on the two tails only. Retain the same head, frame and
  filler proposals throughout each pair. Require all 48 declared linked
  positives, all 24 declared switched crossed placements, zero linked hits
  in either mate type, and zero crossed hits in the positives or split
  mates. Independently validate the split tails under their supplied local
  charts. Use seeds 404326600 + k for plant alias selections, 404426600 + k
  for mate alias selections and 404526600 + k for the independent split
  chart. Reuse plant head alias selections in its mate.
- For 399 position-matched Eye packets, use Python Random seed 4042266399.
  Keep heads and cells outside all eligible tail intervals fixed. Split each
  panel at the start/end boundaries of all eligible tail and head intervals.
  Independently permute cells within each maximal block of unprotected tail
  positions between those boundaries. Condition on no doubles in the whole
  panel by rejection (up to 1,024 proposals per panel). This preserves each
  tested tail's exact glyph histogram and every preserved cell. Report
  movable blocks and accepted draws. Rerun the whole menu in both arms on
  every draw. Count distinct hit panels per arm. The inclusive tail for the
  observed linked count is (1 + number of shuffle packets whose larger arm
  count is at least the observed linked count) / 400. An all-zero observed
  count has inclusive tail 1 by construction. Treat a null that keeps
  contradictory heads fixed as uninformative about tail specificity.
- Independently reproduce CSV trigrams from the JSON physical rows, compare
  indices, row pairs, types, digits and values, and audit all placements and
  forecast positions with equality relations and glyph groups instead of
  building the inverse mapping used by the primary scanner. Independently
  replay retained literal witnesses, all synthetic round trips and null
  invariants. Require zero disagreements. Two or more linked hit panels and
  inclusive tail ≤.05 are needed to advance as a conditional crib signal,
  after the controls and replay pass. Failed controls or incomplete scans
  leave the primary result unclear. A completed empty linked menu closes
  these literal fragments and placements under a fixed inverse chart. Read
  each distinct literal witness and verify its cells, with no chart
  completion or decoding of adjacent Eye text.

### Follow-up A · Remove the anchor restriction and bound small errors

Fixed at 2026-12-05T08:54:29Z after the primary readout and before this wider
enumeration. The primary rows all fail in the head, so repeating the primary
null with a different tail distribution cannot qualify the phrases. Keep
the exact same three texts and reader. In each physical panel skip raw
indices 0 and 1 and enumerate every exact-width single field and every
ordered, nonoverlapping head/tail pairing. For both the original and wider
menus compute the exact minimum number of erased aligned cells, from any
field, that leaves a consistent inverse relation. For each glyph class,
retain its largest same-letter subset and erase the rest. Report the exact
score distributions and the minimum on each panel. Recompute the score by
sorting all glyph/letter pairs and counting runs on every alignment.

For scores 0–2, also test whether there is a repair that preserves ten
correctly forecast tail cells and one in the original terminal span.
Enumerate the two endpoints of an unresolved conflict recursively to depth
two. Cross-check the existence and minimum cost with a separate per-glyph
dynamic program that caps the two forecast counts at ten and one. Erasures
keep the literal offsets fixed. A zero under a given budget closes only
these literal widths, placements and erasure tolerance. Report any survivors
as feasibility and do not infer a statistical lead from the relaxed search.
Use the 48 declared positive placements from the primary as intact controls,
and the first eleven cases' two declared placements each as deliberate one-
and two-cell corruption controls. Replace tail cells with a different
letter's glyph that already appears at least three times in the remaining
field union. Skip changes that produce adjacent doubles and choose the
lexicographically first valid cells and replacement glyph. Require minimum
costs 1 and 2, respectively, and retention of the forecast threshold. On
tiny inputs (seed 4042266100), compare both repair routes to all subsets.

### Follow-up B · Preserve opportunities in the closing controls

Fixed at 2026-12-05T08:54:29Z. The primary crossed controls reached ten
forecasts in only 14/24 planted positions. Keep the primary scoring and its
failed calibration recorded. Use 24 fresh full-size positive case indexes
24–47 from the same generator, and two mates per case. In the switched mate,
encode the exact crossed phrase with the supplied linked chart, preferring
any already-observed legal alias of each letter before drawing from its full
bank. Refill the released portion of the linked close with sorted-palette
draws constrained by no-double joins. Use seed 404626600 + k. In the second
mate, swap the names of two glyph classes of distinct letters within each
linked tail, both known from the local head. Select the swap affecting the
fewest tail cells, then sort by numeric labels for ties. Reject swaps that
introduce a double at the adjoining cells. This retains the exact within-tail
equality relation, tail label multiset only when class sizes match, and all
head-forecast opportunities. Use the corresponding swapped inverse chart
to verify the tail is still locally legal. Require each fresh packet to
return its two declared hits and no others, every switched packet to return
its two crossed hits and no linked hits, and every split packet to fail the
declared placements on a wrong forecast despite the original opportunity
counts. Replay all full physical messages and matched witnesses.

For each linked and switched fresh packet, generate 399 stronger nulls
with one global name permutation per panel on its movable tail classes.
Only permute glyphs with the same multiplicity vector over the original
position-matched shuffle blocks. Pin names found in any protected cell in
the union of tested tails. Condition on no doubles with the original
1,024 cap. This keeps every tested tail histogram, the complete equality
relation within the tail union and all the heads. For each null scan the
whole 55-row menu in both arms. Use the maximum panel count across both arms
for inclusive tails against the planted count of two. Use seed 4047266399
for the sequence. Require at least 22/24 qualifying packets in each arm
at tail ≤.05. Run 399 of these nulls on the same Eye packet for context, seed
4048266399. An Eye score of zero still gives tail 1. Independently validate
every draw's invariants and count the permitted assignments on selected
tiny fixtures by enumeration. No primary result is regraded.

### Follow-up C · Let the recipient wording vary

Fixed at 2026-12-05T08:58:31Z before evaluating this template. The wider
whole-field scan leaves zero exact linked heads and closings individually.
Keep the frame and the surrounding words from the note-verbale example.
Use `PRESENTS ITS COMPLIMENTS TO [recipient]` and `ASSURING [recipient] OF
ITS HIGHEST CONSIDERATION`. Brackets represent one glyph per unknown
letter, with no spaces after normalization. Use one length from 6–18, the
same on both sides, and the original four raw anchor combinations. Scan
every nonoverlapping placement. In one arm the two slots must denote the
same sequence of letters. Merge glyph classes at each corresponding slot
index and reject any forced disagreement between known cue letters. In the
other arm allow each slot to denote independent wording of the same length,
while retaining a shared glyph reader for the known cues. This second arm
isolates what the repeated-recipient requirement adds. Count only direct
forecasts from the 24 known head cells to the 33 known closing cells.
Require at least ten, including one in `CONSIDERATION`, with zero chart
disagreements and zero slot-induced contradictions. Give no inferred slot
letters as output. Independently check using undirected connected-component
reachability and all forecast offsets by literal cell pairs.

Before interpreting a possible zero, also test the standalone 24-letter
known head and 25-letter `OF ITS HIGHEST CONSIDERATION` suffix at each
respective anchor. Violation in either fixed cue rules out every recipient
length for that anchor combination, including lengths outside 6–18, as
long as the cue spans do not overlap. This is a feasibility certificate.

Use 24 full-size supplied-chart plants and 24 matched recipients that differ
in one initial letter. Use seeds 404926600 + k, for k=0–23. Plant in two
panels, with the primary panel/anchor schedule and cyclic fallback for the
chosen recipient length 6 + (k mod 13). Generate the other letters of the
recipient independently uniformly over A–Z. The first head slot glyph must
be present in the known head, and the single-letter mate uses a different
known head letter's glyph at the first closing slot cell. Choose from legal
no-double aliases and retain the same known cues and exterior cells. Use
the primary chart format and filler law. Require both declared placements
in the shared-recipient arm and in the free-recipient arm on every plant.
Require every mate to retain the free-recipient placements and lose the
shared-recipient placements. Audit both full physical round trips. Count
off-target fits separately. Validate both graph routes on 256 tiny cases
via enumeration of unnamed glyph values in a two-letter alphabet.

On the Eyes draw 399 no-double positional shuffles, seed 4049266399, with
protected head spans and closing histograms for all tested lengths and
ends. Use the same block-permutation method as the primary, with a split at
every span boundary. Scan both arms and both starts/ends at every length.
Report movement and the inclusive comparison of the Eye's linked panel
count against each shuffle's larger arm count. If too little can move or
the Eye count is zero the null does not distinguish the recipient arms.
An advance requires both the planted and replay checks, two disjoint
linked panels, and inclusive tail ≤.05. A complete zero closes only the
fixed known cues and this recipient-slot variant at the stated anchors.

### Follow-up D · Count the closing controls' conditional null exactly

Fixed at 2026-12-05T09:02:29Z, after B yielded many tails at the simulation
floor. Keep all 24 linked and all 24 switched packets from B and its exact
tail-class shuffle. Count the probability of at least two panels passing in
one or both arms. Per panel, first discard placements with a conflicting
fixed head or tail equality group. These contradictions are invariant under
the null. Count all bijections in each interchangeable glyph group,
forbidding assignments that introduce a double at a fixed boundary.
For each subset of the remaining placements, additionally forbid assignments
with a wrong forecast. Track correct forecast counts capped at ten and the
terminal forecast flag for each placement, then require both thresholds.
Combine independent groups and recover the exact event mask by
inclusion-exclusion. Combine panel masks using the original maximum-arm
statistic. Independently enumerate complete glyph arrangements and score
their concrete letters on 64 tiny fixtures plus two miniature cases with
simultaneously viable arms. Use checked integer counts and compare with
the B simulation without changing its decision rule. If more than four
placements survive the invariant filter in a panel or 250,000 DP states
are needed for one group, leave that packet's exact probability UNKNOWN.
This conditions on complete tail equality and unchanged synthetic heads.
There is no new significance decision on the Eyes.

### Follow-up E · Combine free placement with the recipient slot

Fixed at 2026-12-05T09:02:29Z. A loose document reading permits an issuer
before `PRESENTS` and a physical tail after `CONSIDERATION`. Apply C's
known cues with both raw offsets free, after raw indices 0 and 1, and all
positive recipient lengths that fit in a panel. First pair every exact
24-letter head cue with every later exact 25-letter suffix cue under a
common one-way chart. This drops `ASSURING`, both recipients and all
forecast thresholds, so it bounds both recipient arms for any
nonoverlapping middle. If no pair survives, stop this branch and report
the exact denominator. If a pair survives, enumerate all legal lengths
before testing `ASSURING`, direct forecasts and both of C's recipient
relations. Positive counts establish feasibility only. Compare exact chart
checks with the independently grouped literal inequalities. Run 24 fresh
supplied-chart positives and one-letter mates with shifted fields,
seeds 405026600 + k, and verify exact physical replay of the declared
placements. The fixed cue spans remain intact throughout.
The synthetic shift schedule was specified at 2026-12-05T09:05:34Z before
the census. Use lengths 6 + (k mod 13) and the original panel schedule.
Draw uniformly from eligible positions where both the head start and tail
end differ from their two registered anchors, using the case RNG before
drawing the chart and filler.

### Follow-up F · Permit one missing or extra cell per field

Fixed at 2026-12-05T09:06:26Z after the exact free-offset variants. A single
missing or extra cell can shift later correspondences, which ordinary
erasures in A cannot model. Keep the three original literals. For each
field, enumerate every contiguous raw window after index 1 of length L−1,
L or L+1. For L−1 omit any one literal letter. For L+1 omit any one
observed cell. For L keep every alignment cell. Count edit-index choices
separately even when repeated letters yield identical alignments. Pair
the fields in order in the same panel without overlap. Also allow one
additional aligned-cell erasure across the pair. Sum exact local minimum
erasures as a lower bound before testing the joint relation. Audit each
local and remaining joint minimum by independent sorted equality classes.
For feasible pairs require the original forecast threshold after erasure,
crediting terminal cells by their original literal index. Report counts
before and after the threshold. Independently check forecast repairs with
both routes from A. No score comparison or statistical promotion is
made for this changed literal menu.

As supplied-chart alignment controls, take both declared linked spans of
each primary plant. On even cases remove one interior head glyph and add
one interior tail glyph. Reverse these edits on odd cases. Choose the
first legal interior deletion and insert the smallest legal observed
palette label after the first cell of the other field. Keep the total
panel size and native row geometry, and replay the altered full panel.
Require the true alignment to be retained and to pass the direct forecast
rule without the additional erasure. Check both edited panels in each
of the 24 cases.

## What was run

All entry points ran under Python 3.9.6 from the repository root with
`python3 -B scripts/work/W404/<entry-point>.py --utc "$(date -u '+%Y-%m-%dT%H:%M:%SZ')"`.
The CSV and trigrams reconstructed from the JSON rows agreed on all 1,036 trigrams
(3,108 physical pupils) and all nine physical row geometries. The CSV
SHA-256 was `5b29cbef844adecf90b8c77ee9f9a47b125c26d78c91017bce0d432a6d38a466`.
The JSON SHA-256 was `b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08`.
[Physical and equality replay](../../scripts/work/W404/replay.py)

| Run | Entry point | Start UTC | Execution time |
| --- | --- | --- | ---: |
| Primary | [screen.py](../../scripts/work/W404/screen.py) | 08:53:15 | 3.49 s |
| A · Free offsets and erasures | [erasures.py](../../scripts/work/W404/erasures.py) | 08:56:06 | 7.46 s |
| B · Matched endings and equality-preserving null | [closing_controls.py](../../scripts/work/W404/closing_controls.py) | 08:58:05 | 131.71 s |
| C · Recipient slot | [recipient.py](../../scripts/work/W404/recipient.py) | 09:01:09 | 11.37 s |
| D · Exact tail probability | [exact_null.py](../../scripts/work/W404/exact_null.py) | 09:04:22 | 0.82 s |
| E · Recipient slot with free offsets | [recipient_offsets.py](../../scripts/work/W404/recipient_offsets.py) | 09:05:41 | 6.30 s |
| F · Missing or extra cells | [indels.py](../../scripts/work/W404/indels.py) | 09:07:46 | 140.55 s |

## Results

### Primary screen

| Raw framing | Eligible linked | Eligible crossed | Eye hits, linked / crossed |
| --- | ---: | ---: | ---: |
| After external 66, flush close | 9 | 9 | 0 / 0 |
| After external 66, close before last row pair | 6 | 9 | 0 / 0 |
| Second row pair, flush close | 6 | 9 | 0 / 0 |
| Second row pair, close before last row pair | 1 | 6 | 0 / 0 |
| Total | 22 | 33 | 0 / 0 |

All 55 rows failed before a chart could forecast a letter. Raw glyph reuse
alone supplied enough positions in 20 linked and 3 crossed rows. The
corresponding repeated glyphs in their heads already demanded conflicting
letters. The 399 position-matched tail shuffles all scored zero in both
arms, for an inclusive tail of 1.000. The largest number of proposals for
one panel was 14 of the cap of 1,024. The tail null cannot discriminate
when it holds the contradictory heads fixed. The nested injective arm was
empty on the Eyes and on the legal no-double plants. The two injective
fixtures with permitted doubles both passed. The linked literal has `SS`
and the crossed literal has two `OO` adjacencies.

All 48 declared linked plant placements passed, with 21–33 forecast cells.
All switched and split mates had zero linked hits. The 24 switched
placements gave 14 crossed hits and 10 failures below ten forecasts. In
the 24 split placements, 13 failed the opportunity threshold and 11
failed on wrong forecasts. The original crossed sensitivity requirement
therefore failed and the primary screen alone grades UNCLEAR. The finite
chart contradictions below give the work item's overall NOTHING verdict.
Independent equality replay agreed on all 24,640 primary placement checks.
All 49,728 synthetic trigrams re-encrypted and replayed from the physical
rows. A separate readback of the stored plaintext, chart and alias choices
reconstructed all 49,728 synthetic cells again. I checked the retained
supplied wording and its chart assignments.
The Eye menu selected no output to read.
[Primary receipt](../../results/work/W404/primary.json) · [Synthetic witnesses](../../results/work/W404/plant_witnesses.json)

### A · Exact contradictions without anchors

| Pair | Anchored placements | Minimum erasures | All ordered offsets | Minimum erasures |
| --- | ---: | ---: | ---: | ---: |
| Linked | 22 | 19 | 6,298 | 15 |
| Crossed | 33 | 8 | 15,013 | 6 |

Across all individual field offsets, the exact head fit 0/712 windows and
the linked ending fit 0/631. The crossed ending fit 31/820 windows on its
own. Across the 21,311 pairs, zero qualify with up to two erasures even
before requiring forecasts. The independently sorted calculation agreed
on every cost. The two repair algorithms agreed with exhaustive subset
checks on 512 tiny cases. They also confirmed all 48 original linked
controls and 44 injected one- or two-cell conflicts at their exact repair
costs. [Erasure receipt](../../results/work/W404/erasures.json)

### B and D · Closing specificity with viable heads

Each of 24 fresh packets passed at both declared linked placements. The
same-chart crossed variants passed at both declared crossed placements in
all 24 cases. All 48 split-chart placements failed on wrong forecasts with
their opportunity counts unchanged. The split edits altered two tail cells
in 45 placements and three in the other three. All three groups replayed
under their supplied charts and actual native geometry.

All 24 linked and 24 crossed packets cleared the conditional null criterion.
The largest simulated inclusive tails were .015 and .010, respectively,
over 399 draws per packet. The 399 equivalent Eye draws changed every panel
each time and still gave zero hits in both arms. D counted the same null
exactly for all 48 synthetic packets. Conditional probabilities ranged
from 2.76 × 10⁻⁸ to .01852 on linked packets and from 2.46 × 10⁻⁸ to .00694
on crossed packets. The exact model expected an aggregate 8.46 linked and
7.97 crossed exceedances across the corresponding simulations, which
observed 8 and 10. The count agreed with 66 complete small enumerations and
had no caps. These probabilities condition on viable synthetic heads and
the complete tail equality patterns.
[Matched controls and shuffles](../../results/work/W404/closing_controls.json) · [Exact counts](../../results/work/W404/exact_null.json)

### C and E · Unknown recipient

The known head failed in 331/331 anchored placements in each recipient arm.
The standalone 24-letter head gave 0/18, and the standalone 25-letter
ending independently gave 0/18. Both fixed cues therefore fail at these
anchors even if the recipient length is unrestricted. The 399 positional
shuffles retained zero linked and zero free-recipient hits, with inclusive
tail 1.000. All 24 supplied-chart pairs passed both declared positions, and
their one-letter recipient changes retained only the free-recipient arm.

With both offsets free, 22/811 standalone heads and 11/802 standalone
endings passed. Across the 19,963 ordered nonoverlapping pairs, there was
no case where both cues passed even under separate readers. The free-offset
recipient template consequently has no placement for any positive slot
length. Its 24 additional shifted positive and one-letter control pairs
replayed successfully. [Anchored recipients](../../results/work/W404/recipient.json) · [Free offsets](../../results/work/W404/recipient_offsets.json)

### F · Missing or extra cells

The paired menus represent 40,816,719 linked and 51,854,361 crossed
alignments, counting distinct edit-index choices. The two independent
local checks excluded every linked pair before joining the fields. The
linked ending alone needed at least two additional erasures in every one
of its 56,781 indel alignments. For the crossed
ending, 9,878/39,351 local alignments were within the one-erasure budget.
Only 1,595 ordered crossed pairs met the sum of the local lower bounds.
Both implementations rejected every one of those under the joint chart,
before applying the forecast threshold. Direct enumeration agreed with the
18 full-menu denominators. All 48 deliberately shifted supplied-chart
controls retained their declared alignment and replayed the full panel.
[Indel receipt](../../results/work/W404/indels.json)

## Limits

The results cover the three registered English literals, the fixed
one-glyph-to-one-letter decoding relation with homophones, and the tested
framing, alignment and recipient-slot variations. The two source formulas
are typical examples. Other wording, translation, greater transcription
changes, variable-length symbols and position-dependent readers remain
open. The Eye shuffles hold the contradictory heads fixed. Their tails of
1.000 describe the resulting zero statistic. The smaller probabilities
measure closing specificity only on the synthetic conditioning in B and D.
These are crib-consistency tests. No Eye plaintext or full key was fitted
and no recovery gate was run.

## Next

The exact fragments, bounded alignment errors and free recipient slot
have each been exhausted. Further work on this item would require an
independently specified wording or a different cipher mechanism.

WORK_SUMMARY id=W404 verdict=NOTHING readable=no gate=none eye_data=yes minutes=25
