# COPYLADDER1751 · 57 cards and copy-preserving controls

Readable synthetic Finnish appeared in the 760-letter regression. It recovered all 1,027 letters and reproduced all nine messages in 52.51 CPU seconds, with the same witness hash as step 1746. The opened 600-letter plants yielded zero full reads with either solver, so 760 remains the lowest demonstrated supply. [Regression](../results/copyladder_1751_20261125/REGRESSION.json)

## Controls at 760 supplied letters

- Step 1746's shuffle preserved the supplied letters and their glyphs, fixed-background cells, per-message glyph counts and absence of adjacent repeats.
- The shuffle broke the copy-window relabellings. None of the 940 repair branches survived, so the joint solver rejected it before building a key formula.

Step 1279 previously held the hidden text and copy coordinates fixed across move laws at 83 cards to compare summary statistics. Step 1165 used copy-preserving controls for a TC2 legality test. The ledger and map showed neither control in a prior 57-card joint recovery comparison. [Prior work](../results/copyladder_1751_20261125/PRIOR.json)

| Control | Move law after the advance | Known-key check | Joint result |
| --- | --- | --- | --- |
| Near | Four-cycles or three disjoint swaps | 1,027 letters, 9 messages, 18 windows | Capped, no key, 1,200.11 CPU s |
| Far | Free random permutations | 1,027 letters, 9 messages, 18 windows | Proved keyless, 347.17 CPU s |

The controls used the same opened English text, supplied positions, reader sites and no-repeat rule. Both kept all 57 glyphs and the parent's sole admissible repair branch, including 31 clean runs across the 18 windows. Each passed independent forward, backward and copy replay. The near result remains unresolved at the cap. [Controls](../results/copyladder_1751_20261125/NULL760_INPUTS.json) · [Search](../results/copyladder_1751_20261125/STAGE1.json)

## Opened ladder

The 2,400 CPU-second case ceiling includes input preparation, the shared v6 proposal, both searches, and miss diagnostics. The joint formula searches legal rows beyond the proposal's menu. The near control uses its case allocation without a proposal. The new draws used public works checked by title, identity and body hash against the earlier panels. [Case protocol](../results/copyladder_1751_20261125/STAGE2_START.json)

The first English formula reached 5.19 GiB with 27 surviving repair branches. The copy of the solver emits each shared constraint once, guarded by the disjunction of the branches that require it. The English formula shrank from 28.85 million to 10.20 million clauses, with the same 27 branches. The solver reproduced every legal key in three exhaustive reduced checks covering 55,964 candidates. Fresh solver processes prevent inherited peak memory from tripping the next case's guard. The English retry returned no key and used 2,403.83 CPU seconds for the case, 3.83 seconds over the ceiling after worker setup and cleanup. The remaining cases reserve 20 seconds for that overhead. [Change and pins](../results/copyladder_1751_20261125/STAGE2_RECOVERY_START.json) · [Exact checks](../results/copyladder_1751_20261125/COMPACT_EXACTNESS.json) · [CPU correction](../results/copyladder_1751_20261125/STAGE2_TIMING_CORRECTION.json)

| 600-letter plant | Shared proposal CPU s | v6 search | Joint search | Wrong reset names / used rows / absent rows |
| --- | ---: | --- | --- | --- |
| English | 1,133.60 | No key, 229.25 CPU s | No key, 158.01 + 541.45 CPU s | 0 / 2 (2, 23) / 1 (23) |
| Finnish | 1,130.14 | No key, 228.45 CPU s | No key, 870.05 CPU s | 0 / 5 (1, 6, 16, 22, 25) / 4 (1, 6, 16, 22) |

The joint solver gained zero qualifying reads over v6 at 600, and the ladder stopped before 450. The windows fixed no additional planted row at root. With the rest of the planted key fixed, the tied formula admitted alternatives for English row 23 and Finnish rows 6, 16 and 22. Finnish row 1 reached its diagnostic cap. [Ladder and row checks](../results/copyladder_1751_20261125/STAGE2_FINAL.json)

The 600-letter near control replayed all nine messages and 18 windows, then capped without a key after 2,376.82 solver CPU seconds, 2,385.81 including preparation and overhead. It shared the English plant's true repair branch and admitted 24 branches in the public copy scan, versus 27 for the plant. [Control inputs](../results/copyladder_1751_20261125/INPUT_near-600.json) · [Final replay](../results/copyladder_1751_20261125/FINAL_REPLAY.json)

The sealed 760 panel retains its frozen suffix-shuffle tier. The opened tests provide one far-control proof and leave both near controls unresolved.

Started November 24 at 23:53:21 UTC and reached closeout at 9,387.66 awake seconds. All 50 accessible protected files matched their original SHA-256 hashes. The 14 sealed records kept their published pins and checked metadata, with no packet or answer contents opened. Retained 128.65 MiB of sources, packets, opened answers, proposals, and solver checkpoints so the cases can be replayed. [Closeout](../results/copyladder_1751_20261125/CLOSEOUT.json)
