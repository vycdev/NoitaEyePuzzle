# Independent TC + BE(3) red-team — October 29, 2026

**REPLICATED under the pre-registered step141 thresholds. No readable Eye plaintext appeared.** The independent synthetic confirmation has **173 corners, 139 triples and 11 onset corners /256**, pooled card-v2 + S2 JOINT, and all six structure items above 10%. The full lag profile remains a mismatch in shape: the synthetic return rate declines substantially across lags1–32. This is compatibility under a specified, conditioned source/key prior, not identification of the Eye mechanism, a decoder, a cipher SIGNAL, Tier2 promotion or recovery-gate credit.

Owner/orchestrator step141, lane4, synthetic Tier1. UTC start **2026-10-29 14:21:56**, hard measured-awake cap12,600s. Charge is the greater of UTC elapsed and anchored monotonic elapsed on the owner-described non-sleeping Mac. Confirmation finished at **14:31:50 UTC, 594.406 charged seconds**. Stage checks/checkpoints, including closeout, are in [CLOCK.jsonl](../results/tc_be3_redteam_20261029/CLOCK.jsonl).

## Independent rebuild and shared components

The new [model.py](../results/tc_be3_redteam_20261029/model.py) implements the TC-m16-L3 key sampler, ordered letter actions, physical pull encoder and separate inverse/scatter decoder. It imports neither step109 nor step121 code or any historical generator. The sampler follows the written law: keyed41/42 site and label regions; all27/30 injective readers in the41-site region; independent uniform within-region common shuffle; disjoint matched cross-region proposals at **c=.015673386**;16 ordered per-letter transpositions with the same region/crossing rule; and whole-letter rejection until the emitted label is outside every reader after the action. The accepted action is fixed for every occurrence. The last-label guard is asserted inactive rather than repaired dynamically.

The rewritten sampler has its own exchangeable order of random draws. It retains the disclosed Mulberry32 algorithm and historical key-stream salt, but **does not claim historical seed-to-key identity**. The historical replay uses saved keys and independently verifies their partitions, decks, all ordered swap transcripts, action products and universal no-double condition. Fresh draws test the same written generative law with independent code; there is no import of the historical reader/key factory.

BE(3) is independently implemented from the step106/121 descriptions. Starting from the frozen baseline source, forks are2,5,9,20,24 in that order. Choose one child uniformly, then one uniform **valid inclusive** same-book fragment start; replace3 letters strictly after the fork in all descendants of that child. Later descendant blocks overwrite earlier blocks. Baseline substitutions and copied motifs are retained except where overwritten, without reinsertion. Reject the complete edit plan only for an opening-tree violation or ciphertext double; never reject for a score. Fresh edit streams use namespace141000000; pilot trials start141020000 and confirmation trials141200000, balanced EN/FI with no replacements.

Shared components and reference exposure are explicit:

- **Books:** the same nine public English/Finnish books, authenticated byte-for-byte. Paths, sizes, hashes and normalization rules are frozen in [PROTOCOL.json](../results/tc_be3_redteam_20261029/PROTOCOL.json). No new corpora were selected.
- **RNG algorithm:** Mulberry32, rewritten in Python and checked against separate Node arithmetic on40 fixed integer draws. This is shared RNG design, not an independent RNG algorithm.
- **Baseline source design:** the frozen manufactured opening tree, natural background,12% substitutions, optional copies and four forced copies. The step76 source adapters were consulted for exact stream allocation, normalization and discarded optional draws; the implementation is a Python port with no generator imports. All16 historical baseline plaintext hashes and event lists replay exactly.
- **Detector:** `trimStarts` and `detect` are reused verbatim from the frozen `scripts/marathon8b_detector_20261029.cjs`, with only a local LCP helper and task-owned I/O wrapper. No historical dependency is imported by the detector wrapper. This detector is **not independently rebuilt**.
- **Statistics and structure:** new [metrics.py](../results/tc_be3_redteam_20261029/metrics.py), with no scorer/statistic imports. Historical card source was consulted to clarify opening/repeat masks, directed triangles, elementary cycles through length8, and bounded closure statuses. The six card scalars, C6, S2, E8, pair diagnostics and all structure counters are rewritten. Closures stop at69; incomplete caps remain UNKNOWN and cannot count as hits.

The complete final protocol and code/input pins were frozen before the successful precheck and every fresh draw. The only published Eye information used is the supplied card constants and lag counts; no raw or cached Eye arrays were read, hashed or fitted.

## Complete pre-draw replay gate

The full step121 confirmation packet and score files authenticate against their committed size/SHA256 manifest. Selection is the first8 TB3 and first8 TB6 confirmation packets in file order,4 English and4 Finnish in each arm. Every check was completed **before the first pilot draw**:

- **16/16 exact ciphertext re-encodes**,16/16 inverse/scatter decodes,16,432 supplied-key characters; all36 opening relations, key transcripts, label bounds and zero doubles/guard firings.
- **16/16 complete baseline and BE source seed replays**, including accepted edit plans and opening-tree rejection counts, using the historical121 edit namespace.
- **16/16 exact detector passage lists** and complete saved structure values, closure statuses, triangle failures, item hits and joint fields.
- Every saved score field, all six scalar scores, b/C6/S2/E8/P8, all64 lag counts/opportunities, five lag bins and all supplemental per-pair/legacy25 fields agree within1e-9. **2,592 numerical comparisons; maximum difference7.673861546209082e-13.** Exact discrete fields agree.
- Fixed RNG, first-mismatch/truncation/no-prefix onset, Pearson and empty-structure controls pass.

[PRECHECK_PASS.json](../results/tc_be3_redteam_20261029/PRECHECK_PASS.json) was written **14:31:04.412 UTC**, SHA256 `9dd3378469fa7f6857340d3305e1d1e5ec33939646a4da52dbbbcdc47f132a3b`. The first fresh draw begins **14:31:23.470 UTC**. Both generation stages verify the receipt/hash and all final protocol pins. No saved-score check or control was deferred until after generation; there are no new random post-draw control cohorts.

Two explained rebuild issues were corrected entirely before fresh generation. The first attempt excluded the last valid fragment start; including it reproduces the saved edit offsets and source exactly. The second attempt exposed an extra legacy diagnostic whose25-position window includes the first mismatch (lags0–24), while primary S2/E8 exclude it; the rebuild was completed to include that diagnostic and all supplemental fields. Final primary definitions were unchanged. Both failed attempts, initial protocols and source hashes are preserved in [PRECHECK_CORRECTIONS.json](../results/tc_be3_redteam_20261029/PRECHECK_CORRECTIONS.json), `FAILURES.jsonl`, `PROTOCOL_ATTEMPT1/2.json` and the ignored, manifested source snapshots. The full gate was rerun from the beginning after correction; there is no unresolved mismatch or post-draw refreeze.

## Binding pilot

32 TB3 versus32 T0 packets, paired keys and baseline sources,16EN/16FI per arm across all9 books. The binding test is the inherited one-sided asymptotic Mann–Whitney test with tie and continuity correction, **TB3 E8<T0**. It passes: **U=297, p=.001986136120460941 < .01**. E8 medians are **.4712171053 versus .5838903743**. TB3 b median147.6667 also passes the inherited≥95 safeguard.

Both arms have structure-hit counts **28,30,32,27,30,20 /32**, in passage/extras/max-offsets/closures/noncommuting/triangle order; every count exceeds4. Thus the binding pilot **PASS** authorizes the256-packet confirmation. The separately frozen descriptive paired sign test is **21 lower /11 higher /0 ties, p=.055092082591727376**; it is not the binding test and supplies no separate significance claim. Pilot corners/triples/onset corners are22/16/3 for TB3 and3/3/0 for T0. [PILOT.json](../results/tc_be3_redteam_20261029/PILOT.json).

## Fresh confirmation

256 TB3 packets,128EN/128FI, all9 books, no replacements. Packet and score files were hashed before aggregation in [CONFIRM_SEAL.json](../results/tc_be3_redteam_20261029/CONFIRM_SEAL.json).

| Criterion | Observed /256 | Required | Pass |
|---|---:|---:|---|
| Corner: b≥110.904 and S2≤66 | **173** |160|Yes|
| Triple: corner and C6≥32.5091324 | **139** |120|Yes|
| Onset corner: triple and E8≤.227 | **11** |10|Yes|
| Pooled card-v2 + S2 JOINT | **True** |True|Yes|

The supplied rounded primary cutoffs are retained; .227 is not replaced by15/66. The stricter step141 rule passes, so the reading is **REPLICATED**, rather than merely the older step121 onset≥5 lead criterion.

| Structure item | Packet statistic threshold | Hits /256 |
|---|---:|---:|
| Passages |18|239|
| Extras |13|247|
| Max offsets |4|247|
| Closures |69|232|
| Noncommuting comparisons |119|243|
| Triangle agreements with zero failures |25|149|

Every item exceeds26/256. There are **zero UNKNOWN closures and zero adjacent doubles**.

| Scalar | Median | Inclusive central95, ranks7/250 | Published value inside? |
|---|---:|---|---|
| Flatness |239.5784|[119.2405,870.6855]|Yes|
| b |161.9737|[79.8265,703.6530]|Yes|
| bc |144.8991|[73.6459,535.3729]|Yes|
| T_b |7108.6586|[6708.3057,8513.8189]|Yes|
| T_bc |7050.3006|[6698.6751,8080.7375]|Yes|
| EW_b |.2478383|[−.1280671,.7838303]|Yes|
| S2 |36|[17,76]|Yes,66|
| E8, descriptive containment |.4545455|[.1666667,.7894737]|Yes,.227|
| C6, descriptive containment |46.4372|[−10.8858,535.6256]|Yes,32.5091324|

The broad intervals and11 onset corners do not make the published low E8 typical: the median remains.4545. Step121 TB3 had191/151/19 corners/triples/onset corners; this independent cohort has173/139/11 and still exceeds every predeclared replication threshold. No threshold was changed after the counts were known.

| Language | n | Corner / triple / onset corner | S2 median | S2 central95, ranks4/125 |66 inside?|
|---|---:|---|---:|---|---|
| EN |128|89 /73 /4|37.5|**[15,77]**|Yes|
| FI |128|84 /66 /7|34|**[18,73]**|Yes|

Language S2 containment is descriptive and does not alter the pooled verdict. English book counts are43,43,42; each Finnish book has21 or22 packets. The receipt lists the exact book allocation and full language scalar/structure summaries. [CONFIRM.json](../results/tc_be3_redteam_20261029/CONFIRM.json).

## Full pooled lag profile — descriptive only

Pooled equality counts divided by pooled opportunities, not averages of packet ratios:

| Lags | Synthetic count / opportunities | Synthetic rate | Published Eye count / opportunities | Eye rate |
|---|---|---:|---|---:|
|1–4|2720 /36,864|**.07378472**|4 /144|.02777778|
|5–8|2047 /36,864|**.05552843**|11 /144|.07638889|
|9–16|2497 /73,728|**.03386773**|17 /288|.05902778|
|17–32|2764 /147,456|**.01874457**|34 /576|.05902778|
|33–64|4206 /294,912|**.01426188**|17 /1152|.01475694|

The shape remains unresolved: especially lag17–32 has a much lower synthetic rate than the published Eye rate, whereas lag1–4 is higher. These descriptive differences were not used for selection or verdict, and the shared pair/events are not independent binomial observations. No fitted profile test, additional Eye statistic or parameter adjustment was performed.

## Conditioning, resource and delivery limits

Confirmation accepts256 complete edit plans after **247 opening-tree rejects and0 double rejects**. This is the explicitly structure-conditioned BE source prior; whole-plan rejection can suppress children whose ancestor blocks would erase later required fork symbols. TC also conditions complete per-letter transcripts on the universal no-double rule. Compatibility is conditional on those priors, the manufactured opening tree, nine books and copied motifs.

All **320 fresh packets /328,640 supplied-key characters** pass key-law assertions, exact framing/openings and separate inverse/scatter decoding, with0 guard firings/doubles. Frozen pins remain unchanged. [VALIDATION.json](../results/tc_be3_redteam_20261029/VALIDATION.json). Generation and scoring were serialized; only one active computation ran at a time, and the inert Python controller awaited the single-thread Node detector with V8/UV pools1. Numerical pools were1. The sandbox denied the own-process nice10 request; inherited priority was used, without bypass or other-process intervention. No helper remains running.

All task/temp/cache/bulk writes are repository-local. No downloads, installs, private fixture/scratch traversal, historical Eye answer, game/save/login access, contact, external research post, system/power/settings/event-log access or shared-ledger/map edit occurred. The owner98%-plus-certified-equivalence recovery gate is unchanged; this synthetic supplied-key study earns no recovery credit and authorizes no Eye run.

Compact hashes and regeneration instructions: [GENERATED_MANIFEST.json](../results/tc_be3_redteam_20261029/GENERATED_MANIFEST.json), [PREDRAW_ATTEMPT_MANIFEST.json](../results/tc_be3_redteam_20261029/PREDRAW_ATTEMPT_MANIFEST.json), [REPRODUCE.md](../results/tc_be3_redteam_20261029/REPRODUCE.md). Lane1 handoff: [step141_IDEAS_ROWS.md](pending/step141_IDEAS_ROWS.md).

NEXT: Test a frozen multiscale block-edit source on fresh synthetic TC packets, with the full lag profile and complete pre-draw replay as binding gates.
