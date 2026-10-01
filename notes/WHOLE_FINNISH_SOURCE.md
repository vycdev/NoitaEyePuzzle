# Whole Finnish archive under corrected first-trio character constraints

Every exact-body-length excerpt in the frozen Gutenberg 45046 archive, including its paratext, fails the declared first-trio source test under all four normalizations. The minimal E2 repeat and copied-prefix condition initially leave 28/48/28/48 ordered offset triples. All fail the corrected one-entry-trim character equalities. This is a conditional finite source-pool rejection, not an Eye decoder, an original-source identification or a general cipher exclusion.

Run `python scripts/whole_finnish_source_probe.py` to regenerate `results/whole_finnish_source_probe.json`. The offline standard-library default takes about two seconds. It requires the already tracked full archive at its exact SHA256, the canonical corpus and the standard correspondence registry. It refreshes no sources, reads no installed game, imports no ignored scratch helper, and exports only counts, offsets and hashes. The existing Lumikki-story producer and its output are unchanged.

## Frozen source and normalizations

The source is the complete archived [Project Gutenberg 45046 plain text](https://www.gutenberg.org/cache/epub/45046/pg45046.txt), including its title material, markers and license. Its [metadata page](https://www.gutenberg.org/ebooks/45046) identifies Finnish, release 1 March 2014, update 24 October 2024 and public-domain status in the USA. The title page gives Hahnsson and 1876. These facts do not establish which snapshot existed when the Eye messages were authored or that their creator selected this text.

Tracked bytes: `data/raw/gutenberg_45046_finnish.txt`, 539,923 bytes, SHA256 `b386d3d4aefce523a7e35f6401dce9441b0c4825234516b0d1bbeb3b2ab6bab2`. Original CRLF bytes remain intact. Text is decoded directly as UTF-8 without replacing its original newlines.

The four policies were declared before counting. Uppercase the full stream, then either retain A-Z plus U+00C5/U+00C4/U+00D6 or fold those three characters one-to-one to A/A/O. Each has either letters only or every nonletter run replaced by one collapsed space, with leading and trailing runs removed. No additional Unicode normalization, AE/OE expansion, title/body concatenation, story boundary selection, rewritten phrasing or padding is applied. Explicit codepoints avoid terminal encoding changing the Finnish letters. The independent implementation agrees with the existing Lumikki normalization on the complete archive.

Every contiguous excerpt at every valid normalized offset is admitted. Offset multiplicities remain distinct even when excerpt hashes coincide. This whole-stream pool contains the normalizations of any contiguous story/body excerpt under these rules, and also allows cross-boundary material. That makes it broader than a story-only pool; normalized character units are not asserted to be bytes or original cipher units.

## Premises and finite filters

The first filter takes every length-117 E2 excerpt satisfying only `E2[46:53] = E2[81:88]`. The corrected 14 retained character equalities already documented in the Lumikki audit imply this seven-character repeat at gap 35.

For each surviving E2 prefix of length 24, the next filter takes every length-98 E1 and length-102 W1 excerpt with that same prefix and three pairwise different characters at index 24. The exact copied-prefix premise requires selected-rank emission, one shared fixed injective character-to-rank map, a common body reset and deterministic updates. Equal prior plaintext gives equal states, and at the first differing character the injective map and permutation deck give different outputs. This argument does not automatically apply to arbitrary GAK, homophones or different resets.

The standard registry then supplies all correspondence specs whose two endpoints lie in E1/W1/E2, using `load_case("eye", "suffix")`. Starts are zero-based body offsets, with the leading marker separate. One entry column is omitted, leaving these five eight-character equalities:

| Map | Reference slice | Other slice |
| --- | --- | --- |
| 0 | E1[40:48] | E1[68:76] |
| 1 | E1[40:48] | W1[40:48] |
| 2 | E1[40:48] | W1[70:78] |
| 3 | E1[40:48] | E2[45:53] |
| 4 | E1[40:48] | E2[80:88] |

There are 40 paired columns. Their interpretation as common normalized plaintext characters remains conditional on the selected action-window model and injective character map. No full-entry columns or two-entry tail-specific policy are introduced. No ordinal character codes, numeric key, ciphertext repair or cipher table are fitted.

## Exact counts and certificates

| Policy | Normalized length | E2 repeat excerpts | Prefix-supported offset triples | Final triples |
| --- | ---: | ---: | ---: | ---: |
| Finnish letters | 414,691 | 39 | 28 | 0 |
| Finnish letters and spaces | 483,763 | 62 | 48 | 0 |
| Folded letters | 414,691 | 40 | 28 | 0 |
| Folded letters and spaces | 483,763 | 70 | 48 | 0 |

Each policy initially has exactly one supported E2 offset and one prefix group. The letter E2 offset is 400,479; the space E2 offset is 743. Every initial participating excerpt is retained with its normalized start/end, excerpt hash and next-character hash. The prefix counting formula subtracts same-next-character pairs from the two branch-domain product, while excluding E2's branch character. Independent Cartesian enumeration of the actual 36/81/36/81 participating E1/W1 pairs reproduces 28/48/28/48.

Every one of the five specs independently rejects every initial triple: 152 triples, 760 complete spec tests and 6,080 character comparisons. The result stores the complete per-triple tests using indices into the source-reference lists. Each failed spec saves its first mismatching relative column and two unequal single-character hashes; no source text is printed.

Map 0 alone suffices. It rejects all six participating E1 offsets in each letter policy and all nine in each space policy. Its first mismatch is at trimmed relative column 0 everywhere except space offset 476,663, where it is at column 1. Minimal per-E1 rejection certificates are saved separately, so the final zero does not require trusting a search procedure or a source ranking.

## Body and paratext classification

Classification happens after selection and never removes an offset. The literal START marker line occupies decoded raw-character span `[854,935)`, the END line `[494523,494602)`, and the body between them is `[935,494523)`. Every normalized unit is mapped to the raw decoded character which generated it. A collapsed space originates at the first nonletter in its run. This gives normalized body-origin intervals `[668,400035)` for letters and `[808,466192)` for spaces. Normalizing stripped raw prefixes gives space lengths 807/466,191 instead; the one-unit difference is the boundary separator, and both conventions are explicitly recorded.

| Policy | Qualifying E2 inside body | After END | Crossing a body boundary |
| --- | ---: | ---: | ---: |
| Finnish letters | 22 | 17 | 0 |
| Finnish spaces | 24 | 7 | 31 |
| Folded letters | 23 | 17 | 0 |
| Folded spaces | 32 | 7 | 31 |

The prefix-supported letter E2 lies after END. The prefix-supported space E2 crosses START. These classifications explain where the relaxed matches occur; they are not post hoc exclusion rules. Both remain in the finite test and are rejected by the same character constraints as the rest of the pool.

## Controls and limits

The producer checks explicit Finnish diacritic/space normalization and origin mapping, plus 120 independent Cartesian toy source cases. A synthetic source uses the actual 98/102/117 lengths, prefix length 24 and all 40 retained columns. Its six omitted entry characters differ. The full pipeline recovers its known offset assignment 0/98/200 under all four policies. An independently materialized selected-rank cipher with a fixed injective map, shuffled deck and common reset produces 317 outputs and verifies the shared prefix followed by three different outputs. Calibration text stays in memory; it is not guessed Eye plaintext or a recovered source.

The result records the frozen source hash, corpus/registry file hashes and producer hash. It has no timing fields, current-date fields, solver dependency or key search. Repeated default runs must produce identical UTF-8 LF bytes.

Root independently rebuilt the six raw first-family windows and forty trimmed columns, normalized the whole book with a separate regex implementation, and replayed all 152 triples, 6,080 comparisons, match counts, mismatch hashes and minimal map-0 coverage without importing this producer. A second peer independently matched all four source pools, all 760 spec tests and 64 participating source-reference origin classifications, including the START/END bounds. Both reviews passed; classification remained metadata only. Root also verified the original 8,791 CRLF pairs and raw-source hash.

The conclusion requires the specified source edition, normalizations, excerpt framing and character/action premises. Other texts, rewriting, translations, homophones, block or byte units, different source combinations and reset policies remain outside. The retrospective Lumikki word association is not upgraded to a key, and these source counts do not establish original author intent. No full Eye plaintext or reencryption has been recovered.

Producer SHA256: `3762bf7611d04aa913a8add13203103ae8fa1fcc2a406ca53911a8a7ffaf1904`.

Result SHA256: `7be2946f1d1ceefc25a336aa36120f0fa448b31f74660e7fe74de63a6c82ca7f`.
