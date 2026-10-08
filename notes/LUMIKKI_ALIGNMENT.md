# Lumikki source proof after entry correction

The archived full-entry source fingerprint was stronger than the corrected 177-column character premise. A new finite test using only retained columns still rejects the frozen Finnish Lumikki story: no length-117 excerpt satisfies E2's required seven-character repeat at body positions 46..52 and 81..87. Only 14 registered character equalities imply this condition. No copied-prefix, cipher key, codebook, deck or reset assumption enters this new count. The plaintext-equality interpretation itself remains conditional.

Run `python scripts/lumikki_alignment_probe.py`. Default regeneration is offline over the tracked primary text, with its exact SHA256 required. It reads no installed game, ignored cache, historical research helper or prior Lumikki output, and performs no catalog scan, Cessation walk or key search. The tracked lore helper loads the canonical messages and registered-context inputs from `data/derived/messages.json` and `results/nonlinear_feedback.json`, and supplies hash helpers.

## What changes in the old source argument

The inspected [primary source script](https://github.com/mvelzel/eye-vibe/blob/0ba8ca9ed4660d74f68abafa3e4743935222e885/scripts/search_lumikki_source.py) calls [first_family_source_matches](https://github.com/mvelzel/eye-vibe/blob/0ba8ca9ed4660d74f68abafa3e4743935222e885/src/eye_mystery/source_fingerprints.py), which requires full 18-character repeats at gaps 30 and 35 and a nested full nine-character repeat at gap 28. Those include entry columns omitted by the weaker policy. Its reported zero count alone therefore does not prove the corrected seven-character source condition impossible.

The separate [message-tree helper](https://github.com/mvelzel/eye-vibe/blob/0ba8ca9ed4660d74f68abafa3e4743935222e885/src/eye_mystery/source_message_tree.py) uses exact message lengths and copied-prefix structure, without any repeated-window entry columns. Its rejection remains unaffected within its narrower pool of lines, punctuation-ended sentences and blank-line paragraphs normalized to length 90..145. That prefix argument needs selected-rank emission, a fixed injective character-to-rank map, common reset and deterministic updates; it does not reject arbitrary GAK. The exact supporting report is the [LUMIKKI storage-word section](https://github.com/mvelzel/eye-vibe/blob/0ba8ca9ed4660d74f68abafa3e4743935222e885/docs/research-log.md#the-lumikki-storage-word-lead). The new producer records inspected URLs and content hashes; none of that historical code is executed.

## Frozen primary source and framing

[Project Gutenberg ebook 45046](https://www.gutenberg.org/ebooks/45046) is Finnish, released 1 March 2014, last updated 24 October 2024, and marked public domain in the USA. Its title page names J. A. Hahnsson as translator and Helsinki, 1876. The archived current [plain text](https://www.gutenberg.org/cache/epub/45046/pg45046.txt) is 539,923 bytes, SHA256 `b386d3d4aefce523a7e35f6401dce9441b0c4825234516b0d1bbeb3b2ab6bab2`, at `data/raw/gutenberg_45046_finnish.txt`. Its original CRLF bytes are retained. This is not a certified 2014 byte snapshot or evidence that the Eye author used this edition.

Before counting, the old literal boundary was fixed: the line matching `^Lumikki\.\s*$` through immediately before the next line matching `^28\.\s*$`, in multiline mode. Chapter number 27 and the next tale remain outside. Separate title-included and title-excluded variants use decoded raw-source character spans `[281370,299265)` and `[281383,299265)`. No adjoining text is added.

Four frozen normalizations uppercase the stream, then either retain Finnish A-Z/Å/Ä/Ö or fold Å/Ä to A and Ö to O; each has letters-only and nonletter-runs-to-collapsed-space variants. Folding is one character to one character, matching the old helper's diacritic rule; no AE/OE expansion is used. Every exact-body-length contiguous excerpt at every valid normalized offset is admitted, a broader pool than the old fragment selection. There is no source ranking or rewritten phrase.

## Minimal retained-column certificate

For each relative column `j=2..8`, registered map 3 equates `E1[39+j]` with `E2[44+j]`, and map 4 equates the same E1 character with `E2[79+j]`. Thus the 14 character equalities imply

`E2[46:53] = E2[81:88]`.

These are zero-based body offsets, with the leading marker separate. The resulting width-seven repeat has gap 35. The producer reconstructs these paths directly from the registered contexts, rather than borrowing the old 18-character fingerprint.

| Normalization | Included / excluded normalized length | E1 valid repeat clips | W1 valid repeat clips | E2 valid repeat clips |
| --- | ---: | ---: | ---: | ---: |
| Finnish letters | 14,450 / 14,443 | 1 | 3 | 0 |
| Finnish letters and space | 16,795 / 16,787 | 0 | 1 | 0 |
| Folded ASCII letters | 14,450 / 14,443 | 3 | 3 | 0 |
| Folded ASCII letters and space | 16,795 / 16,787 | 0 | 2 | 0 |

Counts are identical under the two title boundaries. E1 and W1 columns report their necessary seven-character self-repeats at gaps 28 and 30. All E2 domains are empty, so no nine-excerpt assignment satisfies the conditional 177-character premise. Exact surviving E1/W1 offsets and clip hashes remain in the result; they are not proposed plaintexts. The separate stronger 191-column interpretation is also counted and fails, but is unnecessary for this certificate.

## Checks and limits

The source matcher agrees with independent Cartesian enumeration in 120 synthetic clip-triple cases. A synthetic stream with the actual three body lengths and required offsets recovers its known planted source assignment; literal diacritic/space controls verify the normalization rules. Root independently extracted the story using a separate anchored heading regex and independently normalized it: direct comparison reproduces all eight stream lengths/hashes and all E1/W1/E2 support counts, without importing this producer. It also independently checked the raw context offsets behind the 14-edge certificate.

A complete second default run reproduces all 61,651 result bytes exactly in UTF-8 with LF. The archived relative path uses portable forward slashes. No source snippets, story prefixes or guessed plaintext are exported by the result. The only full source archive is the primary public-domain text, with its provenance recorded by root.

The lowercase Lumikki CRC-32/BZIP2 halfword association remains retrospective, with an unknown original lookup universe; it is not a key or independently specified source selector. These counts address only this frozen edition, boundaries, normalization units and conditional character equalities. Alternate sources, rewritten/translated passages, other framing and plaintext interpretations remain open. No Eye plaintext or reencryption has been recovered.

Result `results/lumikki_alignment_probe.json` SHA256: `e62805bde4167aa748d6a95f642652555c45edc596562b2da23dc6eb76e8fafc`.

An October 8 packing review adds no new test: fixing the stored high word
necessarily fixes part of the base-7 rendered prefix, regardless of the low
word. This follows from storage arithmetic already verified above. The selected
CRC match supplies no additional relation to another chunk or message without
a separately specified construction rule. No word-list or seed search followed.
