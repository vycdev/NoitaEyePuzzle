# Check of GATHER_2175 (Codex checker, GPT-6, 2026-12-02 14:51:17–2026-12-02 14:56:13 UTC)

## Summary

All four Information rows are accurate within their stated scope, and all five listed sources are accessible and relevant.
The public manifest and the November 22 post connect the message-named archive file to Lymm's advertised attachment.
I reproduced the size match. The 5,723-byte file has 128 LF endings, which would bring it to the listed 5,851 bytes under CRLF.
The generator gives defaults and a separate toy example. The two selected November matches still lack the settings needed to reproduce them.
The code's base-map composition also differs from the literal order described in the November 21 post when both are read as index maps.
The DeckLab history largely repeats earlier coverage, and the COPYSPAN item restates a recorded limit on inferring copies.
The reciprocal-fragment comparison points to I2167-1. The checkpoint proposes zero ideas of its own.

## Counts

| | in note | checked | CONFIRMED | PARTLY | WRONG | UNREACHABLE | NOT A FACT | ALREADY KNOWN |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Information | 4 | 4 | 4 | 0 | 0 | 0 | 0 | 3 |

| | in note | checked | NEW AND SOUND | DUPLICATE | ALREADY TESTED | CONTRADICTED | VAGUE |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Ideas | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

| | listed | checked | problems |
| --- | ---: | ---: | --- |
| Sources | 5 | 5 | 0 problems with listed rows. Five distinct supporting documents are cited in the Information table. |

## Information items

| # | item (short) | verdict | Evidence |
| --- | --- | --- | --- |
| F2175-1 | Attachment manifest, message-ID copy and byte count | CONFIRMED | Manifest row 999 has message `1441610628665184386`, Lymm, `deck_cipher.py`, 5,851 bytes and a CDN URL containing attachment ID `1441610628039970836`. The archive README lines 100–108 say “downloaded attachment bodies”. The pinned generator path uses the message ID. The fetched file has 5,723 bytes, 128 LFs and zero CRs. Converting the LFs to CRLF gives 5,723 + 128 = 5,851 bytes. The arithmetic corroborates the archive linkage and leaves exact byte identity unproved. Step 2167 had the attachment locator and its 404s. The working message-ID path and size check add evidence. [Manifest row](https://github.com/lamia-zamia/Noita_eyes/blob/6dfd9022505e73b46e5481450cea65f2b9b0ef7f/corpus/attachments.tsv#L999) · [Archive README](https://github.com/lamia-zamia/Noita_eyes/blob/6dfd9022505e73b46e5481450cea65f2b9b0ef7f/README.md#L100-L108) · [Fetched generator](https://raw.githubusercontent.com/lamia-zamia/Noita_eyes/6dfd9022505e73b46e5481450cea65f2b9b0ef7f/corpus/files/1441610628665184386_deck_cipher.py) · [Prior access record](../../results/gather_2167_20261130/COMMUNITY_READING.md#practice-demonstrations-behind-the-december-summary) |
| F2175-2 | Random mapping construction and defaults | CONFIRMED · ALREADY KNOWN in part | Lines 19–25 define the index-zero identity. Lines 64 and 77–102 limit the mapping family, draw repeatedly from the same index list, and accept a candidate only if its top target is nonzero and unused. Lines 44–57 use the identity deck by default and update before the top-card read for alphabet characters. Other characters pass through. Lines 107–129 set A–Z then 0–9, shift 26, decimation 3 and three draws, call the random constructor and print a toy example. The file supplies no seed or selected map. The numeric parameters and action-before-read convention were known at the practice-family level. The exact defaults and sampling details are evidence from the newly located code. Its `p2[p1]` composition yields `3(i+26) mod 83` for the base index map. A literal reading of the November 21 order as an index map gives `3i+26 mod 83`. The actual run order remains unreported. [Generator](https://github.com/lamia-zamia/Noita_eyes/blob/6dfd9022505e73b46e5481450cea65f2b9b0ef7f/corpus/files/1441610628665184386_deck_cipher.py) · [November account](https://github.com/lamia-zamia/Noita_eyes/blob/6dfd9022505e73b46e5481450cea65f2b9b0ef7f/corpus/threads/silm%C3%A4-cryptography-817530812454010910.md#L55914-L55919) · [F2167-1 and F2167-8](../gather/GATHER_2167.md#information) |
| F2175-3 | DeckLab's February development | CONFIRMED · ALREADY KNOWN in part | The first README lines 9–18 say “automatically generated randomly on page load”, specify four swaps per input symbol and name the ordered A–Z initial deck. The February 19 UTC patch initializes `generateSlidingWindowMapping()` and adds the `Randomize Deck` control. The February 22 UTC README lines 26–36 distinguish 26 ciphertext symbols from 83 and state a constant default with four swaps and one rotation. The February 23 UTC patch prevents a swap from returning the old top card, as recorded by F2167-2. The earlier community receipt also records the random start, switch to a constant default and later rotation plus four swaps. This row adds direct pins for the intermediate revisions. [February 16 README](https://github.com/jacoblnd/DeckLab/blob/a9f303bcab/README.md) · [February 19 patch](https://github.com/jacoblnd/DeckLab/commit/c6251b7ee7.patch) · [February 22 README](https://github.com/jacoblnd/DeckLab/blob/59db7604ab/README.md) · [February 23 patch](https://github.com/jacoblnd/DeckLab/commit/20f84622111240b571783a2124c24dbf6342f774.patch) · [Earlier community receipt](../../results/gather_2167_20261130/COMMUNITY_READING.md) |
| F2175-4 | Scope of the COPYSPAN rejection | CONFIRMED · ALREADY KNOWN | COPYSPAN lines 5–11 record that all 18 inherited 34-cell windows failed the fixed-bijection pattern test and say “A remaining equal-plaintext tie is a model hypothesis”. That result applies to the inherited full windows. Shorter matches alone leave source identity unresolved. Applying that limitation to the practice examples is the gatherer's interpretation. The result and qualification already appear in COPYSPAN, with the failed alignments also recorded in the step 1221 ledger. [COPYSPAN](../COPYSPAN_20261109.md#L5-L11) · [Step 1221 ledger](../IDEAS.md#daily-summary--november-9-2026-step-1221) |

I searched the fact and statement ledgers, the idea ledger, the research map, the README and earlier gathering notes for the IDs, filenames, revisions and distinctive mechanism wording. The ALREADY KNOWN count includes the explicitly identified overlaps in F2175-2 and F2175-3. The later ledger entry for step 2175 records this same checkpoint. [EYE_FACTS](../EYE_FACTS.md) · [DEV_STATEMENTS](../DEV_STATEMENTS.md) · [IDEAS](../IDEAS.md) · [Research map](../../data/research-map.json) · [README](../../README.md)

The November archive labels the two variants as matching and differing input in the second unaligned section, with one result described as “one of many matches with different randomly chosen settings”. The posted examples omit selected maps, seeds, initial decks and trial counts. The November 22 example-program post and December 4 links point to the program and the demonstrations separately. [November 21 examples](https://github.com/lamia-zamia/Noita_eyes/blob/6dfd9022505e73b46e5481450cea65f2b9b0ef7f/corpus/threads/silm%C3%A4-cryptography-817530812454010910.md#L55921-L55943) · [November 22 attachment post](https://github.com/lamia-zamia/Noita_eyes/blob/6dfd9022505e73b46e5481450cea65f2b9b0ef7f/corpus/threads/silm%C3%A4-cryptography-817530812454010910.md#L56177-L56180) · [December 4 links](https://github.com/lamia-zamia/Noita_eyes/blob/6dfd9022505e73b46e5481450cea65f2b9b0ef7f/corpus/threads/silm%C3%A4-cryptography-817530812454010910.md#L61653-L61659)

## Ideas

| # | idea (short) | verdict | pointer or reason | promise 1–5 | sharpest prediction | cheapest test, cost |
| --- | --- | --- | --- | --- | --- | --- |

The dash row points to an earlier proposal. I2167-1 already spells out the reciprocal four-letter fragments, the glyph-mask prediction and the matched controls. This reference contributes zero Idea items or promise scores. [I2167-1](../gather/GATHER_2167.md#ideas)

## Sources spot-check

I opened all five listed sources. Each has a distinct body, and each contains the material its row describes. The web reader could not open the GitHub blob links. The corresponding pinned raw URLs and the public DeckLab patch supplied the bodies, including the February 19 change whose public API returned HTTP 403.

| # | Result |
| --- | --- |
| S2175-1 | The public raw file has the constructor, defaults and toy example. The archive commit marks the message-named path as added on October 14, 2026. The manifest and November 22 post date the advertised attachment to November 22, 2025. [Raw generator](https://raw.githubusercontent.com/lamia-zamia/Noita_eyes/6dfd9022505e73b46e5481450cea65f2b9b0ef7f/corpus/files/1441610628665184386_deck_cipher.py) · [Archive commit](https://github.com/lamia-zamia/Noita_eyes/commit/6dfd9022505e73b46e5481450cea65f2b9b0ef7f) |
| S2175-2 | ISOCOPY specifies fixed entrance charts and the conditional full-window bijection. Its reported rejection concerns that premise, leaving partial copies open. [ISOCOPY](../ISOCOPY_20261109.md#L13-L15) |
| S2175-3 | COPYSPAN documents the failed inherited alignments and treats residual source ties as assumptions. [COPYSPAN](../COPYSPAN_20261109.md#L5-L11) |
| S2175-4 | UNEQUALFORK83 writes the signed prohibitions under its stated reset and update assumptions. The pilot missed its frozen criterion of complete scores and at least three strict wins in each language, so the public read stayed closed. [UNEQUALFORK83](../UNEQUALFORK83_20261122.md#L17-L26) |
| S2175-5 | LINKEDFORK83 is the step 1634 predecessor cited by UNEQUALFORK83. It links relative maps across bounded site changes. The pilot left cases unresolved, and the Finnish panel could reach at most two of the required three strict wins. The public read stayed closed. “First unread” describes the gatherer's reading sequence. [LINKEDFORK83](../LINKEDFORK83_20261122.md#L17-L26) · [Gathering checkpoint](../../results/gather_2175_20261130/CHECKPOINTS.md) |

## Padding and counting

The note gives no numeric totals. Its tables contain five numbered Sources, four numbered Information items and zero Ideas. The manifest and archive README in F2175-1 and the three pinned DeckLab documents in F2175-3 are five supporting documents outside the numbered Sources list. The note says that existing source credits are retained, so five is the count of listed rows. None of those rows is a search-result page, a duplicate or an unsupported source attribution.

One Information item looks padded. F2175-4 repeats the old COPYSPAN finding and its principal qualification without adding evidence about either demonstration. F2175-3 anchors previously described changes to specific revisions. F2175-1 and F2175-2 document different observations about the same artifact. The unavailable leads, the Idea cross-reference and the unfinished 120-minute reading requirement sit outside the Information count.

CHECK_SUMMARY step=2175 info=4 confirmed=4 partly=0 wrong=0 unreachable=0 notfact=0 known=3 ideas=0 new_sound=0 duplicate=0 tested=0 contradicted=0 vague=0 best_promise=0 padded=1
