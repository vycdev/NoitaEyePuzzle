# Step 2309 · pending IDEAS rows (lane 3)

Lane 1 owns `notes/IDEAS.md`; this file carries the rows for that step and a two-sentence summary.
Record-only: nothing below was run, no Eye statistic was computed, and no Eye input was read. Full
specification: `notes/gather/SPEC_2309_twoclass.md`; receipts:
`results/gather_2309_20261208/`.

Two-sentence summary. The two-class closure does not stand: C07 tested the within-record adjacency
graph of consecutive labels, while the struck panel row I2228-3 asks about the 246 cross-window
aligned pairs, so the panel question is open and unrun; a full specification with a planted
pilot and a shuffle null is in the note. The two cheap rows below are the preflights that
specification needs, and the recommendation asks lane 1 to reinstate I2228-3 or open the panel row,
to fix I2230-2's pointer, and to treat the kept I2298-4 as the nearest existing carrier (it names the
246 pairs but tests window phases, not a label colouring), because only the planner rules on a strike.

| Idea | Hypothesis (Tier 1) | Prediction for the published glyphs | Rough cost | Status |
| --- | --- | --- | --- | --- |
| I2309-1 | The 246 repaired copy pairs are ordinary ciphertext alignments, so some of them carry the same label at both ends even though the windows are non-literal. | The number of pairs with equal labels is nonzero and lies inside the count-matched no-double null interval; a zero count would mean the 246 are not ordinary ciphertext alignments (or the label list is not the one used). Report the equal-label pair list. | 30–45 min | unrun |
| I2309-2 | The 246-pair relabelling graph is connected, so any two-colouring is unique up to the swap as I2228-3 claims. | The label graph over the 246 relabelling edges has one connected component; if it has several, the "unique up to swap" clause is false and the split is only per component. Report component sizes and isolated labels. | 15–30 min | unrun |

Grep record (`grep -i` over `notes/IDEAS.md` before writing each row):

- I2309-1: `identity pair` appears once, in row `1262b` ("The return instrument and exact law
  implementation agree"), as a supplied-key round-trip control ("1,104 identity pairs"), not as a
  census of the 246; `equal-label` appears in `I2237-1` ("count equal-label pairs at lags 1–20
  outside the recorded copy cells") and in the `661-definition` row ("No opening/equal-label
  edges"), neither of which counts equal labels inside the 246 copy ties. The nearest measurement
  is fact 43's "13/288" H8 interior agreements, but those are over the 36-pair H8 post-divergence
  windows, not over the 246 copy alignments. No duplicate found. (Cites by id and phrase, not by
  line number: `notes/IDEAS.md` grows under other lanes, and the first session's line numbers had
  already drifted.)
- I2309-2: `connected component` appears in `1741-G3` ("The 81-glyph connected component exceeds
  the maximum orbit of 25") and in row `1263` ("RETCOPY: whole-event copy-map connected
  components"), and `component count` has no hit. Neither is the 246-pair relabelling graph. No
  duplicate found.
- `I2298-4` (not an idea row here; checked because the recommendation names it): `phase system`
  has three hits in `notes/IDEAS.md`, of which only `I2298-4` ("The eighteen windows can be *closed
  by contradiction* rather than scored") is a test row — the other two are a 2026-11-01 ranked list
  and a 2026-11-22 pilot line. `I2298-4` is `kept`, rank 66 (`acceptance.tsv`), and its own gather
  row's cost cell reads "2 (equations over published positions; no key, no search)".

## Recommendation for lane 1 (not an idea row)

**Recommendation — strike bookkeeping, planner-only decision.** Reinstate I2228-3's evidence, or
record the panel two-class test as a new row (proposed id `I2309-TC`) with
`notes/gather/SPEC_2309_twoclass.md` as its frozen specification; fix I2230-2's pointer; and decide
whether the kept rank-66 row `I2298-4` is the carrier instead. I2298-4 already names the 246 pairs as
a window-phase equality system ("a pair at distance d requires the same label at the same offset"),
but its vertices are windows, not labels, so it does not test a two-class colouring and cannot stand
in for I2228-3 without a new predicate. The predicate itself is a choice: the closest published
two-colour device (`F2284-16`, the 1174 devise read by composing words from same-colour letters) is
a **preserve** rule, under which a non-trivial split exists iff the 246-edge graph has at least two
components and is never unique; the **swap** reading is the one that makes the row's own prediction
("No 2-colouring satisfies all 246 aligned pairs") non-vacuous but has no analogue in that record. The reason the strike is wrong: I2228-3 was struck at 2228
"as already covered by C07", but C07 ran on the c1/body16 **adjacency** graph (consecutive labels
within a body), while I2228-3's predicate is the **246 cross-window aligned-pair** graph; the strike's
stated reason is a category error. The planner's own 2228 result says so verbatim: "a two-class
partition of the 83 labels is the C07 two-colouring test in notes/IDEAS.md, whose result was "0
bipartite graphs; odd-cycle lengths [3,3]"". I2230-2 was struck at 2230 "for the same reason", and
its result calls the row "the C07 two-colouring test recorded as I2228-3"; but its own predicate is a
statistical comparison of the positions of repeated labels inside a window against count-matched
shuffles (`GATHER_2230.md` row `I2230-2`), not I2228-3's hard uniform-cross condition. So I2230-2's
pointer should say: C07 is adjacency, I2228-3 is the 246-pair uniform-cross test, and I2230-2 is a
third, statistical predicate on within-window repeated-label positions; none of the three closes
another. This file does not edit `notes/IDEAS.md`; lane 1 owns the strike.

One further wording question for the same reinstatement — a choice, not a one-way fix: the IDEAS
cell of `I2228-3` says every aligned map "preserves" the two classes, while the gather row it was
folded from says "sending one class to the other". Only the swap reading makes the row's own
prediction ("No 2-colouring satisfies all 246 aligned pairs") non-vacuous, and only it matches the
isolog's row/column alphabets; but the nearest historical device (`F2284-16`) uses same-colour
composition, i.e. preserve, under which the test becomes a component-count question (`c(G) >= 2`)
and the uniqueness clause is false. The specification uses swap as the operative predicate and
records both (`SPEC_2309_twoclass.md`, stage 1 and fifth session item 49); lane 1 should say which
predicate it is reinstating rather than silently switching the word.
