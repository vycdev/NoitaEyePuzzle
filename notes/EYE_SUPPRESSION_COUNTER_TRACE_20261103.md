# Eye suppression counter: static pilot stopped, November 3, 2026

**The whole-program trace did not pass its required pilot.** Ghidra's full October analysis produced **no anchor exports before the 45-minute cutoff**. The controller stopped its own job, and the task's gate then prohibited the October/current censuses. Constructor zeroing and the signed placement gate were independently checked at their already-known addresses. **The complete writer count, semantic name and ordinary-run lifecycle remain UNKNOWN.** Exact owner-only Windows instructions are in [LIVE_WATCH.md](../results/eye_counter_trace_20261103/LIVE_WATCH.md).

This is an incomplete static investigation caused by the **Stage 1 time limit and its dependent-stage stop rule**, not an exclusion of a game behavior or a cipher result. No Eye ciphertext was extracted or decoded, no game or emulator ran, and nothing readable was recovered.

## Authorization, clocks and toolchain

The owner/orchestrator explicitly reopened the retired counter task for step 983, lane 1. The [October placement trace](EYE_PLACEMENT_TRACE_20261025.md) and [bounded counter audit](ANOMALY_SCAN_20261025.md#part2-native-suppression-integer--unknown-retired-from-next) remain preserved. No AGENTS.md section was added. One analysis worker was used, with no delegation. [Scope](../results/eye_counter_trace_20261103/SCOPE.json).

The conservative start was **2026-11-03 19:03:50 UTC**. Portable setup finished at **19:21:24 UTC**, about **1,054.45 measured awake seconds**, within its 40-minute allowance. The fresh pilot started at **19:21:24.617 UTC** and stopped at **20:06:25.044 UTC**: **2,700.416 measured awake seconds including launch and shutdown**, against a requested 2,700-second outer limit. The 0.416-second excess is controller/scheduler/shutdown overhead. Stage 5 receipts were ready at **20:10:48 UTC**, about **4,018.88 awake seconds** from the conservative start. Closeout remains within the same four-hour cap. Raw monotonic clocks and the conservative-origin calculation are retained in [CLOCK.jsonl](../results/eye_counter_trace_20261103/CLOCK.jsonl) and [CLOCK_META.json](../results/eye_counter_trace_20261103/CLOCK_META.json). This Mac is specified never to sleep; no power or event logs were accessed.

All **five supplied files** were hashed. Both retail pins match the historical executables, and all three copied executables were separately hash-checked against their owner-source copies. Developer-build and WAK hashes are in [PINS.json](../results/eye_counter_trace_20261103/PINS.json). Originals were read-only inputs.

The official latest release resolved to **Ghidra 12.2**, zip SHA-256 `2c2cd776db3c1f6a097ba418922378ac3649cadd5e844a6f5f088ae628a7be67`. Requested portable **Temurin 21.0.13+9** was verified against both its checksum text and release digest. Ghidra 12.2 requires Java 25, so portable **Temurin 25.0.5+8** was also downloaded and verified against its official digest. Primary sources: [Ghidra release](https://github.com/NationalSecurityAgency/ghidra/releases/tag/Ghidra_12.2_build), [official requirements](https://github.com/NationalSecurityAgency/ghidra/blob/Ghidra_12.2_build/GhidraDocs/GettingStarted.md), [Temurin 21](https://github.com/adoptium/temurin21-binaries/releases/tag/jdk-21.0.13%2B9), [Temurin 25](https://github.com/adoptium/temurin25-binaries/releases/tag/jdk-25.0.5%2B8).

The release lacks a macOS ARM native decompiler. An initial import exposed that omission; its own executor session was interrupted. The verified bundled source was then compiled with Apple Clang 21 and `make -j1`, ARM64, `-O2`. The resulting **3,324,216-byte** native decompiler has SHA-256 `742f8839c69b405a2bc82ee29a6a54220035ec0d4de369f0f27217635ed4f78e`. This setup repair occurred before the fresh pilot and is not an anchor success. No Homebrew, system Java or global installation was used. Python 3.12.15, pefile 2024.8.26, Capstone 5.0.9 and LIEF 1.0.0 were used from the authorized private venv. [Versions, hashes and native build command](../results/eye_counter_trace_20261103/TOOLCHAIN.json).

## Pilot failure and exact limits

The fresh headless command enabled **Windows x86 PE RTTI Analyzer** and **Decompiler Parameter ID**, with `-max-cpu 1`, an 8 GB heap, one active processor and serial garbage collection. It requested `-analysisTimeoutPerFile 2400`. RTTI/type-descriptor and Windows type-archive messages appeared, but automatic analysis never reached the export script before the outer cutoff. There was **no completed analyzer timing report, no exported function index, and no Ghidra anchor file**. The precise cause of the overrun is UNKNOWN; the logs do not establish which analyzer occupied the final interval.

Consequently **0 of 6 required Ghidra anchor groups were exported or verified**: placement/signed gate, singleton getter, constructor zero, west done-byte writer set, east done-byte writer set, and the New Game+ name-to-global binding. This says nothing adverse about those known code paths. It means this method did not establish the pilot within its allowed budget. The permitted settings correction after an anchor miss could not be performed inside the window: no first anchor results arrived before it expired. [PILOT_ANCHORS.json](../results/eye_counter_trace_20261103/PILOT_ANCHORS.json).

The controller terminated only its own process group and returned **124**. Its original failed project lock was free while the fresh project was active; after shutdown both own project locks were free. This checks project-lock release without an inventory of other jobs. The whole-program displacement scanner and typed SSA prototype were prepared, and all four Java sources compile, but **neither census method ran**. Prepared source is not method validation.

**Stages 2 and 3 were not entered**, as required after the failed pilot. This includes all-access reconciliation, adjusted pointers, copies, serializers, lifecycle entry paths, Lua registration tables, configuration keys, developer-build function matching and the independent current-build census. No UNKNOWN bases were silently discarded: their count is **not censused**, not zero. Neither WAK was unpacked. [October status](../results/eye_counter_trace_20261103/WRITERS_october.json), [current status](../results/eye_counter_trace_20261103/WRITERS_current.json), [Lua/dev status](../results/eye_counter_trace_20261103/LUA_BINDINGS_REACHING.json).

## Stage 5: known code and exact watch addresses

These are targeted replays of known sites, not discoveries from a whole-program census. PE headers agree between pefile and LIEF, and copied-file hashes bind these checks to the pins. [Short byte-bound excerpts](../results/eye_counter_trace_20261103/KNOWN_ANCHOR_REPLAY.json).

| Item | October retail VA | Pinned current retail VA |
|---|---|---|
| Preferred module base | `0x00400000` | `0x00400000` |
| Game singleton pointer slot | `0x00e5371c` | `0x0122374c` |
| Pointer-slot RVA | `0x00a5371c` | `0x00e2374c` |
| Getter | `0x4371e0` | `0x439bb0` |
| Constructor | `0x5bc6d0` | `0x635c20` |
| Allocation requested by getter | `0x198` = 408 bytes | `0x1a0` = 416 bytes |
| Signed field offset | `+0xb8` | `+0xc0` |
| **Known zero writer** | **`0x5bc846`** | **`0x635da6`** |
| Eye placement function | `0x5a8d40` | `0x61fe80` |
| Signed positive test | `0x5a8dc0` | `0x61ff00` |
| Side-done reset function | `0x97ac70` | `0xb0a570` |
| West/east set-to-one stores | `0x97ae03` / `0x97aea0` | `0xb0a72f` / `0xb0a7d8` |

Thus there is **one known zero writer per build**; the **complete writer counts remain UNKNOWN**. Constructor allocation proves zero initialization on the lazy-singleton creation path. It does not prove that starting another run, dying or loading a save reconstructs that singleton. Destructor, RTTI class name, vtable, base classes and other this-adjustments were not recovered. [GAME_TYPE.json](../results/eye_counter_trace_20261103/GAME_TYPE.json).

All **9 synthetic register-def-use controls**, **4 targeted field/gate byte checks**, **8 known done-byte store checks**, and **2 independent PE-header comparisons** pass. The done-byte checks cover reset and set sites for both fields in both builds, but they did not test whether a whole-program census finds those sets. They earn **no pilot/census credit**. [CONTROLS.json](../results/eye_counter_trace_20261103/CONTROLS.json).

For a real loaded module base **B**, read the **4-byte pointer G** at `B + pointer_slot_RVA`, then watch the **four bytes at G + field_offset**, displayed as a signed integer. Adding the field offset directly to the slot address is incorrect. [LIVE_WATCH.md](../results/eye_counter_trace_20261103/LIVE_WATCH.md) gives exact startup/constructor handling, pointer replacement and all-thread watches, then the ordered unmodded new game, parallel-world crossing, death, restart, New Game+, save/quit/continue and final mod actions. It explains what each hit proves and why finite silence cannot certify absence of writers. No live watch was performed here.

## Semantics and the nine-message assumption

| Label | Claim and practical meaning |
|---|---|
| **PROVED** | On the known getter/constructor path, the field starts at zero. |
| **PROVED** | The placement check reads a signed 32-bit value and returns when it is **greater than zero**. Zero and negative values pass this particular check. |
| **UNKNOWN** | Which other paths set the field, their values, and resets on new game, death, restart, New Game+, mods, save/load, world reload, pause or menu. |
| **UNKNOWN** | Whether an ordinary unmodded run can reach the placement check with a positive value. This run establishes no normal-run absence mechanism. |
| **PROVED, conditional** | In the previously verified selector/caller, a positive value suppresses the whole side's placement call; the caller still sets its side-done byte after the early return. The gate precedes the message loop and does not choose a replacement message. Complete flag-reset dispatch remains unknown. |
| **UNKNOWN** | Whether all nine Eyes coexist in every ordinary run, or which lifecycle paths can make their presence vary. |

The historical `NEW_GAME_PLUS_COUNT` binding names the separate October session global `0xe41138`. It does not name this Game field, and a possible later dependency remains unresolved. That binding was not freshly reproduced by Ghidra in this failed pilot.

The published nine-message corpus still has no new counter-derived reason to change its contents or order. The known gate controls placement attempts, and the earlier pinned selector trace found fixed stored messages by ID. This audit supplies no alternate ciphertext or decoder input. It also supplies no guarantee that every normal run presents all nine at once. [LIFECYCLE.json](../results/eye_counter_trace_20261103/LIFECYCLE.json).

## Preservation and closeout

Executables, archives, native binaries, projects, caches and full logs remain ignored. Only short relevant function excerpts and compact receipts are committed. JVM settings and later compiler/package temporary paths were directed into repository generated storage. The earliest Java/compiler smoke commands inherited the terminal's temporary-directory setting; no outside temporary content was inspected or cleaned. Historical receipts and the 98%-plus-equivalence recovery gate remain unchanged. No private fixture, historical puzzle answer, save, Steam account, game execution, external research post, unrelated-process intervention, power/event-log audit or persistent system-setting change occurred. The requested Git publication is the only research publication action.

Closeout validation: all **7 Python sources parse**, all **4 Java sources compile**, all stated targeted controls pass, and **11/11 research-map tests pass**. The staged artifact check passed with **18 result files /51,525 new bytes** at its first check; no binary or archive was staged.

**NEXT:** Diagnose the Ghidra auto-analysis overrun with phase checkpoints before another whole-program census, under a fresh owner/orchestrator window.
