# Step 2025 · Tier 1 handoff

The fast check kept every true prefix, but at 10% and 25% depth it rejected only 16% and 22% of wrong eight-decision guesses on the four paired practice sheets, compared with 28% and 42% when the move was supplied. None of the eight sheets met the pruning gate, so the schedule search stayed closed and no new text appeared.

| Step | Tier | Hypothesis | Test | Result |
| --- | --- | --- | --- | --- |
| 2025 partial-prefix soundness | 1 | A root slot contradiction survives leaving each body's later space decisions unknown. | Rebuild mp2024-v1, replay both archived collisions and exhaust legal moves, decks and banks on 24 toy sheets. | **PASS.** Both slot collisions replayed. All 838 rejected partial prefixes had no legal completion and 263/263 true prefixes survived. The supplied-key Finnish replay matched all 1,027 glyphs. [Intake](../../results/schedrefute_2025_20261128/STAGE0.json) |
| 2025 move-withheld schedule refutation | 1 | Root slot conflicts reject enough wrong early space bits to support a search from the empty schedule. | Probe three error types at four cuts on eight sheets, with the move-supplied bank on matching queries from four archives. | **NOTHING.** G1 0/8, true prefixes 32/32. All-sheet eight-bit rates at 10% and 25% were 19/200 and 32/200. Every paired root rejection was also caught by the bank. [Report](../SCHEDREFUTE_20261128.md) |

| Date | Step | Solver | Supplied | Withheld | Known letters | Result | Budget |
| --- | ---: | --- | --- | --- | ---: | --- | --- |
| 2026-11-28 | 2025 | sr2025-v1 | Synthetic glyph prefixes and guessed space flags | Later space flags, move, support, deck and reader sites | 0 | G1 failed 0/8. No new reads or owner-gate credit. | 2 CPU s per check, 29.233 native pilot CPU s including paired bank and parity. [Pilot](../../results/schedrefute_2025_20261128/STAGE1.json) |
