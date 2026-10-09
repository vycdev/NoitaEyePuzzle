# May presence result: UNDETERMINED

The complete archive comparison and the frozen native structural search finished.
Neither identifies May message data. No additional download or login was needed.
The result does not establish an introduction date or prove absence in May.

## Complete archive comparison

The pinned May archive has 10,609 entries; October has 12,144. Every indexed
member was compared by path, size and SHA-256: 9,289 identical, 1,112 different,
1,743 October-only, 208 May-only (12,352 union paths). The complete 4,595,906-byte
inventory is ignored; INDEX.json commits its hash and summary. Archive hashes
and the exact script/specification are bound in FROZEN.json.

There are 80 broad filename candidates, with May status recorded for each:
35 identical, 4 different, 41 October-only. Of 4,057 later text members searched,
60 mention background_cave_02; none contains the five other frozen Eye-facing
literal terms. These finite literal searches do not establish global absence.

The established October message path is native: placement at 0x5a8d40 calls
the packed-message initializer 0x5a7c20; rendering at 0x5a7b20 uses the glyph
builder 0x5a7740 and parser 0x5a79b0. Its five 11x7 glyphs are built in code.
No dedicated external message entity, glyph sprite, or placement/rendering Lua
script is identified on this path. Its external terrain-image dependency,
data/weather_gfx/background_cave_02.png, is byte-identical in May (5,119 bytes,
SHA-256 b6df396384b77898d9d9b79cd3e2cce86cbf17017b80733116e9801d47ed0d78).
The background alone says nothing about message presence.

Six later-only caves/eye*.png images are 9x5 single-eye decorations. The base
eye.png appears in CaveStructure entries in forest.xml and hills2.xml, with
count_min=0, count_max=3. The other five have no complete-path Lua/XML references
in this scan. The images were visually inspected as extracted single sprites;
they do not contain the nine message sequences. Other filename hits include
boss parts, particles, a logo, frog eyes and buried-eye teleport assets.
ASSET_IDENTIFICATION.json records dimensions, references and the limited role
interpretation. These October additions are not evidence of different May
message data. Generated/dynamic references remain outside the literal lookup.

## Native structural search

The matcher erases constants, addresses and register identities, retaining
mnemonics and operand widths/classes, and drops defined padding. It searches
five exact normalized instruction sequences: the digit decoder, whole glyph
builder, pixel loop, whole row parser and newline branch. Each occurs exactly
once in the October control at its established location. All five literal/
register mutation checks pass. All five have zero matches in both May binaries.

LLVM scanned every executable PE section (only .text in each pinned binary).
Every parsed instruction's bytes were rebound to the input, with no unparsed
address lines, timeout or hit cap. Decoded bytes equal the virtual .text size:

| Binary | Instruction rows | Decoded bytes | Unsupported/unknown rows (bytes) |
| --- | ---: | ---: | ---: |
| October retail | 2,933,940 | 9,243,790 | 373 (1,570) |
| May retail | 7,706,958 | 16,008,516 | 281 (1,060) |
| May development | 7,863,858 | 16,373,290 | 245 (937) |

Raw section alignment tails of 370, 188 and 470 bytes respectively were not
decoded by LLVM. Unknown here includes valid syntax unsupported by the
normalizer, not just invalid x86. Unknowns/gaps reset matching. Linear static
disassembly is not a reachability proof and can lose alignment on embedded data.
The search cannot cover changed instruction ordering, algorithms, other
compiler output, packing or a different rendering path. Its misses therefore
leave **UNDETERMINED**, not ABSENT. No May candidate needs bounded follow-up.

## Reproduction

Python 3.12 standard library and the pinned LLVM 21.1.8 tool suffice. Requires
the two existing lawful payload caches and three October reference assembly
files at the exact paths in FROZEN.json; no network or game execution. Reference
assembly generation commands are preserved in the historical renderer/first
release receipts. Use a new output path; producers refuse overwrites:

```powershell
$replay = 'results/may_phase_v1/generated/replay-new'
python scripts/may_phase.py freeze --out $replay
python scripts/may_phase.py indexes --out $replay
python scripts/may_phase.py native --out $replay
python scripts/may_phase.py report --out $replay
python scripts/may_phase_assets.py --out $replay
```

The complete inventory regenerates byte-for-byte. Runtime measurements and
absolute command paths are descriptive and can vary. No seeds are used.
Optional inspected PNG copies are exact payload slices named in INDEX.json;
their sizes/hashes are the inventory's October member receipts.
