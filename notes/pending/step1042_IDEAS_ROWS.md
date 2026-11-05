Longer language context still failed to separate natural puzzle-like prose from decoder-shaped word salad. No Eye ciphertext was accessed, and both frozen judges remain unsuitable for certifying the gate’s null clause.

| Tier1 row | Hypothesis / expected observation | Test | Result and numbers |
|---|---|---|---|
| 1042-v3 | Existing readability rejects decoder-shaped salad while retaining new registers. | Frozen 32 per class/length, A27/A30, lengths 110/300/1027. | NOTHING for readiness: at 1027 EN P 27/32, S1–S6 accepts 2/11/9/0/8/0; FI P 3/32, accepts 2/1/1/0/6/1. |
| 1042-v5-EN | Calibration-only word5/tag7/context features plus decoder-relative contrast separate prose. | Twelve frozen feature/L2 designs; separate calibration model/reference/pilot portions. | UNCLEAR / LOW_POWER: 0/12 eligible; selected P 30/32, S1–S6 accepts 0/14/13/0/1/0. Heldout not run by mandatory stop rule. |
| 1042-v5-FI | The same design ports to A30 with Finnish-only training. | Independent Finnish model, calibration and freeze. | UNCLEAR / FI_UNRESOLVED / LOW_POWER: 0/12 eligible; selected P 10/32, S1–S6 accepts 0/2/2/0/0/0. Heldout not run. |
| 1042-wire | Frozen judge accepts known full recoveries and rejects actual decoder null emissions. | Read-only 1031/1037 CL, 1019 P1, 1025/1029 retained null beams. | NOTHING for adoption: 1/14 known full recoveries passes; 40 negative calls emit no complete text;857,120/1,867,959 partial null states pass diagnostically, never operationally. |
| 1042-audit | Frozen scores and models reproduce independently. | Scalar recount, balanced-loss grid replay, generator-table sums/seeds, byte-exact model rebuild. | PASS: 1,889,477 decisions independently recounted; 768 generator scores, 8 seed replays, 72 legacy-equation controls, 2 byte-exact models. No Eye/gate/recovery credit. |

Adoption proposal: do not adopt this v5 freeze for the owner gate’s null clause. The new `scripts/sj1042_judge.py` interface returns LOW_POWER with null acceptance/null-clause fields; later gates must require certification_eligible before using a decision. A future successful, separately frozen judge must pass book/register heldout targets and matched decoder normalization/framing/emission checks before adoption; no AGENTS or shared decoder changes are made here.

Report: [SALAD_JUDGE_20261105.md](../SALAD_JUDGE_20261105.md). Compact receipts: results/salad_judge_1042_20261105/. Ten downloaded heldout books remain reserved and unscored.

NEXT: Standardize readability normalization and nine-body framing across P1/CL/GROW2, then freeze a matched same-book salad benchmark before another judge.
