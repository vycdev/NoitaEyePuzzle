# Conflict-driven W4 row repair · Step 1798

**The development gate failed.** Both archived English misses remained unread. Both matched shuffles stayed keyless and both regressions read exactly. No fresh opened or sealed packet was drawn. [Development grades](../results/rowrepair_1798_20261126/STAGE1.json)

Stage 0 began at 23:51:09 UTC on November 25 with a four-hour awake limit. All 119 reader pins and the frozen 1797 generator matched. The 1796 English planted-row replay reproduced all nine list sizes and listed 5/9 missing rows. A fresh known-key deck replayed all nine messages in both directions. Free space was 123.6 GiB. [Replay](../results/rowrepair_1798_20261126/STAGE0.json) · [Pins](../results/rowrepair_1798_20261126/PINS.json)

The repair loop traced conflicting reads from all 19 archived starts and tried release sets in increasing size. Empty exact lists gave additional conflicts. It relisted across known moves and used frozen menu rows when a list exceeded 4,096 entries. The procedure allowed 10 releases, 48 scopes per start, 320 scopes per deck, 48 nodes per scope, and 120 repair CPU seconds. The new menu was appended to the original 19. The reader used its frozen 1,500 CPU-second budget.

Brute force agreed on 42 small decks and 89,432 assignments. All 40 fresh floor decks had zero conflicts with the planted rows held. After injecting one to three legal mistakes, the loop found all changed rows in 38/40 decks with the correct rows available in the control menus. In two decks it never tried a scope containing every changed row within the caps. Earlier prefix-only checks reached 22/32 and 27/32. [Controls](../results/rowrepair_1798_20261126/CHECKS.json)

| Archived deck | Supplied letters | Result | Reader CPU s |
| --- | ---: | --- | ---: |
| 1796 EN | 600 | CPU cap | 1,493.91 |
| 1796 EN shuffle | 600 | Keyless | 1,493.63 |
| 1791 EN0 | 720 | CPU cap | 1,493.24 |
| 1791 EN shuffle | 720 | Keyless | 1,493.20 |
| 1796 FI | 600 | 1,027/1,027, nine exact replays | 236.26 |
| 1791 EN1 | 720 | 1,027/1,027, nine exact replays | 23.19 |

| Miss | Wrong selected rows caught | All scope sizes (counts) | Menu additions | Relisting | Learned conflicts |
| --- | --- | --- | --- | --- | ---: |
| 1796 EN at 600 | 8/10 across scopes, 1/10 in one | 1 (4), 2 (95), 3 (205) | 1,206 added, 0/9 planted | 674 truncated lists, 120.03 CPU s | 79 |
| 1791 EN0 at 720 | 6/6 across scopes, 1/6 in one | 1 (9), 2 (91), 3 (212) | 779 added, 0/3 planted | 388 truncated lists, 120.02 CPU s | 148 |

Even with all wrong moves that affect the prefix released by the evaluator, the initial lists for all seven observable missing rows at 600 and all three at 720 exceeded 4,096 entries. Joint relisting with those evaluator-supplied release sets recovered 0/9 and 1/3 before it exhausted its branches or hit the node cap. The 1797 oracle held every other row at its planted value and listed 5/9 and 2/3. Two missing English moves at 600 never occur in the supplied prefix. No tried set released all the observed wrong rows together, and relisting still hit a search limit when the evaluator supplied the right sets. [600-letter split](../results/rowrepair_1798_20261126/SPLIT_opened-en0.json) · [720-letter split](../results/rowrepair_1798_20261126/SPLIT_floor-en0.json)

Kept 119.2 MiB of local inputs, menus, binaries and traces for replay. The 1784 reader, 1797 generator and 1791/1796 replay and evaluator files remain available. This step used synthetic decks and earns zero recovery-gate credit. [Retention](../results/rowrepair_1798_20261126/RETENTION.json)

NEXT: Use joint prefix propagation to narrow several released W4 rows together on fresh 600-letter floor decks with three deliberately wrong moves.
