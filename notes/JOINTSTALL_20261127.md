# The ten-row stall · Step 1932

**Readable Finnish appeared in the eight-row baseline and when row 6 was supplied. The exact joint step hit the same ten-row ceiling.** The frozen FA-360 pilot selected rows 17 and 6. It tried 3,660,081 pairs, capped at **343 of 461** constraints and returned zero keys. No pair cleared constraint 344. It spent 300.020 search CPU seconds, 300.351 including output. The planted key satisfied all 65,536 retained clauses. [Pilot](../results/jointstall_1932_20261127/STAGE3.json)

Constraint 344 ties glyph 1 at indices 67 and 96 of FA-360 message 6, using zero-based indices. It traces from site 0 to site 33 and crosses free rows **17 and 6**, in that order. The planted glyph starts at reset slot 26. On the planted path, row 17 pulls position 49 from 21, and row 6 pulls position 23 from 26. All four caps stalled there. The seed-zero failure pulled 49 from 2 on row 17, then kept position 4 fixed on row 6 and exited the permissible path at 5. [Stall traces](../results/jointstall_1932_20261127/STALL.json)

Supplying **row 6** read in **43.323 CPU seconds**. Supplying **6 and 17** read in **0.544 seconds**. Both recovered 1,025 of 1,027 letters with nine exact replays. The other nine singles capped at 60 search CPU seconds. Eight reached 343, and row 17 reached 97 under the changed constraint order. [Supply runs](../results/jointstall_1932_20261127/STALL.json)

| Static constraints checked | Row 6 alone | Row 17 alone | Product of singles | Exact joint pairs | Product of joint projections |
| --- | ---: | ---: | ---: | ---: | ---: |
| First 343 | 1,153,255 | 597,557 | 689,135,598,035 | 691,638,438,577 | 1,703,365,660,731 |
| First 344 | 2,557 | 1,831 | 4,681,867 | 3,706,365,331 | 1,688,478,373,080 |

Every other row uses its planted move. Each single also fixes its partner. The joint projections count sets with any compatible partner. Through constraint 344, the joint domain is 0.22% of that projection product. Inverted traces and eight brute-force checks agreed. [Counting method and checks](../results/jointstall_1932_20261127/STALL.json)

`js1932-v1` rewinds to the root after four failed branches at the same farthest constraint. It jointly branches on up to three free rows, fewest moved positions first, then checks the stalled clue and preceding constraints. With the branch off, all 47 deterministic counters matched, including 187,226 arcs. All 192 runs on 96 toys agreed with brute force. The panel included 23 keyless and 20 ambiguous decks, and 46 exercised the forced joint branch. The source and binary digest were pushed in `1b503e9c0` before the pilot. [Checks](../results/jointstall_1932_20261127/STAGE2.json) · [Freeze](../results/jointstall_1932_20261127/FREEZE.json)

FA-360's highest reading rung was the eight-row baseline. FB-360, higher rungs and shuffles stayed gated. This opened synthetic test earned zero recovery-gate credit. [Baseline](../results/jointstall_1932_20261127/STAGE0.json) · [Ladder decision](../results/jointstall_1932_20261127/STAGE4.json)

| UTC date | Step | Solver | Version | Mutable rows free | Known letters | Result | Budget |
| --- | ---: | --- | --- | --- | --- | --- | --- |
| 2026-11-27 | 1932 | W4 backward-card trace with joint branching | js1932-v1 | 8 read in baseline, 10 capped in pilot | 360 direct plus 97 opening on FA | Ten-row pilot capped at 343/461. FB and shuffles stayed gated. | 300 search CPU s in pilot, 1,200 per gated rung, 3 h awake limit |

Started at 14:27:49 UTC. The build began after the pair passed, while the remaining singles finished. The final panel used 965.852 native solver CPU seconds, plus 4.580 for counts. The frozen source, binary, stall receipt, witnesses and logs were kept for replay. [Tracked row](../results/jointstall_1932_20261127/TRACKED_ROW.json) · [Retention](../results/jointstall_1932_20261127/RETENTION.json)

NEXT: Test exact intersections of static arc relations for rows 6 and 17 before expanding whole moved sets, using fresh ten-row synthetic decks.
