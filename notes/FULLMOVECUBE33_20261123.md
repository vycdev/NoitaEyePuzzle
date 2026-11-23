# Complete-move prefix cubes · Step 1684

**No new readable text appeared.** All four opened practice searches capped before a verified prefix key. Zero of three English cases beat half the stock time, and Finnish capped at twice its stock time. The fresh 33-card English and Finnish plants and both shuffles stayed ungenerated. [Pilot](../results/fullmovecube33_1684_20261123/STAGE2.json) · [33-card decision](../results/fullmovecube33_1684_20261123/STAGE3.json)

| Opened crop | One-row survivors | Two-row survivors | Pilot / stock seconds | Planted catalogue rank | Planted surviving rank bounds |
| --- | ---: | ---: | ---: | ---: | ---: |
| 29-card EN, 770 | 115,993 | ≥200,001 | 492.8 cap / 986.2 | 2,347,018,778 | 61,941–1,412,464,010 |
| 29-card EN, 780 | 141,839 | ≥200,001 | 86.5 cap / 172.5 | 1,741,461,229 | 11,144–1,219,844,137 |
| 31-card EN, 899 | 230,633 | ≥283,141 | 895.9 cap / 1793.1 | 3,449,465,185 | 283,141–3,198,018,145 |
| 29-card FI, 780 | 910 | ≥200,001 | 89.1 cap / 44.4 | 19,679,868,671 | 18,441–123,087,297 |

One-row counts are exact. Two-row values are lower bounds from distinct arms that survived stock unit propagation. Catalogue ranks count candidates after the stock move-domain cuts and before propagation. All four planted pairs lie beyond the timed visits. Opened answers were used for rank and replay only after all four pilot outputs were sealed. [Output seal](../results/fullmovecube33_1684_20261123/PILOT_OUTPUT_SEAL.json) · [Count and rank details](../results/fullmovecube33_1684_20261123/STAGE2.json)

The census workers stopped at 1,192.2 awake seconds after the 09:39:17 UTC start. Within that limit the two 29-card English cases crossed 200,000 pairs. The 31-card English and Finnish counts were still partial at 46,092 and 199,784. The freeze was written after the census and before the pilot. A single two-row depth applied to all cases because the English one-row counts exceeded 20,000. The post-pilot rank audits finished all four one-row counts and confirmed the two-row threshold across the panel. [Census](../results/fullmovecube33_1684_20261123/CENSUS.json) · [Freeze](../results/fullmovecube33_1684_20261123/FREEZE.json)

The scan used the same clause builder as stock. A complete arm pins every partner in both rows. The search kept learned clauses across arms and used 8, 16 and 32 conflict budgets on the first visit. The 31-card English search refuted all 283,140 pairs it dispatched and capped with further arms open. Literal enumeration checked 3,209,388 key tuples on five- through eight-card puzzles. Both partitions found every legal key once, all four known keys replayed, and all four impossible shuffles had zero keys. The first check launch required a fixture-field correction. [Correctness](../results/fullmovecube33_1684_20261123/STAGE1.json)

The pilot and rank controls used 2,228.4 awake seconds. Peak recorded worker memory was 3.68 GiB. The freeze and compact receipts are tracked. The opened-practice traces, full one-row catalogues and native builds stay in ignored storage. Temporary clause copies were removed. This step advances neither the 29-card frontier nor the 800-letter practice benchmark. [Tracked row](../results/fullmovecube33_1684_20261123/TRACKED_ROW.json) · [Retention](../results/fullmovecube33_1684_20261123/CLOSEOUT.json)

NEXT: Benchmark a split on two directed partner arcs of the most frequent letter on the same opened English prefixes.
