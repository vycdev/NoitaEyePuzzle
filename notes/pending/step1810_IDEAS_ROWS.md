# Step 1810 · DRIFTRULE

A three-clock return in E1 rules out swap two forward under both reset models with a shared non-adjacent bank. Pure advance with a shared reset also fails with adjacent readers allowed, and no readable Eye text appeared.

| Step | Tier | Hypothesis and test | Result |
| --- | --- | --- | --- |
| 1810-DRIFT | 1 | Use unread-card drift and common-reset fork constraints to check a shared bank. | Validated 82 rules on 2,460 practice decks and matched exhaustive search on 648 toy decisions. Reflection reached all 83 residues after two updates and was dropped. |
| 1810-HOP | 1 | Require at least 8/10 rejections in each bilingual off-rule control group before examining the Eyes. | NOTHING for swap two forward with a 27-site non-adjacent bank. It alone passed, at 10/10 in all four cells per tier. E1 42/45 excluded it in A and B. The other 80 local rules missed power. |
| 1810-ADJ | 1 | Let pure advance use a 27-site bank that admits adjacency. | NOTHING for Tier B. It rejected 10/10 W4 controls in each language and has a 35-position Eye core, with a proven minimum bound of 30. UNCLEAR for Tier A, which capped on all W4 controls and received no Eye check. |

[Report](../DRIFTRULE_20261126.md) · [Power](../../results/driftrule_1810_20261126/STAGE3.json) · [Eye proofs](../../results/driftrule_1810_20261126/STAGE4.json)
