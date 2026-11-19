# REPAIRGUIDE diagnosis and pilot protocol

Use the pinned step 1459 framing, language assets, integer bigram objective,
CP-SAT seed 144203, one search worker, linearization disabled, one presolve pass,
and independent nine-message replay. The choice of source language comes from
the pinned C1 case packet. Supply the planted exterior to each benchmark arm
and withhold the released suffix and key. Each arm starts without a complete
hint. The actual 1459 panel uses its frozen blind seed and message rule.

The eight benchmark releases, in order, are EN_a message 1, fi0 message 2,
EN_c message 3, fi0 message 4, EN_a message 5, fi0 message 6, en1 message 7,
and fi0 message 9. Release the entire suffix after the case's known prefix.
Each arm gets 600 awake seconds including build and guidance. Run each
baseline once and reuse its sealed 600-second output for the paired pilot.

Compare the exact planted bigram score, the highest legal incumbent score,
and the solver upper bound. Use the actual repair exterior. When the exterior
differs from the answer, test the planted suffix spliced into that exterior
for legal completion before interpreting its score. Report infeasible or
unresolved splices and score ties separately. An exact top bigram filling is
solved. A strictly better feasible planted filling, including a run with no
incumbent, is search-limited. A strictly better found filling is
selection-limited. Use the eight benchmark releases and the answer-bearing
1459 panel releases in that classification. Exclude the controls and the
cells with no release. A strict majority of the classified unsolved releases
selects G-HINT. Otherwise select G-RESCORE. The classification is the only
input from the diagnostic answers to the fix. Report the two populations
separately as well.

G-HINT uses a left-to-right beam of width 24, a cap of 48 alternatives per row,
and a fixed 60-second guide budget. When needed, first use at most 30 seconds
to find a legal seed without optimizing.
Each branch changes the current emitted letter's move row within the exact
endpoint menu and fixed root domains. Each retained prefix has a concrete
deck and legal row table reproducing both the prefix and all known exterior
emissions. Rank prefixes by the existing conditional five-gram sum.
Use a fully legal beam completion as a CP-SAT hint when available. Otherwise
keep a legal seed if available. Prefer the best witnessed prefix left to right
with CP-SAT partial fixed search, then run the unmodified bigram objective.
No guide prefix becomes a constraint on the repair search.

G-RESCORE keeps at most 20 distinct independently replayed fillings. It
allocates cumulative deadlines of 50%, 75%, and 100% of the time remaining
at the first solve, with unused time carried forward. Each new solve blocks
the previous fills by their released letters and clears the previous hint.
It keeps the original bigram objective in CP-SAT and selects the legal
filling with highest frozen five-gram score, breaking ties by encounter
order. Preserve encounter order when appending certified fills to C1.

For the pilot, compare the baseline and fixed leaders at 98% of all letters
of the released message, including the known prefix. Report exact suffixes,
hidden-letter accuracy, and whether any saved filling reached 98% separately.
Require at least two additional returns at 98%, with no losses. The opened
fi1 case is outside the pilot rule. After a stop, run only opened fi1 with
the selected fix for the record. The full panel is conditional on pilot GO.
Use the exact prior C1 union and 1,200-second per-cell cap, including the
frozen fallback rule. Preserve all sealed prior results and recheck all new
certificates. No gate credit or actual-input run follows from this practice.

Time starts at the recorded first UTC/disk check. Use the pinned Python,
a 4 GiB watchdog, a 6 GiB disk floor, and at most two concurrent one-worker
children. Checkpoint each stage and retain checksums of large artifacts.
