# Check of GATHER_2185 (Codex checker, GPT-6, 2026-12-02 14:42:59–2026-12-02 14:47:27 UTC)

## Summary

The checkpoint is broadly faithful to the official hunt solutions, and all ten listed pages opened.
Cryptic Transmission uses clue-part type for Morse and gives the reading order in the clue list and archive hint.
Eye Chart needs word-length patterns because two entries each have eight letters.
The Road Trip solution names different Tennessee cities in its clue table and route, though both supply the same initial.
Triangles and Where To Next? accurately describe how their first stage determines the next operation.
The checkpoint offers zero Noita glyph predictions, so there is no idea to score.

## Counts

| | in note | checked | CONFIRMED | PARTLY | WRONG | UNREACHABLE | NOT A FACT | ALREADY KNOWN |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Information | 5 | 5 | 3 | 2 | 0 | 0 | 0 | 0 |

| | in note | checked | NEW AND SOUND | DUPLICATE | ALREADY TESTED | CONTRADICTED | VAGUE |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Ideas | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

| | listed | checked | problems |
| --- | ---: | ---: | ---: |
| Sources | 10 | 10 | 1 internal inconsistency in S2185-6 |

## Information items

| # | item (short) | verdict | Evidence |
| --- | --- | --- | --- |
| F2185-1 | Cryptic clue points to Morse | PARTLY | Down 3 resolves to MORSE. The solution says “Wordplays tend to be longer than definitions” and assigns dashes to wordplay and dots to definitions. Typical length motivates the mapping, while clue-part type determines each symbol. The numbered clue lists and archive hint supply Across then Down. The solution uses the 5×5 word square to help solve harder clues. It also says the reversed mapping gives `.-.-`, invalid in English Morse. [S2185-1](https://puzzles.mit.edu/2021/puzzle/cryptic-transmission/) · [S2185-2](https://puzzles.mit.edu/2021/puzzle/cryptic-transmission/solution/) |
| F2185-2 | Pyramid bases give a second-stage instruction | CONFIRMED | After filling the pyramids using the positive-integer base assumption, the solution reads the numerical bases via A1Z26 to obtain “TAKE PYRAMID TIPS MODULO TWENTY PLACE BASE.” The tip remainders go into the final image’s base, where the same rules are reapplied. [S2185-4](https://puzzles.mit.edu/2021/puzzle/triangles/solution/) |
| F2185-3 | State clues, adjacency and city initials order Road Trip | CONFIRMED | The solution uses phrases such as Indiana Jones to narrow city clues. It describes the initial alphabetical city order, a once-each state route with New York and Washington endpoints, and city initials spelling REGIONAL STORM ELEVEN. The uniqueness claim is the solution’s. Its Tennessee city changes between the clue table and printed route, but the initial stays A. [S2185-5](https://2019.galacticpuzzlehunt.com/puzzle/road-trip.html) · [S2185-6](https://2019.galacticpuzzlehunt.com/solution/road-trip.html) |
| F2185-4 | Photosphere headings determine a route and diagonal | CONFIRMED | The puzzle flavor points toward the next destination. The solution starts at “the city not pointed to by another city” (Guangzhou), ends at the upward-facing Benin City and diagonalizes nine nine-letter city names, ignoring the space in Benin City. The heading and extraction evidence comes from the author’s solution. [S2185-7](https://2020.galacticpuzzlehunt.com/puzzle/where-to-next.html) · [S2185-8](https://2020.galacticpuzzlehunt.com/solution/where-to-next) |
| F2185-5 | Eye Chart slot placement and paired-letter extraction | PARTLY | The EYE OF phrases, circled endpoints and intervening characters are supported. “Lengths place them in slots” needs the per-word enumeration of the phrase suffix. THE STORM (3,5) and AGAMOTTO (8) both total eight letters, so total length alone cannot assign those two. The solution reads the chart from the first circled letter to the second. [S2185-9](https://2020.galacticpuzzlehunt.com/puzzle/eye-chart.html) · [S2185-10](https://2020.galacticpuzzlehunt.com/solution/eye-chart) |

I searched [EYE_FACTS](../EYE_FACTS.md), [DEV_STATEMENTS](../DEV_STATEMENTS.md), [IDEAS](../IDEAS.md), the [research map](../../data/research-map.json), the [README](../../README.md), and earlier gathering notes for titles, URLs, quoted wording and distinctive mechanics such as photosphere headings and pyramid tips modulo twenty. There were zero exact fact overlaps. Prior Morse proposals concern Noita glyph encodings, a different claim from the hunt's clue-part mapping. The cross-references for Le Chiffre Indéchiffrable, Publicity Puzzles and Marked Deck point to the earlier coverage they describe. [GATHER_2134](../gather/GATHER_2134.md) · [GATHER_2132](../gather/GATHER_2132.md)

## Ideas

| # | idea (short) | verdict | pointer or reason | promise 1–5 | sharpest prediction | cheapest test, cost |
| --- | --- | --- | --- | --- | --- | --- |

The dash row records that the author proposed zero tests. It contributes zero idea items and zero promise scores.

## Sources spot-check

I opened every listed URL directly. All ten gave HTTP 200 and contained distinct first-party puzzle or solution bodies with the advertised material. Search-result rows and duplicate bodies each counted zero.

| # | Result |
| --- | --- |
| S2185-1 | Across and Down clue lists and final extraction blanks are present. Canned hints are in a distinct archive section. [Puzzle](https://puzzles.mit.edu/2021/puzzle/cryptic-transmission/) |
| S2185-2 | Clue parsing, word square, Morse extraction and author notes are present. [Solution](https://puzzles.mit.edu/2021/puzzle/cryptic-transmission/solution/) |
| S2185-3 | Number-pyramid tables, color classes and the final blank cells are present in the page markup. [Puzzle](https://puzzles.mit.edu/2021/puzzle/triangles/) |
| S2185-4 | The color-dependent rules, base reading and tip extraction are explained. [Solution](https://puzzles.mit.edu/2021/puzzle/triangles/solution/) |
| S2185-5 | The city-and-state-phrase clues appear as travelogue entries, with first-stop and pre-trip wording. [Puzzle](https://2019.galacticpuzzlehunt.com/puzzle/road-trip.html) |
| S2185-6 | The clue table and extraction are present. The table has Atoka for TENNESSEE Williams, while stop 7 in the route is Athens, Tennessee. Both give A. The published updates carry zero Road Trip corrections. [Solution](https://2019.galacticpuzzlehunt.com/solution/road-trip.html) · [Updates](https://2019.galacticpuzzlehunt.com/errata.html) |
| S2185-7 | The flavor text is present. The archive home dates the hunt to July–August 2021, despite the 2020 hostname. [Puzzle](https://2020.galacticpuzzlehunt.com/puzzle/where-to-next.html) · [Archive home](https://2020.galacticpuzzlehunt.com/) |
| S2185-8 | The solution contains the headings table, route, diagonal extraction and author notes on compass accuracy. [Solution](https://2020.galacticpuzzlehunt.com/solution/where-to-next) |
| S2185-9 | The rendered chart is represented by an HTML table, and the answer blanks mark circled slots. [Puzzle](https://2020.galacticpuzzlehunt.com/puzzle/eye-chart.html) |
| S2185-10 | The solution contains the feeder-to-phrase list, per-word enumerations and chart extraction. [Solution](https://2020.galacticpuzzlehunt.com/solution/eye-chart) |

## Padding and counting

The stated ten sources match the ten table rows. The note has five numbered Information items and zero Ideas. Its Ideas placeholder, locator list and brief recaps add zero counted items. Padding is zero. Each Information row covers a distinct puzzle operation, and reading limitations are embedded in those rows. There is no note-derived arithmetic to redo. The timing receipt credits 1.5 minutes of active reading against the 120-minute target, consistent with the checkpoint’s incomplete status. [Timing receipt](../../results/gather_2185_20261130/CHECKPOINTS.md)

CHECK_SUMMARY step=2185 info=5 confirmed=3 partly=2 wrong=0 unreachable=0 notfact=0 known=0 ideas=0 new_sound=0 duplicate=0 tested=0 contradicted=0 vague=0 best_promise=0 padded=0
