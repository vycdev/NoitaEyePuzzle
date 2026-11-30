# Step 2188 — Printed check characters (incomplete checkpoint)

- A printed check depends on the declared field, symbol values and reading order.
- ISBN uses one check over several identifier elements; passing arithmetic does not validate all assigned ranges.
- Passport checks protect individual fields and a specified composite that skips some positions.
- A check can miss some error patterns; the source's assumptions matter.
- No readable Eye text appeared; this is source reading only, not an Eye test.

This is an incomplete checkpoint. The 120-minute active-reading requirement has not been met; do not count this as a completed gathering run. All dates below are 2026-11-30 UTC. Exact quotations are short extracts from the respective sources.

## Sources

| ID | Body and location read | Scope |
| --- | --- | --- |
| S2188-1 | [International ISBN Agency, *ISBN Users' Manual*, appendix 1](https://www.isbn-international.org/sites/default/files/ISBN%20Manual%202012%20-corr.pdf) | Check digit and allocation ranges, pp. 27–28. |
| S2188-2 | [GS1 Global User Manual, release 19, appendix A](https://www.gs1.ee/doc/download/Global_User_Manual.pdf) | Digit layouts and worked 18-digit example, p. 70. |
| S2188-3 | [ICAO Doc 9303 Part 3, eighth edition, §4.9 and Appendix A](https://www.icao.int/publications/documents/9303_p3_cons_en.pdf) | Common checks and worked examples. |
| S2188-4 | [ICAO Doc 9303 Part 4, eighth edition, §§4.2.2.2, 4.2.4](https://www.icao.int/sites/default/files/publications/DocSeries/9303_p4_cons_en.pdf) | TD3 passport field positions; consolidated amendment 2. |
| S2188-5 | [J. Verhoeff, *Error Detecting Decimal Codes* (1969), pp. 11–12, 32–35, 47–48](https://ir.cwi.nl/pub/13045/13045D.pdf) | Definitions, limitations and check-code constructions; more chapters remain. |
| S2188-6 | [Wuille and Maxwell, BIP 173, specification and checksum design](https://github.com/bitcoin/bips/blob/master/bip-0173.mediawiki) | Published Bech32 mapping, limits and stated error guarantees. |
| S2188-7 | [Wuille, BIP 350, motivation and specification](https://github.com/bitcoin/bips/blob/master/bip-0350.mediawiki) | Explicit insertion/deletion weakness and replacement. |

## Information

| ID | Source, read 2026-11-30, exact excerpt | Finding and relevance |
| --- | --- | --- |
| F2188-1 | S2188-1, Appendix 1: “Not all registration group and registrant combinations are valid.” | The first 12 ISBN digits span prefix, registration group, registrant and publication; position 13 checks the entire string. The agency's example has weighted sum 56 and check 4. Variable internal lengths are resolved by range metadata, not the checksum alone. Decimal digits have their usual values; hyphens separate elements and are not multiplied. The specified 13-digit example has no filler rule. |
| F2188-2 | S2188-2, appendix A: “Example of a check digit calculation for the 18 digit field”. | Different GS1 structures occupy specific right-aligned positions. Weights alternate 3 and 1 from N1; the 17-digit example sums to 101 and adds check 9. The source does not specify alphabetic symbols or filler in this example. This is a whole identifier check, not a separately defined multi-record check. |
| F2188-3 | S2188-3, §4.9: “given the value of zero”. | Fixed-width fields are read left to right with repeating weights 7, 3, 1, remainder modulo 10; `<` fills unused positions and counts as 0, A–Z count as 10–35. The agency's AB2134 example pads to nine positions and yields 5. Zero numeric value does not remove a filler position from the sequence. |
| F2188-4 | S2188-4, §4.2.4: “Positions 11-13 and 21 are excluded”. | TD3 individual checks occupy positions 10, 20, 28 and 43; composite at 44 uses 1–10, 14–20 and 22–43, including the individual checks. Nationality and sex are excluded. When the optional personal-number field is entirely filler, its check may be 0 or filler. A composite is not necessarily a check of every printed position. |
| F2188-5 | S2188-5, p. 12: “digits are adjacent”. | Verhoeff's unqualified transposition means adjacent `ab → ba`; his text distinguishes twin and jump transposition errors. He states a construction detecting all single-digit errors and adjacent transpositions, not every possible alteration. A simple alternating modulo-10 check misses swaps differing by five and all jump transpositions (p. 49). These are distinct codes and claims. |
| F2188-6 | S2188-6, specification: “at most 90 characters long”. | Bech32 fixes a last-`1` separator, a 32-symbol value table, a six-character checksum and case rules; it says its specified code detects up to four character errors within its stated format, and discusses limits in its design appendix. This guarantee does not carry over to another alphabet, frame or checksum. |
| F2188-7 | S2188-7, motivation: “inserting or deleting any number of 'q' characters”. | If an original Bech32 string ends in `p`, insertion/deletion of `q` immediately before it leaves its checksum valid. The authors say the two fixed version-0 lengths prevent this weakness affecting that application; Bech32m changes the constant for later versions. Detection of substitutions alone does not settle variable-length copying errors. |

## Ideas

No idea is admitted in this incomplete checkpoint. Mapping a published rule onto Eye glyphs without independently supplied boundaries and symbol values would be an unsupported identification.

## Already covered

[2160](GATHER_2160.md) I2160-2 already proposes an aligned restricted-codebook projection under a reused additive; [2166](GATHER_2166.md) covers synchronization and [2185](GATHER_2185.md) extraction instructions. [Eye facts 101–102 and 152](../EYE_FACTS.md) record the scoped FRAMESUM and TRAILER endpoint screens. The 20261023 common-zero two-trailer wrapper failed under its fixed rule, not all boundary encodings; literal raw row parity A84 failed under its declared menu. No new Eye data or measurement was consulted.

## Found, not read

- [Damm, *Total anti-symmetrische Quasigruppen*](https://archiv.ub.uni-marburg.de/diss/z2004/0516/pdf/dhmd.pdf): the university route redirects to an access-denied page. No bypass attempted. Its full text was not read.
- The lane 2 continuation list in `~/eyeloop/RESEARCH_STATE.md`, including MIT 2020 puzzle pairs, Puzzled Pint July 2020 and Galactic Mathsticks and Night Vision Goggles, remains to be read.

## Access failures

[GS1's manual-calculation webpage](https://www.gs1.org/services/how-calculate-check-digit-manually) returned HTTP 403; S2188-2 is an independent GS1-published worked example. The Damm institutional route above returned access denied. Search snippets and catalogue entries are not treated as source bodies.
