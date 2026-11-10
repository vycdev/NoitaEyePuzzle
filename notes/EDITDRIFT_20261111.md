# EDITDRIFT — step1286, lane3

**The maps agree partly, but this test gives no move-width verdict.** The selected S3 repair agrees on **7/12 direct common-card observations**; U agrees on **10/27**. The mandatory detector-based power pilot fails **0/10 English and 0/10 Finnish**. No additional law is rejected, no width ceiling follows, and no readable Eye text, decoding or key fit occurred.

Write the reverse copy map as `R=X Y^-1`, with gap products `Vx,Vy`. Then `R^-1 R'=Y Vx Vy^-1 Y^-1`, whose support is exactly the disagreement domain. One changed letter gives a conjugate of `Ua Ub^-1`. For `Ua=C Ta`, the common advance cancels by conjugacy, giving support at most8 for L1249 and2s for W(s). Several changed aligned letters give a product of conjugated differentials; matched letters add conjugation without support. Forward ciphertext arrows use the inverse orientation, with the same support argument. This assumes literal source copies; an isomorph does not authenticate one.

Stage0 checks **10 L1249 +10 C0nd known keys, 200 short pairs, 33,200 full-card comparisons**, all exact. One-letter disagreement supports are4–8 versus79–83; two-letter-gap supports10–16 versus80–83. The [freeze](../results/editdrift_1286_20261111/PROTOCOL.json) precedes Eye agreement calculation. Runs merge overlapping/touching direct cells at the same body pair/offset. Positive differential length n is twice the number of gap cells not proved equal by that branch; retain n=2/4. Primary uses distinct DIRECT domain glyphs per run pair, including directly observed openings. Dependencies remain in packet-level controls. Closure-only arrows are secondary.

Before agreement measurement: **S3 has6 eligible pairs,4 with common cards,12 observations; U has14 pairs,8 with common cards,27 observations.** Fact48 supplies one S3 pair, but **zero direct common cards**: its known2/3 result uses closure enrichment. Every eligible pair, including zero-card pairs, is listed in [EYE_PAIRS.csv](../results/editdrift_1286_20261111/EYE_PAIRS.csv).

The pilot uses frozen1279 S3 geometry, T(q=3/4), A27 accent-folded a–z plus space, and four unused provider/title/alias-audited works: EN *A real Cinderella* and *The best stories of Sarah Orne Jewett, Volume1*; FI *Maalla* and *Maisteriko vai kirkkoherra?*. There are10 EN +10 FI plants per L1249/W8/W16/C0nd, plus200 C0nd references per language. Detected repair receives only ciphertext windows/openings; oracle receives true windows/punctures/background. All **480 round trips /492,960 characters** pass; all480 minimum repairs finish, **zero caps**, longest30.037s, with every child reaped.

Below are **5% / median /95%**, after subsampling without replacement to S3's12 observations. Parentheses give usable/attempted cases; missing cases remain failures. C0nd rows use the200-reference arms. These small conditional spreads are descriptive.

|Language / law|True-window oracle|Detected and repaired|
|---|---|---|
|EN L1249|.933 /1 /1 (5/10)|.833 /.833 /.833 (1/10)|
|EN W8|.625 /.792 /.917 (6/10)|.592 /.667 /.742 (2/10)|
|EN W16|.604 /.667 /.958 (6/10)|unavailable (0/10)|
|EN C0nd|0 /0 /.083 (104/200)|.175 /.750 /.942 (15/200)|
|FI L1249|.775 /.958 /1 (4/10)|.833 /.833 /.908 (3/10)|
|FI W8|.608 /.750 /.750 (4/10)|.671 /.708 /.746 (2/10)|
|FI W16|.438 /.625 /.875 (6/10)|.171 /.667 /.808 (4/10)|
|FI C0nd|0 /0 /.200 (113/200)|.483 /.750 /.933 (17/200)|

True-window unsampled L1249 medians are1/.962, versus C0nd0/0. Detection loses that separation and rarely provides12 cards: only1/10 EN and3/10 FI L1249 cases qualify, and only15/200 and17/200 references qualify. Neither the required200 valid references nor8/10 strict exceedances is attained. **Stage2 stops; corrected p=N/A.** At U's27-card target, no narrow detected pilot qualifies; only one English C0nd reference qualifies. Full spreads and missing counts are in [STAGE1](../results/editdrift_1286_20261111/STAGE1.json) and [placements](../results/editdrift_1286_20261111/STAGE3.json).

The single frozen Eye run is descriptive:

|Branch|n=2 agreements/cards|n=4 agreements/cards|Pooled|All-repair min / median / max|
|---|---|---|---|---|
|S3|4/9|3/3|7/12=.583333|.454545 /.600000 /.714286 (940)|
|U|9/23|1/4|10/27=.370370|.269231 /.370370 /.500000 (6,216)|

Every repair was measured; none has an empty denominator. Card-count min/median/max are S3 8/15/21 and U25/29/37. Closure secondary is13/23 and13/37; it earns no primary credit. **L1249, W8, W16 and C0nd receive no additional rejection; W16 is the largest tested width not rejected, without an upper bound.** Keep both source branches conditional and separate; plants inherit S3 geometry, not a U-faithful source law.

[Independent replay](../results/editdrift_1286_20261111/REPLAY.json), [input/code/bulk receipts](../results/editdrift_1286_20261111/REPRODUCE.md), and [clock](../results/editdrift_1286_20261111/CLOCK.jsonl) preserve the checks. Start **2026-11-10T22:26:51Z**; all elapsed UTC seconds count toward3h. A direct-opening storage correction preceded Eye agreement; a seed-overlap correction preceded score inspection and preserves the entire first480-case cohort without credit. Final seeds are disjoint. One compute worker, at most one repair child; all writes local, no long job, private/game/account access or external post. Recovery gate unchanged and uninvoked.

NEXT: Build and power-test a repeat detector linking runs across one or two aligned edits on fresh synthetic plants.
