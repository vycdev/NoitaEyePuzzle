# Eye placement-counter static retry, November 3, 2026

**Both independent Capstone censuses pass their controls. Each retail build has one proved direct scalar writer: constructor zeroing, at October `0x5bc846` and current `0x635da6`. Complete writer identity and ordinary-run lifecycle remain UNKNOWN.** The scan retains **462 October /993 current UNKNOWN field-displacement accesses**, including **148/517 possible scalar writers**, plus **1,025/1,067 range/copy candidates**. These candidates include other objects; they are not all Game writes. No Eye message was extracted or decoded, no cipher experiment ran, and no game or whole-program emulator ran. The updated [owner-only Windows watch](../results/eye_counter_retry_987_20261103/LIVE_WATCH.md) is still needed to establish an actual runtime nonzero writer or reset path.

This is step **987**, lane 1, owner retry **new1348**. The owner explicitly reopened the previously retired counter task and authorized static use of the supplied game copies. The conservative start is **2026-11-03 21:18:00 UTC**, with a **12,600-second measured awake cap**. The Mac is specified not to sleep; monotonic timing is used without inspecting power or event logs. [Clocks](../results/eye_counter_retry_987_20261103/CLOCK.jsonl), [scope](../results/eye_counter_retry_987_20261103/SCOPE.json).

## Inputs and setup

All **five game-file pins** and **ten reused tool checks** matched. The three executable work copies are under this run's ignored generated directory. Ghidra **12.2**, portable Temurin **25**, the locally built ARM decompiler, pefile, Capstone and LIEF were reused; no download or package installation was needed. The shell did not provide `python`, so actual Python work uses `/Users/vycdev/eyeloop/venv/bin/python -B`. Setup finished at **79.35 awake seconds**, inside the fifteen-minute allowance. [Pins](../results/eye_counter_retry_987_20261103/PINS.json), [toolchain](../results/eye_counter_retry_987_20261103/TOOLCHAIN.json).

The earlier step 983 receipts and scripts remain unchanged. The current owner recovery rule, **98% plus proved ciphertext equivalence**, is unchanged and was not invoked: this task does no fitted puzzle recovery.

## Code discovery and independent census

| Virtual `.text` measurement | October retail | Current retail |
|---|---:|---:|
| Declared bytes | 9,243,790 | 11,558,430 |
| Linear sweep bytes | 9,243,694 | 11,558,286 |
| Recursive-descent bytes | 8,913,178 | 11,195,874 |
| Overlap | 8,913,177 | 11,195,873 |
| Linear-only bytes /regions | 330,517 /39,623 | 362,413 /43,550 |
| Recursive-only bytes | 1 | 1 |
| Uncovered bytes | 95 | 143 |
| Linear instruction candidates | 2,933,863 | 3,508,155 |
| Recursive instruction starts | 2,609,800 | 3,159,684 |
| Function-entry candidates | 68,300 | 87,505 |

Recursive discovery starts from entry, every decoded direct call/jump target, relocation pointers into code and available export/exception roots. The standard exception directory is empty in both 32-bit PEs. There are **65,101/95,659 distinct relocation-pointer roots**. The **370/482 file-alignment tail bytes are all zero** and are measured separately from the declared virtual extent.

Root-source reachability is also measured separately:

| Root source; overlapping sets | October bytes | Current bytes |
|---|---:|---:|
| Entry | 253,999 | 320,439 |
| Direct-target roots | 7,315,348 | 8,858,642 |
| Relocation-pointer roots | 8,860,264 | 11,129,403 |
| Exports | 252,518 | 318,958 |
| Exception roots | 0 | 0 |

Every linear-only region is listed as a delta/length pair in [CODE_COVERAGE.json](../results/eye_counter_retry_987_20261103/CODE_COVERAGE.json). The direct-target root set includes targets found by the sweep, so the discovery methods are complementary. Covered bytes and candidate entries do not certify that every decoded row is reachable code. Function owners initially use entry-candidate intervals; Ghidra checks boundaries separately.

| Field-displacement census | October `+0xb8` | Current `+0xc0` |
|---|---:|---:|
| Access candidates, including address-only LEA | 947 | 3,420 |
| GAME | 2 | 3 |
| NOT_GAME | 483 | 2,424 |
| UNKNOWN | 462 | 993 |
| Proved direct scalar writers | 1 | 1 |
| UNKNOWN possible scalar writers | 148 | 517 |
| Range/copy candidates | 1,025 | 1,067 |

The scanner includes every memory operand with the specified displacement, any width, and all singleton accesses/getter calls. Backward def-use handles copies, adjustments, pushes/pops and frame-local spills. A CFG join companion requires agreement across incoming paths. An initial source pass plus two interprocedural rounds propagates Game argument contexts and returns. Context seeds identify possible Game uses of generic helpers; they do not establish an exclusive callee type.

The range pass includes whole-program named imported memory routines and their direct thunks, `rep` stores/copies, wide stores starting below the field, and compiler store neighborhoods crossing it. Unknown destinations and counts stay explicit. Unrecognized computed aliases, data-driven serializers and indirect calls prevent a complete C++ points-to or writer-absence proof.

Every candidate retains address, candidate function, operation, width/value where known, class and evidence. [October census](../results/eye_counter_retry_987_20261103/CENSUS_october.json), [current census](../results/eye_counter_retry_987_20261103/CENSUS_current.json), [writer and partner index](../results/eye_counter_retry_987_20261103/WRITERS_both.json). Compact tables are lossless and decoded by `common.unpack_records` /`load_census`; [PACKING.json](../results/eye_counter_retry_987_20261103/PACKING.json) records exact round trips. Zero UNKNOWN rows were dropped.

### Required controls and corrections

All **16 synthetic cases per build** pass, including the inherited nine, the planted spilled-getter mutant, branch joins, push/pop copies, ESP locals and supplied Game argument contexts. Both censuses independently find the known constructor zero and signed test as GAME. They recover all four direct done-byte stores per build:

| Store | October VA | Current VA |
|---|---|---|
| West zero | `0x97ac70` | `0xb0a570` |
| East zero | `0x97ac77` | `0xb0a577` |
| West one | `0x97ae03` | `0xb0a72f` |
| East one | `0x97aea0` | `0xb0a7d8` |

One added join control initially failed: a textual last assignment could be bypassed by a branch. One correction made CFG agreement authoritative; all controls and the census were rerun. A separate Lua cross-check caught cached imported function pointers; one parser correction and full replay passed all four independently known Lua pairs. Failed packets and earlier outputs remain ignored and pinned. [Controls](../results/eye_counter_retry_987_20261103/CONTROLS.json), [join correction](../results/eye_counter_retry_987_20261103/CONTROL_CORRECTION.json), [short excerpts and Lua checks](../results/eye_counter_retry_987_20261103/EXCERPTS.json).

## Ghidra phase checkpoints and reconciliation

The fresh import used `-noanalysis` and saved in **28.7 seconds**. Each analyzer group then ran in its own saved-project invocation, with other analyzers disabled, one analysis CPU, serial GC and one Stack analyzer worker.

| Phase | Result |
|---|---|
| Windows x86 PE RTTI only | Finished; **164.217 analyzer seconds**, **15,897 functions**; one ambiguous-vtable location and four failed disassembly sites reported. |
| Disassembly, function starts and call fixups | Finished; **90 analyzer seconds**, **31,981 functions**. |
| Data references and Stack | Finished; **217 analyzer seconds**, **31,981 functions**. |
| Decompiler Parameter ID only | **TIMEOUT** at **990.113 seconds** including the outer allowance; no phase checkpoint. Its own process group was stopped. No parameter-phase completion or partial results are credited. |
| Recovery checkpoint, no analysis | Opened/saved successfully in **31.3 seconds**, retaining **31,981 functions**. |
| Targeted review | All **1,028 function requests** processed: **1,025 full decompilations plus 3 normalized outputs** after bounded retries; saved project has **31,983 functions**. Two candidate boundaries required guided creation. |

The October Ghidra window ran from **21:29:16 to 22:41:31 UTC**, within ninety minutes. No default whole-program analysis was rerun. The observational Game layout seeds the known singleton/getter/constructor; it is not a recovered RTTI name. The constructor automatic parameter rejected a direct type edit, which is logged. The Game object's RTTI class name, vtable and destructor remain **UNKNOWN**.

All **1,489 GAME/UNKNOWN field/range sites** receive a reconciliation disposition. Both known Game-field origins agree. There is **one class-context disagreement**, **three function-boundary disagreements**, and **122 sites without a matching high-level memory operation**, including optimized/address-only cases. **1,486 joint UNKNOWN classifications are not independent confirmation of a type.** Independent Sleigh byte decodes match every candidate; four are explicitly **pseudo-only** outside Ghidra's recognized listing, with reachability still UNKNOWN. [Phases](../results/eye_counter_retry_987_20261103/GHIDRA_PHASES.json), [reconciliation](../results/eye_counter_retry_987_20261103/RECONCILE.json), [raw checks](../results/eye_counter_retry_987_20261103/GHIDRA_RAW_CHECKS.json).

The disagreement at **`0x429af9`** is a generic string-move helper with a call-site-derived **Game+0x94** context. Its size depends on the source string; standalone Ghidra SSA retains the untyped formal. With valid short-string lengths, at most sixteen bytes are copied, versus thirty-six bytes to Game+0xb8; its metadata stores also precede the counter. The candidate remains listed and earns no counter-writer credit.

## Developer build, Lua and lifecycle

The developer constructor has a unique identical store neighborhood: entry **`0x5e37d0`**, zero **`0x5e3946`**. Two byte-shape-identical getter aliases, **`0x437d00` /`0x439300`**, share slot **`0x109c8e0`**. The first matching pass treated the aliases as ambiguous and included `FS:[0]`; the corrected pass excludes the exception-frame slot and retains both valid aliases. **56 relevant labels** were searched; no label or setter is bound to the observed field. Matching Lua names are linked to retail functions where available. [Developer comparison](../results/eye_counter_retry_987_20261103/DEVELOPER.json).

RTTI independently identifies the done-reset tables as **`GameLogSystem`**, with **22 virtual slots** and the reset at **slot 2 /byte offset 8**. October vtable **`0xd138dc`** points to **`0x97ac70`**; current **`0x1045954`** points to **`0xb0a570`**. This identifies the reset class and slot; its complete dispatch to new game/death/restart/load events remains UNKNOWN. [Reset table proof](../results/eye_counter_retry_987_20261103/RESET_TABLES.json).

Literal `lua_pushcclosure` → `lua_setfield` sequences recover **255 October /375 current proved Lua global bindings**, with unresolved alternatives retained. Cached API registers and Lua-state preservation are checked. Four October pairs independently match Ghidra, including **`BiomeMapLoad_KeepPlayer → 0x6d4640`** and **`SessionNumbersGetValue/SetValue → 0x6dede0/0x6defc0`**. Lua/XML matching the requested native bindings was scanned: **382 October /654 current source files** contain literal calls. Full matching bodies are ignored and pinned; file hashes, line/name records and short New Game+ excerpts are committed. Literal syntax does not prove invocation in a particular run. [Bindings and sources](../results/eye_counter_retry_987_20261103/LUA_BINDINGS.json).

All **1,174/1,585 scalar/range records** have direct caller and literal function-pointer records, covering **840/1,206 candidate functions**. Bounded reverse paths run to exact Lua bindings or nearby lifecycle strings; proximity is explicitly a candidate label. Every UNKNOWN is retained. Some Lua entries can reach the constructor if the singleton is absent; that conditional creation is not an event-specific reset. [Lifecycle claims and graph index](../results/eye_counter_retry_987_20261103/LIFECYCLE.json).

## Plain-English conclusions

| Label | Claim |
|---|---|
| **PROVED** | Successful lazy Game creation writes **zero** before pointer publication. The existing-instance getter itself does not reset the word. |
| **PROVED** | The placement guard treats the word as signed and returns for **greater than zero**. Zero and negative values pass this guard. |
| **PROVED** | After a side-placement call returns, its caller sets the side-done byte even after an early suppression return. The guard precedes the message loop and suppresses that whole attempt. |
| **PROVED** | October **`NEW_GAME_PLUS_COUNT`** names the separate static global **`0xe41138`**: the name branch at **`0x5bc321`** leads to the value store at **`0x5bc338`**. This does not name Game+0xb8 or exclude an unresolved later dependency. |
| **UNKNOWN** | What non-constructor paths set the Game word, their values, and its semantic source name. |
| **UNKNOWN** | Whether new game, death, restart, New Game+, mod init, save/load, world reload, pause or menu resets/reuses/reconstructs this Game state. |
| **UNKNOWN** | Whether an ordinary unmodded run reaches an Eye guard with a positive word. No ordinary-run counter-based absence mechanism is proved. |
| **UNKNOWN** | Whether all nine Eye instances coexist in each ordinary run. A transient positive word could conditionally suppress a side attempt, but its ordinary reachability is unproved. |

The authored nine-message corpus gains no reason here to drop, reorder or replace a message. The gate changes placement attempts; it supplies no alternate stored text. Earlier placement-search failures and the separate mod-used flag are distinct known conditions. No cipher SIGNAL, recovery-gate credit or Tier 2 promotion follows from this static audit.

## Preservation and closeout

Executables, archives, Ghidra projects, full C/p-code outputs and extracted source bodies remain ignored. Only compact receipts and short excerpts are committed. Lossless table round trips preserve candidate rows; full outputs and final source are pinned in the manifest. Historical receipts and pinned tools are preserved.

Two scheduling/setup exceptions are recorded: the first short synthetic-only control replay briefly overlapped discovery, and a bootstrap Python import created an owned ignored script cache that was relocated under generated storage. All credited controls were replayed serially. Later analysis jobs were serialized; unfinished own graph helpers were interrupted and restarted with indexed lookups. The sandbox denied `taskpolicy`/`nice` overrides and process enumeration; inherited scheduling remained, and no system setting or unrelated process was changed. The known own tool session supplied interruption. [Scheduling record](../results/eye_counter_retry_987_20261103/SCHEDULING.json).

No private fixture or historical puzzle-answer file was read, hashed or searched; no save, Steam login, game execution, external research post, power/event log or persistent system change occurred. Git synchronization and the requested push are the authorized repository closeout. Pending lane 984/986 ledger rows are folded without opening their protected research products. Map tests, staged artifact-budget results and final timing are recorded in the closeout verification receipt.

**NEXT:** Build a passive WinDbg logging script with singleton rebinding and verified field-write breakpoints for the owner's separate Windows watch.
