# Check of GATHER_2184 (Codex checker, GPT-6, 2026-12-02 14:43:33–14:47:33 UTC)

## Summary

All four Information rows are accurate within their stated scenery and production scope.
The main omission is prior coverage. Step 2156 already cites the same passage on fixed world layout and randomly chosen terrain pieces, and the developer register already credits Barrett's tile generator.
Purho's examples of randomizing enemies and items within pieces and his list of graphics tools add detail to the prior record.
The launch archive gives three separate forge images at (1464, 5976), plus an observatory image table and a conditional snowperson placement in Snowy Depths.
All five source bodies were accessible and matched their listed scope. The receipt supports a 2.58-minute elapsed checkpoint.
The note offers zero glyph predictions and makes no claim about how the Eye panels were authored.

## Counts

| | in note | checked | CONFIRMED | PARTLY | WRONG | UNREACHABLE | NOT A FACT | ALREADY KNOWN |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Information | 4 | 4 | 4 | 0 | 0 | 0 | 0 | 2 in part |

| | in note | checked | NEW AND SOUND | DUPLICATE | ALREADY TESTED | CONTRADICTED | VAGUE |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Ideas | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

| | listed | checked | problems |
| --- | ---: | ---: | ---: |
| Sources | 5 | 5 | 0 |

## Information items

| # | item (short) | verdict | evidence |
| --- | --- | --- | --- |
| F2184-1 | Fixed world outline, herringbone pieces and randomized contents | CONFIRMED · ALREADY KNOWN in part | In “Procedural Generation of the World,” Purho says that the overall structure stays the same, describes “a series of pre-made pieces” laid in a herringbone pattern, and gives random enemies and items as examples of choices within the pieces. The source's “mostly” introduces the pacing and control rationale. The same interview's fixed outline and randomized terrain pieces are already recorded in S2156-41 and F2156-29. The specific within-piece examples add detail. [80 Level interview][s2] · [Step 2156, source and information lines](../gather/GATHER_2156.md#L59) |
| F2184-2 | Graphics tools and Barrett's tile generator | CONFIRMED · ALREADY KNOWN in part | In “Pixel simulation tools,” Purho lists “Photoshop, Multimedia Fusion, Aseprite, and Krita” for graphics and, in a separate library list, credits Sean Barrett's Herringbone Wang Tile Generator for procedural generation. The passage gives no tool or artist attribution for an individual scene. The developer register already records the generator credit from this interview. The graphics-tool list adds detail. [Purho interview][s3] · [Prior developer register](../DEV_STATEMENTS.md#L344) |
| F2184-3 | Forge image fields and coordinates | CONFIRMED | The active entry on line 90 gives `background_filename` ending in `forge_background.png`, `colors_filename` in `forge_visual.png`, and `material_filename` in `forge.png`. It sets `pos_x="1464"` and `pos_y="5976"`. Step 2153 cited the same XML for a mountain background at a different line. [Pinned XML, line 90][s4] · [Step 2153, F2153-2](../gather/GATHER_2153.md#L30) |
| F2184-4 | Conditional snowperson placement and observatory layers | CONFIRMED | In `spawn_props`, after the `safe(x, y)` check, the `else` branch of `r < 0.9` calls `LoadPixelScene` with `snowperson.png`, `snowperson_visual.png`, and `x-12, y-38`. Lines 449–459 name material, visual and background images for the two vertical observatory variants. Step 2153 cited this script for the buried-eye placement and teleporter references, a different passage. [Pinned Lua, observatories][s5a] · [Pinned Lua, spawn branch][s5b] · [Step 2153, F2153-3](../gather/GATHER_2153.md#L31) |

## Ideas

| # | idea (short) | verdict | pointer or reason | promise 1–5 | sharpest prediction | cheapest test, cost |
| --- | --- | --- | --- | --- | --- | --- |
| — | No ideas listed. | — | The note's sole row says “None.” | — | — | — |

## Sources spot-check

| ID | result |
| --- | --- |
| S2184-1 | Opened the Aalto PDF. Printed pp. 165–167 cover collection and interview methods, and pp. 171–179 cover the seven timelines, development phases and how the dates were assembled. Those passages are consistent with the checkpoint's scope. Step 2153 had already read pp. 171–179 in the same paper. Step 2144's methods item used the separate 2023 conference paper. [Aalto PDF][s1] · [Step 2153, S2153-8](../gather/GATHER_2153.md#L22) · [Step 2144, S2144-7](../gather/GATHER_2144.md#L19) |
| S2184-2 | Opened the April 5, 2019 interview and located the generation section. Step 2144 cited the simulation section, and step 2156 had already cited the generation section. [80 Level interview][s2] · [Step 2144, S2144-24](../gather/GATHER_2144.md#L36) · [Step 2156, S2156-41](../gather/GATHER_2156.md#L59) |
| S2184-3 | Opened Joel Couture's March 13, 2019 Purho interview. Both “Pixel simulation tools” and “Spelunky influences” are present and discuss the listed topics. The developer register previously cited this interview. [Game Developer interview][s3] · [Developer register](../DEV_STATEMENTS.md#L344) |
| S2184-4 | Opened lines 78–97 from the public GitHub raw file at the cited commit after the rendered blob failed in the web fetcher. The pinned index dates build `2326595580679356504` to October 15, 2020 at 16:59:04 UTC. The scene list was previously sampled in step 2153. [Pinned XML][s4] · [Pinned archive index][index] · [Step 2153, S2153-4](../gather/GATHER_2153.md#L18) |
| S2184-5 | Opened both listed ranges via the public GitHub raw file at the same commit after the rendered blob failed in the web fetcher. The original source link anchors to the first range. The second anchor below goes directly to the spawn code. Step 2153 previously sampled this script. [Pinned Lua, scene tables][s5a] · [Pinned Lua, spawn calls][s5b] · [Step 2153, S2153-5](../gather/GATHER_2153.md#L19) |

The five bodies are distinct and each contains the indicated material. The cited passages and receipt make the reading plausible. All five bodies had prior coverage in the repository, with different passages or additional details in this checkpoint. The “Found, not read” links are outside the Sources table.

## Padding and counting

The note contains five source rows, four Information rows and zero Ideas. Its companion ledger entry in commit `216e90081` reports those counts. The paper contributes reading context without a separate Information row. [Checkpoint ledger](../IDEAS.md)

Zero Information rows look padded. F2184-1 and F2184-2 each repeat one substantive point and add a concrete detail. The counts mark each of those rows as already known in part. F2184-3 and F2184-4 report specific records. The Ideas placeholder and the negative access notes are outside the item counts.

The receipt's cumulative times recompute as 67 seconds / 60 = 1.12 minutes and 155 seconds / 60 = 2.58 minutes, rounded to two decimals. The second interval itself is 88 seconds. The receipt records elapsed time and leaves active reading time unmeasured. [Reading receipt](../../results/gather_2184_20261130/READING.tsv)

[s1]: https://acris.aalto.fi/ws/portalfiles/portal/165507727/06_-_Kultima_et_al_-_Noita.pdf
[s2]: https://80.lv/articles/noita-a-game-based-on-falling-sand-simulation
[s3]: https://www.gamedeveloper.com/game-platforms/road-to-the-igf-nolla-games-i-noita-i-
[s4]: https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/2326595580679356504/biome/_pixel_scenes.xml#L90
[s5a]: https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/2326595580679356504/scripts/biomes/snowcave.lua#L445-L505
[s5b]: https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/2326595580679356504/scripts/biomes/snowcave.lua#L1062-L1084
[index]: https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/README.md#L115

CHECK_SUMMARY step=2184 info=4 confirmed=4 partly=0 wrong=0 unreachable=0 notfact=0 known=2 ideas=0 new_sound=0 duplicate=0 tested=0 contradicted=0 vague=0 best_promise=0 padded=0
