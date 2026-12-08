#!/usr/bin/env python3
"""Step 2320: append the folded row block and insert the daily summary."""
ROOT = "/Users/vycdev/code/NoitaEyePuzzle"
P = f"{ROOT}/notes/IDEAS.md"

BLOCK = """
<!-- Step 2320, lane 1, 2026-12-08, the docket's missing row: see notes/gather/DOCKET_2320.md. -->

# Step 2320 — one docketed test folded, and the docket's prices reconciled (lane 1, record repair)

Folded by lane 1 at step 2320 from `notes/gather/GATHER_2242.md:295`, the test's own gather row, because
`results/gather_2307_20261208/docket.tsv` row 5 lists the id while the id-anchored ledger count could not
see it. Hypothesis, prediction and cost are transcribed verbatim from that row; no figure was estimated
and nothing was run. The same test also appears in the step-2242 review section as numbered item 5
(`notes/IDEAS.md:2171`) and as row `2242-F`'s "Test or check" cell (`:2163`); neither carries an id that a
search for `I2242-7` finds, and neither carries a prediction or a status, so this row is the ledger's copy
and those two restatements are left as they stand.

| ID | Hypothesis | Prediction about the published glyphs | Rough cost | Status |
| --- | --- | --- | --- | --- |
| I2242-7 | Reconcile the **23 injectivity drops** with the **22.2 expected false ties** implied by the 90.97 % parent precision, using the removed-pair list already in `STAGE0`. | If the 23 dropped pairs are the same pairs the precision would call false, the retained 246 carry ≈1 false tie and the window-tie premise is sound; if they are disjoint, the retained set carries ≈22 false ties and every 246-tie result (WINDOWCRIB, WINDOWTIE) has an unmodelled ~9 % contamination. Cheap and decisive either way. | 0.5 h: both receipts exist; no eye input | unrun; folded from GATHER_2242.md at step 2320 |
"""

SUMMARY = """**Daily summary, 2026-12-08 (step 2320, lane 1, the owner's docket reconciled with the idea ledger).** I checked all forty tests on the owner's test list against the shared idea ledger so that a sitter who looks a test up finds it with one price taken from the note that proposed it. Seven of the twelve tests the ledger's own row count could not see turned out to be already written into the file, inside pasted blocks of pending rows that the count never reads, so the file has a second blind spot of the kind we fixed for statuses last week. Of the rest, two are struck (their strikes live only in the step journal, and one of them still reads as live inside a pasted block), two are published facts rather than ideas and stay out of the ledger by design, and one was genuinely missing and is now folded in with the price its own note prints. I corrected four cost cells to the figures their owning notes print and left two unpriced because those notes print no figure at all, and every hypothesis, prediction, status and result was left untouched. Most of the remaining disagreement sits in the docket rather than the ledger: three of the four figure conflicts it flagged have the ledger already matching its source, so the docket's cells are what need changing, and that alignment is written into this step's receipts for the lane that owns it; no readable text appeared and nothing was run.

"""

def main():
    text = open(P, encoding="utf-8").read()
    assert "Step 2320 — one docketed test folded" not in text
    # insert the summary as the newest paragraph, immediately after the leading comment block
    marker = "**Daily summary, 2026-12-08 (step 2318, lane 1,"
    i = text.index(marker)
    text = text[:i] + SUMMARY + text[i:]
    if not text.endswith("\n"):
        text += "\n"
    text += BLOCK
    open(P, "w", encoding="utf-8").write(text)
    print("summary inserted at char", i, "block appended")

main()
