# Tracker one-sided kill test — October 29, 2026

No readable Eye text appeared. **S2 was selected, but fresh confirmation is too weak at eye length**: power is **58.351% against m8 and 77.836% against full XGAK**, below the required 80% minimum. **The tracker cyclic sub-line closes. No Eye value, rank or REJECTED/COMPATIBLE verdict was computed.** The power stop does not exclude the tracker model.

## Scope, freeze and clock

Owner/orchestrator Tier1, three-hour measured awake cap including delivery. Conservative start **2026-10-29T08:35:43Z**. Charge the greater of UTC elapsed and the same venv-Python monotonic elapsed plus its initial charge; the owner declares this Mac never sleeps. The interruption is fully charged, not subtracted. Report checkpoint **1470.151 seconds**; checks/Git continue on the same clock. [Clock](../results/tracker_onesided_kill_20261029/CLOCK.jsonl), [base](../results/tracker_onesided_kill_20261029/CLOCK_BASE.json).

Isolated branch `codex/tracker-onesided-kill-20261029`, launch `c966a366`. Protocol frozen **2026-10-29T08:40:33.129534+00:00**, before any new plant. [PROTOCOL.json](../results/tracker_onesided_kill_20261029/PROTOCOL.json) SHA256 **`0c86daf36ab9bf67b90033e8b5a9c684d601769baecfdfc99b2ca13e0286e972`**. New trial bases 36000000/36100000, disjoint from step 80's 35000000/35100000 and each other; no pilot or confirmation packet from step80 was reused for selection. The nine named book hashes, `totalEye(.6)`, forced 30/35 lags, resets/opening tree, encoder/key priors and iteration 58 detector are unchanged. `full` denotes the separately pinned full-XGAK prior, not a proved infinite-m endpoint. No card cohort is rerun in this task.

Stages1–3 are synthetic only. Published all-nine card, PMG-powers/F3 and earlier reports are prior knowledge; no fresh target holdout is claimed. No source/key-law tuning, packet replacement or passage-threshold change. The initial shell did not expose the unqualified `python` command; all actual Python execution uses `/Users/vycdev/eyeloop/venv/bin/python` explicitly. No package installation or source download was needed.

## Stage1: exactly three candidate statistics

Every map uses the canonical detector orientation i<j and discards the first 8 aligned positions before collapsing repeated arrows. Unchanged V sums, over unordered map pairs, common-domain disagreements triggered by any shared nonidentity arrow, plus starts at which both compositions exist and differ. This is a necessary-condition obstruction proxy, not a minimum deletion count or sufficient common-cycle test.

- **S1:** unchanged V.
- **S2:** V divided by the number of map pairs sharing at least one nonidentity arrow, with 0 when this denominator is0. Exact fractions are used for comparisons and ties; a zero denominator overrides even a positive commutator contribution.
- **S3:** V only on passages with at least 20 positions remaining after the 8-position trim (original length>=28). The detector itself is unchanged.

The primary asks whether a target is **above** T_v2. Inclusive add-one rank is `(1 + #reference >= target)/401`, rejection strictly below .05, attainable floor **1/401=.002493766**. There is one primary comparison and no multiplicity correction. At n400, rejection occurs for at most 19 inclusive upper-tail reference hits. T_v4 is secondary/descriptive only and is not generated unless the Eye gate passes.

[Oracles](../results/tracker_onesided_kill_20261029/ORACLES.json) all pass: unchanged V=0/2/165; S2's three triggered pairs give 4/3; S2=0 with no triggered pair even when V=1; S3 excludes 19-position tails and includes 20-position tails with score 2. Another 256 artificial map cases give 768 independent scalar recomputations and 768 label-renaming checks; five intrinsic-purity hand controls pass. Every oracle ran before the first plant.

## Stage2: fresh PilotA selection

Fresh 64 packets per T_v2/m8/full,32 EN / 32 FI each, identical source hashes per trial. Power follows step80's empirical plug-in scheme for **one independent deck packet** against 400 iid T_v2 reference draws. For each target value x, integrate `BinomCDF(19;400, fraction(T_v2>=x))`; average over the 64 target values. This integrates reference-count variation, not uncertainty in the 64-packet empirical distribution; these are not population power guarantees or two-sample significance tests.

| Statistic | m8 power | full power | Minimum |
| --- | ---: | ---: | ---: |
| S1 | 84.407% | 79.720% | 79.720% |
| S2 | 91.493% | 84.375% | 84.375% |
| S3 | 82.769% | 77.475% | 77.475% |

**Choose S2**, highest minimum **84.375%**, above the 60% selection gate. Ties were frozen to S1,S2,S3 order; no tie occurred. Selection is sealed in [PILOT_A.json](../results/tracker_onesided_kill_20261029/PILOT_A.json) before PilotB generation. [Compact PilotA values](../results/tracker_onesided_kill_20261029/PILOT_A_VALUES.json).

T_v2 supplied-key map purity is **622/1243=50.040%** eligible passage tails. These maps are checked against powers of the **same planted 83-cycle**, using supplied output-labelling coordinates. Seven packets have no eligible passages. Individual passage counts are correlated within packets and are not independent sample sizes.

## Stage3: fresh PilotB confirmation and stop

A second fresh 64 packets per law,32 EN / 32 FI and source-paired, evaluates **S2 only**. No retrospective S1/S3 confirmation or reselection occurs.

| Statistic | m8 power | full power | Minimum | Gate |
| --- | ---: | ---: | ---: | --- |
| S2 | 58.351% | 77.836% | 58.351% | FAIL: required>=80% |

The result is **too weak at eye length**. The lower confirmation power, especially against m8, demonstrates the importance of the independent gate after selection. It does not identify the source of sampling variability or prove the models equivalent. Descriptively **13/64=20.312%** T_v2 packets have S2=0.

T_v2 supplied-key purity is **648/1297=49.961%**; eight packets have no eligible tails. Pooled across the two independent pilots, **1270/2540=50.000%**. [PilotB](../results/tracker_onesided_kill_20261029/PILOT_B.json), [compact values](../results/tracker_onesided_kill_20261029/PILOT_B_VALUES.json).

An additional descriptive, key-free **single-map extendability** check gives 1220/1243 in PilotA  and 1292/1297 in PilotB. Because 83 is prime, an identity restriction or an injective partial map without any closed cycle shorter than 83 extends to a power of some 83-cycle. Different maps may require different cycles, so this check is much weaker than supplied-key/common-cycle purity. The frozen prospective Eye-purity adapter would use this key-free check, with that limitation explicit, rather than fit a cycle key. It was not invoked.

## Stage4: forbidden by the power gate

**NOT_COMPUTED.** No Eye input, cached Eye packet, historical map or raw Eye hash was read or computed. The adapter was never launched, and the prospective fresh 400-per-law references were not generated. Eye value, own map purity, one-sided p and descriptive ranks are unavailable. No REJECTED/COMPATIBLE verdict is assigned; a failed power pilot is neither verdict. [Stop receipt](../results/tracker_onesided_kill_20261029/EYE_RESULT.json).

## Stage5: independent validation and preservation

All **384 supplied-key packet roundtrips /394,368 characters** pass; every packet has **0 adjacent doubles**. An independent fixed 83-label scalar implementation recomputes S2 on **all 192 Pilot B packets**, using separate array maps and loops, with exact rational equality. Source pairing, language balance, unique key hashes within each law, disjoint trial ranges and all source/code pins pass. Four direct finite binomial sums agree within 2.23e-16. [Validation](../results/tracker_onesided_kill_20261029/VALIDATION.json), [source audit](../results/tracker_onesided_kill_20261029/SOURCE_AUDIT.json).

The unchanged synthetic detector audit is rerun with its sole output redirected to this task's receipt, preserving the historical file. Its independent brute-force windows, inverse and relabelling checks are recorded in [DETECTOR_CONTROLS.json](../results/tracker_onesided_kill_20261029/DETECTOR_CONTROLS.json). Research-map build/tests and the staged artifact budget are recorded in CHECKS.json after closeout.

The result is conditional on nine books and the manufactured copying/source law. Conditional tracker synchronization and incidental detected passages prevent treating V as a universal tracker invariant. No readable Eye text, fitted unknown key/plaintext, recovery-gate credit, cipher SIGNAL or Tier 2 promotion. The 98% plus proven-equivalence owner gate and AGENTS.md are unchanged.

No private fixture/historical plaintext answer, scratch traversal, game/saves/login, contact/external research post, unrelated-process intervention, global software, system/power setting or power/event log access. All task/temp/cache/bulk writes are repository-local. One sequential controller and one single-threaded Node child, pools 1, no subagents/busy waits; all helpers awaited. Pending idea rows are folded/deleted if present; IDEAS receives five plain-English daily sentences and Tier1rows. The existing fingerprint map node is updated. [Reproduction](../results/tracker_onesided_kill_20261029/REPRODUCE.md), [generated manifest](../results/tracker_onesided_kill_20261029/GENERATED_MANIFEST.json).

Delivery checks passed at 2026-10-29T09:02:52.702781+00:00 (1629.702 charged seconds): independent validation, detector audit, 11/11 map tests, all 14 report links, whitespace and staged artifact budget. Git delivery remains charged under the same cap; the final response records the delivered commit.

NEXT: Calibrate a repeat-map discriminator between m8 and full XGAK on fresh synthetic packets, without Eye access.
