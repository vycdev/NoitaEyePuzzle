# Eye placement trace, October 25, 2026

**The native code assigns IDs by side and by a seeded search slot, rather than by depth or by a changing plaintext. IDs 0/2/4/6/8 are E1–E5; IDs 1/3/5/7 are W1–W4. Each E/W pair uses the same candidate cells in the opposite first parallel world.** This verifies an existing community observation. The resolved path changes locations and whether placement is attempted; it does not change a selected message's stored content or apply an east/west reading transform. One native integer suppression gate, its complete writers, and parts of engine lifecycle/graphics remain **UNKNOWN**.

This owner/orchestrator-authorized Tier 1 task began **2026-10-25 10:11:12 UTC**, with hard deadline **13:11:12 UTC**. The [first-hour boundedness preflight](../results/eye_placement_trace_20261025/PREFLIGHT.json) passed before 11:11:12. The initial checkout was clean, on main at `788449fcbf6e9cd7b68be0d328490e3e1bed8d0c`. One agent worked in the shared checkout; no delegation occurred. [Scope/baseline](../results/eye_placement_trace_20261025/SCOPE.json), [stage clocks](../results/eye_placement_trace_20261025/CLOCK.jsonl), [source/dependency summary](../results/eye_placement_trace_20261025/SUMMARY.json).

## Exact message-to-location table

Let **Ck = (ik,jk)** be search slot k below, not the kth distinct successful cell. A failed slot consumes its entire 1,000-attempt allowance and can leave its message absent. Different slots can select the same cell. With map width w, horizontal offset ox and vertical offset oy, define:

`east(Ck) = (512*w + 512*ik - ox + 48, 512*jk - oy + 64)`

`west(Ck) = (-512*w + 512*ik - ox + 48, 512*jk - oy + 64)`

These are the integer arguments passed to the packed-message initializer. For fractional/custom offsets, the exact double-to-float, float arithmetic and truncation sequence is in the replay script; the displayed formulas are exact for the normal integral map parameters. Both default maps are **70 × 48**; native loading sets `ox = 512*w/2`, and the indexed XML's `biome_offset_y="14"` gives `oy = 7168`. Thus normal paired x coordinates differ by **71,680**, with identical y. These are initializer coordinates; final sprite placement/extents remain outside the verified CPU boundary.

The example uses the community wiki's seed **1249563923**, the supplied default map, and open placement gates. Both pinned builds give these coordinates for that seed:

| Native ID | Repository/community name | Exact rule | Example initializer x,y | Selection within its side |
| ---: | --- | --- | --- | --- |
| 0 | E1 / east1 | east(C1) | 22064, -6080 | First east search slot |
| 1 | W1 / west1 | west(C1) | -49616, -6080 | First west search slot |
| 2 | E2 / east2 | east(C2) | 52272, 14400 | Second east search slot |
| 3 | W2 / west2 | west(C2) | -19408, 14400 | Second west search slot |
| 4 | E3 / east3 | east(C3) | 52784, -5056 | Third east search slot |
| 5 | W3 / west3 | west(C3) | -18896, -5056 | Third west search slot |
| 6 | E4 / east4 | east(C4) | 52784, 6208 | Fourth east search slot |
| 7 | W4 / west4 | west(C4) | -18896, 6208 | Fourth west search slot |
| 8 | E5 / east5 | east(C5) | 36400, 2624 | Fifth east search slot; no W5 |

All rows share the gates described below. ID selects the hardcoded packed list; it does not select another placement algorithm. [Example rows for six seeds and both builds](../results/eye_placement_trace_20261025/EXAMPLE_LOCATIONS.csv), [map/community audit and c0 values](../results/eye_placement_trace_20261025/MAP_AND_COMMUNITY.json). The repository's engine IDs and names agree with the earlier all-nine rendering audit. The [cached wiki revision 84130](https://noita.wiki.gg/wiki/Eye_Messages?oldid=84130) lists y=-6079/-5055 for the two negative-height examples, one pixel above this initializer trace. This reporting difference does not change the ID mapping or pair relation; final sprite interpretation is not proved here.

## Callers, entry trigger and lifecycle gates

Both retail PE hashes are rechecked before use: October **c3c7d0c132033a8282ef4a6106f6f53e8bbf59cb991298eb309969b126c4e965**, installed/current **808d2a0ab51ea0b46e9ad2aeb3327a4b0ce3feae04f32ba26326bf585b5779bd**. “Current” means this pinned installed build, not an assertion about all later releases. LLVM 21.1.8 and Capstone provide static disassembly; every LLVM instruction row retained in a window is rebound to PE bytes. Misaligned exploratory neighborhood starts are not used as semantic evidence.

| Role | October retail | Pinned current retail |
| --- | --- | --- |
| Placement function | 0x5a8d40 | 0x61fe80 |
| Its west call, ECX=-1 | 0x97adfe | 0xb0a72a |
| Its east call, ECX=+1 | 0x97ae9b | 0xb0a7d3 |
| Enclosing biome notification function | 0x97ac90 | 0xb0a590 |
| Poll → notification call | 0x97ac61 in 0x97ac00 | 0xb0a561 |
| Packed initializer; sole direct call to it | 0x5a7c20; 0x5a8fe9 | 0x61ed60; 0x620129 |
| West/east done bytes | 0xe43994 / 0xe43982 | 0x120740e / 0x120740d |
| Function clearing both done bytes | 0x97ac70 | 0xb0a570 |

The complete `.text` E8/E9 byte scans find exactly **two placement references per build**, confirmed at the listed call instructions; no literal address reference to either placement entry is found in any PE section. Initializer scans each find the sole listed call. This enumerates these direct/literal forms, **not every possible computed/indirect caller**. [October placement references](../results/eye_placement_trace_20261025/october_placement_REFS.json), [current references](../results/eye_placement_trace_20261025/current_placement_REFS.json), [October caller window](../results/eye_placement_trace_20261025/october_placement_callers_DISASSEMBLY.json), [current caller window](../results/eye_placement_trace_20261025/current_placement_callers_DISASSEMBLY.json).

In October, the poll compares the Game object's frame/tick field at +0 against the tracker field +0x4c, then schedules the next check at current+61. It reads the entity's x/y float fields +0x50/+0x54, queries the biome and calls the notification function only for a non-null result. Two further direct calls to the poll are confirmed at 0xa9c613 and 0xba9b93. Whole scheduler/component reachability remains UNKNOWN. The notification function rejects a biome name of length zero or the exact `_EMPTY_` string before checking side entry. October biome lookup 0x770590 wraps the x cell by map width and clamps the y cell; its special neighbor-selection branch and complete callees remain UNKNOWN.

October tests **player x < -17408** for west, otherwise **x > 17408** for east. The current code derives the threshold from `trunc(w/2)*512`: **±17920 for normal w=70**. Its player x is read at entity+0x70. Equality at either boundary does not trigger. There is no independent y threshold in this side test. The player must also pass the biome/name preconditions. Translation/message helpers are on the same notification path as the “Entered East/West” notice; their complete implementations and failure behavior remain UNKNOWN.

The native placement argument is always the literal **-1 or +1**. It is not the player's arbitrary parallel-world number. Jumping farther east with a clear flag still requests first-east-world placements. After placement returns, the caller sets its side's done byte **even if the placement function returned early or found no cells**. Further crossings do not retry while that byte stays set. The clearing functions have a literal function-pointer reference in `.rdata` (October 0xd138e4, current 0x104595c), but the registration/dispatch and full reset/load lifecycle are UNKNOWN. “Once until these flags are cleared” is supported; “exactly once per saved run under every lifecycle” is not.

## Every input in the resolved selector

| Read/input | Effect supported by code | Limit |
| --- | --- | --- |
| Side argument -1/+1 | Skip even IDs for -1; skip odd IDs for +1. Iterate the remaining IDs ascending. | No other side argument occurs in enumerated callers. |
| World seed, October global 0xe40d08/current 0x1205004 | Seeds the local candidate-cell generator after XOR with 0x0e4bc7e0. | No seed input goes into the packed-message contents. |
| Game/World/Map pointers | Game+0xc → World; World+0x48 → Map. | Normal pre-existing singleton path is modeled/inspected; allocation, exceptions and whole-engine startup are not run. |
| Map+0x50/+0x54 | Width/height for bounded random cell selection and x side offset. | Dynamic maps can change these inputs. |
| Map+0x38/+0x40 | Double coordinate offsets subtracted before float conversion. | Loader sets default width/2 and XML height offset; custom/runtime reloads can change them. |
| Map+0x68 and selected cell pointer | Fetch raw record at `j*w+i`; reject null/out-of-bounds cells. | No uniqueness/deduplication or depth sort occurs. |
| Cell record+0x20 string | Accept only exact `data/weather_gfx/background_cave_02.png`. | This is string equality, not a terrain physics or pixel-scene search. |
| World-state mod-used byte | Return immediately if true. October `[global0xe41114]+0x114`; current `[global0x1205010]+0x120`. | Both field bindings name `mods_have_been_active_during_this_run`; this includes earlier mod use, not just the current active-mod list. |
| Game integer +0xb8 / current +0xc0 | Return immediately if its signed value is **greater than zero**. | **UNKNOWN semantic name and complete writers. Do not relabel it New Game+ count or orb count.** |
| Per-side caller done byte | Prevent subsequent placement calls until reset. | Complete save/reset dispatch is UNKNOWN. |

The mod-used name is bound to the exact native field by generated field-access code in both builds; the aligned October binding is 0x509ebd..0x509eda, the current binding stores at 0x559ba1. The count gate is initialized to zero in the inspected Game constructor, but the bounded displacement/alias preflight did not identify its full writer chain. The initial literal-global-only alias heuristic missed even the known getter-based gate; adding getter entry points finds that gate, **not its meaning**. These heuristic attempts receive no absence/coverage credit. [Current field anchor](../results/eye_placement_trace_20261025/CURRENT_MOD_FLAG_ANCHOR.json), [count preflight](../results/eye_placement_trace_20261025/COUNT_GATE_ALIAS_AUDIT_WITH_GETTER.json).

**Orb count:** the registered `GameGetOrbCountThisRun` binding calls 0xa04b50. It counts a different world-state vector using offsets +0xe4/+0xe8; the resolved selector does not read that vector or call this getter. Thus there is no direct orb-count selection of ID/content here. This does not exclude an unresolved upstream effect on a gate or map.

**New Game+:** `NEW_GAME_PLUS_COUNT` is bound to separate session-number global 0xe41138 in October. The inspected Lua increments it and calls `BiomeMapLoad_KeepPlayer` with the 64×48 New Game+ map script. The placement loop does not directly read this named counter. A changed map can change eligible cells, dimensions and positions; whether the unidentified suppression integer blocks a particular New Game+ lifecycle remains UNKNOWN. The community viewer's NG+ mode alone cannot resolve this native gate.

## Seeded cell search and Lua/XML contribution

The local PRNG is reset at each side call. Convert unsigned `(world_seed XOR 0x0e4bc7e0)` to double; if it is **>=2147483647**, halve it; truncate and apply the Park–Miller step. Subsequent steps multiply by 16807 modulo 2147483647, representing a zero residue by 2147483647. Each attempt consumes two steps: `i=trunc(state*4.656612875e-10*w)`, then `j=trunc(next_state*4.656612875e-10*h)`. A selected ID gets at most 1,000 attempts; the next selected ID continues the same generator state. Skipped opposite-side IDs consume no draws. The exact scale is the stored double, not a substituted reciprocal.

Consequently corresponding east/west search slots have identical state histories and accepted cells **provided seed and map inputs are the same at both calls**. A map or seed changed between entries can break that equality. No condition rejects a cell used by an earlier message. The seed 239847392 (the XOR constant) illustrates the fixed-point/overlap behavior; controlled 1×1 maps independently verify all five east IDs can overlap. Native unsigned conversion also resolves the sign-conversion issue recorded in the older viewer comparison for this isolated path; it does not regrade its historical receipts or validate complete generated worlds.

The archive scan covers **3,898 October and 5,402 current Lua/XML members**, with 66/78 files matching the declared placement/map terms. It finds source map loading and `Topology background_image` declarations, rather than a dedicated eye-wall entity on the known native path. Normal October `magic_numbers.xml` selects the stored map image; current selects `data/scripts/biome_map.lua`, which sets 70×48 and loads that image. `_biomes_all.xml` supplies color-to-biome definitions and the 14-chunk vertical offset. The native loader at 0x76e0fa..0x76e1ad stores dimensions and computes `ox=w*.5*512`, `oy=biome_offset_y*512`; the earlier random constructor offsets are overwritten on this path. Pixel-scene files and ordinary Lua spawn helpers do not supply the nine packed arrays in the inspected path. Dynamic/computed script references remain outside the literal scan. [Source receipt](../results/eye_placement_trace_20261025/LUA_XML.json).

Decoding each default RGB map and reading the exact Topology start tags yields **1,500 eligible October cells and 1,517 current cells**, with **103 cell classifications changed** between the old map and the current community mask. The current reconstruction matches the cached original Binoculars mask at all **3,360 cells**. These are static supplied-map masks, not full game world generation. One duplicate color definition has the same eligibility in both declarations; neither declaration is silently preferred for an eligibility decision. Some unrelated later XML elements are malformed under a strict XML parser, so the audit extracts the single literal Topology start tag without repairing the rest of each document. Default image/XML load behavior and dynamic mutations are stated assumptions, with hashes and unknown colors retained in the receipt.

## Runtime content, orientation, c0 and cipher framing

The earlier [CPU render trace](TYPOGRAPHY_AND_RENDER_TRACE_20261024.md) already verifies all nine constant lists, cells and rasters. The present caller supplies **only x, y and ID** to the initializer. The ID selects a fixed list; world seed, orb count, player progress and side do not replace its stored eyes. The common parser draws the same five glyph orientations and row offsets on either side. No ID-specific mirror, gaze swap, row reversal, first-marker handling or alternative reading-direction argument is found in this resolved path. Final cache/texture/sprite/virtual graphics implementations remain UNKNOWN; this is not a complete on-screen execution proof. In particular, the submission code uses coordinate-derived cache names, so multiple IDs reaching the same coordinates do not prove that all those different rasters become visible: cache reuse, sprite overlap and precedence remain UNKNOWN.

Under the repository's triangle convention, c0 values in ID order are **50,80,36,76,63,34,27,77,33**. They are fixed by ID **as part of the authored message data**. Placement never reads or calculates c0 from coordinates, and the renderer treats its three eyes normally. The first three row-major stored eyes are not the three cells of c0. No runtime evidence establishes c0 as a coordinate, counter, seed, ordering tag or authoring nonce; an offline metadata purpose remains possible.

There is a deliberate-looking geometric pairing **E1/W1, E2/W2, E3/W3, E4/W4**, plus unpaired E5, but that pairing was already explicit in cached Binoculars. There is **no depth order**: the example's heights are plainly not monotone. Native storage IDs interleave pairs, while actual side calls generate either all east or all west entries; which side is generated first depends on player travel. Therefore the code supplies pairing and per-side search order, **not proof that plaintext should be concatenated in one global order** or that either wall should be read backwards.

The requested quick literal check uses the ID-interleaved candidate order **E1,W1,E2,W2,E3,W3,E4,W4,E5**. It discards all c0 values, carries letter/deck state across every boundary and retains every header action. It tests the original **2,359 magician banks ×18 literal decks ×83 read slots ×2 timings ×2 initial frames =14,097,384 settings**. The two frames are no initial cut or one initial E1-c0 left cut; there are no interior marker cuts or resets. No additional orders, keys, scorers or fitted parameters are searched.

**Result: zero complete joined streams, zero caps; longest compatible prefix 14 observations, below the first boundary at 98.** All settings stop in E1, as the prior E1 necessity already predicted. This is a requested framing replay with **zero new independent negative coverage**, not a second cipher-family exclusion. A separate supplied 135-symbol control crosses two panel boundaries; all 332 native configurations agree with the old exhaustive Python decoder, and a reset changes the second panel. [Declared framing](../results/eye_placement_trace_20261025/CARRIED_PROTOCOL.json), [controls](../results/eye_placement_trace_20261025/CARRIED_CONTROLS.json), [result](../results/eye_placement_trace_20261025/CARRIED_RESULT.json). No readable continuation, unknown-key fit or original-key gate credit/change occurred.

## Verification, artifacts and reproduction

Unicorn executes only isolated placement, RNG and string-equality instructions against synthetic memory. The pre-existing singleton getter has an explicit inspected contract; the initializer is a recording/stop boundary. Unknown executed targets fail closed. The **94 synthetic controls** match an independent integer/float model over **11,299,442 instruction events**, including null/wrong/prefix-only/empty background strings, signed suppression values, high-bit seeds, no eligible cells, empty width and permitted overlaps. There are **64 paired-rank checks**. A further **28** supplied-default-map/fractional-offset cases pass, including the exact PRNG halving boundary. Each emulation invocation has a 15-second/3,000,000-instruction cap and the overall UTC guard. [Native controls](../results/eye_placement_trace_20261025/EMULATION.json). These are mechanism controls, not unknown-original-key recovery or blind trials.

Public Capstone 5.0.9 and Unicorn 2.1.4 were installed only into this task's ignored local venv. **Filesystem restriction exception:** the initial `python -B -m venv` bootstrap preceded the process-local TEMP/TMP redirection. Python 3.12 ensurepip uses a TemporaryDirectory and writes its wheel there; the inherited TEMP/TMP were `C:\Users\Vycto\AppData\Local\Temp`, outside the two authorized write roots. Thus transient bootstrap temporary writes occurred outside the permitted roots. This was a setup mistake, disclosed to the user; no manual inspection, alteration or cleanup of those temporary files followed. Subsequent pip installation used the repository-local temporary directory and `--no-cache-dir`, and the research outputs are repository-local. No global package installation occurred. This run cannot claim perfect compliance with the write-root restriction.

Python research commands use `-B`. No game executable/DLL was launched or loaded into the host process. No private fixture, historical answer, saves, Steam login, login-dependent download, contact, external posting, power/event-log audit, other-process changes or persistent system/tool/power changes occurred. Game files were read only. Historical inputs, sources and receipts remain unchanged. Native executable bytes, disassembly, package files, full source bodies and generated wires remain ignored with sizes/hashes in the [manifest](../results/eye_placement_trace_20261025/MANIFEST.json). Twelve additional [float-conversion controls](../results/eye_placement_trace_20261025/FLOAT_CONVERSION_CONTROLS.json) pass after making the model's final x+48 binary32 rounding explicit; they include large fractional offsets that expose this distinction.

The four new scripts are the regeneration source. Initial commands were `python -B scripts/eye_placement_trace_20261025.py scope`, its `refs`/`disasm` commands recorded in individual receipts, and calls to its `lua_xml`, `preflight`, `neighborhoods`, `fields`, `displacement_scan` and `alias_count_audit` functions. The new venv runs `scripts/eye_placement_emulate_20261025.py` and `scripts/eye_placement_compare_20261025.py`; ordinary Python runs `scripts/eye_placement_literal_20261025.py`. For a future authorized replay, set a fresh repository-local OUT/GEN and that run's explicit UTC deadline in the imported trace module before invoking producers; they refuse receipt overwrite. Original timing and baseline receipts are descriptive, not byte-identical replay targets. No automatic research continuation is authorized by these instructions.

Required closeout checks and exact preservation results are in [VERIFICATION.json](../results/eye_placement_trace_20261025/VERIFICATION.json). The puzzle remains unsolved; no Tier 2 promotion or new research-map node follows from a confirmed placement mechanism.

**NEXT:** Resolve the native Game+0xb8/current+0xc0 suppression counter and its save/reset/New Game+ lifecycle with a bounded def-use audit, keeping unresolved branches UNKNOWN and using no game execution. This requires new owner/orchestrator direction; it is not started as a second task here.
