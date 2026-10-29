# Red-team replication — October 29, 2026

**The 18 detector windows/maps and the published 69 closures / 119 noncommuting failures / 17 agreements–59 failures off-overlap are reproduced. All 485 completed pilot packets agree exactly. Both packets that crashed the old counter now finish with about 2.1 MB resident memory.** The reduced block null passes its empirical mixing rule and supports the earlier rarity estimates. The affine and translation certificates are confirmed. No readable Eye text appeared; no key, plaintext or language model was fitted.

There is one substantive definition discrepancy: the published counter enumerates cycles through **length 8**, while its written scope says **through length 9**. Both give the same Eye numbers; they differ greatly on dense synthetic packets. The new counter exposes both choices. The null and translation checks also have source-independence qualifications, described below rather than counted as fully source-isolated replications.

## Scope, clock and independence

Owner/orchestrator Tier 1, recorded start **2026-10-29T00:14:14Z**, hard cap **14,400 measured awake seconds**, including delivery. The persistent monotonic baseline charges the initial UTC interval conservatively on the owner-declared never-sleeping Mac. [Clock baseline](../results/red_team_replication_20261029/CLOCK_BASE.json), [checkpoints](../results/red_team_replication_20261029/CLOCK.jsonl), [owned paths/input allowlist](../results/red_team_replication_20261029/SCOPE.json). Work uses an isolated worktree at `generated/redteam_worktree_20261029`, starting at `915923a6`, one executor and no subagents. Single-thread numerical libraries and bounded own workers stay within the six-worker limit; helpers exit or are awaited.

All new measurement code is in fresh `scripts/redteam_*_20261029.*` files. The first detector is Python exhaustive-start enumeration, unlike the original JavaScript offset/sliding-window implementation. The new counter is compiled C++, with streaming cycle enumeration and no set of relation strings. The native null detector is a direct port of the independently computed Python detector.

| Stage | Original-source consultation and order |
| --- | --- |
| Detector | Independent 18-window result, maps and relabel/shuffle controls were recorded at 00:15:40 UTC, before original detector source was displayed during the subsequent counter comparison. |
| Counter | Independent 69/119/17–59 output was recorded at 00:16:16 UTC. Only afterward, before the 00:16:59 replay checkpoint, were original counter/detector sources inspected. This revealed the lexical representative and length-8 recursion. The initial JSON was replayed with identical numbers at 00:17:00; the earlier tool output and clock checkpoint establish the pre-source computation. |
| Certificates | Both affine composition orders were computed and saved before consulting the original protocol/source snippets. An initial assertion used conventional right-to-left notation; the protocol explicitly uses left-to-right words. The translation enumerator was written beforehand but executed after that consultation, so its numerical certificate is confirmed without claiming complete source isolation for that subcheck. No original affine engine was imported. |
| Block null | The certified step-60 sampler and diagnostic source were first inspected after the complete independent output at 00:24:01 UTC. However, the older, uncertified step-59 sampler was incidentally displayed in the shared counter file during stage 2. This is an independence limitation for stage 4. Production uses new Python code, Python RNG, scipy matching and the independent detector; no historical sampler produces a draw. |
| Dose bracket | Published step-63 encoders are intentionally reused after stages 1–2, as requested. Detection uses the independent Python implementation and counts use the new native counter. This is a descriptive source/key experiment, not an Eye fit. |

Original source/protocol/receipt bytes and AGENTS.md remain unchanged. The active 98% plus proven-equivalence recovery gate receives zero credit. No private fixture, broad scratch/results/raw/truth search, unrelated historical answer, game/saves/login, download/install, contact/external research post, unrelated-process intervention, settings or power/event-log access occurred. Initial compiler calls inherited temporary-directory configuration; later builds explicitly set repository task TMPDIR. That initial compiler-temp detail was not independently audited.

## 1. Detector: replicated

From the written specification: remove c0; trim each body's longest prefix present in an earlier body; at every cross-body pair of starts extend the partial injection until its first conflict; retain length ≥24, literal equality ≤25%, repeat strength `length − distinct labels` ≥3, with no legal left extension and a maximal right endpoint. Count each unordered message pair once. Positions below are c1-based, zero-based, with exclusive right endpoints, matching MAPS.json.

The cuts are **0/24/24/2/5/5/9/20/20**. Every one of the **18 windows** matches the saved maps on pair, offset, both endpoints, length, strength, distinct count, equality count and every arrow. The standalone Python measurement took **1.213 seconds**. One seeded common random relabeling reproduces all 18 windows and exactly conjugates their maps. An independent within-body shuffle, conservatively scanning the full shuffled bodies without prefix trimming, has **0 passages**. Its absence of passages is consistent with the historical no-protected-block null, not a new p-value.

[Detector receipt](../results/red_team_replication_20261029/STAGE1.json), [independent maps](../results/red_team_replication_20261029/INDEPENDENT_MAPS.json). No detector discrepancy was found. A later 32-packet null comparison between independent Python and native detectors also has zero endpoint mismatches.

## 2. Bounded exact counter: replicated with an explicit scope correction

The finite statistic uses elementary message cycles, no repeated message except the return endpoint, nonempty translated interval intersection, zero net offset, and equivalence under cyclic rotation/reversed inverse. Off-overlap counts compare the full composed path map to the inverse closing edge on common-domain labels absent from the positional overlap. Noncommutation counts defined disagreeing arrows over unordered pairs of forward passage maps, excluding pairs of two exact A–E windows.

The initial independent numeric/least-message representative already gave **69 / 119 / 17–59**. Source comparison then established that the original uses a **lexicographically least comma-separated decimal edge-code string**, which can differ from numeric order. The reusable implementation reproduces that exact representative without storing any cycle: start at the unique forward edge whose even code has least lexical rank, and admit only larger-ranked edges. This also fixes the representative used for off-overlap checks. [Exact definition, interface, proof and caps](../results/red_team_replication_20261029/COUNTER_README.md).

On the saved Eye maps, both maximum lengths 8 and 9 give **69 closures**, **37 with overlap ≥24**, **1,365 timed label agreements / 0 failures**, **119 noncommuting failures in 173 opportunities**, and **17/59 off-overlap**. The initial native run took **0.0053 seconds** with about **1.77 MB** resident peak.

All **485** historically completed pilot packets are deterministically regenerated from the step-63 source/key seeds and agree exactly on closures, noncommuting failures, off-overlap agreements and failures; passage and maximum-offset counts also match. There are **0 mismatches**. Native time summed over those packets is **2.419 seconds**, maximum **0.816 seconds**, resident peak **1.95 MB**. This includes all five complete 96-packet cells and the five completed U4 high-dose packets; missing historical packets are not reclassified as successes. An additional **96 dense-packet subgraphs**, with reordered/subselected maps, agree with the original counter on all four counts. Three-map and four-map hand fragments give **1/9/0–0** and **3/15/0–0** respectively; a node-cap witness returns an explicit failure status.

[485-packet comparison](../results/red_team_replication_20261029/STAGE2_PILOT.json), [compact original baseline](../results/red_team_replication_20261029/STAGE2_BASELINE.csv), [96 subgraphs](../results/red_team_replication_20261029/STAGE2_SUBGRAPHS.json), [hand/cap controls](../results/red_team_replication_20261029/STAGE2_CONTROLS.json).

| Dense step-63 trial 0, frozen length ≤8 | Passages | Closures | Noncommuting failures | Off-overlap agree / fail | Native seconds | Peak RSS |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| pure_rotation_D2 | 157 | 15,629,994 | 4,176 | 1,225,864 / 4,168,312 | 10.224 | 2.08 MB |
| cycle83_anchor_site_D2 | 186 | 65,976,863 | 14,250 | 13,890,807 / 21,085,546 | 45.647 | 2.13 MB |

Each completed well within the declared **600-second / 2-billion-node** cap and **64 MiB managed-memory envelope**, far below 4 GB. The input caps bound bodies/maps, and the DFS uses only edge storage and a depth-bounded composition stack. There are no hashes, collisions, table truncations or relation strings. A cap status makes every partial count unavailable as an exact result. [Dense results](../results/red_team_replication_20261029/DENSE.json).

The original `npath.length < 8` recursion excludes every length-9 cycle, contrary to the written length-2-through-9 definition. A nine-message ring with one identity edge per side has **0** closures in the original and compatible new length-8 mode, versus **1** in the written length-9 mode. Therefore the **written definition requires 9**; the **published numerical statistic is 8**. This is an original implementation/prose mismatch, not a failure of the replacement counter. Historical receipts remain unchanged. A future catalogue must explicitly freeze a scope and recompute its references consistently.

| Same dense trial 0, written length ≤9 | Closures | Off-overlap agree / fail | Native seconds | Peak RSS |
| --- | ---: | ---: | ---: | ---: |
| pure_rotation_D2 | 38,056,464 | 3,352,354 / 10,057,202 | 24.588 | 2.08 MB |
| cycle83_anchor_site_D2 | 185,703,436 | 39,304,951 / 56,334,383 | 123.807 | 2.13 MB |

Noncommuting counts are unchanged by cycle scope. Both scopes have zero timed failures. [Length-9 dense receipt](../results/red_team_replication_20261029/DENSE_SCOPE9.json), [original nine-ring result](../results/red_team_replication_20261029/ORIGINAL_NINE_RING.json). **Memory is repaired; runtime still grows quickly with dense repetitive packets.** Catalogue cost projections are given with the dose results below.

## 3. Certificates: confirmed

The protocol's left-to-right word `M8^-1 M9` means **apply inverse M8, then M9**, conventionally `M9 ∘ M8^-1`. It is defined on 19 points. Its fixed points are:

`5, 6, 11, 17, 21, 22, 29, 37, 38, 51, 60, 63, 67, 69, 74, 77, 79`.

The only moved points are **54→82** and **73→14**. Under any common relabeling, affine extensions would make this composition affine on F83. Fixing two distinct points forces an affine function to be the identity, contradicting either moved point. This confirms the common-affine-labeling refutation for all 18 maps. It does not refute context-dependent affine charts or establish an Eye cipher. Conventional opposite-order composition has only 17 defined fixed points and no moved point; the apparent initial assertion mismatch was notation, not a false certificate.

For A–E alone, **M2 (D), then M8 (A)** fixes **79** and moves **0→74**, among ten moved points. A nonidentity translation fixes no point, so common translation extensions are impossible. No length-1 map/inverse has both a fixed and moved point; this is a minimal length-2 fixed/moved certificate. [Full fixed/moved lists and enumeration](../results/red_team_replication_20261029/STAGE3.json), [initial two-order computation](../results/red_team_replication_20261029/STAGE3_INITIAL.json).

## 4. Reduced block null: numerical replication; source-independence qualification

The independent implementation constructs the allowed bipartite graph from all nine protected count demands and fixed-opening/block boundary inequalities: **2,587 edges**, matching the published graph. Identity plus three independently seeded maximum-weight allowed matchings supply dispersed starts. Each chain uses **65,536 burn-in proposals**, **256 proposals between retained samples**, and **2,048 retained samples**. Proposals are 15/16 uniform transpositions and 1/16 uniformly chosen source cycles of length 2..83. Symmetric cycle moves connect feasible matchings; the ideal stationary target is uniform allowed P, followed by a uniform no-double residual conditional on P. This is not uniform sampling over final packets or a finite-time mixing proof.

Every one of **8,192** retained packets passes exact per-body counts, all 36 opening relationships, common-P protected blocks and no-adjacent-double checks. Production took **172.381 seconds**, including **100.924 seconds** of independent native detection. No draw was replaced. All four chains and both diagnostics pass the prospective R-hat ≤1.05 / bulk and tail ESS ≥400 rule:

| Diagnostic | Max rank/folded R-hat | Bulk ESS | Tail ESS |
| --- | ---: | ---: | ---: |
| Changed block positions | 1.007112 | 479.502 | 918.694 |
| Extra passages | 1.000268 | 6,536.476 | 7,428.059 |

| Endpoint | Exceedances / N | Raw inclusive add-one p | Bonferroni-3 p |
| --- | ---: | ---: | ---: |
| Extras ≥13 | 13 / 8,192 | 0.001708776 | 0.005126327 |
| Global maximum offsets ≥4 | 0 / 8,192 | 0.0001220554 | 0.0003661662 |

The smallest attainable raw p is **1/8,193**. The maximum is over all message pairs, not only W1→E2. The published extras p≈.0021 is within the descriptive binomial interval [.000845,.002712] and within sampling error; event MCSE is about .000439. Zero four-offset packets meets the requested ≤2/8,192 check and is consistent with the historical zero/16,384, without making its tail probability zero. The original three-endpoint multiplicity is retained conservatively even though this rerun reports only two tails.

After production, comparison with original diagnostic functions gives differences below **2.8×10^-12**, and a 32-packet independent Python/native detector audit has zero mismatches. This is an empirical mixing pass and numerical replication. Because the related older sampler source was exposed during the counter audit, it is **not a fully source-isolated stage-4 replication**. [Protocol and starts](../results/red_team_replication_20261029/STAGE4_PROTOCOL.json), [results](../results/red_team_replication_20261029/STAGE4.json), [post-result audit](../results/red_team_replication_20261029/STAGE4_AUDIT.json).

## 5. Dose bracket and catalogue capacity

The same 16 source/key trials (0–15; 6 EN, 10 FI across the nine pins) are paired across doses and the two encoders. All **96 fast fingerprints** (passages, extras, maximum offsets and noncommuting failures) complete with the independent detector. The full exact cycle scope is the explicitly declared **frozen length ≤8**. The original two serial queues and an additional single-process low-dose queue share the same **1,800-second** stage deadline; the latter replaces itself with a batch counter, creates no child, and compares any duplicate outputs. This scheduling clarification changes no plant, count or time budget.

Full exact fingerprints complete for **88/96** plants: **5 reached a cap and 3 were unattempted** when the stage ends at 00:55:01 UTC, 1,798.1 seconds after its start. Capped/unattempted full fingerprints remain unavailable. Every available native fast coordinate agrees with the separate complete fast pass; duplicate counter replays also agree. No dense-case completion conditioning is used for the closure summaries below.

| Cell | n | Passages mean / median | Extras median | Max offsets median | Exact full /16 | Closures/passage | Relations/passage |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| cycle83_anchor_site_D0 | 16 | 2.500 / 1.5 | 1.5 | 1.0 | 16 | 0.325 | 4.125 |
| cycle83_anchor_site_D1 | 16 | 46.375 / 46.5 | 46.5 | 2.0 | 16 | 12,702.861 | 34.513 |
| cycle83_anchor_site_D2 | 16 | 178.375 / 178.5 | 178.5 | 4.0 | 10 | unavailable | 120.793 |
| pure_rotation_D0 | 16 | 0.312 / 0.0 | 0.0 | 0.0 | 16 | 0.400 | 0.600 |
| pure_rotation_D1 | 16 | 35.250 / 39.5 | 39.5 | 1.0 | 16 | 4,339.149 | 8.270 |
| pure_rotation_D2 | 16 | 156.500 / 160.5 | 160.5 | 4.0 | 14 | unavailable | 38.728 |

Ratios are pooled counts divided by pooled passages, not a fit to the Eye values. The Eye ratios are **69/18 = 3.833** and **119/18 = 6.611**. Passage means cross 18 between doses 0 and 1 for both encoders; no fractional dose is fitted or generated. At the upper bracket, pure rotation has **4,339.149 closures/passage** and **8.270 relations/passage**; anchor-site has **12,702.861** and **34.513**. Matching passage scale therefore does not automatically match closure scale. High-dose passage means are 156.5 and 178.375, with ranges 0–288 and 17–287. These are descriptions of the fixed source/key prior, not family exclusions.

[All per-cell results and cap statuses](../results/red_team_replication_20261029/STAGE5.json), [all 96 fast vectors](../results/red_team_replication_20261029/STAGE5_FAST.json), [full attempted vectors](../results/red_team_replication_20261029/STAGE5_RAW.json), [scheduling disclosure](../results/red_team_replication_20261029/STAGE5_SCHEDULING.json).

For **51×1,024 = 52,224** plants, the old completed-pilot mixture averages **0.00499 native seconds/packet**, but it omits both crashing dense cells. Treating all packets like those completed cases projects only **0.072 CPU hours**, which is misleading as a full-catalogue forecast. At the two dense trial-0 rates, the same grid instead projects **148.3 / 662.2 CPU hours**, or ideal **24.7 / 110.4 hours with six native workers**, before detection/generation/I/O. An equal-six-cell-mixture extrapolation from all observed bracket work is **525.133 CPU hours**; because it includes capped and unattempted cases this is only a **lower-bound work scenario for that sampled mixture**, not a forecast for the unmeasured mechanisms. The other fifteen mechanisms are unmeasured. Some larger packets reach 600 seconds, so complete catalogue cost under these caps is unknown. A full catalogue should not be launched on the misleading low-dose projection. [Cost scenarios](../results/red_team_replication_20261029/PROJECTION.json).

## Delivery and reproducibility

The new counter has a reusable [definition/cap README](../results/red_team_replication_20261029/COUNTER_README.md) and [reproduction instructions](../results/red_team_replication_20261029/REPRODUCE.md). Bulk packets, nulls, binaries and logs remain ignored with [hash/size commitments](../results/red_team_replication_20261029/GENERATED_MANIFEST.json). A same-seed null performance replay reproduces every diagnostic and tail exactly and adds zero new null samples; its trailing `/usr/bin/time -l` memory query was denied (`sysctl kern.clockrate`), so Python null-production peak RSS is unavailable rather than invented. The successful detector performance replay measured 20.37 MB; all native-counter peaks are recorded directly by `getrusage`. Task-owned Python caches initially created under scripts were moved to ignored generated storage, and subsequent commands use `-B`.

Pending idea rows are folded and deleted if present. IDEAS receives five Tier 1 rows and exactly five plain-English daily-summary sentences; existing research-map nodes are updated with this replication and scope correction. Historical gate/failure receipts and AGENTS.md remain unchanged. Artifact-budget and research-map checks, source inventory and final measured clock are retained in the compact receipts. The puzzle remains unsolved; there is no new cipher SIGNAL, recovery authorization or Tier 2 promotion.

NEXT: Develop an exact aggregated cycle counter for the written length-9 scope, with length-8 regression checks on the capped dense synthetic packets before another catalogue pilot.
