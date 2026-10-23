# Trailer-altar glyph identification, October 23, 2026

**None of U1..U7 was identified confidently. No new keyword or decryption
result emerged.** All seven exact shapes recur in `data/biome_impl/altar.png`,
the material-map counterpart of `altar_visual.png`, at the same coordinates
and in the same inscription. That is shared artwork, not an independently
labelled exemplar. The documented rune tables supply no exact unedited match.
The community's proposed position readings are conditional reconstructions.

This owner/orchestrator-authorized Tier 1 task began at **10:57:29 UTC**, with
a three-hour cap of **13:57:29 UTC**. The finite image searches and evidence
inspection finished before that cap; no three-hour elapsed-window claim is
made. The [scope](../results/altar_glyph_identification_20261023/SCOPE.json)
records owned paths, inputs and limits. There were **zero Eye input file reads,
zero cipher trials, zero unknown-key fits and zero gate credits**. The original
exact-key gate is unchanged. There was no external posting, Steam login,
login-dependent download, private-fixture access or game-code execution.

## Complete local image inventory and exact search

The [extraction receipt](../results/altar_glyph_identification_20261023/EXTRACTION.json)
pins both WAK archives. The installed archive is actually at
`C:/Program Files (x86)/Steam/steamapps/common/Noita/data/data.wak`.
An initial image-extension inventory was followed by a
[signature audit](../results/altar_glyph_identification_20261023/EXTRACTION_SUPPLEMENT.json)
of every otherwise unselected WAK member and installed loose file. That found
PSDs, extensionless PNGs and a backup PNG. Custom `.plz` pixel scenes were also
extracted and decoded. No loose PLZ files were present in the install tree.

| Source | Ordinary image-extension files | Additional signature-detected images | PLZ pixel scenes | Total source files |
| --- | ---: | ---: | ---: | ---: |
| Cached October 2020 WAK | 7,979 | 5 | 93 | 8,077 |
| Installed WAK | 9,036 | 10 | 97 | 9,143 |
| Installed loose files, including bundled mod/tool images | 132 | 0 | 0 | 132 |
| **Total** | **17,147** | **15** | **190** | **17,352** |

Every extracted source file stays under this task's ignored `generated/`.
Four named `.png` entries, `spliced/boss_arena/1.png` and `5.png` in each
archive, are identical **two-byte non-images**. These are the main search's
one unique decoding error, retained with all four aliases, not silently
counted as searchable images. The remaining recognized raster assets decoded.

The [supplemental decoding receipt](../results/altar_glyph_identification_20261023/DECODING.json)
records ten PSD stored composites, 94 raster layers and eight layer masks,
including hidden layers. It also records all 190 PLZ bodies and decoded rasters.
PLZ uses a six-field little-endian header and FastLZ, with two equal-length
raw-storage cases. Ten files have negative signed extents; their absolute
extents were rendered as an explicit sensitivity, with all byte lengths checked.
This is not a claim that those anomalous scenes render that way at runtime.
There were no supplemental decoding errors. The decoder is the
[upstream FastLZ implementation at a pinned commit](https://github.com/ariya/FastLZ/blob/b1342dabcf5257ab303743c9332fe75e9147a011/fastlz.c),
compiled locally; no Noita executable or Lua was run. No independent original
PNG was available to validate the PLZ channel-order interpretation: 186 paired
PNGs were absent and four were the two-byte placeholders. Exact single-colour
mask matching is unaffected by RGB channel permutation.

The seven targets are exactly the original four-by-four alpha-zero masks at
`[54+6i,72,58+6i,76)` for `i=0..6`. Search includes:

- Every native image window, every animated frame, all eight rotations and
  reflections, and uniform nearest-neighbour integer scales **1, 2, 3 and 4**.
- Exact transparent-cutout and alpha-positive masks.
- Every exact single-RGBA-colour foreground against all other colours;
  invisible RGB is canonicalized where alpha is zero. This also detects flat
  painted letters on textured backgrounds and incidental background pockets.

There is no thresholded near-match, interpolated resize, anisotropic scaling or
stroke editing in this exhaustive game-image search. Those comparisons belong
to the separately documented alphabet analysis below. Identical source bytes
and identical decoded frames are searched once per search pass, retaining
aliases. The supplemental pass may duplicate decoded content from the main
pass; counts are executed windows, not independent exemplars.

The [main](../results/altar_glyph_identification_20261023/EXACT_SEARCH.json) and
[supplemental](../results/altar_glyph_identification_20261023/EXTRA_EXACT_SEARCH.json)
passes cover 483,719,354 and 23,360,645 decoded pixels respectively, in 8,804
and 175 within-pass distinct decoded frames. Results are:

| Target | Main windows | Supplemental windows | Total |
| --- | ---: | ---: | ---: |
| U1 | 160,937 | 198 | 161,135 |
| U2 | 3,908 | 150 | 4,058 |
| U3 | 1,364 | 778 | 2,142 |
| U4 | 1,188 | 61 | 1,249 |
| U5 | 3,050 | 343 | 3,393 |
| U6 | 201 | 90 | 291 |
| U7 | 404 | 59 | 463 |
| **Total** | **171,052** | **1,679** | **172,731** |

There are 172,611 scale-one and 120 scale-two windows, and **zero scale-three
or scale-four windows**. Of these, 216 match alpha-zero, 919 alpha-positive and
171,596 the single-colour criterion. A transform can have multiple equivalent
witnesses, especially U4/U7; each matching target/window is counted once.
These tiny masks produce many incidental matches, particularly inside large
Japanese, Korean and Chinese font atlases.

## Every hit and its surrounding image

The complete line-by-line receipts are
`results/altar_glyph_identification_20261023/generated/EXACT_HITS_v2.jsonl` and
`EXTRA_EXACT_HITS_v2.jsonl`. Each line records the native half-open rectangle,
frame, scale, transform(s), mask channel, exact colour if applicable, source
image hash and surrounding crop rectangle. `SEARCH_FILES.json` and
`EXTRA_SEARCH_FILES.json` join those hashes to every archive/loose-file alias.
Committed per-file counts and source names are in
[part 1](../results/altar_glyph_identification_20261023/HIT_FILES_01.json),
[part 2](../results/altar_glyph_identification_20261023/HIT_FILES_02.json),
[part 3](../results/altar_glyph_identification_20261023/HIT_FILES_03.json) and
[part 4](../results/altar_glyph_identification_20261023/HIT_FILES_04.json).

The ignored [local hit browser](../results/altar_glyph_identification_20261023/generated/HITS.html)
shows **every** hit with its surrounding image, native coordinates and source
names; it filters by glyph, filename and a clear-border criterion. It uses
local extracted images and no network. The
[manifest](../results/altar_glyph_identification_20261023/MANIFEST.json)
pins its data and the full hit lists. No image, public-source body, bulk hit
list or dependency is committed.

As a whole-glyph diagnostic, a one-native-pixel empty foreground border was
checked around every match. Only **29** windows pass that filter:

- **14 are the seven original forms in the altar material and visual maps**,
  at x=54,60,66,72,78,84,90 and y=72, scale one, with ordinary surrounding row
  `B D U1 U2 U3 U4 U5 U6 U7 E F H J L N O P`. Both archives retain these assets.
- Five are non-letter art: U4 at `(90,177)` in `materials_gfx/coal_static.png`;
  U4 at `(6,91)` in `materials_gfx/corruption.png` and installed `darkness.png`;
  U3 at `(27,19)` in `ragdolls/failed_alchemist/hand2.png`; and U1 at `(30,255)`
  in `wang_tiles/wand.png`. Coordinates are top-lefts of four-by-four windows.
  Their surrounding pixels are textures, a hand sprite and a tile diagram.
- Ten are flat-colour pockets within large ordinary font characters. Their
  [font metadata and exact character rectangles](../results/altar_glyph_identification_20261023/FONT_CONTEXTS.json)
  show that they are fragments inside larger CJK glyphs, including black
  background pockets and antialias shades, not complete altar runes. The
  receipt's alpha-positive outside-pixel count is not a rune-stroke count;
  that distinction is retained in the inspection correction.

All **592** matches in the explicitly selected text-bearing asset paths were
viewed in 13 numbered contact sheets, as were the five other non-atlas isolated
contexts. This includes the trailer mountain-hall PSD layers. Their apparent
text hits are fragments of ordinary serif Latin text, not the missing runes.
Other hits are stone, ornament, terrain or portions of larger letters. No hit
was found in `data/buildings_gfx/runes.png`. The other bulk windows are fully
catalogued but were **not all visually read**. Thus the result is no independently
labelled exemplar in the reviewed contexts, not proof that no meaningful
near-match or differently rendered ancestor exists anywhere.

## Documented in-game alphabets

The requested `data/raw/glyph_lore_wiki.html` is an archived **Game Lore** page,
revision 84974, redirected from Glyphs. It documents two letter systems:
Finnish orb-room runes and regular world/tablet/book glyphs. The latter have
tall, short and alternate forms. It also mentions real-world alchemical symbols
but supplies no third letter table. These are documented correspondences,
not a developer statement about the trailer row.

The full-resolution referenced images were fetched read-only, without login:
[regular translation key](https://noita.wiki.gg/images/Glyphs_translation_regular.png),
[orb-rune translation key](https://noita.wiki.gg/images/Glyphs_translation_orb_runes.png),
and the [style comparison](https://noita.wiki.gg/images/Glyph_comparison.png).
The [source receipt](../results/altar_glyph_identification_20261023/WIKI_SOURCES.json)
pins their bytes, dimensions, hashes and original archived image tags. The live
page fetch returned HTTP 403 through the browsing tool; direct public image
retrieval succeeded, so the local archived text remained the documentation source.

All **194 labelled cells**, including blank alternatives, were segmented.
There are **157 nonempty documented forms**: 26 tall uppercase, 25 short
uppercase, three other uppercase forms, 26 lowercase, 25 numeral forms, ten
punctuation forms, 19 symbols and 23 orb-rune forms. Blank cells are preserved
as unavailable exemplars, not invented glyphs. Cell rectangles, labels and
pixel colours are retained in the hashed generated `WIKI_CELLS.json`.

Every nonempty form was compared with every U using the preceding altar note's
exact tight-box area intersection-over-union, native orientation, eight
symmetries, centred-square sensitivity, and one solid horizontal/vertical/
diagonal segment toggle, both inside the original box and with a one-pixel
external margin. Exact uniform pixel upscaling was removed first. Edits and
transformations remain unpenalized resemblance measures, not identifications.
The full compact [score receipt](../results/altar_glyph_identification_20261023/WIKI_COMPARISON.json)
retains every comparison and edit witness.

| Target | Best native documented form | Best unedited form allowing symmetries | Confident letter |
| --- | --- | --- | --- |
| U1 | short L, .667 | short X, .875 | None |
| U2 | short L, .667 | short digit 3, .750 | None |
| U3 | short N, .700 | short N, .700 | None |
| U4 | short F, .857 | short F, .857 | None |
| U5 | short R, .556 | short K, .750 | None |
| U6 | short C, .600 | short N, .700 | None |
| U7 | short J, .800 | short J, .800 | None |

There are **zero exact unedited matches**. Permissive edits can yield exact
U1/X, U2/U, U4/F and U5/K resemblances, illustrating why edited wins cannot
authenticate the proposed M/G/I/C/R/T/K order. Ordinary controls do better:
**all ten known B,D,E,F,H,J,L,N,O,P letters rank uniquely first in native
orientation**, seven with exact score one. That supports the table extraction
and ordinary-letter readings while leaving the unusual forms unresolved.

## What the pinned community actually identified

All **96** files under `corpus/threads` at
`6dfd9022505e73b46e5481450cea65f2b9b0ef7f` were reused from the earlier public
download and individually reverified against their Git blob IDs. Recorded
queries find 332 altar lines, 563 altered/unusual-glyph lines and 37 keyword
lines, with overlaps. Full contexts remain ignored. The
[search receipt](../results/altar_glyph_identification_20261023/COMMUNITY_SEARCH.json)
retains every path/hash/line number; the
[findings receipt](../results/altar_glyph_identification_20261023/COMMUNITY_FINDINGS.json)
classifies the inspected claims and links them to the pinned export.

- **April 23, 2025:** Alexander distinguishes the readable ordinary letters from
  ACGIKM inferred from missing letters. Lymm favours a keyword interpretation
  and thematic MAGICK reading; neither supplies a position-labelled exemplar.
  The named Trailer Altar Mystery thread itself has no exported messages.
  [Original discussion](https://github.com/lamia-zamia/Noita_eyes/blob/6dfd9022505e73b46e5481450cea65f2b9b0ef7f/corpus/threads/silm%C3%A4-novel-1063583558154854521.md#L9167).
- **June and September 2025:** participants question unfinished-font explanations;
  gonzo still calls the alphabet a theory. The claim that its artist no longer
  remembers details is second-hand here, with no direct artist statement.
  [June discussion](https://github.com/lamia-zamia/Noita_eyes/blob/6dfd9022505e73b46e5481450cea65f2b9b0ef7f/corpus/threads/silm%C3%A4-novel-1063583558154854521.md#L13366),
  [September qualification](https://github.com/lamia-zamia/Noita_eyes/blob/6dfd9022505e73b46e5481450cea65f2b9b0ef7f/corpus/threads/silm%C3%A4-novel-1063583558154854521.md#L31535).
- **December 2025:** a tentative mirrored-M resemblance is followed by a correction
  to L, without a stable U-position identification. Lymm's imagined reverse side
  is explicitly constructed and edited; it is not newly discovered game art.
  The older `BDMAGICK0` order would assign U1=M,U2=A,U3=G,U4=I,U5=C,U6=K,U7=0
  by adopting that hypothesis.
  [Tentative resemblance](https://github.com/lamia-zamia/Noita_eyes/blob/6dfd9022505e73b46e5481450cea65f2b9b0ef7f/corpus/threads/silm%C3%A4-novel-1063583558154854521.md#L38932),
  [constructed reverse alphabet](https://github.com/lamia-zamia/Noita_eyes/blob/6dfd9022505e73b46e5481450cea65f2b9b0ef7f/corpus/threads/silm%C3%A4-novel-1063583558154854521.md#L39284).
- **May 4–10, 2026:** Lymm and Sam construct phrases from missing CGIKM plus two
  high letters. Adding card to magic trick changes the proposed order. The
  displayed `[A]BDMGICRTKEFHJLNOP...` implies U1=M,U2=G,U3=I,U4=C,U5=R,U6=T,U7=K,
  but this is a phrase-derived mapping, not seven independently read glyphs.
  Treating the old separator as a letter and the edge as A are explicit premises.
  Divides By Zero also suggests a different phrase and notes that the middle
  shape is absent from `runes.png`.
  [Phrase construction](https://github.com/lamia-zamia/Noita_eyes/blob/6dfd9022505e73b46e5481450cea65f2b9b0ef7f/corpus/threads/silm%C3%A4-novel-1063583558154854521.md#L65120),
  [explicit mapping and qualification](https://github.com/lamia-zamia/Noita_eyes/blob/6dfd9022505e73b46e5481450cea65f2b9b0ef7f/corpus/threads/silm%C3%A4-cryptography-817530812454010910.md#L97744).

The evidence supports a history of **competing guesses**, not authenticated
glyph-by-glyph identities. This is an absence within the specified export and
queries, not a claim about unexported discussions or inaccessible attachments.

## Forced letters and remaining keywords

No position gained a reliable label, so the
[earlier conditional analysis](ALTAR_KEYWORD_ALPHABET_20261023.md) is unchanged.
For a conventional A..Z keyword alphabet beginning ABD, with the seven cells
finishing its keyword portion and EFHJLNOP beginning the unused-letter suffix,
the seven must contain **C,G,I,K,M plus two distinct letters after P**.
There are **226,800 orders** if the right fragment is unassigned, or **181,440**
if it is independently confirmed as the next suffix letter Q. No position,
R, T, A edge identity or Q edge identity was authenticated in this run.

There is no finite exhaustive list of literal phrases: repetitions create
infinitely many phrases with the same first-occurrence order. The
[constraint receipt](../results/altar_glyph_identification_20261023/KEYWORD_CONSTRAINTS.json)
checks 15 illustrative phrases yielding 14 distinct compatible full alphabets.
Examples remaining compatible even with Q in the suffix include:

| Conditional phrase | First-occurrence order before the ordinary suffix |
| --- | --- |
| A BAD MAGIC CARD TRICK | ABDMGICRTK |
| A BAD MAGIC TRICK | ABDMGICTRK |
| A BAD MAGICK TRICK | ABDMGICKTR |
| A BAD STICK GAME | ABDSTICKGM |
| A BAD STACK MAGIC | ABDSTCKMGI |
| A BAD RISK MAGIC | ABDRISKMGC |
| A BAD DARK MAGICKS | ABDRKMGICS |
| A BAD DARK MAGIC TIME / TICK | ABDRKMGICT |

The QUICK/QUACK alternatives also fit the unassigned-right-fragment model,
but consume Q and therefore fail the Q-confirmed-suffix sensitivity. Except
for the existing card-trick phrase, these examples adapt the community's
missing-A constructions by adding initial A for the stated model; they are
not new transcriptions or new cipher keys selected by Eye output. Longer
inventories, earlier unseen key letters or a different suffix boundary retain
the previous report's limitations.

**The conditional cipher rerun was not released.** No newly supported complete
keyword differed from ABDMGICRTK. No decryption outputs were generated or read
in this task; the earlier card-trick sweep's negative result is historical and
unchanged. The picture still does not prove deliberate seven-letter alteration,
an actual developer keyword, or use of that keyword by the Eye cipher.

## Verification, reproduction and stopping point

The [validation receipt](../results/altar_glyph_identification_20261023/VALIDATION.json)
records **672 planted mask checks**, covering every target, symmetry, scale
and three pixel channels, plus **12 independent brute-force array comparisons**.
All passed. The ordinary table controls passed 10/10. These validate matching
and comparison mechanics, not historical identities or key-recovery capability.
Initial interrupted search and decoder/header implementation corrections remain
explicit in the receipts; no historical receipt was rewritten or regraded.

The [script](../scripts/altar_glyph_identification.py) and manifest give pinned
dependencies, source/build command, seed, per-stage regeneration commands and
the hierarchy of inventory hashes. The inventory hierarchy verifies every
extracted file by SHA-256 and size without committing a multi-megabyte asset
inventory or duplicate image bodies. Use an explicitly owned fresh output
directory for replay; compact receipts refuse overwrite. A complete replay is:

```powershell
python -m pip install --target results/altar_glyph_identification_20261023/generated/deps --no-deps Pillow==12.0.0 numpy==2.2.6 attrs==25.3.0 psd-tools==1.26.0
python scripts/altar_glyph_identification.py scope
python scripts/altar_glyph_identification.py extract
python scripts/altar_glyph_identification.py extras
python scripts/altar_glyph_identification.py decode
python scripts/altar_glyph_identification.py search
python scripts/altar_glyph_identification.py search_extra
python scripts/altar_glyph_identification.py wiki
python scripts/altar_glyph_identification.py community
python scripts/altar_glyph_identification.py compare
python scripts/altar_glyph_identification.py contexts
python scripts/altar_glyph_identification.py font_contexts
python scripts/altar_glyph_identification.py validate
python scripts/altar_glyph_identification.py conclusions
python scripts/altar_glyph_identification.py manifest
```

Required documentation checks are `python scripts/build_research_map.py`,
`node tests/test_research_map.cjs`, `git diff --check`, and the staged
`python scripts/check_artifact_budget.py`. No unrelated experiment is rerun.
All passed: the map validates 220 nodes, all 11 map tests pass, whitespace checks
are clean, and the 20 staged compact result files add 1,095,792 bytes, with a
largest file of 636,132 bytes. No image or generated binary is staged.

**Verdict: NOTHING for an independently labelled exact exemplar; identities and
keyword remain UNCLEAR.** The best next bounded task is to compare the earliest
public pre-release artwork and its dated source history for a labelled ancestor
of these forms. That is a recommendation requiring new owner/orchestrator
direction. This run stops after documentation checks, commit and push.
