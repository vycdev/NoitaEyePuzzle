# Step 2184: fixed scenery — incomplete checkpoint

Premade pieces shape parts of Noita's generated world.
The makers also describe random choices within those pieces.
Launch files name separate material, visual and background images for ordinary scenes.
Their placement records and scripts give positions or offsets for particular examples.
These observations do not identify the Eye panels' authoring method or text.

This is an incomplete Tier 1 reading checkpoint, not a completed 120-minute pass. Reading began 2026-11-30 21:37:16 UTC; the receipt records the observed clock and avoids claiming separately measured reading time. No raw Eye assets, glyphs, solver or experiment were accessed.

## Sources

| ID | Body and passages read on 2026-11-30 UTC | Scope |
| --- | --- | --- |
| S2184-1 | [Kultima, Ojanen and Nylund, paper](https://acris.aalto.fi/ws/portalfiles/portal/165507727/06_-_Kultima_et_al_-_Noita.pdf), printed pp. 165–167, 171–179 | Museum sources and production chronology; no fixed-scene implementation found in these passages. |
| S2184-2 | [80 Level, April 5, 2019, Procedural Generation of the World](https://80.lv/articles/noita-a-game-based-on-falling-sand-simulation) | Maker interview; level structure and premade pieces. |
| S2184-3 | [Purho, Road to the IGF, March 13, 2019, Pixel simulation tools and Spelunky influences](https://www.gamedeveloper.com/game-platforms/road-to-the-igf-nolla-games-i-noita-i-) | Maker's tools and level generation account. |
| S2184-4 | [Launch build scene list, lines 78–97](https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/2326595580679356504/biome/_pixel_scenes.xml#L78-L97) | Ordinary placement records, one pinned build. |
| S2184-5 | [Launch Snowy Depths script, lines 445–505 and 1062–1084](https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/2326595580679356504/scripts/biomes/snowcave.lua#L445-L505) | Ordinary scenery data and calls, same build. |

## Information

| ID | Source, date read and brief excerpt | Relevance |
| --- | --- | --- |
| F2184-1 | S2184-2, 2026-11-30: “a series of pre-made pieces” | Nolla describes herringbone pieces and additional randomized enemy/item placement; the larger area order mostly stays fixed. This is general world generation, not an Eye claim. |
| F2184-2 | S2184-3, 2026-11-30: “Photoshop, Multimedia Fusion, Aseprite, and Krita” | Purho lists graphics tools and separately credits Barrett's tile generator; this does not assign an individual scene to a particular tool or artist. |
| F2184-3 | S2184-4, 2026-11-30: `background_filename`, `colors_filename`, `material_filename` | The forge record names three different images and `pos_x`/`pos_y`; their names and coordinates are data, not proof of what survives in play. |
| F2184-4 | S2184-5, 2026-11-30: `x-12, y-38` | A conditional snowperson call pairs material and visual images at an offset; the vertical observatory data names material, visual and background files. No images were opened. |

## Ideas

| ID | Origin, glyph prediction and rough future cost |
| --- | --- |
| — | None. The examples describe scenery and do not support a specific glyph prediction. |

## Already covered

The paper's timeline assembly and museum chronology were covered in [2153](GATHER_2153.md); interview methods in [2144](GATHER_2144.md); and the orb-room history in [2150](GATHER_2150.md). The same launch scene list and Snowy Depths script were sampled in [2153](GATHER_2153.md); the records above concern different ordinary examples. The 80 Level simulation update section was covered in [2144](GATHER_2144.md).

## Found, not read

[Gamereactor's 2019 Teikari interview](https://www.gamereactor.eu/video/439393/Noita+-+Arvi+Teikari+Interview/) has a description but no dialogue in the fetched page. [Purho's GDC talk](https://www.gdcvault.com/play/1025695/Exploring-the-Tech-and-Design) was previously blocked as text in 2144. The official modding wiki's requested API page redirected to its home; the community [API copy](https://noita.wiki.gg/wiki/Modding%3A_Lua_API) and [scene guide](https://noita.wiki.gg/wiki/Modding%3A_Making_a_custom_environment) returned 403 on open, despite indexed snippets. Nolla cave and terrain devlogs, other biomes, and the lane's remaining maker/editor leads still need substantive reading.

[Compact reading receipt](../../results/gather_2184_20261130/READING.tsv).
