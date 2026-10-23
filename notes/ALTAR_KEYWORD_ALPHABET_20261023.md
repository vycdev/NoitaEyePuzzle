# Trailer altar: keyword-alphabet reading and seven-glyph comparison

October 23, 2026. One owner/orchestrator-authorized artwork task, begun at
09:14:51 UTC. **A short keyword followed by unused letters is a plausible reading
of the row, but is not established. The glyphs do not independently establish
`M G I C R T K` or “a bad magic card trick”.** No alternative complete order was
identified reliably. Nothing here decodes the Eye Messages, identifies their
initial deck, or validates the community's letter classes.

The [previous source audit](ALTAR_PARTITION_SOURCE_20261023.md) remains the
provenance record. This run reads the already extracted October 2020
`data/biome_impl/altar_visual.png`, the two installed
`data/fonts/font_pixel_runes.xml` / `.png` files, and the named large-ring and
heart images. The altar PNG is 2,038 bytes, SHA-256
`c37410716d35d8da2b0c7ae3bf8f40a391ce225fda2deb39e7f42a031b04a023`.
The earlier audit found it byte-identical to the installed altar. The installed
font is a comparison source, not an authenticated historical designer's key.

## Independence and scope

The owner's prompt already gave the seven proposed letters **in position order**;
the preceding report and extraction script also contained that assignment.
Consequently, the requested “before looking at the community's letter order”
cannot be a blind test in this session. No new community position mapping was
consulted. Instead, the [scope](../results/altar_keyword_alphabet_20261023/SCOPE.json)
declared a uniform all-font comparison before scoring, and the
[morphology rankings](../results/altar_keyword_alphabet_20261023/SHAPES.json)
were saved at **09:20:55.673211 UTC**, before constrained combinations were run.
These rankings are mechanically independent of the proposed phrase's letters,
but the research design and interpretation are **confirmatory**. Later external
stroke-margin and ring comparisons are labelled sensitivities, not fresh blind
tests. All phrase construction below is post-disclosure.

Exact owned paths and input allowlist are in the scope. No Eye raw input, private
fixture, historical truth packet, decryption output, unknown cipher key, login,
or external posting was used. No cipher experiment or cipher key fitting occurred.
Alphabet-order enumeration below is artwork transcription under an explicit
model, not fitting that model to ciphertext. No recovery-gate credit is claimed.

## What the ordinary letters establish

Native left-to-right reading at y=72..75 confirms:

`[left fragment] B D U1 U2 U3 U4 U5 U6 U7 E F H J L N O P [right fragment]`.

The complete glyphs occupy the same rectangles measured in the earlier audit.
The seven unusual glyphs are the four-column cells beginning at x=54, 60, 66,
72, 78, 84 and 90. The left fragment is one column at x=42 and the right fragment
one column at x=141. Neither fragment independently identifies A or Q. Stroke
pixels are transparent cutouts in stone, not a painted letter-class colour.

The ordinary tail `E F H J L N O P` is strictly alphabetical. The letters between
E and P that it skips are **G, I, K, M**. **C is an additional required earlier
letter**, because an unused-letter suffix beginning at E must already have
consumed A, B, C and D. Thus the orchestrator's five-letter list is correct
conditionally, although C is not a gap *within* E..P.

Use the conventional definition: keep each keyword letter's first occurrence,
then append all unused letters of **A..Z** in alphabetical order. Spaces and
punctuation are ignored, case is folded, and accents are not transliterated.
If the row begins `A B D`, those seven cells finish the keyword prefix, and
the ordinary tail begins the unused-letter suffix, then:

| Assumption | Forced membership of U1..U7 | Remaining freedom |
| --- | --- | --- |
| Left fragment is starting A; right fragment unassigned | C, G, I, K, M | Any two **distinct** letters from Q..Z, in any order among the seven: 45 sets, **226,800 orders** |
| Same, and right fragment is the next suffix letter Q | C, G, I, K, M | Any two distinct letters from R..Z: 36 sets, **181,440 orders** |
| Alphabet begins B D, with no earlier A, and the left fragment is excluded | A, C, G, I, K, M | One letter from Q..Z: **50,400 orders**; an explicitly separate nine-letter-prefix sensitivity, not an identification of the fragment |

No positions of C/G/I/K/M are forced. R and T are not forced; neither are the
several other possible letters above P. These counts exclude extra symbols and
assume one occurrence of every A..Z letter. A Finnish inventory could append
Å, Ä and Ö after Z; then those three would also be eligible high letters, so
the stated A..Z counts and Q..Z-only choices would no longer be exhaustive.
With that 29-letter inventory there would be 393,120 orders without a confirmed
Q, or 332,640 with Q confirmed, under the otherwise unchanged assumptions.
No 36-symbol or 83-symbol inventory follows from the picture.

There are two essential limitations. If additional keyword letters precede the
visible left fragment, some skipped letters could be there rather than in the
seven. If the alleged sorted tail is itself still inside the keyword, it need
not omit previously used letters. In fact **every permutation** is a
keyword-mixed alphabet if the entire permutation is allowed as its keyword.
The meaningful hypothesis here is a relatively short prefix and a real sorted
remainder. The visible ordinary letters alone do not locate that boundary or
prove this construction.

## How surprising is the alphabetical pattern?

The [combination receipt](../results/altar_keyword_alphabet_20261023/COMBINATION.json)
uses exact counts, not a simulation:

| Random-row comparison | Probability under that specific null |
| --- | --- |
| Shuffle the eight identified tail letters, with that region and membership fixed; ask whether their order is increasing | 1/8! = **0.0000248016**, about one in 40,320 |
| Search any eight-letter consecutive window of a uniformly ordered 17-distinct-letter row | At most 10/8! = **0.000248016**, by a union bound |
| Shuffle the 17 complete glyph images, with the ten ordinary identities fixed; ask whether their relative order is `B D E F H J L N O P` | 1/10! = **0.000000275573**, about one in 3,628,800 |

The last two comparisons measure different events; their numbers must not be
multiplied. The window bound assumes all symbols have distinct ordered letter
identities, which is not established for the seven. The ten-letter calculation
needs only the ten declared ordinary labels, but their recognizability and
selection were not blind. No discovery-wide denominator is known for all artwork,
fonts, orientations, reading choices and proposed patterns previously inspected.
These are conditional random-order benchmarks, **not adjusted significance
claims**, probabilities of designer intent, or likelihoods against other ordered
artwork. The receipt also records a much smaller model-imposed full-alphabet
event; it includes the unobserved forced-letter identities and is explicitly
**not** evidence measured from these pixels. The sorted tail is a substantive
ordering clue; its numerical rarity does not authenticate a particular keyword.

## Comparing every font glyph

The XML has **240 entries, 238 with nonempty white ink**, including all 26
uppercase and 26 lowercase letters. Every nonempty entry was compared with
each of the seven unusual glyphs and ten ordinary controls. Font ink means
opaque white (alpha positive and red at least 128); opaque black shadow and
transparent white are excluded. Altar ink means alpha zero inside each declared
cell. Only the tight ink bounding box is compared.

The score is intersection area divided by union area, between zero and one,
after scaling each box to a unit square. An integer grid at the least common
multiple of the two widths and heights gives **exact** area overlaps, rather
than an arbitrary low-resolution resample. The native score uses the image's
original orientation. A second score maximizes over all eight square symmetries:
0/90/180/270-degree clockwise rotations, and each after a left-right mirror.
This includes a vertical flip. A centred square-padding sensitivity retains the
original aspect ratio before normalization. No translation, shear, curve fitting,
or learned template was added.

For stroke changes, every solid horizontal, vertical or 45-degree diagonal line
segment of foreground or background pixels is considered, including a single
pixel. Toggle exactly one such segment, tighten again, and compare all eight
symmetries. The initial comparison operates inside the original tight font box.
The later [extended-stroke receipt](../results/altar_keyword_alphabet_20261023/EXTENDED_STROKES.json)
also adds a one-pixel blank margin on each side, allowing an external stroke up
to that margin. There is no claim to cover arbitrary freehand strokes or
unbounded extensions. Edits, rotations and aspect changes are **unpenalized**;
their best scores are permissive resemblance measures, not probabilities.
Every case is measured separately; each letter's table entry retains its better
case, with ties preserved by the numeric score.

The atlas also contains punctuation and Cyrillic glyphs, which were included
in the search rather than silently discarded. The highest raw symmetry scores
over the *entire* atlas are U1: `!`/Cyrillic Ч **.733**; U2: Cyrillic д **.725**;
U3: Cyrillic Ь **.655**; U4: F **.565**; U5: Cyrillic ц **.786**;
U6: Cyrillic д **.725**; U7: Cyrillic п **.574**. Their Unicode IDs and the next
four matches are in the morphology receipt. These remain inexact shape matches;
they do not identify Latin letters or establish Cyrillic text on the altar.

Here are the leading letter matches. Case identifies the actual font exemplar.
All 26 best-case letter rankings, exact transforms, edit coordinates and hashes
are retained in the receipts. `mirror` means a left-right reflection before
the stated clockwise rotation.

| Position, native x | Best native letter | Leading matches allowing all symmetries | Best match after one stroke, with external margin | Identification |
| --- | --- | --- | --- | --- |
| U1, 54..57 | n .600 | b .714 (mirror); n .600; T .571 (180°) | z .846; b .818; L/n .800 | No convincing unique letter; proposed M is weak |
| U2, 60..63 | p .538 | B .636 (180°); D .612 (270°); N .589 (mirror+180°) | I .875; o/q .840 | No convincing unique letter; G is not preferred |
| U3, 66..69 | n .553 | n .553; o/q .528 (mirror+180°) | I .875; q .769; d/g .737 | I is possible only after editing/rotation; U2 has the same I score |
| U4, 72..75 | F .565 | F .565; U .521 (90°); D .500 (180°) | F .684; u .644; I .625 | F-like by this metric, although F also appears ordinarily later; C is weak |
| U5, 78..81 | T .467 | j .520 (mirror+90°); n .481 (mirror+90°); d .469 (90°) | K **1.000**; H .750; F/r .714 | An edited K resemblance, not an authenticated R |
| U6, 84..87 | j .551 | b .618 (mirror); F .615 (mirror+90°); k .567 (mirror+180°) | F .769; d .737; k .714 | No convincing unique letter; T is not preferred |
| U7, 90..93 | j .490 | n .569 (mirror+90°); e .520 (90°); j .490 | b .750; h/q .688 | No convincing unique letter; K is not preferred |

The striking U5/K result deletes **all six pixels of K's main vertical stem**,
then rotates 270 degrees and normalizes the result. This is a single straight
stroke under the declared menu, but a substantial change to the character.
It does not make U5 a proven K. U2 and U3 both become I-like after the same
two-pixel removal with different reflections, which illustrates ambiguity.
No unusual glyph has an exact unedited match under this normalization and the
eight symmetries. Ordinary native controls recover the expected letter at rank
one for **8/10** glyphs; H ranks third and P seventh. Allowing independent
rotations/reflections reduces this to **5/10**; square padding gives 6/10,
in-box stroke edits 5/10, and external-margin edits 4/10. These controls warn
against interpreting a winning resemblance as a dependable transcription.

The [validation receipt](../results/altar_keyword_alphabet_20261023/VALIDATION.json)
checks **364** native area scores against an independent exact rational
rectangle-intersection implementation: maximum difference **zero**. All seven
leading extended-stroke witnesses replay to their saved score. This validates
the arithmetic, not the historical letter assignments. Local contact sheets
were visually inspected and remain ignored.

## Ring artwork as an auxiliary comparison

The named large ring and heart were also compared as **unlabelled shapes**.
The [art receipt](../results/altar_keyword_alphabet_20261023/ART_COMPARISON.json)
records raw-pixel thresholds, centres, radii, sector hashes and scores. The
earlier 24/18-glyph counts define the sector numbers. Boundary phase is chosen
only to minimize ink near the equally spaced sector boundaries, not to match
an altar glyph: 7.5 degrees for the large ring and 18.25 for the heart.
Sampling uses half-degree angular steps and one-pixel radial steps; off-image
heart samples are background. This is approximate segmentation, with possible
split strokes, and does not replace the earlier native tracing.

Best unlabelled-sector overlaps for U1..U7 are respectively **.514, .467, .422,
.370, .437, .511, .371**. They do not supply a persuasive independent mapping.
Assigning those sectors the previously proposed MAGICK/heart letters would
add another transcription dependency, not a developer-authored label map.
There is no authenticated R/T exemplar here. No additional tablets were
extracted: their known strings do not themselves label the seven variant
shapes. This comparison is complete for the two named bands, not every rune
in the game's art library.

## Combining letter constraints and shape evidence

All **226,800** seven-letter orders from the A-start/Q-unassigned scenario were
enumerated and scored by the mean of their seven already-saved letter overlaps.
The Q-confirmed and no-earlier-A sensitivities enumerate 181,440 and 50,400
orders respectively. These calculations never read ciphertext. The highest
scores vary substantially with the comparison convention:

| Comparison convention | Highest-scoring order(s) | Best mean overlap | `MGICRTK` mean overlap | `MGICRTK` rank among 226,800 |
| --- | --- | --- | --- | --- |
| Native orientation | IKMGTQC | .448639 | .312820 | 175,596 |
| Any of eight symmetries | IGQUCKM / IGQUMKC | .482634 | .400696 | 140,126 |
| Preserve aspect ratio, any symmetry | ICQUGKM / ICVUGKM | .377393 | .274731 | 217,889 |
| One in-box stroke, any symmetry | SCIUKGM | .707081 | .577775 | 84,142 |
| One stroke with external margin, any symmetry | ZIGUKCM | .753657 | .631403 | 68,231 |

These are **score leaders, not identified or linguistically supported orders**.
Ranks use the saved six-decimal letter scores and competition ties. No scoring
convention yields a stable complete transcription. No per-letter or mean
similarity is a calibrated likelihood; the ranks cannot assign a probability
to the phrase or reject a different artist's rune style. In particular, the
glyph evidence does **not** independently support M G I C R T K in that order.
U4/C and U1/M are especially weak even under the permissive menu. A later
confirmatory 5,040-order comparison restricted to the community's exact
{C,G,I,K,M,R,T} set is also retained in the combination receipt, without
treating that set as independently identified. `MGICRTK` ranks **3,888/5,040**
by symmetry overlap within that fixed set, versus 3,438 native, 4,469 with
aspect preservation, 2,009 with in-box stroke edits, and 1,827 with the external
margin. Even granting R/T membership does not recover the proposed order.

## English and Finnish keyword examples

The disclosed phrase does deduplicate exactly as claimed:

`a bad magic card trick -> A B D M G I C R T K`.

Appending the unused A..Z letters then gives:

`ABDMGICRTK EFHJLNOPQSUVWXYZ`.

It fits every ordinary full letter, and fits the two fragments **if** those
fragments are A and Q. That is a clean mathematical fit, not independent
evidence for the seven assignments. No exact order is established by the
glyphs, so there is no defensible list of phrases with a *glyph-validated*
seven-letter order. The following small, explicitly constructed comparison
list instead shows compatibility with the conditional membership constraint:

| Language/status | Phrase or word list | Deduplicated A..Z letters | Interpretation |
| --- | --- | --- | --- |
| English, owner-disclosed community candidate | a bad magic card trick | **ABDMGICRTK** | Correct fit, exact seven order unverified |
| English, constructed shorter variant | a bad magic trick | **ABDMGICTRK** | Same required set; T/R order differs |
| English, constructed extension | a bad magic card trick: abracadabra | **ABDMGICRTK** | Same alphabet, demonstrating phrase nonuniqueness |
| English, constructed alternative | a bad, grim card trick | **ABDGRIMCTK** | Same required set, another order |
| Finnish word list with personal name and loanword, constructed | Abdi, magia, crack, tikka | **ABDIMGCRKT** | Same required set; deliberately artificial, no natural-sentence or historical-source claim |
| Finnish-related rejected comparison | Abrakadabra, magia, kortti | **ABRKDMGIOT** | Does not begin ABD; does not fit this prefix |
| Magic word alone, rejected comparison | Abrakadabra | **ABRKD** | Neither the required prefix nor ten distinct letters |

The Finnish word-list example is **not a recovered clue**. The loan spelling
`crack` is listed in [Wikisanakirja's Finnish entry, revision 4789024](https://fi.wiktionary.org/w/index.php?title=crack&oldid=4789024).
A narrow lexical lookup did not provide a readable official dictionary entry;
that access limit is retained in the
[lexical receipt](../results/altar_keyword_alphabet_20261023/LEXICAL_RECEIPT.json).
No Finnish dictionary,
game text, or phrase corpus was searched exhaustively, and no independently
sourced natural Finnish phrase with the required prefix was identified.
These examples are all A..Z-only; no accented letters were silently removed.
The same deduplicated alphabet belongs to indefinitely many phrases obtained
by appending already-used letters. Even a future exact alphabet transcription
would therefore not uniquely identify the original wording.

## Implication, reproduction and stop

**Verdict:** the row has an ordered remainder consistent with a conventional
short-keyword alphabet. That makes the interpretation plausible, but the
boundary, fragments and unusual glyph identities are unresolved. The particular
“a bad magic card trick” construction is mathematically compatible and remains
confirmatory; the font and ring pixels do not authenticate it. The unusual
forms' existence supports an artwork distinction, not those seven particular
letters as a developer-defined class.

A confirmed keyed alphabet could motivate a future hypothesis about a lookup
order or initial deck, but supplies neither an 83-card order nor a read/update
rule, action bank, reset convention, letter classes or a decoder. This report
gives no evidence that the altar alphabet is used by the Eyes. All earlier
exact-original-key gates, stopped campaigns and preservation receipts remain
unchanged. The result is **UNCLEAR for the cipher**, with a useful conditional
artwork pattern rather than credible cipher SIGNAL.

The [source script](../scripts/altar_keyword_audit.py) and compact receipts are
committed; extracted images, complete all-glyph score dumps, dependencies and
inspection views remain under ignored `generated/`. The
[manifest](../results/altar_keyword_alphabet_20261023/GENERATED_MANIFEST.json)
records sizes and SHA-256 hashes. From the repository root, with the named
local inputs available:

```powershell
python -m pip install --target results/altar_keyword_alphabet_20261023/generated/deps Pillow==12.0.0
python scripts/altar_keyword_audit.py shapes
python scripts/altar_keyword_audit.py extended-strokes
python scripts/altar_keyword_audit.py art
python scripts/altar_keyword_audit.py combine
python scripts/altar_keyword_audit.py validate
python scripts/build_research_map.py
node tests/test_research_map.cjs
python scripts/check_artifact_budget.py
```

`shapes` verifies exact saved scores/rectangles/input hashes on replay rather
than overwriting the first morphology receipt. The original oversized pretty
JSON is retained ignored; its compact committed serialization has identical
parsed data, with both hashes in the
[formatting receipt](../results/altar_keyword_alphabet_20261023/FORMATTING_RECEIPT.json).
An initial auxiliary heart sampler's out-of-image error was corrected to
background sampling before that auxiliary receipt completed; primary font
scores were unaffected. The first replay checker also compared in-memory
rectangle tuples with JSON lists; canonicalizing their types corrected the
checker and the exact data replay passed. The validation receipt retains these implementation
limits and corrections. No historical research artifact was rewritten.

Validation completed: exact initial morphology replay; 364/364 independent area
checks; 7/7 stroke-witness replays; all generated-file hashes verified; all
11 research-map tests; whitespace checks; and the staged artifact budget.
The nine result receipts add **782,457 bytes** after Git's text normalization;
the largest is **513,402 bytes**. No image or dependency is staged.

The best next bounded task is to find an **independently labelled exemplar for
the seven forms in pre-2020 artwork or source files**. This run stops after
documentation checks, commit and push. No further research is authorized by
this report.
