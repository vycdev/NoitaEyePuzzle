# Step 1778 · JOINTLAYOUT

With the full text and all reader sites hidden, the solver located every used site on the Finnish practice deck and missed ten on the English deck. It found no exact key on either fresh deck, and the shuffled English control failed at the common starting deck.

| Tier 1 ID | Hypothesis and test | Result |
| --- | --- | --- |
| 1778-CONTROL | Frozen 1776 public sources and seeds reproduce the opened benchmark. Validate both sparse move laws independently. | CONTROL PASS. Six plants and four shuffles matched, both full known keys replayed, and 1,440 six-card move checks agreed. [Controls](../../results/jointlayout_1778_20261125/STAGE0.json) |
| 1778-SENSITIVITY | A cheap shared-history residual restores one misplaced reader when the others are fixed. Compare both true layouts and one, two and four bad sites under short repair. | SIGNAL on the conditional synthetic rank test. Planted first 4/4 in 0.898 CPU s, and 0/10 short solver certificates in 1,797.07 CPU s. [Ranks](../../results/jointlayout_1778_20261125/PILOT_RANKS.json) |
| 1778-JOINT | Search all reader sites from whole text and give the top three legal banks to the exact solver. Test two fresh books and one shuffled-letters control. | UNCLEAR for key recovery. Fresh 0/2 exact, top-bank errors FI 0/21 and EN 10/25. CPU s 1,158.70 and 823.19. Null proved keyless at reset in 2.12 s. No Eye fit or recovery-gate credit. [Report](../JOINTLAYOUT_20261125.md) |
| 1778-ARCHIVE | Run the same frozen search from scratch on the opened English L1249 development plant. | UNCLEAR. Top bank missed 1/24 used sites. Its proposal matched 1,006/1,027 glyphs. No legal key or exact replay in 917.08 CPU s. [Case](../../results/jointlayout_1778_20261125/CASE_en-l1249.json) |
