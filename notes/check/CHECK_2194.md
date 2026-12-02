# Check of GATHER_2194 (Codex checker, GPT-6, 2026-12-02 14:31:26–14:38:29 UTC)

## Summary

The note is generally reliable as an interim record of soundtrack descriptions, release notes, and archived game scripts. Eleven information items are confirmed and two need qualification.

The June 2020 and February 2021 snapshots both request sound events 00–03 on eligible kicks. The February scripts also set run flags 1–4.

The animal-effects script spawns a particle when its first random check passes and can then request a sound in the same execution.

Nolla's November 24 notes explicitly give two ways the update made the machines harder to lose, by adding copies and raising their health.

The archived original of the 2012 Grimrock article supplies the byline missing from the reprint. The reprint establishes that Kaarlonen's existing soundscape was available for use, with actual reuse implied.

All 42 source rows are accounted for. The note proposes zero ideas about the published glyphs.

## Counts

| | in note | checked | CONFIRMED | PARTLY | WRONG | UNREACHABLE | NOT A FACT | ALREADY KNOWN |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Information | 13 | 13 | 11 | 2 | 0 | 0 | 0 | 1 |

| | in note | checked | NEW AND SOUND | DUPLICATE | ALREADY TESTED | CONTRADICTED | VAGUE |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Ideas | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

| | listed | checked | problems |
| --- | ---: | ---: | --- |
| Sources | 42 rows | 42 rows | Five repeat rows within the list. All listed passages were reachable through direct fetches or the web reader. Prior source overlap is noted below. |

## Information items

| # | item (short) | verdict | evidence |
| --- | --- | --- | --- |
| F2194-1 | Two soundtrack volumes and their broad areas | CONFIRMED | The artist descriptions give 23 and 20 tracks from the game's dynamic soundtrack and say they were “mixed and reimagined for standalone listening.” Vol. 2 names Snowy Depths and Hiisi Base. Vol. 3 names Underground Jungle, the Vault, and Temple of the Arts. I counted 26 entries in the Vol. 2 player. Entries 24–26 are the A-, B-, and C-side versions, leaving 23 individually titled tracks. Vol. 3 lists 20. [Vol. 2](https://niilotakalainen.bandcamp.com/album/noita-official-soundtrack-vol-2), [Vol. 3](https://niilotakalainen.bandcamp.com/album/noita-official-soundtrack-vol-3) |
| F2194-2 | Seven separate track pages and album affiliations | CONFIRMED | The title and credits blocks put Lupaus paremmasta, Burning Garbage Bins, Kick the Cart!, and The Walls Want Your Attention on Vol. 2, and Pyramidista kuuluu kummia, Torni, and Kolmisilmä on Vol. 3. Their track-specific metadata gives no placement or trigger description. The full out-take titles carry number prefixes. [S2194-3–6 and S2194-41–43](../gather/GATHER_2194.md#sources) |
| F2194-3 | June kick scripts and audio base | CONFIRMED | Each of the four entity XML files points to its corresponding numbered Lua file. Lines 7–14 of all four scripts read `m_latest_source` and, on `src == -1`, request event 00, 01, 02, or 03, enable `fx` and add `fish_attractor`. Base XML lines 166–168 name `music.snd` and `music/ancient_tracks`. The archive index dates manifest 627288473781852547 to June 23, 2020 at 15:14:36 UTC. Earlier scene placements are a separate finding. [Build index](https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/README.md), [S2194-8–15 and S2194-35–37](../gather/GATHER_2194.md#sources), [June placements](../gather/GATHER_2150.md#information) |
| F2194-4 | February kick scripts add run flags and use a bank | CONFIRMED | The four `script_kick` bindings match the numbered scripts. Line 16 of each script sets the matching flag from `musicmachine1` through `musicmachine4` inside the sound-request branch. The June files omit that call. February base XML line 168 names `music.bank`. The archive index dates manifest 6416285317607400022 to February 3, 2021 at 21:53:35 UTC. The prior record covers consumption of four machine flags and explicitly leaves their setters untraced. [S2194-17–25](../gather/GATHER_2194.md#sources), [Build index](https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/README.md), [Earlier flag-consumer finding](../DEV_STATEMENTS.md#october11-key-music-implementation-precedent) |
| F2194-5 | Reset, audio-dead, and animal effects | PARTLY | Both cleanup callbacks disable `fx` and remove `fish_attractor`. The base XML declares an initially disabled, 60-frame animal callback tagged `fx`. The kick scripts enable components carrying that tag. Animal Lua lines 8–22 search radius 700 for `helpless_animal` and skip entities with `AdvancedFishAIComponent`. After a position-seeded 30-of-100 check passes, the code always loads one of two particle effects, then optionally plays `confused` after another check. The note's “particle effects or … sound” misses that order and dependency. [S2194-17 and S2194-26–28](../gather/GATHER_2194.md#sources) |
| F2194-6 | November 24 machine-protection changes | CONFIRMED | Under MISC. IMPROVEMENTS, the November 24, 2020 notes say copies were added in certain locations to reduce loss and that machines had “more health to make them harder to detonate accidentally”. S2173-4 already credits the section for localization and text fixes. S2156-4 records where the scene list mentions copies. The protection rationale itself is new in this record. [Official archive](https://noitagame.com/release_notes/), [S2173-4](../gather/GATHER_2173.md#sources), [S2156-4](../gather/GATHER_2156.md#sources) |
| F2194-7 | Disabled-teleporter audio and redacted secrets | CONFIRMED · ALREADY KNOWN (redaction only) | The March 30, 2021 BUG FIXES entry says “Some disabled teleporters started playing audio after loading game”. The separate SECRETS block is redacted. F2156-20 and F2192-1 already record the redaction. The February 19 beta notes also give the same teleporter wording. [Official archive](https://noitagame.com/release_notes/), [Cumulative beta notes](https://github.com/acidflow-noita/noita-wayback-machine/blob/8b8a87508508b1e6b42bb0f1b7417359dcfeae96/NOITA_BUILDS_RELEASE_NOTES/8914002450628658655/_release_notes.txt), [F2156-20](../gather/GATHER_2156.md#information), [F2192-1](../gather/GATHER_2192.md#information) |
| F2194-8 | April 8 biome property and separate music entries | CONFIRMED | MODDING names `audio_music_trigger_without_danger` for Biome and says “Used in watercave.” GENERAL mentions new side-area music. BUG FIXES says that the final boss could block mini-boss music from far away. The entries recur in the April 30 combined text. [Official archive](https://noitagame.com/release_notes/) |
| F2194-9 | Druidstone's work-in-progress music teaser | CONFIRMED | The December 24, 2017 reprint's Battle music teaser subsection credits Scoring Helsinki and calls the example “a small teaser of the battle music”. S2171-5 already used this same update's editor section. Its music passage is a separate finding. [IndieWatch reprint](https://indie.rpgwatch.com/games/druidstone--the-secret-of-the-menhir-forest-1286/news.html), [S2171-5](../gather/GATHER_2171.md#sources) |
| F2194-10 | Planned audio design for Grimrock II | CONFIRMED | The August 8, 2014 RPGWatch reproduction presents ambient sounds and sound effects for gameplay as “a deliberate design choice” for immersion, then describes an intro and outro that needed a cinematic score. The passage is written before release. [RPGWatch reprint](https://rpgwatch.com/games/legend-of-grimrock-2-529/news.html) |
| F2194-11 | Grimrock II sound-authoring reference | CONFIRMED | The October 6, 2023 forum copy includes `playSoundAt(sound, level, x, y)`, the `defineSound` options `loop` and `maxDistance`, and the dynamic `SoundComponent`. The archived primary reference contains all four details. The live primary URL returned 403. [Forum copy](https://mail.grimrock.net/forum/viewtopic.php?t=18720), [Archived primary reference](https://web.archive.org/web/20230521043918id_/http://www.grimrock.net/modding/scripting-reference/) |
| F2194-12 | From Grotto retrospective on the Noita soundtrack | CONFIRMED | In the January 6, 2023 interview, Pekka says the band got back to making album music after the soundtrack and describes working on it as an “intense project”. He also names the release of Vol. 3 as a highlight. [Tuonela Magazine interview](https://tuonelamagazine.com/2022-in-music-from-grotto/) |
| F2194-14 | Grimrock ambient production and attribution | PARTLY | The July 19, 2012 reprint says the team had a Kaarlonen soundscape it “could use” and that budget made the writer the practical choice for more tracks. That wording implies reuse without expressly saying the soundscape shipped. The direct original returned 403. A July 24 Wayback capture of the July 18 original supplies the byline “antti” and explicitly says the writer made the temple and prison tracks. The reprint itself omits this byline. [IndieWatch reprint](https://indie.rpgwatch.com/games/legend-of-grimrock-477/news.html), [Archived original](https://web.archive.org/web/20120724060229id_/http://www.grimrock.net:80/2012/07/18/making-of-grimrock-ambient-tracks/) |

## Ideas

| # | idea (short) | verdict | pointer or reason | promise 1-5 | sharpest prediction | cheapest test, cost |
| --- | --- | --- | --- | --- | --- | --- |

The note's Ideas row is an explicit statement that no idea was proposed. The best-promise field is therefore zero.

## Sources spot-check

I checked every listed row in its original order, including both endpoints. I opened the pinned GitHub files as raw text. Direct requests to the three RPGWatch-family pages returned 403, and the web reader exposed each cited excerpt under the corresponding article heading. Their news indexes carry article text. No listed row was a search-results page. The content and section labels make all claimed reads plausible. [Source list](../gather/GATHER_2194.md#sources)

| Source IDs | Check |
| --- | --- |
| S2194-1–2 | Both artist album pages have the stated dates, track lists, descriptions, and recording credits. |
| S2194-3–6 | Four distinct artist track pages. Their title and credits sections identify the albums and release dates. |
| S2194-8–9 | June base XML contains the cited components. Machine 00 entity XML has the 00 Lua binding. |
| S2194-10–13 | All four June kick files exist and give their respective sound event. |
| S2194-14–15 | June audio-dead and reset files both exist and contain the cleanup calls. |
| S2194-17–21 | February base and all four entity XML files exist. The base shows the bank change and each entity shows its numbered binding. |
| S2194-22–25 | All four February kick files exist and each has a different numbered run flag. |
| S2194-26–28 | All three February companion files exist. The audio-dead and reset bodies in S2194-26 and S2194-27 are byte-identical to S2194-14 and S2194-15. The animal-effects file is paired with S2194-38 below. |
| S2194-29 | October 19 mentions miniboss music. October 29 describes an FMOD 2.0 update and other audio changes. S2173-3 had already credited October 29 on the publisher's mirror, for other lines. |
| S2194-30 | March 30 includes the teleporter fix, droplet sounds and redactions. This is the same page as S2194-29, in a different dated section. S2156-23 previously covered the update's redactions. |
| S2194-31 | April 8 includes the cited modding entry. This is the same page as S2194-29, in another dated section, and the April 30 combined notes repeat the entry. S2173-6 and S2192-2 previously credited other sections of the April 8 update. |
| S2194-33 | The pinned cumulative beta file contains the February 19 teleporter line at 395 and the March 12 droplet line at 145. December 17 and 21 material at lines 829 and 790 was already recorded in F2156-36. The additional-source paragraph repeats this same checked file. |
| S2194-45 | The IndieWatch listing shows the July 19 reprint and its excerpt. The original's archived byline and date are available as described under F2194-14. |
| S2194-41–43 | The three distinct artist pages identify the albums as Vol. 2, Vol. 2, and Vol. 3 respectively. |
| S2194-40 | The dated interview page contains the written questions and the band's answers, including the cited section. |
| S2194-39 | The forum thread contains the quoted reference sections and identifies the post as a preservation copy. The primary capture corroborates the relevant passages. |
| S2194-35–37 | June entity XML files 01, 02, and 03 exist and link their respective numbered Lua handlers. |
| S2194-38 | June animal-effects file exists and is byte-identical to February S2194-28. This is evidence that the file stayed the same across the two sampled builds. |
| S2194-34 | The August 8 RPGWatch listing contains the Grimrock II music-production excerpt. |
| S2194-32 | The December 24 IndieWatch listing reproduces the editor and music passages. The same Christmas update had already been credited for its editor section in S2171-5. |

The November 24 passage from S2173-4 is cited outside the 42 source rows and was checked on Nolla's archive. I also checked the pinned February path for the extra base-level `music_machine_00_kick.lua` callback. It returned 404, leaving the numbered entity callbacks as the verified kick handlers in this check. [Nolla archive](https://noitagame.com/release_notes/), [Pinned February base callback URL](https://raw.githubusercontent.com/WUOTE/noita-builds-data/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/6416285317607400022/entities/props/music_machines/music_machine_00_kick.lua)

## Padding and counting

The step ledger's 42 source entries, 13 information items and zero ideas match the visible content. The source rows represent 40 URLs since S2194-29–31 all use one page. Three callback pairs repeat exact file contents across separate snapshot addresses, leaving 37 distinct page or file bodies within the list. Counting dated sections as entries is consistent with the ledger. F2194-13 is absent and blank lines interrupt the Information table after F2194-9. I counted all 13 labeled rows and excluded the Ideas placeholder. [Note](../gather/GATHER_2194.md), [Step ledger](../IDEAS.md#daily-summary-on-november-30-2026-utc-for-step-2194)

I counted one padded information item, F2194-2. The seven separate track pages repeat names and album affiliations already visible in the two album track lists, and the row's remaining finding is the absence of track-specific implementation details. The other rows contain distinct sourced claims even where their relevance to the Eyes is limited. The `known` tally includes the repeated redaction subclaim in F2194-7. The earlier cases about machine placements, flag consumers and the Druidstone editor concern different findings from the ones reported here.

The checkpoint's 14 isolated reading intervals add to 56 seconds, or 0.933 minutes, against the stated 120-minute minimum. Its earlier interleaved retrieval and reading are uncredited. [Timing checkpoint](../../results/gather_2194_20261130/CHECKPOINT.md)

CHECK_SUMMARY step=2194 info=13 confirmed=11 partly=2 wrong=0 unreachable=0 notfact=0 known=1 ideas=0 new_sound=0 duplicate=0 tested=0 contradicted=0 vague=0 best_promise=0 padded=1
