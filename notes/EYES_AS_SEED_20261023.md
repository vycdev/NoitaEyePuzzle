# Eyes as world seeds, October 23, 2026

**No self-evident message or new designed structure was found.** The declared menu has **860 provenance entries and 627 distinct unsigned 32-bit seeds**. All 627 and **2,000 distinct random control seeds** were processed headlessly. Alchemy repetition initially differs from uniform controls, but all identical ordered-recipe pairs share rounded initial states; a spacing-preserving control reproduces the repetition. Visual inspection covers 20 Eye worlds and four random worlds, not every possible seed, image scale or encoding.

## Authorization and inputs

The owner's next bounded Tier 1 task started **13:02:29 UTC**, with a **16:02:29 UTC** stop cap. It completed before the cap; three hours were not claimed to have elapsed. One worker used this checkout without sub-agents. The [scope](../results/eyes_as_seed_20261023/SCOPE.json) preceded generation; [preflight](../results/eyes_as_seed_20261023/PREFLIGHT.json) records setup corrections. The old static game-instruction screen left dynamic seed outputs untested. No cipher campaign was reopened.

Exact exposed inputs: data/derived/messages.json and the 150 low/high word pairs in data/raw/xkeeper_noita_eyes.php. Their hashes and every seed origin are in [SEEDS](../results/eyes_as_seed_20261023/SEEDS.json). Engine IDs order E1,W1,E2,W2,E3,W3,E4,W4,E5. Source indices and short final blocks are preserved. No private fixture or reserved holdout was accessed. There were zero cipher decryptions, unknown-key fits, original-key recoveries or gate changes.

No game executable, Steam login, login-dependent download or external post occurred. Public tools and packages stay in ignored results/eyes_as_seed_20261023/generated/. The normal command helper failed to initialize; Node supplied local process/file access and the network-enabled runner retrieved public sources.

## Tools, pins and headless coverage

[TOOLCHAIN](../results/eyes_as_seed_20261023/TOOLCHAIN.json) retains full commits, source-tree hashes, runtime and package pins.

| Tool | Exact revision | Headless source capabilities / execution here |
| --- | --- | --- |
| [TwoAbove/Noitool](https://github.com/TwoAbove/noita-tools) | c714ca373b93c6bf442d0aafe9de91d7388039aa | Source providers cover recipes, perks/rerolls, fungal shifts, biome modifiers, shops/wands, starting items, water cave, Wang/pixel scenes and map previews. Here: alchemy and fungal WASM for all seeds, coordinate RNG vectors and the original biome-modifier provider. Its published perk/shop/scene tests also validate Telescope. Its full map provider was not integrated. |
| [Lymm37/Telescope](https://github.com/Lymm37/noita-telescope) | 9e8b8a085649115630225b1b74563f91a53c02b4 | Callable recipes, perks, shifts, shops/wand statistics/cards, biome layouts, Wang tiles, pixel scenes, objects and previews. Here: every seed's two recipes, 21 unpicked perks, 20 conditional shifts, seven mountain shops, six pacifist chests, all configured main-world tile regions, cosmetic scenes, static/special objects and Eye coordinates. No biome-modifier provider was used from it. |
| [Binoculars web](https://github.com/chillie-ilya/lymms-binoculars-web) | e3517488b5780133bc5c9015c0565239cb5ffe5b | Eye coordinates over fixed NG/NG+ background masks, not seed-generated terrain. Executed in a headless JavaScript VM for all 2,627 seeds. |
| [Original Binoculars Python](https://gitlab.com/realgonzogames/lymms-binoculars) | 96e233eccdb6738485cd17f0f7ad6a498501643d | Same coordinate task with unsigned Python arithmetic. Executed for all 2,627 seeds and its published overlap seed. |
| Repository [native coordinate RNG](../scripts/noita_native_rng.py), introduced by 97833b9ba0790b6ff16eaacc27361b28e814a517 | Existing source unchanged | Unsigned seeds, integer coordinates within +/-1,000,000 and bounded ordinary integer draws. No fractional APIs, complete worlds or recipes. All 27 inherited provider-vector groups rechecked without editing historical receipts. |

Noitool and Telescope are MIT-licensed. Neither checked Binoculars repository states a license in its files; those sources remain local and are not redistributed.

Fixed settings: normal mode, NG=0, PW=(0,0), all spell unlocks, no perk pickups/rerolls, no held flask, unvisited alternate shrine, cosmetic scenes enabled, October 23, 2026 at noon for calendar effects. Conditional fungal flask/gold/grass flags are retained. No NG+ or parallel-world sweep, physics, frame-dependent loot or final terrain simulation was attempted.

Two ignored Telescope adaptations respect Node Buffer offsets for PNG decoding and export/await the Mines overlay preload. The latter removes an observed IO race. A minimal canvas-buffer shim supports generation; Pillow composes the real selected tile/scene buffers. No RNG rule was changed. Runtime Node 24.19.0 lies outside Noitool's declared 22.23.4..22.x range; this adapter has explicit smoke checks, not supported-runtime certification.

## Validation and fidelity limits

[Validation](../results/eyes_as_seed_20261023/VALIDATION.json): **28/30 checks pass**. Seed-123 recipes, all 21 perk offers, ten third-shop spells, fungal transformations and biome-modifier keys match published Noitool tests. The shop test needs row-major sorting of Telescope's column-major traversal; its initial order-only mismatch remains in [preflight validation](../results/eyes_as_seed_20261023/VALIDATION_PREFLIGHT.json). A published seed-1674055821 selector at (645,77) produces wandtrap_h_06. Both Eye viewers reproduce the five overlapping positions (53296,16960) at seed 239847392, and seed-123 world replay is deterministic.

The two retained failures are Telescope's seed-1 coordinate draws at (5000,-610) and (-3694,-610). Noitool matches all ten inherited draw vectors. The repository port passes all 27 groups, including 49 draw values, eight states and six raw steps: [native controls](../results/eyes_as_seed_20261023/NATIVE_RNG_CONTROL.json).

Recipes agree between Noitool and Telescope **2,627/2,627**. Complete fungal-core sequences agree only **318/627 Eye seeds and 1,052/2,000 controls**; 1,257 disagree. Telescope and web Binoculars agree everywhere, but original Python disagrees for **242 Eye and 982 control seeds**, the high-bit seed counts. Source arithmetic uses unsigned Python versus signed JavaScript XOR. No engine-ground-truth winner was established: [coordinate receipt](../results/eyes_as_seed_20261023/BINOCULARS.json).

All 2,627 generations returned without exceptions in **759.596 seconds**. There were **12 capped pathfinding fallbacks**, all reproduced by seed zero; those regions use upstream fallback layouts and are not certified valid paths. Other seeds emitted no such warning. All 24 preview regenerations match their original biome/tile/scene/object hashes: [generation](../results/eyes_as_seed_20261023/GENERATION.json), [replay](../results/eyes_as_seed_20261023/REPLAY.json).

These are community implementations, provider tests and cross-checks, not live-engine or October 2020 validation. Missing exceptions, edge noise, player history and unsupported engine behavior remain material limits.

## Complete seed menu

Arithmetic is unsigned modulo 2^32. Aliases retain every origin but are generated once.

| Rule | Provenance entries |
| --- | ---: |
| Low/high halves of all 150 stored constants | 300 |
| Both halves of each first and last stored constant | 36 |
| Each first canonical symbol | 9 |
| IDs, ordinals 1..9, ASCII digits, nine decimal repetitions | 36 |
| Joined decimal IDs/ordinals, 012345678 and 123456789 | 2 |
| Sum/product/XOR of full, post-marker, c16-body and c1..c15-header values | 108 |
| Forward/reverse base-83 readings of those four framings | 72 |
| CRC-32/IEEE, Adler-32, FNV-1a-32, djb2 of forward/reversed digit strings, with/without printed 5 delimiters | 144 |
| Forward/reverse base-5 row-major orientation strings without delimiters | 18 |
| Individual c1..c15 values of all nine messages | 135 |
| **Total / distinct seeds** | **860 / 627** |

Canonical values are 0..82; base-5 strings concatenate the physical rows' 0..4 orientations. No digit repair or silent trigram rearrangement occurs. Zero products and repeated header/constants remain aliases. [Exact provenance](../results/eyes_as_seed_20261023/SEEDS.json), [menu accounting](../results/eyes_as_seed_20261023/MENU_RECEIPT.json).

The 2,000 unique controls use CPython Random(20261023).getrandbits(32), rejecting Eye seeds and duplicates. The ignored list is hashed. Natural Eye seeds are correlated and nonuniform; a difference from uniform seeds is not automatically designed content. No adaptive new Eye seed was added. Final provenance review corrected the last-block label from first displayed block to last stored; PHP reverses twice, restoring source block order. Numeric seed order, all860 entries and every generated output remain unchanged. The original menu is retained ignored with a checksum in [MENU_CORRECTION](../results/eyes_as_seed_20261023/MENU_CORRECTION.json).

## Statistical and reading outcomes

[ANALYSIS](../results/eyes_as_seed_20261023/ANALYSIS.json) retains 36 primary comparisons. Collision reference distributions use 999 subsets of 627 controls without replacement. Word incidence uses one-sided Fisher tests; eight distributions use two-sided Kolmogorov-Smirnov comparisons. A 36-test Bonferroni factor is reported. Reusing 2,000 controls limits tail resolution and is not 999 independent world cohorts.

- Distinct Eye seeds have **zero whole-output collisions** for first-three/all-21 perks, all-20 fungal cores, complete shops, scene inventories/placements, object outputs, Wang layouts and complete Eye-coordinate sets. The corresponding control channels also have zero collisions. Biome-modifier repetition is ordinary under controls.
- The normal coarse biome map is identical for every Eye and control seed **by construction**. The Wang/scene/loot layers vary with seed.
- Scene-count means are **3,369.40 / 3,376.50**, object-count means **726.27 / 726.13**, Eye/control respectively. All eight distribution tests have raw p=.196..976 and corrected p=1. Tile nonzero fraction, neighbour/reflection agreement and perk/fungal repeats do not stand out in these tests.
- **243 scene-type frequencies** were tested, including every rare ranked scene, with a factor of **279** including the primary menu. None survives correction; minimum raw p=.00672. Every Eye scene type occurs in controls, at least five times for the rarest: [scene comparisons](../results/eyes_as_seed_20261023/SCENE_FREQUENCIES.json).
- Ten initial-letter streams per seed use internal IDs and English labels for recipes, 21 perks, fungal source/target pairs, shop objects/spells and shop spells alone. The fixed 20-word English/Finnish clue menu yields **seven stream-word hits across six Eye seeds, versus 35 control hits**. Every hit is the isolated word **SEED**, with no readable continuation. No word test survives correction: [all Eye strings](../results/eyes_as_seed_20261023/WORD_HITS.json).
- Across-seed readings preserve source order, rule parameters and equal-seed aliases, using first recipe/perk initials. **68 groups / 408 strings** contain zero declared words. All 408 were inspected literally, including 18 long streams; no sustained passage was found. In 999 control assignments, maximum word length reaches five: [aggregate reading](../results/eyes_as_seed_20261023/CROSS_SEED.json).

The initial-letter probe is a finite clue-word screen, not exhaustive English/Finnish recognition. Individual extreme-map ranks were bounded over 627 seeds and six statistics; 2,000 controls cannot resolve a strong family-wise individual-tail claim. Extremes were visually inspected, not promoted as discoveries.

### Alchemy anomaly and explanation

Eye ordered recipe pairs collide **21** times, versus zero in uniform controls. Ordered/unordered both-recipe, AP-only and LC-only tests have nominal corrected p=.036 in the original 36-test menu. These flags are preserved.

All 21 ordered pairs are neighbouring small even/odd seeds such as 0/1, 16/17 and 50/51. Each shares both the rounded recipe PRNG state, floor(seed*0.17127+1323.5903), and shuffle seed, floor(seed/2)+12534. Equal recipes follow independently of Eye meaning.

A [separately declared post-hoc diagnostic](../results/eyes_as_seed_20261023/ALCHEMY_DIAGNOSTIC_SCOPE.json) translated all 627 seeds modulo 2^32 by the first 999 control seeds, preserving spacing. This adds **626,373 alchemy-only evaluations**, not complete generated worlds or new Eye seeds.

| Collision measure | Eye | Spacing-control mean | Range | Plus-one fraction at least Eye count |
| --- | ---: | ---: | --- | ---: |
| Ordered AP+LC | 21 | 21.441 | 17..30 | .643 |
| Unordered AP+LC | 44 | 50.768 | 42..61 | .988 |
| AP unordered | 58 | 67.964 | 53..88 | .975 |
| LC unordered | 69 | 67.454 | 54..87 | .421 |

[Exact pair states/control](../results/eyes_as_seed_20261023/ALCHEMY_SPACING_CONTROL.json). The anomaly is accounted for by seed clustering and algorithm quantization. This explanation is post-selection work, not fresh validation or a Tier 2 signal.

## Visual inspection and artifacts

The [selection](../results/eyes_as_seed_20261023/PREVIEW_SELECTION.json) has **12 fixed natural Eye seeds, eight ranked Eye candidates and four random controls**. Fixed samples cover every first stored low word, zero/one and E1's CRC; ranking covers clue fragments, rare scenes and map extremes.

All 24 were viewed in four six-map contact sheets; eight main-descent crops were viewed at original generated resolution. Ordinary caves, industrial layouts and maze-like passages appear, without self-evident readable text or a new designed arrangement. Common four-symbol sky art, fixed rooms and background silhouettes occur in controls too. These existing assets are not Eye-seed evidence. Previews omit known Eye/wall-message overlays and map-viewer custom art; they are tile/material previews, not game screenshots. Human inspection is exploratory, not complete coverage of all 627 worlds: [inspection](../results/eyes_as_seed_20261023/INSPECTION.json).

All 72 preview PNGs, four contact sheets, scene buffers, source checkouts, dependencies and bulk readouts remain ignored. [Preview hashes](../results/eyes_as_seed_20261023/PREVIEW_MANIFEST.json) and [artifact manifest](../results/eyes_as_seed_20261023/MANIFEST.json) retain sizes, hashes and regeneration commands. No rendered image or tool bulk is committed.

## Reproduction

Clone the four TOOLCHAIN.json pins under their existing generated folder names. Install esbuild@0.25.4, lodash@4.17.21 and decimal.js@10.5.0 under generated; upng-js@2.1.0 under Telescope; numpy==2.3.4, scipy==1.16.2 and Pillow==12.0.0 under generated/python_deps. No native canvas dependency is used. Do not start Noitool's distributed worker or external service.

Run separately from the repository root:

~~~text
python scripts/eyes_as_seed.py --menu --native-control
node scripts/eyes_seed_generate.mjs --prepare
node scripts/eyes_seed_generate.mjs --validate
node scripts/eyes_seed_generate.mjs --run
python scripts/eyes_seed_analyze.py --analyze
node scripts/eyes_seed_generate.mjs --alchemy-spacing
node scripts/eyes_seed_generate.mjs --render results/eyes_as_seed_20261023/PREVIEW_SELECTION.json
python scripts/eyes_seed_analyze.py --render
python scripts/eyes_seed_analyze.py --manifest
~~~

The runner's absolute October 23 time guard prevents automatic later restarts. Reproduction on another date needs new owner direction and an explicit updated stop time. The [menu](../scripts/eyes_as_seed.py), [generator](../scripts/eyes_seed_generate.mjs) and [analysis](../scripts/eyes_seed_analyze.py) supply the exact algorithms. Package records and source pins retain dependency provenance.

## Result and proposed next task

The bounded seed screen is complete. No verified decoder, readable Eye plaintext or authenticated designed seed-world message was found. This is a negative Tier 1 screen with explicit tool-fidelity and image-coverage limits; it does not exclude the general seed idea. Original-key requirements and historical receipts are unchanged. The research-map build and all11 map tests pass; syntax, all9 constant decodes,27 native-vector groups and24 replay checks pass, with the two headless-provider deviations retained. [Check receipt](../results/eyes_as_seed_20261023/CHECKS.json). Stop after the staged artifact-budget check, commit and push.

The single best proposed next task is to calibrate unsigned seed handling and fungal-shift generation against October 2020 code before treating headless map negatives as engine-level evidence. This is a proposal, not authorization to start it.
