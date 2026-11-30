# Gathering 2186 · Tree and egg records: incomplete checkpoint

An early build includes a tree-named scene split into several image layers.
Its tree biome script also names a worm egg and a tree book.
A later sampled build adds another egg whose hatch list names longlegs.
Neither file identifies the handwritten sheet's intended tree, bird or author.
No readable Eye text appeared.

Lane 1, Tier 1. This is a partial checkpoint, not a completed two-hour reading pass. The owner note transcribes `PUU PIXEL SCENE` and `MUNA + LINTU`; F2164-20 dates the photograph and limits attribution, not the sheet itself. The build archive dates below are manifest dates, not creation dates. [Timing and next steps](../../results/gather_2186_20261130/CHECKPOINT.md).

## Sources

| ID | Distinct body and scope read on 2026-11-30 UTC |
| --- | --- |
| S2186-1 | [September 24, 2019 tree scene list](https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/910936296980076528/biome_impl/spliced/tree.xml), all eight records, plus the same build's [scene index](https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/910936296980076528/biome/_pixel_scenes.xml) that includes it. |
| S2186-2 | [September 24 tree biome definition](https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/910936296980076528/biome/mountain_tree.xml) and its explicitly named [biome script](https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/910936296980076528/scripts/biomes/mountain_tree.lua), egg and book rules. Counted together as one linked source group. |
| S2186-3 | Same build's [worm egg](https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/910936296980076528/entities/items/pickup/egg_worm.xml), [projectile](https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/910936296980076528/entities/projectiles/egg_worm.xml) and [hatch script](https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/910936296980076528/scripts/items/egg_hatch.lua), linked body chain counted together. |
| S2186-4 | [July 9, 2020 tree biome script](https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/7945241100034807357/scripts/biomes/mountain_tree.lua), [purple egg](https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/7945241100034807357/entities/items/pickup/egg_purple.xml), [projectile](https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/7945241100034807357/entities/projectiles/egg_purple.xml), [hatch script](https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/7945241100034807357/scripts/items/egg_hatch.lua). One linked source group. |
| S2186-5 | [October 7, 2019 player discussion](https://www.reddit.com/r/noita/comments/dec04g), opening post and first replies. A player's account, not a maker statement. |

## Information

| ID | Source, read date and brief exact excerpt | Relevance and limit |
| --- | --- | --- |
| F2186-1 | S2186-1, 2026-11-30: `background_filename`, `colors_filename`, `material_filename`. | The scene index includes this tree list; eight records name separate tree image layers and positions. The image files were not opened; a named scene is not proof that this is the sheet's scene. |
| F2186-2 | S2186-2, 2026-11-30: `RegisterSpawnFunction( 0xff9393d2, "spawn_egg" )` and `egg_worm.xml`. | The tree biome definition names the script; the script registers a marker and a worm egg in its selection table. This is a documented rule, not evidence that the marker occurs in a particular played instance. |
| F2186-3 | S2186-3, 2026-11-30: `value_string="worms"`; `worms = { "worm_tiny", "worm", "worm_big" }`. | The linked egg projectile selects a hatch list of worms. This does not identify a bird sequence. |
| F2186-4 | S2186-4, 2026-11-30: `egg_purple.xml`; `purple = { {"longleg", 3}, {"longleg", 4}, {"longleg", 5} }`. | By the sampled July build the same biome script has a second egg option, whose hatch script specifies longlegs. The snapshots do not establish when the addition was made. |
| F2186-5 | S2186-5, 2026-11-30: “a bird shown in the sky, next an egg”. | A player described an opening sequence by October 7, 2019. This points to a different candidate from the worm-egg spawn, but is not a maker's identification or proof of a link to the sheet. |

## Ideas

| ID | Source, prediction about published glyphs and rough cost |
| --- | --- |
| — | None. The scene and player description do not support a specific new glyph prediction. |

## Already covered

The lore sheet's attribution limits are [F2164-20](GATHER_2164.md#information). General egg mechanics are [F2170-3](GATHER_2170.md#information); archive coverage and dating are [F2156-1](GATHER_2156.md#information); separate ordinary scene layers are [F2184-3](GATHER_2184.md#information). The February 24, 2020 release body and March 30, 2021 release body are already counted in 2164 and 2156 respectively; their egg-charm and Jungle tree passages do not tie those objects to the sheet. The April 2024 Epilogue 2 body is already [S2173-6](GATHER_2173.md#sources); its unspecified “easter egg” does not name an actual egg-and-bird scene. The DiGRA paper is already [S2176-1](GATHER_2176.md#sources): the additionally sampled streaming and limitations passages do not name the sheet or attribute its tree or bird.

## Found, not read

Follow the tree scene's inclusion and marker paths, and identify any dated ordinary bird scene directly. Read the museum interview's first 23 minutes if checked text or captions are available, the rest of the curator paper, Lake and creature update bodies, the lane 1 maker/editor list and the remaining Nolla and Hapatus posts. The inventories for the sampled September 2019, July 2020, October 2020 and April 2021 builds contain the tree scene path; absence from other dates has not been established. Current commentary about the lore and intro is not a maker identification. No raw Eye assets, game, solver or experiment were opened.
