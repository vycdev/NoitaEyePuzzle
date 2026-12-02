# Check of GATHER_2197 (Codex checker, GPT-6, 2026-12-02 14:25:57–14:30:22 UTC)

## Summary

Ten of the eleven information items accurately report their sources.  
The Grimrock II guide describes event connectors, counters and scrolls that show text or images.  
Pelit reports that the team intended the sequel's hardest puzzles to be optional.  
Petri's 2011 alcove example is accurate, but he only floated the possibility of a later post on triggers.  
Häkkinen's archived reply explains why Druidstone separated secret hunting from combat. Its separate puzzle missions were already recorded.  
The ledger still gives seven information items from the initial checkpoint. The current note has eleven, and it proposes zero ideas about the Eye glyphs.

## Counts

| | in note | checked | CONFIRMED | PARTLY | WRONG | UNREACHABLE | NOT A FACT | ALREADY KNOWN |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Information | 11 | 11 | 10 | 1 | 0 | 0 | 0 | 1 (one clause) |

| | in note | checked | NEW AND SOUND | DUPLICATE | ALREADY TESTED | CONTRADICTED | VAGUE |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Ideas | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

Sources | 7 listed / 7 checked / 4 flagged for date clarification or overlap. One reused citation outside the list was also checked.

## Information items

| # | item (short) | verdict | evidence |
| --- | --- | --- | --- |
| F2197-1 | Hardest Grimrock II puzzles planned as optional | CONFIRMED | In “Tiilenpäitä lukemassa,” the unattributed paragraph says “Haastavimmat puzzlet ovat vapaavalintaisia.” The next sentence considers difficulty adjustment for reflex and dexterity puzzles. [Pelit](https://www.pelit.fi/artikkelit/legend-of-grimrock-2/) |
| F2197-2 | Event connectors and multi-activation counters | CONFIRMED | “Connectors” explains the event-to-action mapping with a pressure plate and portcullis. “Using Counters and Timers” gives a three-press example that fires at zero. [Grimrock II guide reproduction, S2194-39](https://mail.grimrock.net/forum/viewtopic.php?t=18720) |
| F2197-3 | Scroll contents, map markers and secret indicators | CONFIRMED | `ScrollItemComponent` displays “a piece of text or an image” in the item's tooltip and documents both forms on examination. `MapMarkerComponent` adds text to the automap, and `SecretComponent` plays a discovery sound and increments the count. [Grimrock II scripting reference reproduction, S2194-39](https://mail.grimrock.net/forum/viewtopic.php?t=18720) |
| F2197-4 | Tactical information helps players plan combos | CONFIRMED | The February 13 diary excerpt says fixed combat values support planning and describes “visualizing the outcome of attacks,” visible enemy stats and visible reach. The reproduction cuts off immediately after that passage. [RPGWatch reproduction](https://indie.rpgwatch.com/games/druidstone--the-secret-of-the-menhir-forest-1286/news.html) |
| F2197-5 | Reconfigure favors visible constraints | CONFIRMED | In the answer about movable blocks, Tiihonen calls for clear constraints, predictable results and visible obstacles. He regards “picturing the solution in their head” as a success. [Niche Gamer interview](https://nichegamer.com/reconfigure-interview-dungeon-crawling-puzzles-meet-sci-fi-fps-combat/) |
| F2197-6 | Most Reconfigure puzzles accessible on first encounter | CONFIRMED | In the answer about equipment and alternative solutions, Tiihonen says most puzzles and secrets “should be always accessible” on first encounter. He describes occasional further exploration and suggests a map note for a return visit. [Niche Gamer interview](https://nichegamer.com/reconfigure-interview-dungeon-crawling-puzzles-meet-sci-fi-fps-combat/) |
| F2197-7 | Stuffo iOS tutorial changes | CONFIRMED | The 1.0.7 entry is dated 12 March 2023 and lists “Tuned tutorial text timings and positions” and a menu option to disable tutorials and other text. The 1.0.6 entry on 10 March lists improved tutorial placement for portrait displays. [App Store version history](https://apps.apple.com/ro/app/stuffo-the-puzzle-bot/id6444358789) |
| F2197-8 | Grimrock alcove example and later trigger explanation | PARTLY | The symbolic map and Lua example put leather boots in a west-facing alcove at (1,5). Petri ends with “I could tell more,” which makes the proposed trigger post tentative. The note calls it a promise. [Archived developer post](https://web.archive.org/web/20110924174408/http://www.grimrock.net/2011/09/09/building-the-dungeon-part-ii/) |
| F2197-9 | Live refresh of dungeon edits | CONFIRMED | Before the code example, Petri describes saving a level file while playing so “changes get instantly refreshed” without loading the level and walking back to the room. [Archived developer post](https://web.archive.org/web/20110924174408/http://www.grimrock.net/2011/09/09/building-the-dungeon-part-ii/) |
| F2197-10 | Druidstone secret hunting and separate puzzle missions | CONFIRMED, ALREADY KNOWN in part | In reply 234 to a question about hidden walls and areas, Häkkinen says “all essential information is open,” explains why secret hunting distracted from battle, and mentions a few non-combat puzzle missions. The earlier record already describes separate puzzle missions. The maker's explanation is additional. [Archived reply](https://web.archive.org/web/20190220045010/http://druidstone-game.com/randomness#comment-234), [GATHER_2172, F2172-4 and S2172-7](../gather/GATHER_2172.md#information) |
| F2197-11 | Enemy AI was largely deterministic, with variation under consideration | CONFIRMED | After the combat and loot discussion, Häkkinen says enemy behavior was largely deterministic, writes “still going to fix,” and sketches random decks of monster actions. That section falls after the RPGWatch excerpt's cutoff. [Archived developer post](https://web.archive.org/web/20190220045010/http://druidstone-game.com/randomness) |

I searched the fact and developer ledgers, `notes/IDEAS.md`, `data/research-map.json`, `README.md` and 66 earlier gathering notes. The earlier forum credit covers audio, and the earlier Grimrock editor feature list concerns the first game. F2197-2 and F2197-3 cover the sequel’s connector and display documentation. [GATHER_2194, S2194-39 and F2194-11](../gather/GATHER_2194.md#information), [GATHER_2171, S2171-4](../gather/GATHER_2171.md#sources)

## Ideas

| # | idea (short) | verdict | pointer or reason | promise 1-5 | sharpest prediction | cheapest test, cost |
| --- | --- | --- | --- | --- | --- | --- |
| — | — | — | The Ideas section gives zero proposals. | — | — | — |

## Sources spot-check

| Source | Access and scope |
| --- | --- |
| S2197-1 | Direct page opened. The date is 9 April 2013, and the full Finnish article includes the quoted puzzle paragraph. [Pelit](https://www.pelit.fi/artikkelit/legend-of-grimrock-2/) |
| S2197-2 | Direct requests to the cited URL and the main host returned 403. The indexed copy of the exact all-news page includes the reproduction and its cutoff, beyond the search snippet. Häkkinen's original is dated 13 February 2019, and Silver's repost is dated 14 February. The earlier note already located the excerpt, and S2197-6 includes its original. [RPGWatch all-news page](https://indie.rpgwatch.com/games/druidstone--the-secret-of-the-menhir-forest-1286/news.html), [GATHER_2176](../gather/GATHER_2176.md#found-not-read) |
| S2197-3 | Direct page returned 200 during this check. The full interview credits Ivan Katić and gives 29 September 2026. Both cited answers are present, so the note's reported indexed read is plausible. [Niche Gamer](https://nichegamer.com/reconfigure-interview-dungeon-crawling-puzzles-meet-sci-fi-fps-combat/) |
| S2197-4 | Direct page opened. The disclosed version history includes 1.0.6 through 1.1.1 and both cited entries. [App Store](https://apps.apple.com/ro/app/stuffo-the-puzzle-bot/id6444358789) |
| S2197-5 | The 24 September 2011 capture contains the complete 9 September article signed Petri. This full version expands the earlier credit for the same work. [Archived Grimrock post](https://web.archive.org/web/20110924174408/http://www.grimrock.net/2011/09/09/building-the-dungeon-part-ii/), [GATHER_2172, S2172-4](../gather/GATHER_2172.md#sources) |
| S2197-6 | The 20 February 2019 capture contains the full 13 February article and reply 234. The opening overlaps S2197-2. The section on enemy AI and Häkkinen’s separate reply are additional material. [Archived Randomness and reply](https://web.archive.org/web/20190220045010/http://druidstone-game.com/randomness#comment-234) |
| S2197-7 | The 22 February 2018 capture contains Häkkinen's 19 February post and its move to handcrafted maps and encounters. The earlier record had located an excerpt of this same article as well as recording the related design change. The full archive extends that excerpt. [Archived production post](https://web.archive.org/web/20180222120051/http://druidstone-game.com/druidstone-moves-preproduction-production), [GATHER_2176](../gather/GATHER_2176.md#found-not-read) |

The seven rows lead to source content and could plausibly have been read as described. The reused forum thread also opened directly and contains the October 2023 guide and scripting passages. [S2194-39](https://mail.grimrock.net/forum/viewtopic.php?t=18720)

## Padding and counting

The note gives no explicit totals. Counting labeled rows yields seven listed sources, eleven information items and zero ideas. Blank lines interrupt both tables, so the continuation rows can appear outside their tables in Markdown. The ledger still gives four new bodies, seven information items and zero ideas for the initial checkpoint. The current note adds three source rows and four information items, and the source rows include overlapping editions. [GATHER_2197](../gather/GATHER_2197.md), [IDEAS ledger entry](../IDEAS.md#daily-summary-on-november-30-2026-utc-for-step-2197)

I counted zero padded information items. Rows sharing a source describe distinct capabilities or statements, and the negative clue finding in S2197-7 appears only in the source description. The Information section contains no arithmetic on source values.

CHECK_SUMMARY step=2197 info=11 confirmed=10 partly=1 wrong=0 unreachable=0 notfact=0 known=1 ideas=0 new_sound=0 duplicate=0 tested=0 contradicted=0 vague=0 best_promise=0 padded=0
