# Step 2333 — IDEAS rows for a later lane-1 fold

Lane 3, step 2333, 2026-12-09. Reading only: no test, measurement, fit, statistic or program was run, and no
gathered idea was tested. Six rows are offered. They are new reasoning from named accepted `F…` rows, and
each predicts something observable in the published glyphs; the note that carries the reasoning, the
duplicate control and the routes table is `notes/gather/GATHER_2333.md`.

**Two-sentence summary (plain English).** I went back through the record's own accepted statements looking
for things a fact implies but no idea has ever claimed; six survived after a second, wider reading pass, and
the strongest is that labels sharing the same set of followers must belong to one letter's class, which is
cheap to check. The seam is thin — six, and a nineteenth candidate was struck on checking — because the
three properties the record holds most densely have already been turned into ideas, and the notes that were
never mined are about makers, press or method.

| ID | Hypothesis | Prediction about the published glyphs | Rough cost | Status |
| --- | --- | --- | --- | --- |
| I2333-1 | **Successor sets make classes.** A ciphertext-only handle identifies groups of labels from their followers: the follower set of a symbol is the union of the pools of the letters that can follow its letter (F2326-15's own wording of the published mechanism). | Two labels that share the same set of immediate successors belong to one hidden letter's class, so the labels collapse into fewer distinct successor sets than labels; no label stands in its own successor set, which the no-repeat rule already demands. A within-body shuffle of the labels destroys the collapse. | 1–2 h, one positional pass over the published label sequences plus a within-body shuffle null | unrun |
| I2333-2 | **A periodic positional check at the recorded 20 offset.** Service practice checked cipher traffic positionally, in the international service "every twenty groups" (F2283-41), and a check may be interleaved rather than terminal, covering only the preceding three groups (F2283-32). | One cell per period, with the period set at the recorded 20 offset, carries a value from a small reserved class: those cells agree across bodies more often than cells at other positions of the same bodies, and a position-preserving shuffle collapses the excess. | about 45 min, published positions only | unrun |
| I2333-3 | **The last cell is a personal signature.** A tail field can name a person rather than carry a check: the only group after the text is "an optional *personal* signature", repeated with the text (F2283-39). | The last cell of each body holds a label used nowhere else in that body, so the nine terminal labels are nine distinct singletons and none recurs inside any body. A shared closing value falsifies it. | 15 min, published positions only | unrun |
| I2333-4 | **Two interleaved half-series in the shared opening.** A devise may itself be an interleaved cipher, its label hidden in a string that is not readable as text (F2284-4), and a lone half of an alphabet series keeps every other member, B D F H (F2284-46). | Inside the 24-cell shared opening the even cells and the odd cells are each a separate ordered series — each repetition-free and each monotone under one declared order — so the run is two strands of twelve and not one series of twenty-four. | 20–30 min, published positions only; no images | unrun |
| I2333-5 | **A constant interval between parallel passages.** Where a transposition has repeated passages, "the interval between these parallel passages was constant and must therefore correspond to the width of the transposition key" (F2286-48). | Within one body, the repeated passages sit at a small number of *repeated* offsets, as a width forces, rather than at unrelated distances; a body whose passages all sit at different offsets is not a transposition. | 30 min, published positions only | unrun |
| I2333-6 | **Editorial suppression leaves a replacement trace.** Where a cipher suppresses doubles by rule, the suppression can be editorial, "conditional on keeping the same row" (F2143-3), and every such practice has to *choose* a replacement; the eyes' corpus has no adjacent equal glyphs at all (fact 2). | If the missing doubles were suppressed editorially, each label's distance-one successor counts carry a lump on one or two preferred replacements, while the distance-two counts carry only a deficit. No lump means no replacement set, i.e. a rule that cannot emit the double. | about 1 h, counts only; power limited — the record already calls per-label successor counts thin (`I2298-7`), and `I2257-18` names the same mechanism, so a reader may judge the two collapse | unrun |

**Near neighbour, recorded rather than hidden.** `I2203-1` already tests whether the 246 aligned offsets are
more often multiples of five than a shuffled control. `I2333-5` tests a constant interval within a body, a
different claim on overlapping cells; a reader may prefer to run `I2203-1` first. **Four further neighbours
are recorded for `I2333-1`, `-2`, `-3` and `-6`:** `I2301-9` (successor dependence of the first label),
`I2292-1` ("the head as a fixed table entry with a reserved class"), `I2209-3` (a trailing glyph distinct as a
class) and `I2257-18` (a device that replaces doubles). Each is stated in the note's Limits with the reason a
reader might prefer it. The duplicate greps are in `results/gather_2333_20261209/DUPLICATE_GREPS.md`.

No fold is due from this file inside its own step; lane 1 folds it at its next fold window and may strike any
row it judges a restatement. **The later sittings added no row:** the third opened the wall sections of notes
whose tables were already read and the fourth opened the stage prose of the two newest on-property notes and one
older note about edited copies; both struck every candidate they raised, so the count remains six and this file
is unchanged in substance.
