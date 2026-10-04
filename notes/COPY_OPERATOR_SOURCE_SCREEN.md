# One contextual repeat symbol: historical-source comparison

## Why this is a different test

The completed character-only source screens found no matching historical
passages. The calibrated homophonic language search also produced no verified
Eye plaintext. Neither result covers a symbol whose meaning depends on the
previous decoded character.

The [Copiale decipherment paper](https://aclanthology.org/W11-1202.pdf),
printed pages 6-7, describes a colon that doubles the preceding consonant.
It also describes multi-letter symbols and other mechanisms. This motivates
testing a contextual repeat operator; it supplies no evidence of a connection
to Noita. The present rule copies any immediately preceding character and is
not a full implementation of Copiale or a claim about German plaintext.

## Model fixed before the Eye run

Each complete body may have its own ordinary symbol-to-character map and
zero or one special cipher label. Ordinary labels always decode to the same
normalized character; different labels may share a character. The optional
COPY label emits the immediately preceding output character. Every input
label emits exactly one character. COPY is forbidden at the first position,
because this model provides no external seed. Consecutive copies are allowed.

The exact same five reference sections are tested: Finnish and English
Kalevala editions and the three separate English/Latin Newton sections. The
four earlier accent/spacing normalizations remain unchanged, as do both
ciphertext directions and every full-length source offset. No window crosses
between reference sections. Eight bodies, after their initial markers, yield
320 cases; the ninth remains numerically undecoded.

Reversal is evaluated afresh in reversed-body coordinates. The source remains
forward. In particular, a source character preceding a window does not supply
an undeclared COPY seed. Newton transcriptions stay local under the publisher's
terms. Public results must omit their text excerpts.

## Exact predicate and witness

For a candidate source window, call a cipher label inconsistent when its
positions contain different plaintext characters. If no label is inconsistent,
a stationary map already witnesses a match. If exactly one label is
inconsistent, it must be the COPY label. Check that every one of its positions
is later than zero and equals the preceding plaintext character. If two or
more labels are inconsistent, one operator cannot repair the ordinary map.

These conditions are necessary and sufficient. In the one-label case, each
remaining label has a well-defined ordinary character, and all COPY emissions
are checked directly. The method tests all possible opcode choices implicitly;
it does not infer a key from glyph shape or choose a source after seeing a fit.
A unique passing opcode within one window is not a unique decipherment.

## Validation and interpretation

Before Eye data, an independent literal decoder enumerates no opcode and each
possible opcode on all three-label ciphertexts and binary plaintexts of lengths
1 through 6. Explicit cases cover COPY-only matches, consecutive operations,
first-position failure, reversal, Unicode characters and final source offsets.

Zero matches would exclude only the fixed source/window/normalization/reading
combinations under this zero-or-one-copy model. It would not exclude historical
languages, other sources, multi-letter symbols, multiple operators or general
stateful ciphers. A survivor requires a concrete witness, common-key checks if
claimed, controls for chance fitting, and further independent validation.

## Result and checks

The fixed first-eight screen completed on 2026-10-04 with **zero complete
matches**, whether or not a COPY opcode is allowed.

| Reference section | Cases | Window comparisons | Matches |
| --- | ---: | ---: | ---: |
| Finnish Kalevala | 64 | 31,146,000 | 0 |
| English Kalevala | 64 | 45,549,872 | 0 |
| English Emerald Tablet | 64 | 63,120 | 0 |
| Latin Tabula Smaragdina | 64 | 52,464 | 0 |
| Latin Commentarium | 64 | 147,184 | 0 |
| Total | 320 | 76,958,640 | 0 |

These are overlapping window comparisons repeated across policies and bodies,
not independent observations. No p-value or general language exclusion follows.
Both the stationary and COPY-required survivor counts are zero. Allowing an
immediate-repeat operator therefore does not rescue these exact source models.

The independent sequential decoder agreed with the optimized predicate on all
55,986 binary-plaintext/three-label pairs of lengths 1-6, all 15,240 complete
offset cases, 15 named fixtures and two additional offset traps. These include
positive cases that require COPY and fail ordinary stationary decoding.
[Control results](../results/copy_operator_synthetic_checks_v1.json) record the
executed source identities and counts.

Independent source review checked the scanner and first-eight boundary. A
separate result check confirmed all 320 unique corpus/policy/body/direction
cases, their complete offset counts, zero survivors and empty examples. It
used the new result only; no independent full-corpus rerun is claimed.

The [public result](../results/copy_operator_source_screen_v1.json) preserves
all per-case counts and reference/source hashes without reference excerpts.
The local full result is 128,448 bytes, SHA-256
`f08d46a406b16302e2183e9c4edb5028eba5a00be8a52b0582f48eae97f1b959`.
No key, plaintext or solution to all nine messages was recovered.

## Reproduction

The standard Python library suffices. Obtain the exact Newton local reference
snapshot under its publisher's terms as described in the
[Newton screen](HOMOPHONIC_NEWTON_SCREEN.md); the two Kalevala files are archived.
Then use fresh marker/output paths:

```text
python scripts/test_copy_operator_screen.py
python scripts/copy_operator_source_screen.py --started scratch/copy_reproduction_STARTED.json --output scratch/copy_reproduction.json
```

The actual driver creates its marker before opening Eye input and decodes only
the first eight physical records. Full local output may contain source excerpts
if a modified experiment finds matches; the public projection above omits that
field. This optional experiment does not change the older default rebuild.

## General text extension

For a fixed proposed opcode r, set t[0]=c[0], requiring c[0] != r. For later
positions set t[i]=c[i] for ordinary labels and t[i]=t[i-1] for r. Induction
shows that a stationary map F applied to t gives exactly the COPY decoder's
plaintext, including consecutive operators. Each body resets independently;
neither a previous body nor an omitted marker supplies a seed.

This reduction suggests an unknown-text search with one shared opcode and
shared map. The opcode and mapping must be selected on fitting messages only,
with fresh synthetic COPY plants and the same opcode-search budget on nulls.
The transformed sequence can contain adjacent identical labels; the original
ciphertext's no-repeat condition must not be imposed on it. A held-out body
starting with the selected opcode invalidates the unseeded candidate; inventing
a seed or choosing a new opcode from its language score would change the model.
The subsequent [unknown-text study](HOMOPHONIC_COPY_LANGUAGE_SEARCH.md)
implemented this extension, passed known-answer calibration and completed
a fixed first-eight run. It produced no verified plaintext; neither a general
model exclusion nor a recovered mechanism follows.
