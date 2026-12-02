# Check of GATHER_2188 (Codex checker, GPT-6, 2026-12-02 14:38:19–14:44:52 UTC)

## Summary

The seven source bodies support the substance of this incomplete checkpoint. Four information rows are confirmed and three need corrections.\
All three worked examples reproduce the published check digits. ISBN gives 4, GS1 gives 9 and ICAO gives 5.\
GS1 starts the 18-digit example with weight 3, while GTIN-13 starts with weight 1 in the same table.\
Verhoeff's adjacency wording is on printed page 11 and the simple alternating check's blind spots are on page 50.\
ICAO's TD3 composite includes the four field checks and skips nationality and sex. The archived Part 3 document confirms the filler rule.\
The Bech32 insertion/deletion finding is supported by BIP 350, which credits Pieter Wuille alone.\
The checkpoint contains no testable Eye idea to score.

## Counts

| | In note | Checked | CONFIRMED | PARTLY | WRONG | UNREACHABLE | NOT A FACT | ALREADY KNOWN |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Information | 7 | 7 | 4 | 3 | 0 | 0 | 0 | 0 |

| | In note | Checked | NEW AND SOUND | DUPLICATE | ALREADY TESTED | CONTRADICTED | VAGUE |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Ideas | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

| | Listed | Checked | Problems |
| --- | ---: | ---: | ---: |
| Sources | 7 | 7 | 2 |

## Information items

| # | Item | Verdict | Evidence |
| --- | --- | --- | --- |
| F2188-1 | ISBN-13 check and range metadata | CONFIRMED | Appendix 1, §§A1.1–A1.2, pp. 27–28, shows the first 12 digits across the four elements, with the check in position 13. The ordinary digit values receive the weights, and hyphens mark element boundaries. This example has no filler. Recounting `978011000222` with weights 1, 3 gives `9+21+8+0+1+3+0+0+0+6+2+6=56`, so the check is `60−56=4`. The manual says “Not all registration group and registrant combinations are valid” and uses range metadata to split and validate allocations. [ISBN Users' Manual, Appendix 1](https://www.isbn-international.org/sites/default/files/ISBN%20Manual%202012%20-corr.pdf#page=27) |
| F2188-2 | GS1 right alignment and SSCC calculation | PARTLY | Appendix A, p. 70, right-aligns the identifiers at their check positions. The `3,1` sequence starts at N1 for the 18-digit SSCC. GTIN-13's N1 is under weight 1. Across the table, the rightmost data digit takes weight 3. Recounting the SSCC payload `37610425002123456` gives `9+7+18+1+0+4+6+5+0+0+6+1+6+3+12+5+18=101`, and `110−101=9`. The example uses only decimal data in a single identifier. [GS1 Global User Manual, Appendix A](https://www.gs1.ee/doc/download/Global_User_Manual.pdf#page=70) |
| F2188-3 | ICAO 7–3–1 weights and zero-valued filler | CONFIRMED | Part 3 §4.9 applies 7, 3, 1 left to right by position, takes the remainder modulo 10, assigns A–Z values 10–35 and gives `<` value zero. Appendix A Example 2 assigns weights even to the three filler positions in `AB2134<<<`. Recomputed `70+33+2+7+9+4+0+0+0=125`, so the check is 5. [ICAO Part 3, §4.9](https://www.icao.int/sites/default/files/publications/DocSeries/9303_p3_cons_en.pdf#page=27), [Appendix A, Example 2](https://www.icao.int/sites/default/files/publications/DocSeries/9303_p3_cons_en.pdf#page=51) |
| F2188-4 | TD3 field checks and composite | CONFIRMED | Part 4 §4.2.4 gives check positions 10, 20, 28 and 43 and composite position 44 on the lower line. The composite covers 1–10, 14–20 and 22–43, including the field checks. “Positions 11-13 and 21 are excluded” refers to nationality and sex in §4.2.2.2. For the unused personal-number field filled with `<`, position 43 may be `0` or `<` at the issuing authority's option. [ICAO Part 4, field table](https://www.icao.int/sites/default/files/publications/DocSeries/9303_p4_cons_en.pdf#page=27), [composite table](https://www.icao.int/sites/default/files/publications/DocSeries/9303_p4_cons_en.pdf#page=32) |
| F2188-5 | Verhoeff's error classes and alternating-check limits | PARTLY | “digits are adjacent” is on printed p. 11 (PDF p. 15). Twin errors begin there and jump transpositions are defined on printed p. 12. The biquinary construction's coverage of all single errors and adjacent transpositions is stated on p. 47. The simple alternating sum's misses are on printed p. 50 (PDF p. 54), in §2.3.0. Printed p. 49 lists code categories. For its alternating `+1,−1` weights the adjacent swap changes the sum by ±`2(a−b)`, which is zero modulo 10 for digits differing by five. A jump transposition swaps across one intervening digit, so the two positions have equal weights. [Verhoeff, pp. 11–12](https://ir.cwi.nl/pub/13045/13045D.pdf#page=15), [checks modulo 10, p. 50](https://ir.cwi.nl/pub/13045/13045D.pdf#page=54) |
| F2188-6 | Bech32 format and substitution guarantee | CONFIRMED | The Bech32 specification gives a 90-character limit, last-`1` separator, 32-value data-part table, six checksum characters and case rules. Its checksum text states detection of an error “affecting at most 4 characters.” This is the substitution guarantee. The HRP footnote explains the low-five-bit assumption for the appendix's error bounds, and the 2024 disclosure identifies the insertion/deletion weakness. [BIP 173, Specification and Checksum design](https://github.com/bitcoin/bips/blob/master/bip-0173.mediawiki#specification) |
| F2188-7 | Bech32 `q` insertion/deletion and Bech32m | PARTLY | The mechanics are accurate. BIP 350's Motivation says `q` insertion or deletion immediately before final `p` preserves the old checksum, and attributes version 0's protection to its two allowed lengths. The specification changes the final XOR constant from `1` to `0x2bc830a3` for witness versions 1–16 and keeps Bech32 for version 0. The note uses the plural “authors.” BIP 350 credits Pieter Wuille alone. [BIP 350, byline, Motivation and Specification](https://github.com/bitcoin/bips/blob/master/bip-0350.mediawiki) |

The earlier-record check used distinctive names, phrases and example identifiers in `notes/EYE_FACTS.md`, `notes/DEV_STATEMENTS.md`, `notes/IDEAS.md`, `data/research-map.json`, `README.md` and earlier gathering notes. I cross-checked the snapshot before the note's introducing commit (`a414902e6^`). The earlier record covers analogous Eye checksum and framing work, including [I2160-2](../gather/GATHER_2160.md#ideas) and [Eye facts 101–102 and 152](../EYE_FACTS.md). Those entries describe Eye hypotheses and completed screens. The seven source-specific claims have no earlier match. The ledger summary that names these five source families was added later in `adff014ae`.

## Ideas

| # | Idea | Verdict | Pointer or reason | Promise 1–5 | Sharpest prediction | Cheapest test, cost |
| --- | --- | --- | --- | --- | --- | --- |
| — | No idea admitted | — | The Ideas paragraph requires independent boundaries and symbol values before identifying an Eye rule. It specifies no rule or prediction to test. | — | — | — |

## Sources spot-check

| # | Result |
| --- | --- |
| S2188-1 | Opened the International ISBN Agency's sixth-edition PDF. Appendix 1 contains the calculation and range material on pp. 27–28. [Agency PDF](https://www.isbn-international.org/sites/default/files/ISBN%20Manual%202012%20-corr.pdf#page=27) |
| S2188-2 | Opened the GS1 AISBL release 19.0 PDF from GS1 Estonia and checked the layout and worked example on p. 70. [Manual PDF](https://www.gs1.ee/doc/download/Global_User_Manual.pdf#page=70) |
| S2188-3 | The cited legacy URL returned HTTP 403. The Wayback availability API found the February 17, 2026 capture. I opened the captured eighth-edition PDF and ICAO's current copy, and checked §4.9 and Appendix A in both. The access problem is with the cited route. [Archived PDF](https://web.archive.org/web/20260217025613id_/https://www2023.icao.int/publications/Documents/9303_p3_cons_en.pdf), [ICAO publication PDF](https://www.icao.int/sites/default/files/publications/DocSeries/9303_p3_cons_en.pdf) |
| S2188-4 | Opened the eighth-edition Part 4 PDF. The front matter records Amendment 2 dated February 20, 2026, and the cited sections contain the TD3 position tables. [ICAO publication PDF](https://www.icao.int/sites/default/files/publications/DocSeries/9303_p4_cons_en.pdf) |
| S2188-5 | Opened the original CWI-hosted 1969 tract. The listed page ranges exist and support the stated reading scope. The alternating-check claim in F2188-5 needs p. 50, outside those ranges. [CWI full text](https://ir.cwi.nl/pub/13045/13045D.pdf) |
| S2188-6 | Opened the canonical BIP text on GitHub and checked the specification and checksum design against the same source's raw text. Wuille and Maxwell are credited. [BIP 173](https://github.com/bitcoin/bips/blob/master/bip-0173.mediawiki) |
| S2188-7 | Opened the separate BIP 350 text on GitHub and checked the Motivation and Specification against its raw text. It addresses a defect of BIP 173 and specifies a different checksum constant. [BIP 350](https://github.com/bitcoin/bips/blob/master/bip-0350.mediawiki) |

All seven listed rows identify distinct source bodies that could plausibly have been read. The two flagged source rows concern the legacy link and the missing printed page. The source table contains no search-result pages or duplicate rows.

## Padding and counting

The checkpoint gives no numeric totals. Its actual counts are seven listed sources, seven numbered information items and zero ideas, consistent with the checkpoint text. The opening bullets summarize the body and carry no separate information IDs. The Damm listing and failed GS1 webpage appear outside the Sources and Information tables. No numbered row is padded.

CHECK_SUMMARY step=2188 info=7 confirmed=4 partly=3 wrong=0 unreachable=0 notfact=0 known=0 ideas=0 new_sound=0 duplicate=0 tested=0 contradicted=0 vague=0 best_promise=0 padded=0
