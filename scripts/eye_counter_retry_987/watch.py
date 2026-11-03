"""Refresh the owner-only Windows instructions; never performs a live watch."""
import json
from common import *
def main():
 clock('stage5_watch_start');base=(OLD/'LIVE_WATCH.md').read_text();rows=[]
 for build,cfg in BUILDS.items():
  c=load_census(build)
  for r in c['accesses']:
   if r['base_class']=='GAME' and r['kind'] in ('WRITE','ZERO','INC','DEC') and r.get('effective_Game_offset')==hex(cfg['field']):
    address=int(r['address'],16);trigger='Successful lazy Game creation. At the constructor store, ESI is the candidate Game address.' if int(r['function'],16)==cfg['ctor'] else 'Entry action UNKNOWN; use the saved direct caller and function-pointer paths to correlate an observed hit.';rows.append('|'+build+'|`'+r['address']+'`|`'+hex(address-0x400000)+'`|'+r['asm']+'|'+trigger+'|')
  for r in c['range_copy_candidates']:
   if r['base_class']=='GAME' and r.get('covers_field') is True:
    address=int(r['address'],16);rows.append('|'+build+'|`'+r['address']+'`|`'+hex(address-0x400000)+'`|'+r['asm']+'|Game destination range overlaps the field in the supplied call context; exact entry action and values UNKNOWN. Log destination, length and stack before the copy.|')
 addition='''
## Step 987 static-census update

These are execution breakpoints in the exact pinned builds. Rebase each RVA to
its actual module base B. Keep the four-byte hardware watch as the primary
observation, because the complete indirect-writer set remains UNKNOWN.

|Build|Writer VA|Writer RVA|Instruction|Expected trigger|
|---|---|---|---|---|
'''+ '\n'.join(rows)+'''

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
'''
 (OUT/'LIVE_WATCH.md').write_text(base+addition);clock('stage5_watch_complete',proved_writer_breakpoints=len(rows))
if __name__=='__main__':main()
