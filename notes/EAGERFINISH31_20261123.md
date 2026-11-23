# 31-card Finnish resume and eager endings

November 23, 2026 · Step 1662. The 899-letter practice frontier stays at **29 cards**. The eager solver reproduced the already-opened English practice ending. The Finnish cap left the two-plant panel at **1/2 reads**.

## Exactness and power pilot

The retained Finnish partition had 63 disjoint open leaves at depth one across seven roots. Expanding the complete partition matched step 1657's receipt and verified that its 60 new refutations account for the change from 123 to 63 leaves. [Start](../results/eagerfinish31_1662_20261123/START.json) · [Freeze](../results/eagerfinish31_1662_20261123/FREEZE.json) · [Partition audit](../results/eagerfinish31_1662_20261123/STAGE0.json)

The eager ending adds every deferred transport edge with the stock formula's own copy routine before solving. All four historical tiny cases and both tiny shuffles matched stock search and literal enumeration for keys and ending texts across **38,316** enumerated keys. One shuffle had zero endings and the other had 28. The true English crop yielded the planted key and ending through eager SAT, with C1 rule R2 selecting it. This control took **62.951 s**, including the eager build and SAT verification of the supplied key. [Tiny checks](../results/eagerfinish31_1662_20261123/TINY.json) · [Opened English control](../results/eagerfinish31_1662_20261123/EN_OPENED.json)

The 120 s power pilot installed all 164 deferred edges. The resulting formula had 347,952 variables and 8,888,833 clauses. The last snapshot recorded 13,022 conflicts, **169.7 per search second**, and 6,820 live learned clauses. Peak memory was **3.88 GiB**, below the 6 GiB ceiling. These measurements establish build feasibility and search progress. The number of conflicts needed for a conclusion remains unknown. [Pilot](../results/eagerfinish31_1662_20261123/EN_PILOT.json)

## Finnish resume

Finnish reached the **2,700 s** cap without a verified crop key. The answer stayed sealed. The first round at 2,048 conflicts closed 0/63 leaves. The frozen stall rule then split all 63 into 64,512 branches, and propagation refuted 34,570. The completed 8-conflict round refuted 15,162/29,942, and the partial 32-conflict round refuted 6,839/14,053. The last complete snapshot at **2,695.477 s** left **7,941** depth-two leaves across the same seven roots. The retained snapshot records 727 leaves at the 32-conflict rung and 7,214 at the 128-conflict rung. The earlier linear estimate did not account for a split of this size. [Resume](../results/eagerfinish31_1662_20261123/STAGE2.json) · [Seal](../results/eagerfinish31_1662_20261123/FI_SEAL.json) · [Unsubmitted long-job proposal](../results/eagerfinish31_1662_20261123/LONGJOB_PROPOSAL.json)

## Matched shuffles

The eager solver exhausted the **English shuffle in 933.454 s** against its 1,800 s cap. It used the exact step 1654 crop certificate and replayed all nine crops. CaDiCaL reported a refutation after 391,221 conflicts and 1,622 solve calls. There were zero models, zero legal endings and no C1 pick. The stock solver had capped on the same shuffle after 600 s and 1,500 s in steps 1654 and 1657. [English receipt](../results/eagerfinish31_1662_20261123/EN_SHUFFLE.json)

The **Finnish shuffle was unattempted (0 s)** because the plant yielded no crop key. The exploratory 64-cube stock search was conditional on an English eager cap, so it was unattempted. The 31-card pass rule requires 2/2 sealed practice reads and two silently exhausted shuffles. This panel has one read and one silently exhausted shuffle. [Finnish receipt](../results/eagerfinish31_1662_20261123/FI_SHUFFLE.json) · [Exploratory receipt](../results/eagerfinish31_1662_20261123/EN_CUBES.json) · [Frontier decision](../results/eagerfinish31_1662_20261123/STAGE3.json)

## Tracked row

| Date | Step | Solver | Readers | Cards | Supplied letters | Sealed reads | Awake budgets |
| --- | ---: | --- | --- | ---: | ---: | --- | --- |
| 2026-11-23 | 1662 | Recursive prefix cube resume, stock plant ending, eager matched endings and C1 | Floor readers, width four | 31 | 899 | 0/1 this step, 1/2 across the panel | Finnish 2,700 s. Each shuffle 1,800 s. Pilot 120 s. Conditional stock cubes 1,200 s. |

The five workers ran singly and were all reaped. They used **3,821.102 awake seconds** and **3,695.644 CPU seconds**. Peak memory was 4.34 GiB. The final Finnish frontier, tiny outputs, and both shuffle receipts were retained. The ignored outputs total 19.2 MB, with no scratch above 1 GiB. No Eye inputs were used, packets 1609 and gp1581 stayed closed, and the step earned zero owner recovery-gate credit. [Tracked row](../results/eagerfinish31_1662_20261123/TRACKED_ROW.json) · [Resources](../results/eagerfinish31_1662_20261123/RESOURCES.json) · [Retention](../results/eagerfinish31_1662_20261123/RETENTION.json)
