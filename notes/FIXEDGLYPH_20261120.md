# FIXEDGLYPH · step 1494

**The S3 windows cannot establish whether glyphs 28 and 35 are fixed.** Both glyphs occur in zero retained S3 window cells. The checker detected both fixed cards in 80/80 planted cases, but 224/234 ordinary observed glyphs with the same zero exposure passed too (95.73%, limit 10%). The pilot stopped the Eye verdict and crib stages. No readable Eye text appeared and no key was fitted.

| Selected branch | Retained offsets | Distinct window cells | Glyph 28 cells (endpoint hits) | Glyph 35 cells (endpoint hits) |
| --- | ---: | ---: | ---: | ---: |
| S3 | 506 | 361 | 0 (0) | 0 (0) |
| U | 787 | 468 | 1 (4) | 4 (7) |

Exposure counts deduplicate cells shared by windows. They omit offsets touching a selected edit, which leaves both target counts unchanged. S3 supplied the pilot geometry. U received an exposure count only. [Counts](../results/fixedglyph_1494_20261120/TARGET_EXPOSURE.json) · [Stage stop](../results/fixedglyph_1494_20261120/STAGE2_SKIP.json).

## Exact implications

With reset decks, distinct readers and emission before the move, an observed fixed card stays at one reader. It appears exactly where that reader's letter does. Both endpoints of a retained literal-copy offset, shared opening or other retained source tie must agree on its presence. A genuine arrow between it and a different glyph contradicts fixation in either direction. The two first-diverging letters cannot both emit it. If it starts one message, it starts all nine.

The Eyes have no adjacent equal glyphs, so a fixed glyph's letter cannot occur consecutively there. Universal no-double for *all inputs* would forbid a fixed reader outright. The controls exempt the corresponding key-row self-pair and choose planted letters without doubles in the projected source.

Free permutations and complete moves of support at most four or eight allow common fixed sites. In repository L1249 the actual pull is `U_a(s) = (T_a(s)+1) mod 83`. The pinned identity perturbation gives `U_0(s) = s+1`, which moves all 83 sites. The same holds for the advancing W4/W8 convention in ORBITS1337. The W4 control here bounds the *whole* move, with no advance. It covers every unclamped site by construction. [1279 move laws](../scripts/eg1279_priors.py) · [ORBITS1337](ORBITS_20261116.md).

## Correctness and power

Stage 0 checked seven hand-scored glyphs and eight 83-card plants. All 16 masks exactly matched their supplied letter across 1,027 cells per plant. Stage 1 used the unchanged 1337 tree, lengths and S3 projection, with paired texts and 20 English and 20 Finnish plants per arm. Across both stages, 168 known-key round trips and 588,195 synthetic arrow checks passed. [Correctness](../results/fixedglyph_1494_20261120/STAGE0.json) · [Freeze](../results/fixedglyph_1494_20261120/PROTOCOL.json).

| Arm | Both fixed cards detected | Ordinary glyphs passing | Ordinary pairs passing | Observed ordinary glyphs with zero S3 cells passing |
| --- | ---: | ---: | ---: | ---: |
| Free, two fixed | 40/40 | 35/3,240 (1.08%) | 8/129,600 (0.0062%) | 35/50 (70.00%) |
| Whole-move W4, two fixed | 40/40 | 441/3,240 (13.61%) | 2,555/129,600 (1.97%) | 191/193 (98.96%) |
| Free, zero fixed | — | 41/3,320 (1.23%) | 23/136,120 (0.0169%) | 41/51 (80.39%) |
| Whole-move W4, zero fixed | — | 443/3,320 (13.34%) | 2,466/136,120 (1.81%) | 183/183 (100%) |

The null arms pool to 484/6,640 glyphs (7.29%) and 2,489/272,240 unordered pairs within plants (0.91%). Observed-only rates are 326/6,482 (5.03%) and 1,047/259,646 (0.40%). At zero S3 exposure, 224/234 glyphs and 453/464 pairs (97.63%) pass, with false passes in 66/70 contributing packets. These rates describe the controls. Glyphs 28 and 35 were selected from the S3 isolates. No numbered fact or solver constraint follows. [Pilot](../results/fixedglyph_1494_20261120/STAGE1.json) · [Independent tally](../results/fixedglyph_1494_20261120/AUDIT.json).

Start 02:02:33 UTC. One worker, 9,000 awake seconds allowed, 452.742 seconds through audit. An isolated 75.5-second replay reproduced all scored receipts and the packet hash. Two loader and format corrections preceded all scoring and target counts. Initial filename discovery exceeded the results allowlist. Subsequent reads used named paths. [Clock](../results/fixedglyph_1494_20261120/CLOCK.jsonl) · [Regeneration](../results/fixedglyph_1494_20261120/REPRODUCE.md).
