# Can a 30-cell opening start whole-sheet repair?

**Readable synthetic text appeared in the supplied-move baseline. The 30-cell openings met the shortlist bar on 4 twins. Branch A opened the pilot.**

| Sheet | True size | Sizes proved possible | Other unresolved sizes | Forced cards right / wrong | Forced wires | Moves at true size |
| --- | ---: | --- | --- | ---: | ---: | ---: |
| EN1 | 11 | 11† | 9, 10, 12, 13, 14, 15, 16 | 3 / 0 | 2 | unknown |
| FI1 | 10 | 10, 11, 12, 13, 14, 15, 16 | — | 68 / 0 | 81 | 2 |
| EN2 | 14 | 14 | 13, 15, 16 | 71 / 0 | 83 | 1 |
| FI2 | 12 | 12 | 11, 13, 14, 15, 16 | 71 / 0 | 83 | 1 |
| EN3 | 15 | 15† | 12, 13, 14, 16 | 3 / 0 | 2 | unknown |
| FI3 | 8 | 8, 9, 10, 11, 12, 13, 14 | 15, 16 | 63 / 0 | 79 | 3 |

† A separate planted-key audit proved these sizes possible. The opening search capped there. Across 54 sheet-and-size pairs, it proved 15 impossible, found witnesses for 16, and left 23 undecided. Seven counts closed exactly and one reached 10,000. Counts fix the space reader at zero because rotating the whole key preserves every glyph. All 83 physical space sites are possible. [Opening census](../results/cribchain_2123_20261130/STAGE1.json)

Five repairs reversed a 24-card scramble with the true move supplied. They used 85.44 CPU seconds, plus 81.55 for co2012’s naming routine with the repaired move and unnamed reader sites supplied. All five keys named 1,027 cells and replayed nine bodies. The stock deck-only FI1 call was interrupted after reporting 895 covered cells at 201.15 CPU seconds. FI2’s interrupted repairs used at most 557 CPU seconds combined. [Baseline](../results/cribchain_2123_20261130/STAGE0.json) · [Naming handoff](../results/cribchain_2123_20261130/NAMING_HANDOFF.json)

All six planted keys passed. The formula matched brute force on 12 toys. FI1 had two wires with demonstrated alternatives and FI3 had four. EN1 and EN3 each had 81 unresolved wires. Unused wires can change while every crib read follows the same path. The census records the affected slots. [Toy checks](../results/cribchain_2123_20261130/STAGE1_TOYS.json) · [Planted checks](../results/cribchain_2123_20261130/STAGE1_PLANTED_AUDIT.json)

The pilot read 3/6 opened and 2/4 fresh sheets in 7,975.86 CPU seconds. All five matched 1,027 characters and re-encrypted every body after short repair and naming. EN1, EN3, FI2, fresh EN2, and fresh FI1 ended without proposals, with CPU left in their allocations. The shuffle was proved keyless at 0.02 CPU seconds. W4 remained unresolved at 610.40. The pilot missed its fresh-read bar, so P39 stayed unsealed. [Pilot grades](../results/cribchain_2123_20261130/STAGE2.json) · [Chain profile](../results/cribchain_2123_20261130/CHAIN_PROFILE.json) · [PG 21858](https://www.gutenberg.org/ebooks/21858), [PG 22000](https://www.gutenberg.org/ebooks/22000), [PG 79710](https://www.gutenberg.org/ebooks/79710), [PG 75187](https://www.gutenberg.org/ebooks/75187)

The separate W4 budget continuation used the same opening formula. W4 was unresolved at 2,410.66 combined CPU seconds. It ruled out sizes 8–10. The final solver slices exceeded the shared allowance by 10.66 CPU seconds. [W4 receipt](../results/cribchain_2123_20261130/W4_BUDGET.json)

The initial inventory listed tracked result filenames. All puzzle runs used synthetic inputs.

The run began at 07:07:34 UTC. The census and its continuation used 5,818.49 accounted CPU seconds. The retained 7.47 MiB contains the frozen build, language tables, and synthetic sheets, openings, and replay witnesses. Removed 1.75 MiB of temporary state and logs. [Rule](../results/cribchain_2123_20261130/PREREG.json) · [Retention](../results/cribchain_2123_20261130/RETAINED.json) · [Ledger fold](../results/cribchain_2123_20261130/LEDGER_FOLD.json)

NEXT: Share learned opening constraints across move sizes and measure true-move recall on fresh 30-cell practice sheets within 2,400 CPU seconds.
