# Environmental keys, October 25, 2026

**No readable Finnish or English appeared. The puzzle remains unsolved.** The source-pinned inventory contains **973 patterns**, producing **7,630 distinct literal keys** and **11,190 distinct integer seeds**. The finite screens cover **12,538,514,070 declared settings**; 126,618 direct-integer Cessation views are outside that source grammar. No complete shared opening, complete procedure first message, seeded opening survivor, multi-message plaintext or unresolved target cap remains. This is a finite menu negative, not an exclusion of environmental keys or the cipher families.

Owner/orchestrator-authorized Tier 1. Start **2026-10-25 11:17:32 UTC**; hard deadline **14:17:32 UTC**. One agent, no delegation. Checkout base `2adb090aebf164fbc93a13587ad27cba0054ed89`. [Scope](../results/environmental_keys_20261025/SCOPE.json), [stage clocks](../results/environmental_keys_20261025/CLOCK.jsonl), [summary](../results/environmental_keys_20261025/SUMMARY.json), [first target release](../results/environmental_keys_20261025/TARGET_RELEASE.json). All nine canonical messages were already exposed; no blind or fresh held-out claim, unknown-key fitting, original-key gate credit or gate change.

## What surrounds the eye walls

The native placement trace supplies a background predicate, not a separate authored eye-room scene. Both builds select cells whose background is exactly **`data/weather_gfx/background_cave_02.png`**. That unchanged 256×256 image has 63,649 dark pixels and 1,887 light pixels, with no independently identified rune row or calendar. The preceding CPU renderer makes the eye raster itself from fixed glyphs. Final terrain/graphics adjacency is not simulated here.

The default October map has **1,500 eligible cells in 25 biome definitions**; the pinned current map has **1,517 in 33**. October's largest groups are solid wall 953, lake 233, tower solid wall 127 and clouds 66; current's are solid wall 941, deep lake 159, tower solid wall 155 and lake 74. Materials include dense/static rock, their borders, soil/sand, coal/metals, snow/ice and temple brick, depending on the selected biome. Literal Lua scene/entity links and material/edge textures are retained in [WALL_CONTEXT](../results/environmental_keys_20261025/WALL_CONTEXT.json), [material definitions/textures](../results/environmental_keys_20261025/MATERIAL_TEXTURES.json) and the compact source/reference inventories.

For the previously documented seed 1249563923, both builds give the following *initializer-cell* contexts. Each eastern/western pair shares its map cell. A different seed can choose other eligible art; these are not universally adjacent rooms.

| Messages | Map cell i,j | Biome | Authored surroundings selected by source |
| --- | --- | --- | --- |
| E1/W1 | 8,2 | `clouds.xml` | Shared cave background in the cloudscape cell; no dedicated eye-room entity |
| E2/W2 | 67,42 | `solid_wall.xml` | Dense rock and its material/edge textures |
| E3/W3 | 68,4 | `solid_wall.xml` | Dense rock and its material/edge textures |
| E4/W4 | 68,26 | `solid_wall.xml` | Dense rock and its material/edge textures |
| E5 | 36,19 | `temple_wall.xml` | Temple-wall source art; no western fifth message |

Named other-room art includes the trailer altar and demonic altar; orb-room basins, columns/frieze and material-triggered creation-rune images; temple left/main/right/top rooms and their rectangular panel grid; meditation/hourglass/buried-eye scenes; liquid-cave hole panels; pyramid inscriptions; moon backgrounds; and achievement-pillar symbols. Their presence in the survey does not establish shared individual authorship or physical adjacency to a wall. Generic UI/entity dependencies were captured for provenance but excluded from artwork-key extraction.

## Cauldron source correction and embedded artwork

The verified Cessation key is associated with the **liquid/air schedule**. This run independently binds it to the native calendar table: the January 1–30 **air=1** view is `110011110100111100101001010110`; native **void=1** bits are its complement. It is not evidence of a painted calendar. [Native association](../results/environmental_keys_20261025/NATIVE_ART_ASSOCIATION.json); [community calendar description](https://noita.wiki.gg/wiki/Cauldron_Room). The full 64-byte schedule is source context here; no additional calendar-key campaign was started.

Three complete 512×512 Cauldron PNGs were recovered from the current PE's data bytes, by the same XOR 0x2a observed in loader 0x633c90. Every PNG chunk CRC and bound is checked before offline decoding. Function 0x6342e0 calls that loader and consumes the calendar at 0x634538. The blank rear slate, foreground pillar carvings, pedestal and cauldron rim were inspected. No calendar picture or complete font-authenticated inscription was recovered.

| Role | Current PE file offset | Native address | Decoded PNG bytes | Loader call |
| --- | --- | --- | ---: | --- |
| Foreground | 0x00d54da0 | 0x1155ba0 | 315,130 | 0x63489f |
| Material map | 0x00da1cd0 | 0x11a2ad0 | 27,029 | 0x634870 |
| Background/slate | 0x00da8680 | 0x11a9480 | 169,164 | 0x6344b8 |

[NATIVE_ART](../results/environmental_keys_20261025/NATIVE_ART.json) binds source executable hashes, storage/decoded hashes, dimensions and chunks. The same raw/XOR42 PNG-signature scan finds none in the pinned October PE; this does **not** prove absence in every possible historical representation. No game or game DLL was executed, and no installed bytes were modified.

## Reusable candidate inventory

**973 base patterns /1,999 source-coordinate origins /122 contributing distinct images**, from **419 distinct selected images inspected**. The base survey contributes 969 patterns; the material addendum contributes 4. The complete numerical table, exact coordinates, palettes, scale, reading order and threshold alternatives are in [CANDIDATES.csv](../results/environmental_keys_20261025/CANDIDATES.csv) and [four material profiles](../results/environmental_keys_20261025/material_addendum/CANDIDATES.csv). Every source-coordinate origin is also retained in the tracked [October table](../results/environmental_keys_20261025/ORIGINS_october2020.csv) and [current table, including native art](../results/environmental_keys_20261025/ORIGINS_installed.csv). Extracted images and full key material stay ignored with hashes and regeneration commands.

| Extraction kind | Distinct base patterns |
| --- | ---: |
| regular-pixel-strip | 170 |
| nominated-binary-grid | 16 |
| grid-ink-counts | 18 |
| component-areas | 9 |
| altar-glyph-area | 1 |
| altar-glyph-width | 1 |
| altar-glyph-holes | 1 |
| moon-inscription-row-counts | 2 |
| moon-inscription-column-counts | 2 |
| temple-panel-ink-counts | 32 |
| temple-panel-binary | 28 |
| temple-panel-ternary | 28 |
| eye-background-profile | 479 |
| eye-background-light-counts | 2 |
| eye-background-cell-counts | 32 |
| eye-background-binary-cells | 32 |
| liquid-panel-hole-areas | 16 |
| orb-inscription-row-counts | 33 |
| orb-inscription-component-widths | 33 |
| cauldron-carving-row-counts | 12 |
| cauldron-carving-column-counts | 12 |
| cauldron-carving-centre-profile | 12 |
| cauldron-frieze-cell-counts | 1 |
| cauldron-frieze-binary-cells | 1 |

The exact extraction grammar is deliberately finite. A regular strip is a complete row/column profile shared by at least two adjacent scanlines, using two or three exact colours, at least four runs, with6–96 cells after common integer run-width scaling. Exterior *dominant-background* runs are trimmed; internal gaps remain. Every full 256-pixel cave-background row/column is additionally considered. Nominated rectangular grids include all corner/axis scans and snake alternatives, with all binary/ternary label permutations. Material profiles use that same grammar; no new image transform was introduced after base outcomes.

Representative entries make the subjective mask choices explicit:

| Candidate | Source/window | Literal measurement |
| --- | --- | --- |
| A0033 | `altar_visual.png`, x44..139, y72..75; 17 selected glyph slots | Ink areas: `7 8 8 8 8 6 8 8 8 8 7 8 9 7 8 7 7`; full raster and width/hole alternatives retained |
| A0055 | `temple/altar_background.png`, [149,44,309,92),10×3 grid | Fixed RGB-sum<60 counts, then median threshold 12: `111111000001111100000111110000`; this is an exploratory darkness reading, not an authenticated glyph translation |
| A0778 | `liquidcave/background_panel_big_01.png`, [0,0,90,70) | Blue-dominant connected-hole areas, both row and column orders; all exact values in CSV |
| A0969 | Native Cauldron foreground, [185,335,332,349),21 cells | Luminance-count median 4 view: `001111100000000111111`; the 21-cell split is a declared reading assumption |
| M0001/M0002 | `edge_temple_hor.png`, rows[0,2)/[22,24), two-pixel units | `1000010000001` / `1000000100001`, reversals of one another |
| M0003/M0004 | `edge_temple_ver.png`, matching alternate edge, and `templebrick_alt.png` | Exact 21-/32-cell ternary profiles, palettes/coordinates in the addendum table |

The available installed normal rune font was consulted by exact raster comparison. It does not authenticate a complete key for the altered compact altar row, the differently drawn orb creation alphabet, or the textured moon inscriptions. Their shapes, counts and byte/bit readings remain candidates; no guessed word or repaired alphabet was substituted. The initial altar 17-slot metric excludes its uncertain leading border-like form; the exact measured window is retained rather than claiming a complete inscription. Earlier exhaustive altered-glyph work remains historical evidence, not rerun as a new identification.

Binary/ternary sequences become exact digits and A/B(/C) strings, under all label permutations and forward/reverse readings. Count sequences use spaced decimal values, compact decimal only for single digits, and A=0 letters only within A–Z. Seed readings are explicit low/high 32-bit integers and CRC32 of exact UTF8 spellings. Raw numeric-value and ASCII/columnar deck constructions are both included. Complete source/variant origins are in the ignored key material; distinct strings, seeds, bit keys and initial decks are deduplicated. These choices do not establish an intended key derivation.

## Cipher screens and calibration

| Menu | New source-supported or declared settings | Result |
| --- | ---: | --- |
| 51 inherited literal families plus 6 CRC recipe groups; 1,807 settings per literal before source/history skips | **11,606,348** supported of 13,787,410 nominal | 0 joint complete opening sets; selected full diagnostics contain 0 complete messages |
| 2,359 magician + 2,970 classic/Elmsley banks × 4,126 new decks × 83 slots × 2 timings × 2 marker frames | **7,299,834,728** (21,987,454 bank/deck pairs before slot/timing/frame factors) | 0 complete E1/all-nine decodes; 0 caps; longest E1 prefix 17 |
| Frozen 2,268-cell seeded-deck menu: seven RNGs, 50 streams, XGAK/class/in-faro/magician rules | **24,786,536** new seed executions / **5,166,169,736** declared seed/bank settings | 0 opening survivors, caps or all-nine numeric decoders; longest first opening 19 |
| Cessation-style transfer: 21,103 distinct bit keys × 2,886 routes/maps/views | **60,903,258** | 0 complete E1/all-nine routes; longest E1 prefix 19 events; 126,618 direct-integer views unsupported |

These counts describe configurations of a finite menu, **not independent statistical trials or entire-family exclusions**. Seeded magician triple indexes and procedure action aliases are exact necessary-condition quotients. Standard/keyword-mixed plaintext labels have identical feasibility; selected distinct labelings are re-encrypted separately. Exact prior dictionary settings, the 18 historical decks/developer-key decks, and every already completed seed range/extra set are skipped and itemized. The four material profiles additionally skip all base artwork strings, bit keys, seeds and physical initial decks.

Before each target release, all 57 language-ranking groups put the natural-text plant first with one top-score spelling, followed by 4,341 new-domain source comparisons (1,080 unsupported source constructors remain unsupported). The original-key gate receives **zero** credit. Procedure controls independently compare 10,624 scalar cases and 34 positive complete configurations; every literal initial-deck construction agrees with the old source helper. Seed controls pass repeated published/source vectors and all 83-label comparisons on actual artwork-derived high/low seeds, with supplied-key full-message roundtrips. Cessation reproduces the published 482 events/456 bits/57 ASCII characters, 18,562 tiny Python roundtrips and 4,000 compiled/source comparisons per release. The historically failed H6 language scorer remains **ineligible**; no uncalibrated H6 target campaign was reopened.

[Literal calibration](../results/environmental_keys_20261025/CALIBRATION.json), [literal main](../results/environmental_keys_20261025/LITERAL_main.json), [literal extensions](../results/environmental_keys_20261025/LITERAL_extra.json), [procedure result](../results/environmental_keys_20261025/PROCEDURE_NATIVE.json), [seed trials](../results/environmental_keys_20261025/SEEDED_TRIALS.csv), [Cessation result](../results/environmental_keys_20261025/CESSATION_RESULT.json), and the separate [material addendum](../results/environmental_keys_20261025/material_addendum/SCOPE.json) retain exact coverage and source-domain/historical skips.

## Actual reading, verification and corrections

The selected 228 literal settings give 2,052 independently re-encrypted message prefixes. The 400 selected procedure settings give 703 standard/mixed label assignments and 6,327 source re-encryptions. Cessation's 400 selected settings give 3,600 independent Python prefix/stop replays. All selected prefixes/label variants, every distinct Cessation byte display and all literal contiguous segments of at least six characters were read. There is no sustained Finnish/English continuation. Isolated words inside invalid streams do not supply a plaintext. [Reading receipt](../results/environmental_keys_20261025/READING.json).

The independent source audit binds every candidate origin to an exact image hash, rereads all base regular-profile pixel bands (2,711 scanlines), and checks 16 corner/axis/snake routes on a nonsquare labelled grid. Final verification independently checks all 10 material origins and 20 pixel scanlines, all 21 frozen release pins, disjoint base/addendum key sets and receipt arithmetic. The [verification receipt](../results/environmental_keys_20261025/VERIFICATION.json) also confirms 19 inherited source files and the prior documentation text remain unchanged. No claim is made that every target trial was independently decoded a second time. Thresholds, the speculative Cauldron frieze subdivision, unresolved glyph identities, literal-only dependency resolution, unavailable historical loose fonts and unexecuted runtime world composition remain limitations.

Corrections are preserved: a numeric supplied-key control caught the inherited physical-Solitaire port's digit-count mismatch **before target input**, so the existing digit-preserving dictionary port is used; the original source is unchanged. A display-only adapter guards explicit invalid-position `None` values. The final material audit follows nested Graphics/EdgeGraphics instead of only cell opening tags; its four profiles were tested additively, without altering base receipts. An initial material-adapter source path pointed at the dictionary receipt directory; this failed before its target release, then the correct frozen RNG directory was used. The native-calendar text locator initially omitted two zero literal stores; the final byte-bound constructor audit verifies all 64. None changes a cipher rule, scorer, fitted-key gate or historical result.

## Artifacts, reproduction and boundaries

All images, source bodies, model packets, bit/literal keys, compiled programs, complete displays and caches stay under this task's ignored `generated/` directories. Large JSON inventories/protocols are preserved byte-for-byte there, with compact tracked pointers. The manifest pins their hashes/sizes and the exact search sources. No images or executables are committed. Python 3.12, existing local Pillow/NumPy/Numba and the already-local Capstone package are used; no installation or game/software/media download occurred. TEMP/TMP, pip cache and numerical caches are repository-local before research tools run. No game process, saves, private fixture, historical Eye answer, Steam login, contact, external post, unrelated-process intervention, power/event-log access or persistent settings change occurred. Authorized Git commit/push closes this task.

Recorded regeneration stages, using a fresh output/checkout and preserving the receipts, are:

```powershell
python -B scripts/environmental_keys_20261025.py scope
python -B scripts/environmental_keys_20261025.py survey
python -B scripts/environmental_keys_20261025.py expand
python -B scripts/environmental_keys_20261025.py supplement
python -B scripts/environmental_keys_20261025.py native_png
python -B scripts/environmental_keys_extract_20261025.py
python -B scripts/environmental_keys_sweep_20261025.py calibrate
python -B scripts/environmental_keys_decks_20261025.py controls
python -B scripts/environmental_keys_decks_20261025.py prepare
python -B scripts/environmental_keys_cessation_20261025.py controls
python -B scripts/environmental_keys_seeded_20261025.py controls
python -B scripts/environmental_keys_seeded_20261025.py prepare
# Run the two literal groups, procedures, Cessation and seeded targets;
# exact interpreter paths/timeouts are in RUN_*.json and TARGET_RELEASE.json.
python -B scripts/environmental_keys_inspect_20261025.py literal
python -B scripts/environmental_keys_inspect_20261025.py procedure
python -B scripts/environmental_keys_inspect_20261025.py selection
python -B scripts/environmental_keys_audit_20261025.py context
python -B scripts/environmental_keys_audit_20261025.py native_context
python -B scripts/environmental_keys_audit_20261025.py verify_inventory
python -B scripts/environmental_keys_audit_20261025.py materials
python -B scripts/environmental_keys_material_addendum_20261025.py
```

Numerical scripts need the existing task-local scientific interpreter specified in their run receipts; standard-library/image stages use the local Pillow paths in the survey script. Future replay requires new owner direction, a new deadline/output and the retained safeguards. No further search is started during this run's closeout.

**Single best next agent-only task:** Bounded def-use audit of the native Eye-suppression counter and its save/reset/New Game+ lifecycle, with an early boundedness preflight. Requires new owner/orchestrator direction; it is not started here.
