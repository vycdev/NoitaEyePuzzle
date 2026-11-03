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
