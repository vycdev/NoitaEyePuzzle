# Prefix-first English W4 reading · Step 1924

**The four-row cutoff recovered all 83 cards in the English starting deck and 22 row moves, but the full-message reader hit its cap even with the true starting deck and the true moved positions for every retained row.** The prefix key read 515 of 516 letters and reproduced every prefix glyph, including the one differing letter. A two-row oracle run read 1,025 of 1,027 letters and exactly re-encrypted all nine messages. The prefix-only route produced no full English read, and zero of three cutoffs passed the pilot gate. [Pilot](../results/prefixfirst_1924_20261127/pf1924_STAGE1.json) · [Recovered deck and moves](../results/prefixfirst_1924_20261127/pf1924_EN1-600_d4_BACKBONE.json)

## English pilot

Before the first English run, the rule ranked mutable rows by increasing known-letter count, including archived copy supplies, with ties broken by zero-based row index. Each prefix ended before its first known dropped letter. Removing the dropped sites barred those letters at withheld cells, while reversible reindexing let the original 1896 engine consume the prefixes and the surviving Arm A menu rows. The unchanged cd1917-v1 accepted both clamped and unrestricted rows. [Frozen pilot rule](../results/prefixfirst_1924_20261127/pf1924_STAGE1_RULE.json)

| Rows dropped | Prefix lengths in message order | Known kept | Planted slots read, prefix / later | Planted rows in prefix | Oracle finish, CPU s | Prefix search and proof, CPU s |
| --- | --- | ---: | ---: | ---: | --- | --- |
| 2 · 23, 16 | 98, 102, 117, 101, 136, 123, 21, 119, 113 | 602 | 83 / 59 | 25 | 1,025/1,027 · 0.061 | Keyless · 4.883 |
| 4 · 23, 16, 25, 9 | 15, 15, 15, 48, 136, 123, 21, 119, 24 | 359 | 83 / 83 | 23 | Capped · 120.001 | Key · 0.674, backbone · 4.851 |
| 6 · 23, 16, 25, 9, 21, 2 | 15, 15, 15, 16, 136, 46, 21, 119, 24 | 305 | 82 / 83 | 22 | Capped · 120.001 | Keyless · 0.240 |

The two-row cutoff left both previously diagnosed menu misses, rows 21 and 25, active. The four-row cutoff left row 21 active and its move and moved positions could vary. Full-menu blocking certified the remaining 22 prefix moves and their moved sets, including the fixed identity, with zero wrong moves and zero unresolved starting slots. The oracle finish reached 87.3 million arc trials. The six-row cutoff dropped both menu misses, but two true dropped letters fell in withheld prefix cells, row 2 in message 5 and row 21 in message 8. The truth census found no such cells in the other two cutoffs. [Two rows](../results/prefixfirst_1924_20261127/pf1924_STAGE1_d2.json) · [Four rows](../results/prefixfirst_1924_20261127/pf1924_STAGE1_d4.json) · [Six rows](../results/prefixfirst_1924_20261127/pf1924_STAGE1_d6.json) · [Prior menu audit](COREGUIDE_20261127.md)

## Replays and scope

Both frozen engines and FA-480 witnesses matched their archived digests or contents. Arm A read 1,025/1,027 in 37.954 CPU seconds, Arm P read 1,027/1,027 in 0.019855, and the mixed-policy FA-480 check also read 1,027/1,027 in 0.019901. Every witness exactly replayed nine messages. The closed gate withheld the pf1924-v1 build, toy checks, full runs, and both shuffle controls. The two keyless results apply to the tested prefix menus. The capped finishes leave their wider search unresolved. [Intake](../results/prefixfirst_1924_20261127/pf1924_STAGE0.json) · [Gated stages](../results/prefixfirst_1924_20261127/pf1924_STAGE2_STAGE3.json)

The run started at 12:34:18 UTC and the pilot checkpoint landed at 469.410 awake seconds. The pilot used 250.711 solver CPU seconds. The driver is committed, and about 3.5 MiB of truncated packets, menus, witnesses and logs is retained locally. All cases were synthetic and earn zero owner-gate credit. [Retention](../results/prefixfirst_1924_20261127/pf1924_RETENTION.json)

| UTC date | Step | Solver and supplied information | Tracked number | Budget |
| --- | --- | --- | --- | --- |
| 2026-11-27 | 1924 · opened | jm1896 Arm A and cd1917-v1, supplied sites and 600 original letters plus 68 copy supplies | EN1-600 · 0 full prefix-first reads, 0/3 pilot rungs pass. Best prefix · 83/83 starting slots and 22 moves. | 120 CPU s per oracle finish, 300 per menu search and backbone pass. [Tracked receipt](../results/prefixfirst_1924_20261127/pf1924_TRACKED_ROW.json) |

NEXT: Test a constraint-first ordering for the free W4 moves using the four-row English prefix backbone.
