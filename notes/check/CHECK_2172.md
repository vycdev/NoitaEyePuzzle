# Check of GATHER_2172 (Codex checker, GPT-6, 2026-12-02 14:54:57–14:58:23 UTC)

## Summary

Three of four information items are fully supported by their citations, and the fourth has a small attribution gap.

The Grimrock II guides document a coded Twigroot Forest sign, a later vocabulary scroll and an Archives Storage puzzle that uses the same vocabulary.

The cited Storage walkthrough gives the code and reward, while GameBanshee explicitly identifies the code as text on the Storage Room sign.

The Druidstone review confirms that puzzle missions are optional, and the two 2017 updates document a reversal on dividing the game into acts.

All seven source rows point to retrievable material. Six distinct URLs cover seven documents or excerpts, and the Steam item was logged as an indexed excerpt.

The timing receipt supports the incomplete-checkpoint label. The note proposes zero Eye ideas.

## Counts

| | in note | checked | CONFIRMED | PARTLY | WRONG | UNREACHABLE | NOT A FACT | ALREADY KNOWN |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Information | 4 | 4 | 3 | 1 | 0 | 0 | 0 | 0 |

| | in note | checked | NEW AND SOUND | DUPLICATE | ALREADY TESTED | CONTRADICTED | VAGUE |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Ideas | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

| | listed | checked | problems |
| --- | ---: | ---: | --- |
| Sources | 7 | 7 | 2 scope caveats (S2172-1 and S2172-3) |

## Information items

| # | item (short) | verdict | evidence |
| --- | --- | --- | --- |
| F2172-1 | Twigroot Forest code and buried treasure | CONFIRMED | In “Part 02: Playing With Fire (Part 1),” Oymon prints “AR E. UHU KO.” as the first line of the forest sign, says its clues come later, and gives a route and dig spot under “TREASURE.” The guide presents the route as usable immediately with the translation in hand. [Oymon’s walkthrough](https://steamcommunity.com/sharedfiles/filedetails/?id=382561383) |
| F2172-2 | Lexiconary vocabulary scroll | CONFIRMED | Lexiconary §34 gives the figurine setup that opens the way to §35. Section 35 puts a scroll on the northeast shelf, gives “UHU = forward,” and links the vocabulary to Archives puzzles and earlier buried chests on the intended route. [Classic Games Revisited](https://classicgames.sorcerers.net/grimrock2/ruins-of-desarune.php) |
| F2172-3 | Coded movement route opens secret Storage | PARTLY | The Archives walkthrough supplies the code and movements, then says “This opens the door to the Storage” and lists the Secret #5 loot. It introduces the code as instructions and leaves its physical carrier unstated. GameBanshee §13 independently places the code on one of two signs and distinguishes the longer Storage Room code from the shorter code for the Archives door. [Gamer Walkthroughs](https://gamerwalkthroughs.com/legend-of-grimrock-2/archives/), [GameBanshee, Archives Puzzle](https://www.gamebanshee.com/legendofgrimrockii/walkthrough/archives.php) |
| F2172-4 | Optional Druidstone puzzle missions | CONFIRMED | Greg Delmage’s July 10, 2019 review discusses the world map and optional bonus objectives, then separately discusses puzzle missions and says “They are entirely optional.” [RPGFan review](https://www.rpgfan.com/review/druidstone-the-secret-of-the-menhir-forest/) |

I searched [EYE_FACTS.md](../EYE_FACTS.md), [DEV_STATEMENTS.md](../DEV_STATEMENTS.md), [IDEAS.md](../IDEAS.md), [research-map.json](../../data/research-map.json), [README.md](../../README.md) and gathering notes numbered below 2172 for the sign text, locations, scroll, Storage reward, review wording and source identifiers. I also checked the record before the addition of GATHER_2172. The earlier Grimrock spell-rune facts and Druidstone editor history concern different claims. The current forest-sign entry in IDEAS.md was introduced in the same commit as GATHER_2172. No information item earned ALREADY KNOWN. [GATHER_2171, F2171-1 to F2171-4](../gather/GATHER_2171.md#information)

## Ideas

| # | idea (short) | verdict | pointer or reason | promise 1–5 | sharpest prediction | cheapest test, cost |
| --- | --- | --- | --- | --- | --- | --- |
| — | No ideas listed | — | The placeholder explains why the analogy yields no glyph prediction. | — | — | — |

## Sources spot-check

| # | Access and scope |
| --- | --- |
| S2172-1 | Oymon’s public guide body was accessible anonymously and contains the relevant forest passage. The gathering lane reports reading an indexed excerpt. Count one excerpt-only caveat. The cited URL is the guide itself. [Steam guide](https://steamcommunity.com/sharedfiles/filedetails/?id=382561383) |
| S2172-2 | The public web reader returned the Archives §§14–16 and Lexiconary §§34–36 text. The site credits gibberishh. The Archives passage supplies pressure-plate routes, and the Lexiconary passage supplies the vocabulary. [Classic Games Revisited](https://classicgames.sorcerers.net/grimrock2/ruins-of-desarune.php) |
| S2172-3 | The page was accessible directly. Its Archives section gives the coded movement sequence and secret reward under the storage-area route. Count one scope caveat because the public text leaves the physical sign implicit. [Gamer Walkthroughs](https://gamerwalkthroughs.com/legend-of-grimrock-2/archives/) |
| S2172-4 | The RPGWatch news archive contains Dhruin’s September 10, 2011 item quoting the Grimrock development blog on text-file levels and Lua. The archive contains the excerpt the note describes. [RPGWatch Grimrock archive](https://rpgwatch.com/games/legend-of-grimrock-477/news.html) |
| S2172-5 | The RPGWatch archive reproduces the June 29, 2017 Update #2 passage on acts, progress on Act 1 and cinematic cameras. This is a separate dated article from S2172-6 on the same archive URL. [RPGWatch Druidstone archive](https://rpgwatch.com/games/druidstone--the-secret-of-the-menhir-forest-1286/news.html) |
| S2172-6 | The archive reproduces the August 18, 2017 Update #3 signed “Jussi,” crediting Petri with the camera adjustment and saying “acts are gone.” The post also has its own permalink. [RPGWatch Update #3](https://rpgwatch.com/news/druidstone--dev-update-3-38358.html) |
| S2172-7 | The public web reader returned Greg Delmage’s bylined review and the world-map and puzzle-missions paragraphs. [RPGFan review](https://www.rpgfan.com/review/druidstone-the-secret-of-the-menhir-forest/) |

Direct anonymous HTTP requests returned 403 for Classic Games Revisited and the two RPGWatch archive pages, and 406 for RPGFan. The public web reader exposed the relevant article text in each case.

## Padding and counting

The tables contain seven source rows, four information rows and zero ideas, matching the headline row counts. The source total includes the disclosed indexed excerpt and two separate news posts on one archive page. The four information rows describe distinct objects, mechanics or review claims. The intro repeats findings already in the table, and the “None” placeholder adds no idea. The padding count is **0**.

The checkpoint endpoints are 84 seconds apart, or 1 minute 24 seconds. That supports the note’s “less than two minutes” wording. The checkpoint receipt’s “Below 1 minute 24 seconds” is imprecise at the displayed time resolution. The interval includes searches and overlap checks, with substantive reading untimed. [Timing receipt](../../results/gather_2172_20261130/CHECKPOINTS.md)

CHECK_SUMMARY step=2172 info=4 confirmed=3 partly=1 wrong=0 unreachable=0 notfact=0 known=0 ideas=0 new_sound=0 duplicate=0 tested=0 contradicted=0 vague=0 best_promise=0 padded=0
