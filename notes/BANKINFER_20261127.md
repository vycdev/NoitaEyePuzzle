# Reader-set inference on practice decks · Step 1954

**The reader-set search did not recover either Separator16 practice deck in 600 CPU seconds, even with the correct space site and move supplied.** Supplying the unlabelled reader bank recovered both texts exactly up to letter naming. Rung B2 stayed gated at A2, with zero space-site branches attempted.

| Rung | Supplied, with zero letters in both rungs | EN1 | FI1 |
| --- | --- | --- | --- |
| A1 | Unlabelled bank, space site and space move | 1,027/1,027, 0.916 CPU s, 39 nodes, one mechanical key | 1,027/1,027, 0.244 CPU s, 9 nodes, one mechanical key |
| A2 | Space site and space move | Capped at 600 CPU s, 23,625 nodes, zero keys | Capped at 600 CPU s, 22,937 nodes, zero keys |

A1 treats “unlabelled reader set” as the supplied positions with ordinary names withheld. The first witness was graded using one ordinary-letter permutation across all nine messages, with space fixed. Replaying both aligned keys reproduced all 18 ciphertexts exactly. Each A1 key admits 26! assignments of the ordinary names. [A1 receipt](../results/bankinfer_1954_20261127/A1.json) · [A2 receipt](../results/bankinfer_1954_20261127/A2.json)

All six A1 controls exhausted without a key in 0.003–1.347 CPU seconds. In A2 the English L1249 control exhausted without a key in 259.247 CPU seconds. The other five controls reached 600 CPU seconds with zero keys. The capped controls leave open whether more search would find a legal key.

## How far the search got

The solver fixes trigger decisions and reset positions. A resolved motion prefix maps each candidate reset position to the sites that glyph would read along the prefix. It removes candidates that would put two readers next to each other or exceed 27 readers, including the supplied space site. When the reachable sites of two glyphs are disjoint, their minimum new-reader counts add. Any unread reader slots are completed at the end of the search.

| A2 diagnostic | EN1 | FI1 |
| --- | ---: | ---: |
| Most connected cells out of 918 | 156 | 152 |
| Bound reader positions in the tightest reset state | 17 | 19 |
| Reset positions per glyph in that state, range and median | 1–72, 23 | 1–75, 22 |
| Glyphs fixed to one reset position in that state | 11 | 8 |
| Banks consistent with that state’s membership bounds | 32,206,477 | 3,000,629 |

The space site alone leaves about 3.56 quadrillion possible banks at the root. The remaining counts describe the reader membership bounds in the recorded states. Trigger and reset decisions can restrict them further. The capped searches establish a recovery shortfall on these two opened decks. [Search anatomy](../results/bankinfer_1954_20261127/ANATOMY.json)

## Validation and closeout

The rebuilt sh1950-v1 matched both original plant replays and the EN1 shuffle exactly, including the input and key digests and 39, 9 and 69 nodes. The new solver agreed with exhaustive search on 24 supplied-space and eight withheld-space toys, including six with every reset position withheld. All four full keys replayed all 36 messages. [Intake](../results/bankinfer_1954_20261127/STAGE0.json) · [Validation](../results/bankinfer_1954_20261127/STAGE1.json)

The first optimized A2 build overflowed the search stack. The heap-backed build repeated validation and restarted both rungs at their full budgets. The standalone diagnostic compile used Clang’s default temporary-object directory. The timed builds used repository-local temporary storage. [Correction](../results/bankinfer_1954_20261127/STACK_FIX.json)

The run began at 20:45:46 UTC and reached closeout after 50.8 awake minutes. All inputs were synthetic. The repository retains the source, local binary, inputs, nulls, seeds and diagnostic files for replay. Ignored storage was 5.7 MiB. [Closeout](../results/bankinfer_1954_20261127/CLOSEOUT.json) · [Reproduction](../results/bankinfer_1954_20261127/REPRODUCE.md)
