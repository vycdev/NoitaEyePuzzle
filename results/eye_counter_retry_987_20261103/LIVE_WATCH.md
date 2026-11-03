# Owner-only Windows watch, if the static census remains open

Do not run these actions on the Mac. Use the exact executable identified by PINS.json on the owner's Windows PC, with a 32-bit debugger or a debugger that supports this 32-bit process. These are observations of the owner's game and require no edits to game values or logic.

## Exact addresses

For October retail, the preferred image base is `0x00400000`, the Game singleton **pointer slot** is VA `0x00e5371c`, RVA `0x00a5371c`, and the signed field is Game+`0xb8`.
For pinned current retail, the preferred image base is `0x00400000`, the slot is VA `0x0122374c`, RVA `0x00e2374c`, and the signed field is Game+`0xc0`.
Use the debugger's actual load base B for `noita.exe`, which may differ from the preferred base. Read a **4-byte pointer** G from `B + slot_RVA`. The field's address is **G + field_offset**, not `B + slot_RVA + field_offset`. All code addresses in the report translate as `B + (reported_VA - 0x00400000)`.

## Arm before actions

1. Verify the executable hash against PINS.json and note the exact build and module base. Start at the process entry break or attach at the main menu. Never treat a zero or stale singleton pointer as a field address.
2. Set a 4-byte **write** hardware breakpoint on the singleton pointer slot. This catches allocation, replacement and destruction. Each time G changes, remove the old field watch and arm it at the new nonzero G+offset. Constructor initialization precedes publication to the slot, so a slot watch alone does not capture that earlier write. To capture it too, break at the constructor entry (October RVA `0x001bc6d0`, current RVA `0x00235c20`), read the candidate Game address from ECX and arm ECX+offset before resuming; confirm that candidate is later published to the singleton slot. The constructor zero is already a static anchor.
3. Add G+offset as a **4-byte signed integer**, and choose “Find out what writes to this address” or the debugger's 4-byte write hardware breakpoint. Keep it enabled across menus, loading and continued play. Ensure the debugger applies it to all game threads, including threads created later. The hardware watch checks four bytes; signed interpretation is the value-display setting. A watch on a previously freed Game object is invalid.
4. On every hit, record instruction pointer as module RVA, the writing instruction, old/new signed values, register values, thread, call stack, action in progress and whether G changed. A hardware write break often stops after the store, so the old value must come from the prior recorded value or debugger history. Resume after recording. Do not modify the field.

## Ordered actions and interpretations

|Action|What a hit establishes; what silence leaves open|
|---|---|
|Start a normal unmodded new game from the menu.|Establishes writes during creation and initial world loading. Record the value before entering either parallel world, then reach the first east and west parallel-world crossings while the watches remain armed. Log the field at the placement check and the side done-byte changes before continuing to the death test. Repeat those observations after New Game+ if feasible. A positive value at a reached placement gate proves that gate suppresses placement in this observed unmodded run.|
|Die normally.|Identifies writes on the observed death path. A zero after death does not prove the value was never transiently positive.|
|Restart and start another game.|Tests reuse versus replacement of Game and reset writes; rearm after pointer replacement.|
|Reach New Game+ normally, including `BiomeMapLoad_KeepPlayer`.|Binds any hit to that observed transition; compare the independent named `NEW_GAME_PLUS_COUNT` only as separate evidence.|
|Save and quit, close the process, relaunch, then continue.|Tests persistence through a real process restart. Reattach and rearm at process entry; a watch cannot survive process termination. Record value after load as well as all captured load-time writes.|
|Finally enable one ordinary mod and start a fresh test run.|Tests whether that mod lifecycle writes this field. Mod use has a separate placement-blocking flag, so absent eyes alone does not identify the counter. Keep this test last so earlier observations are unmodded.|

Where possible, place execution breaks at the Eye signed gate (October RVA `0x001a8dc0`, current RVA `0x0021ff00`) and side-done reset functions (October RVA `0x0057ac70`, current RVA `0x0070a570`) to relate the counter value to actual checks. Optional one-byte watches on the two done bytes can show whether an attempted but suppressed placement permanently consumes that side until reset.

One captured positive write names a concrete writer and stack for static follow-up. A captured reset names the observed reset path. No writes in this finite action sequence cannot prove absence of every writer, mod path, exceptional load or custom mode, and watching the counter alone cannot prove that any particular Eye instance exists.

## Step 987 static-census update

These are execution breakpoints in the exact pinned builds. Rebase each RVA to
its actual module base B. Keep the four-byte hardware watch as the primary
observation, because the complete indirect-writer set remains UNKNOWN.

|Build|Writer VA|Writer RVA|Instruction|Expected trigger|
|---|---|---|---|---|
|october|`0x5bc846`|`0x1bc846`|mov dword ptr [esi + 0xb8], 0|Successful lazy Game creation. At the constructor store, ESI is the candidate Game address.|
|current|`0x635da6`|`0x235da6`|mov dword ptr [esi + 0xc0], 0|Successful lazy Game creation. At the constructor store, ESI is the candidate Game address.|

A normal new-game action may reuse the existing singleton; a constructor hit is
not promised for that action. The proved zero stores execute before the new
pointer is published to the global slot. At these stores, use **ESI+offset**;
ECX can already have been used for a string member call. Confirm that the
candidate object is later published as G.

For the extra current-build signed gate at VA `0x634382` / RVA `0x234382`, an
optional execution breakpoint can correlate the same field with its second
native selector. Its semantic event/name remains UNKNOWN; do not treat it as a
new cipher input or a proven counter writer.

Also include these observed actions in the ordered table above: pause and
resume; open and close the menu; reload a world by an ordinary supported game
transition, recording the exact action. Keep unmodded observations first and
mod-assisted actions last. A reset claim requires an actual captured write or
replacement/constructor sequence, not a zero read after an event.

### Possible bulk-copy contexts

The census contains generic copies and unidentified objects, not additional
proved counter writers. Do not set hundreds of unconditional execution breaks
at UNKNOWN sites. Use the G+offset hardware watch to discover an actual write,
then match its instruction RVA to WRITERS_both.json and the census.

At a named `memmove`/`memcpy` CALL site, the x86 cdecl destination, source and
length are at `[ESP]`, `[ESP+4]`, `[ESP+8]` **before** CALL. At routine entry,
shift those offsets by four for the return address. A useful conditional break
requires the destination range to overlap `[G+offset,G+offset+4)`. Secure `_s`
variants have different arguments and need their own signature.

The October Game+0x94 string-move context at VA `0x429af9` is not a proved
counter write. Under valid short-string lengths its data copy ends before
Game+0xb8, and its metadata stores also precede the counter. Record a hit and
actual destination/length if this context is investigated; do not rename the
counter from that shared helper. Current partner candidates, when identified,
are in WRITERS_both.json.

The static retry did not run this watch, launch the game, inspect saves or
change any game value. A positive write plus its action and stack would settle
a concrete path; finite silence still cannot prove absence of all writers.
