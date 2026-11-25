# Copy-map width ceiling at 83 cards · Step 1765

**The required overlap check failed before the power test.** Of 1,127 detector windows after the 9/9 trim, 31 across 12 of the 80 archived step 1764 holdouts had zero aligned position pairs in any of the 18 planted copy windows. Twenty-nine were literal copies outside the specified list. Two contained unequal hidden letters, with four unequal positions across both windows. The width ceiling and boundary tolerance remain unmeasured. No readable Eye text appeared. [Gate receipt](../results/oraclewidth_1765_20261125/GATES.json) · [Counterexamples](../results/oraclewidth_1765_20261125/STAGE0_DIAGNOSTIC.json)

The ledger and research map contained no earlier test of this exact oracle comparison. The step 1764 replay recovered all **200/200** holdout calls, **80/80** frozen detector outputs and measurement rows, and **10/10** six-statistic pair fits. The oracle extractor checked **1,440** planted windows against the hidden letters and an independent push-based replay of the generating key. Every planted window passed. [Stage 0](../results/oraclewidth_1765_20261125/STAGE0.json) · [Step 1764](SQWIDTH_20261125.md)

| Archived detector windows after the 9/9 trim | Count |
| --- | ---: |
| Entirely within at least one planted window | 1,003 |
| Partial aligned overlap | 93 |
| Zero aligned overlap | 31 |

Overlap requires the same two messages and at least one identical pair of positions. We checked the interval calculation against direct intersections of position pairs and independently recounted the zero-overlap detections from the archived packets. They occurred under every law, with **3 L1249, 4 W4, 7 W8 and 17 free**. The receipt lists coordinates and unequal offsets. [Detector and oracle audit](../results/oraclewidth_1765_20261125/STAGE0_DIAGNOSTIC.json)

| Planned arm | 40 calibration plants per law and language | 160 calibration plants per law and language |
| --- | --- | --- |
| A · Full planted copy windows | Unmeasured | Unmeasured |
| B · Planted copy windows, 9/9 trim | Unmeasured | Unmeasured |
| C · Detected windows, 9/9 trim | Unmeasured | Unmeasured |

The Stage 0 gate stopped the freeze, both feature menus and all five pair comparisons (L1249–W4, L1249–W8, L1249–free, W4–W8 and W4–free). Zero new calibration plants or holdouts were drawn. Boundary perturbations and the public Eye comparison stayed gated. [Stage dispositions](../results/oraclewidth_1765_20261125/GATES.json)

**For lanes 1–2**, keep L1249 as the narrow baseline and W4 as the next sealed practice law. W8 and free remain stress controls. The overlap audit leaves copy-map width and the value of a boundary locator open.

The measured-awake clock started at **07:38:05 UTC**, with **152.2 GiB** free. The experiment and verification used **16.54 CPU seconds** with one worker. The ignored workspace retains the **477,722-byte** per-window alignment file for audit. The synthetic input packets and fitted statistics remain in their pinned step 1764 bundle. Replay with `~/eyeloop/venv/bin/python -B scripts/ow1765_run.py verify` from this clone. [Start](../results/oraclewidth_1765_20261125/START.json) · [Verification](../results/oraclewidth_1765_20261125/VERIFICATION.json)
