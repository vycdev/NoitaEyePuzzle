# Altar partition and original ring artwork, October 23, 2026

**The three-colour letter partition is a community construction, partly motivated
by real differences in the altar glyphs. It is not a three-colour alphabet drawn
in the game.** The original trailer altar contains seven nonstandard glyphs among
ordinary runes. Their assignment to `MGICRTK`, the two uncertain edge letters,
and the alphabet supposedly continuing out of sight depend on a proposed
interpretation. The inspected game files do not supply that interpretation.

The main ring and mana readings agree with the public descriptions. The heart
has the stated 18 glyphs and is compatible with the published reading, with
hand-drawn variants retained as uncertain in the initial record. The large
ring's outer band has 32 glyph positions and a genuinely larger spacing; calling
that spacing a terminator or an instruction remains an interpretation.
**The trailer altar and the three principal ring PNGs are byte-identical in the
cached October 2020 archive and the installed build.** No cipher experiment,
local Eye input file read, key fitting, Steam login or external posting occurred.
The cited public reports contain previously published ciphertext illustrations;
these were not used as inputs to any cipher calculation.

## Provenance: what the sources actually say

The public files were read at these exact commits. Their bytes, Git blob hashes,
and download commands are in the [source manifest](../results/altar_partition_source_20261023/SOURCE_MANIFEST.json).

1. FrobtheBuilder's [Field Notes, entry 5](https://github.com/FrobtheBuilder/eye-cipher-field-notes/blob/1b6da7c70d7e3d960c65451413366d4cc53e1a27/index.html#L241)
   says: “Suppose letters are sorted into a few groups, and every letter in a
   group shuffles the deck the same way”. This is a general model proposal.
   The pinned HTML supplies no altar asset, altar transcription or red/green/blue
   partition. `altar` and `MGICRTK` are both absent from that file. Its model
   compatibility results are not independent authentication of an artwork clue.

2. Lamia-zamia's [audit, section 1B](https://github.com/lamia-zamia/Noita_eyes/blob/6dfd9022505e73b46e5481450cea65f2b9b0ef7f/docs/Research%20audit%20%E2%80%94%202026-10-02.md#b-test-the-existing-three-category-xgak-construction)
   attributes the partition to
   `corpus/files/1503888153012998377_altar_alphabet_letter_categories.png`.
   Its exact table is red `MGICRTK`, green `ABDEFHJLNOPQ`, blue
   `SUVWXYZ0123456789`, with Q optionally blue. It calls the interpretation
   “speculative community hypotheses, not authenticated key material”.

   The earlier discussion gives the provenance more precisely. On May 10, Lymm
   proposed the phrase “a bad magic card trick”, crediting Sam for the magic-trick
   suggestion. The proposed keyed alphabet deduplicates that phrase, then appends
   unused letters. The seven altered forms are assigned the seven letters
   `MGICRTK` by that reconstruction, rather than by a game-supplied character table.
   The edge A and the unseen continuation are explicitly hypothetical in the
   [original discussion](https://github.com/lamia-zamia/Noita_eyes/blob/6dfd9022505e73b46e5481450cea65f2b9b0ef7f/corpus/threads/silm%C3%A4-cryptography-817530812454010910.md#L97748).
   Lymm then suggested grouping ordinary symbols, changed symbols, and letters
   absent from the visible altar, including digits.
   [That proposal](https://github.com/lamia-zamia/Noita_eyes/blob/6dfd9022505e73b46e5481450cea65f2b9b0ef7f/corpus/threads/silm%C3%A4-cryptography-817530812454010910.md#L97901)
   is an inference about a cipher, not an observation of three ink colours.

   On May 12 at 23:34 in the export's displayed time, Lymm introduced the colour
   illustration with: “Slight edit of that to show the 3 letter categories I'm
   proposing”. The same message permits moving Q to blue.
   [Original message and attachment reference](https://github.com/lamia-zamia/Noita_eyes/blob/6dfd9022505e73b46e5481450cea65f2b9b0ef7f/corpus/threads/silm%C3%A4-cryptography-817530812454010910.md#L99366).
   These are community proposal dates; the audit's filename date is not the date
   when the game artwork was made or when the category idea first appeared.

   **Access limit:** that illustration is not present in the pinned public Git
   tree, and its pinned raw-file URL returns 404. The
   [attachment index](https://github.com/lamia-zamia/Noita_eyes/blob/6dfd9022505e73b46e5481450cea65f2b9b0ef7f/corpus/attachments.tsv)
   records a 6,613-byte image uploaded by Lymm on May 12. Its signed Discord URL
   has expired, as the
   [corpus documentation](https://github.com/lamia-zamia/Noita_eyes/blob/6dfd9022505e73b46e5481450cea65f2b9b0ef7f/docs/Discord%20export%20%E2%80%94%20corpus.md#export-limitations-verified)
   warns. This run verified the original text attribution and audit table, not
   the missing illustration's pixels. It did not recreate an annotation and
   present that as an original asset.

3. TheBlackTemple's [NoMoreEyes description](https://github.com/TheBlackTemple/NoMoreEyes/blob/eb1c4f9c787454e03d2d29e6a97e164f6ab4de47/README.md#the-magick-ring)
   names `animated_emitter_large.png`, `heart_effect.png` and `mana.png` and
   chooses three o'clock, clockwise. Its exact strings and the original-pixel
   comparison are below. It discusses a separate altar in
   `boss_victoryroom_visual.png`; that is **not** the trailer-altar alphabet
   texture. It does not authenticate the three-colour letter partition.
   The three ring images in its public `assets/` directory match the original
   game members byte for byte, not merely by visual resemblance.

## Original assets and the reading protocol

The [scope record](../results/altar_partition_source_20261023/SCOPE.json) was first
written at 08:31:40 UTC, before extraction. Named candidate files were added as
their identities were established. Only named members were extracted, first
from the cached archive, then from the installed WAK. Extraction uses the existing
`historical_wak_source.read_index`, with bounded offsets and path validation.
The local game was never executed or modified. All PNGs, public-source bodies,
font copies, dependencies and inspection views remain under the ignored
`results/altar_partition_source_20261023/generated/` directory.

The primary ring convention was fixed before tracing: native image orientation,
twelve o'clock, clockwise, recording the first glyph centre after the ray and
retaining any glyph straddling it. The later three-o'clock comparisons are
explicit cyclic rotations to the source's anchor; they are not new readings
selected for a cipher result. Flat art is read top to bottom, left to right.
Coordinates below are zero-based and rectangles are half-open in the receipts.

The [independent observation record](../results/altar_partition_source_20261023/INDEPENDENT_TRANSCRIPTION.json)
was saved at **08:44:03 UTC**, before unredacted community ring text was opened.
SHA-256: `89dee2c4846dcd897116c6d6efb1ec285d304b52be5b26bb261eaee517abde4e`.
The owner prompt had already disclosed the partition and MAGICK label, so a
blind partition test was not possible. The record contains uncertain heart
letters and no exact outer-frame reading. The exact trailer texture was located
after reading the original proposal, and its alphabet interpretation and the
outer-frame letter comparison are therefore **confirmatory**, not a wholly blind
replication. The report does not upgrade these into blind evidence.

The installed loose `data/fonts/font_pixel_runes.xml` supplies actual decimal
character IDs and rectangles in `font_pixel_runes.png`. Both uppercase and
lowercase glyphs were checked; several have different forms. No historical loose
font is present in the cached payload, so historical font identity was not
tested. These small bitmap glyphs are a comparison key, not proof that every
larger hand-drawn variant has an unambiguous letter identity.

## What is actually on the trailer altar

The relevant file is **`data/biome_impl/altar_visual.png`**, 184 by 96 pixels.
Its rune row occupies y=72..75. It has five opaque RGB colours:
`(53,55,71)`, `(64,66,85)`, `(76,80,97)`, `(83,86,105)`, `(89,92,113)`.
The glyph strokes are **transparent cutouts**, RGBA `(0,0,0,0)`, in that blue-grey
stone texture. They are not red, green or blue classes. The material companion
`data/biome_impl/altar.png` is also unchanged between builds.

The [pixel receipt](../results/altar_partition_source_20261023/PIXEL_RECEIPT.json)
records native rectangles, transparent-stroke counts and mask hashes for every
position. There are **17 complete glyphs and two edge fragments**:

| Native x positions | Measured reading | Community assignment |
| --- | --- | --- |
| 42 | Single-column edge fragment; ambiguous | A |
| 44..46, 48..51 | Ordinary B, D shapes | B, D |
| 54..57, 60..63, 66..69, 72..75, 78..81, 84..87, 90..93 | Seven nonstandard forms; no authenticated letter mapping | M, G, I, C, R, T, K |
| 96..99, 102..105, 108..111, 114..117, 120..123, 126..129, 132..135, 137..139 | Ordinary E, F, H, J, L, N, O, P shapes | Same letters |
| 141 | Single-column edge fragment; ambiguous | Q, optionally placed in the unseen class |

Thus the art supports a distinction between ordinary and unusual visible forms.
It does **not** establish all seven unusual letters, the exact key phrase,
the identities of the two fragments, a 36-character alphabet, or the unpictured
letters/digits around a supposed reverse side. The proposed green group adds
the inferred A/Q to ten complete ordinary glyphs. The red group assigns the
seven unusual forms by the proposed keyed alphabet. The blue group is the
unseen remainder of the assumed inventory. That chain explains both the colours
and the Q alternative without attributing either to developer-painted pixels.

## Ring measurements and comparison

The stored MAGICK and heart textures have nonzero red and green channels and
zero blue throughout; their green fields vary with position. Mana uses red and
black pixels, with zero green and blue. All three are fully opaque. These encoded
channels are image measurements, not a letter-class legend or a claim about
their particle-rendering semantics.

The large ring was measured about `(169.5,171.5)`, the heart about `(40.5,41)`,
and mana about `(53.5,53.5)`. The receipt lists the radial bands, threshold,
angular projection settings, source-pixel counts, coordinate hashes and every
occupied angular span. Nearest-pixel polar views use the fixed initial anchor.
Heart characters are counted by tracing their shapes: an angular projection
merges neighbouring strokes and is explicitly not used as a character counter.

| Feature | Original-pixel result | Comparison to NoMoreEyes |
| --- | --- | --- |
| Main letter band, radii 37..55 | 24 glyphs, four MAGICK cycles; M crosses the top ray | Matches `MAGICKMAGICKMAGICKMAGICK` at the source's anchor |
| Inner binary band, radii 67..86 | 17 marks: four ovals, thirteen strokes; quarter groups of 3,4,3,3 strokes from the top | Matches `01111011101110111` after rotating to the right-hand oval |
| Middle binary band, radii 91..113 | 20 alternating marks, ten of each | Matches `01010101010101010101`; top-ray order starts with 1 |
| Outer binary band, radii 117..138 | 24 ovals, no empty mark sector | Matches `000000000000000000000000` |
| Outer frame, radii 147..154 for stem projection | 32 glyph positions; largest centre spacing 18.5 degrees versus median 11.0625, ratio 1.672 | Compatible with `m[gap]kmgickmgickmgickmgickmgickmgick`; exact letter tracing was after comparison |
| Heart, radii 26..43 | 18 occupied glyph sectors, about 20 degrees each | Compatible with `MCKMGICKMGICKMGICK`; ambiguous C/K/M variants retained |
| Mana, radii 37..55 | 24 marks: four ovals, twenty strokes; no empty sector | Matches `011111011111011111011111`; strict post-top-ray reading is four `111110` groups |

The quoted ring strings come from the pinned
[MAGICK, heart and mana sections](https://github.com/TheBlackTemple/NoMoreEyes/blob/eb1c4f9c787454e03d2d29e6a97e164f6ab4de47/README.md#the-magick-ring).
The wider outer spacing is real. It is a space between glyphs, not an additional
decoded character. Its meaning, including a proposed termination operation,
does not follow from its size. The heart variants do not independently identify
R or T, and the rings do not supply the proposed seven-letter red category.

**Retained correction:** the initial record correctly counted 17 inner-band
marks but accidentally described four strokes in two quarters, which would
total 18. The pixel replay gives `01110111101110111` from the top: one group
of four strokes and three groups of three. The initial record is preserved
unchanged, with this correction in the replay receipt. Its tentative heart
R/T labels are also withdrawn; they were uncertain C/K-like forms, not recovered
letters. No plaintext, key or research gate was evaluated from these readings.

## October 2020 versus the installed build

| Target member | PNG bytes | Dimensions | SHA-256 prefix, identical in both |
| --- | ---: | --- | --- |
| `data/biome_impl/altar_visual.png` | 2,038 | 184 x 96 | `c37410716d35d8da` |
| `data/particles/image_emitters/animated_emitter_large.png` | 28,664 | 340 x 344 | `7d839270f5abf051` |
| `data/particles/image_emitters/heart_effect.png` | 2,523 | 82 x 83 | `80d206d999bec03c` |
| `data/particles/image_emitters/mana.png` | 1,438 | 108 x 108 | `7973af3262d8373b` |

Full hashes, WAK offsets and decoded-pixel hashes are in
[ASSET_MEASUREMENTS.json](../results/altar_partition_source_20261023/ASSET_MEASUREMENTS.json).
The archive hashes are `4afafaa1598444488132e9fe80b76ba6ec999496728fef454404e11b6fed3a4f`
(October, 12,144 members) and
`c95a0c01a55ec29267afef6bbec8a0cae0ba2b350638e2203674ed4dfb9227c3`
(installed, 14,745 members). The installed version file reports
`9dbd52ced019a643169a2db02f46c77f8766c6e5`; this is local provenance metadata,
not authentication of a stock installation.

Sixteen named PNGs per build were inspected while resolving the asset names.
The smaller `animated_emitter.png`, the trailer material layer and the separate
victory-room visual are also unchanged. Two additionally inspected Holy Mountain
files, `data/biome_impl/temple/altar_background.png` and
`data/biome_impl/temple/altar_visual.png`, do differ. They are different artwork
from the trailer altar that supplies the category proposal. No whole-art-library
or historical-font comparison is claimed.

## Reproduction and stopping point

With both existing local archives available, from the repository root:

```powershell
python -m pip install --target results/altar_partition_source_20261023/generated/deps Pillow==12.0.0
python scripts/altar_artwork_audit.py
python scripts/altar_artwork_audit.py --fetch-public-sources
python scripts/build_research_map.py
node tests/test_research_map.cjs
python scripts/check_artifact_budget.py
```

The [generated-file manifest](../results/altar_partition_source_20261023/GENERATED_MANIFEST.json)
contains sizes, hashes, dependency version and exact regeneration commands.
Validation passed: 73 generated-file hashes, nine pinned public source files,
the preserved initial record's exact staged hash, all 11 research-map tests,
and the staged artifact budget (six result files, 144,037 new bytes, no images).
The [source script](../scripts/altar_artwork_audit.py) reads only the declared
local members and the nine named public source files. It performs no cipher
trial. No extracted image, game bulk dump or public discussion body is committed.
The original-key gate and historical research receipts remain unchanged.

The best next task is to find an independently authored mapping for the seven
nonstandard trailer-altar glyphs. Until then the shared-shuffle partition should
remain an unverified community hypothesis. This bounded run stops after its
documentation checks, commit and push.
