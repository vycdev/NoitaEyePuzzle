# Check of GATHER_2186 (Codex checker, GPT-6, 2026-12-02 14:38:57–14:43:36 UTC)

## Summary

All five Information items are confirmed. The note is reliable as a partial source trace.
The September 2019 archive includes eight tree scene records, each with three named image layers and a position.
The September tree biome registers a worm egg, and the July 2020 beta adds a purple egg whose hatch table names longlegs.
A player described a bird followed by an egg in the opening on October 7, 2019. The original post is available in public archives.
The introduction overstates F2164-20. The earlier note records the museum's collection timeline and gives no date for taking the photograph.
The sources leave the handwritten sheet's intended tree and bird unidentified. The note proposes no testable Eye idea.

## Counts

| | in note | checked | CONFIRMED | PARTLY | WRONG | UNREACHABLE | NOT A FACT | ALREADY KNOWN |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Information | 5 | 5 | 5 | 0 | 0 | 0 | 0 | 0 |

| | in note | checked | NEW AND SOUND | DUPLICATE | ALREADY TESTED | CONTRADICTED | VAGUE |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Ideas | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

| | listed | checked | problems |
| --- | ---: | ---: | --- |
| Sources | 5 groups, 12 linked bodies | 5 groups, 12 linked bodies | 0 content problems. Reddit required archive access. |

## Information items

| # | item (short) | verdict | evidence |
| --- | --- | --- | --- |
| F2186-1 | September 2019 tree scene and layers | CONFIRMED | Scene index line 11 lists `data/biome_impl/spliced/tree.xml`. The list has eight active records, each with `background_filename`, `colors_filename`, `material_filename`, `pos_x` and `pos_y`. Recounted eight distinct positions and 24 layer paths. [Scene index][index] · [Tree list][tree] |
| F2186-2 | September tree biome registers a worm egg | CONFIRMED | Biome XML line 7 names `mountain_tree.lua`. Script line 7 has `RegisterSpawnFunction( 0xff9393d2, "spawn_egg" )`. Lines 204–213 list the worm egg in `g_egg`, which the handler passes to `spawn` at lines 254–256. This establishes the rule at a marker. [Biome XML][biome] · [Biome Lua][sep-lua] |
| F2186-3 | Worm egg hatch chain | CONFIRMED | Pickup line 74 loads the projectile, whose lines 30–37 select `value_string="worms"` and call `egg_hatch.lua`. Hatch line 21 reads `worms = { "worm_tiny", "worm", "worm_big" }`. [Pickup][worm-pickup] · [Projectile][worm-proj] · [Hatch Lua][sep-hatch] |
| F2186-4 | July 2020 beta adds purple egg to the tree table | CONFIRMED | The later `g_egg` table at lines 193–208 retains the worm egg and includes `egg_purple.xml`. The pickup loads the projectile, which selects `purple`. Hatch line 27 has `purple = { {"longleg", 3}, {"longleg", 4}, {"longleg", 5} }`. This dates its presence in the sampled beta. [Biome Lua][jul-lua] · [Pickup][purple-pickup] · [Projectile][purple-proj] · [Hatch Lua][jul-hatch] |
| F2186-5 | Early player account of a bird then an egg | CONFIRMED | The archived opening post for `dec04g` says “a bird shown in the sky, next an egg” while asking about the first-play intro. Its `created_utc` converts to 2019-10-07 00:35:17 UTC. The author is describing an observation and asking for interpretations. [Arctic Shift post][reddit-archive] · [PullPush post][reddit-pullpush] |

I searched the named reference files and earlier gathering notes for the exact paths, marker, hatch lists, Reddit ID and wording, and broader tree and egg terms. I also checked the record before the note's first commit. Earlier entries cover the archive's dating convention, the same image fields in a forge scene, and general egg hatching. The five specific claims above add a different scene, implementation details or a dated post. [Archive coverage](../gather/GATHER_2156.md#information) · [Forge layers](../gather/GATHER_2184.md#information) · [Egg mechanics](../gather/GATHER_2170.md#information)

The introductory photography claim sits outside the numbered Information list. F2164-20 and the paper describe the May 2021 initial donation and later additions. Figure 3 identifies the subject of the photo and supplies no capture date. [F2164-20](../gather/GATHER_2164.md#information) · [Paper, pp. 166 and 168](https://acris.aalto.fi/ws/portalfiles/portal/165507727/06_-_Kultima_et_al_-_Noita.pdf#page=13)

## Ideas

| # | idea (short) | verdict | pointer or reason | promise 1-5 | sharpest prediction | cheapest test, cost |
| --- | --- | --- | --- | --- | --- | --- |
| — | No ideas listed | — | The “None” row is a placeholder. The follow-up list proposes reading sources. | — | — | — |

## Sources spot-check

| Row | Check |
| --- | --- |
| S2186-1 | Both pinned bodies returned HTTP 200 from GitHub Raw. The active index entry and all eight scene records are present. |
| S2186-2 | Both pinned bodies returned HTTP 200. The biome links the script, which includes both egg and book rules. The latter loads `book_tree.xml` at line 251. |
| S2186-3 | All three pinned bodies returned HTTP 200. The pickup, projectile and hatch Lua form the cited chain. |
| S2186-4 | All four pinned bodies returned HTTP 200. The second egg entry and the linked purple hatch list are present. The repeated script paths point to different versions. |
| S2186-5 | The direct Reddit URL and Reddit JSON did not expose the thread. Arctic Shift returned the opening post and two early replies. PullPush also returned the same post body and timestamp. [Archived replies][reddit-comments] |

All five rows refer to distinct source groups and their stated scopes are plausible. There are no search-result-only, duplicate or content-incompatible rows. The pinned README lists manifest `910936296980076528` on September 24, 2019 and `7945241100034807357` on July 9, 2020, the latter under `noitabeta`. [Pinned archive index][manifests]

## Padding and counting

The table counts match the same-step tally in `notes/IDEAS.md`. The four GitHub groups contain 11 bodies and the Reddit thread is the twelfth. The spawn rule and hatch behavior establish different facts, so the two rows about the worm egg are substantive. The note keeps its caveats, unread leads and “No readable Eye text appeared” outside the Information count. Padded items total 0. [Step tally](../IDEAS.md#daily-summary-on-november-30-2026-utc-for-step-2186)

[index]: https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/910936296980076528/biome/_pixel_scenes.xml#L11
[tree]: https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/910936296980076528/biome_impl/spliced/tree.xml
[biome]: https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/910936296980076528/biome/mountain_tree.xml#L7
[sep-lua]: https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/910936296980076528/scripts/biomes/mountain_tree.lua
[worm-pickup]: https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/910936296980076528/entities/items/pickup/egg_worm.xml#L74
[worm-proj]: https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/910936296980076528/entities/projectiles/egg_worm.xml#L27-L38
[sep-hatch]: https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/910936296980076528/scripts/items/egg_hatch.lua#L21
[jul-lua]: https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/7945241100034807357/scripts/biomes/mountain_tree.lua#L193-L208
[purple-pickup]: https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/7945241100034807357/entities/items/pickup/egg_purple.xml#L74
[purple-proj]: https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/7945241100034807357/entities/projectiles/egg_purple.xml#L27-L38
[jul-hatch]: https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/7945241100034807357/scripts/items/egg_hatch.lua#L27-L28
[reddit-archive]: https://arctic-shift.photon-reddit.com/api/posts/ids?ids=dec04g
[reddit-pullpush]: https://api.pullpush.io/reddit/search/submission/?ids=dec04g
[reddit-comments]: https://arctic-shift.photon-reddit.com/api/comments/search?link_id=dec04g&limit=5&sort=asc
[manifests]: https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/README.md

CHECK_SUMMARY step=2186 info=5 confirmed=5 partly=0 wrong=0 unreachable=0 notfact=0 known=0 ideas=0 new_sound=0 duplicate=0 tested=0 contradicted=0 vague=0 best_promise=0 padded=0
