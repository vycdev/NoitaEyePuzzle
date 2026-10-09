# Noita Eye Messages: two reproducible checks

**Draft — not posted. October 9, 2026.** The puzzle remains unsolved and this
investigation has stopped. These are bounded checks, not a decoder or new theory.

## Mod-101 and selection

We reproduced mvelzel's reported closures and tested nested families of sums,
differences, alternating sums and XOR, including marker/first-symbol choices,
messages, rows, subsets, tries and both directions. Common label permutations
preserve lengths, shared headers, equality patterns and no adjacent repeats.

Each cell gives **unrestricted / marker-fixed null exceedances**, out of 20,000
per policy, matching or exceeding the declared score for the observed closures:

| Family | All moduli 2..257 | Prime moduli 2..257 | Fixed 101 |
| --- | ---: | ---: | ---: |
| SMALL | 2 / 2 | 1 / 0 | 0 / 0 |
| MEDIUM | 15,284 / 16,226 | 5,273 / 5,356 | 26 / 28 |
| LARGE | 20,000 / 20,000 | 7,820 / 7,698 | 35 / 39 |

Broad prime-only rates are 38.49–39.10%; fixing 101 beforehand gives add-one
p=0.0018–0.0020. The frozen overall verdict remains **UNDETERMINED**, reflecting
this sensitivity. The score and finite selection family are explicit assumptions;
they do not reconstruct every historical search. A duplicate-event error was
corrected and independently reviewed; nonlinear equivalence detection is incomplete.

**Discovery order matters:** mvelzel's [archived README](../data/raw/mvelzel_readme.md#L434-L470)
records the message/trie closures first, including the 918-edge trie. The wand
rule was found afterwards by scanning 74 `Random(0,100)` comparisons; 83 occurs
in two duplicated sources. Thus the fixed-101 row assumes a prior absent when
the lead was found. The **no-prior rows are the relevant discovery comparison**.
The wand coincidence is weak independent support, selected through its own search.
This interpretation does not revise the frozen verdict.

## May 2020 build comparison

Every member of the May and October WAK archives was compared: 10,609 versus
12,144 entries; 9,289 identical, 1,112 changed, 1,743 October-only and 208 May-only.
The native placement background is identical. Six later-only eye decorations
do not identify different message data; the established October message and
glyph path is native code.

Five instruction patterns ignoring constants, addresses and register identities
match October but neither May executable. Changed compilation or implementation
can evade them. **UNDETERMINED:** no May message data identified, no absence proof.
The complete inventory and matcher received independent review; no game was run.

[Report, exact scopes and reproduction](../REPORT.md#final-report--october-9-2026).
Credit mvelzel for the original numerical leads; Lymm's formal work supplies the
existing deck-theory context and already assumes the stronger inverse law.
No new theorem or flaw in that qualified theorem is claimed.
