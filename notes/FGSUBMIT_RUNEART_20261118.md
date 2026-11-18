# FGSUBMIT and RUNEART · November 18, 2026

**The runner accepted fg1412 and started its two frozen slots. The art reader recovered readable Noita inscriptions, and none matched the nine-message format.**

## fg1412

The measured run began at 19:58:11 UTC. The completed gate38 grade and output seal were published in `8ad6c7c68` and `2063835c6`. The copied seal matched the published seal, and all 46 files it lists were present at their recorded sizes. The existing grade remains 2 of 4, with a clean null.

I pushed the launch wrapper in `580857c93` and queued the request at 20:02:46 UTC with 124.9 GB free. Two dummy rehearsals passed, including a restart. The runner accepted at **20:12:01 UTC**, started at 20:13:31, and logged the removal of 33 answer directories and verification of all 16 frozen launch files. The deletion journal uses 1,209 pre-existing file commitments. All four evaluator answers remain in lane 3 and their contents stayed sealed. The frozen command ran from the launch tree, giving each case 14,400 seconds under the original R2 rule. The runner confirmed `running` at closeout. [Acceptance](../results/fgsubmit_1433_20261118/ACCEPTANCE.json) · [Launch amendment and collector path](../results/fgsubmit_1433_20261118/LAUNCH_AMENDMENT.json)

## Pixel inscriptions

The reader used the tall, short and lowercase English rune tables, their published variants, and the separate Finnish orb alphabet. The loose Windows rune-font atlas was absent from these Mac copies. A short A from the mountain inscription supplied one additional mask. The scan covered **17,219 image sources, 17,321 rasters and 8,862 distinct raster images** across both archives and the static executables, including Photoshop layers, compressed scenes and the three Cauldron PNGs. Four two-byte PNG placeholders had decoded PLZ counterparts. [Scan](../results/runeart_1433_20261118/SCAN.json) · [Alphabet reference](https://noita.wiki.gg/wiki/Game_Lore)

All **4 of 4** planted strings passed at native scale and 2×. Early shuffled controls matched decorative bars, including a one-column orb E. The final reader required at least three letters and two distinct labels, recovered the same plants, and found **zero** shuffled runs across both builds. It retained 802 exact-mask fragments with their coordinates. [Plant controls](../results/runeart_1433_20261118/CONTROLS.json) · [Development nulls](../results/runeart_1433_20261118/SCAN_DEVELOPMENT.json)

The catalogue records **49 inscriptions and one documented QR trigger**, with 45 inscriptions located in the two builds. It includes 12 complete buried English manuscripts and nine Finnish orb emitters. All 24 buried readings agree with the wiki by letter. Orb readings preserve two letter differences from the wiki and three numeral-shaped marks absent in October 2020. None of these 21 multi-line texts appeared among 9,665 checked text-file instances. Shorter readings include the tutorial stones, Holy Mountain and Hiisi Base signs, both moons, the Avarice Diamond, and the Latin ending and troubleshooting cards. Four published short readings have world locations and unverified local placement. [Catalogue and text-file checks](../results/runeart_1433_20261118/INSCRIPTIONS.json) · [Full local transcriptions](../results/runeart_1433_20261118/generated/INSCRIPTIONS_FULL.json) · [Public glyph compilation](https://docs.google.com/document/d/1YoMPK_CNa9IkinfhNfXF8vDUnNvJ_ujqqWSaF95oJjk/edit)

## Format screen

One whole inscription had a target length, **113 letters**. The best shared opening among E1/W1-sized texts was **3 letters**, and only one inscription reached 98 words. Neither unit produced the nine-message opening tree or a pair eligible for the 98-site equality mask. The same result held with wiki English translations of the Finnish inscriptions. The 4,096 length-matched English control draws yielded zero joint matches, and both synthetic format checks reproduced the 98-site mask. No known-text candidate advanced to the planner. [Format scores](../results/runeart_1433_20261118/FORMAT.json) · [Regeneration manifest](../results/runeart_1433_20261118/MANIFEST.json)

NEXT: Collect fg1412 from the launch-tree subroot when it finishes, seal the five outputs, and grade them under the frozen R2 rule.
