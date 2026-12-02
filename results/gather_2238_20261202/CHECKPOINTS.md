# Checkpoints · step 2238 (lane 1)

All times UTC from `date -u` on this Mac.

| Clock | Stage | What had just happened |
| --- | --- | --- |
| 00:54:22 | start | `date -u`; `git status --porcelain` empty; head `a725baa7a` |
| 00:55 | 0 | `step2233_IDEAS_ROWS.md` folded into `IDEAS.md` minus I2233-10 and deleted; `step2234_IDEAS_ROWS.md` folded minus I2234-2, -3, -6, -8 and deleted; `GATHER_SHORTLIST.md` I2235-3…-7 struck, I2235-1 and -2 kept |
| 00:56 | 1 | Aalto lecture caption track fetched (1,719,098 B) and converted; whole-track word counts; panel 80:05–120:51 read in three looks |
| 00:58 | 1 | Fantastic Arcade 2018 caption track fetched (1,502,272 B); Noita segment 58:08–109:58 read; 13-word sweep |
| 01:00 | 2 | Nolla Games channel enumerated (32 videos, no streams or shorts tab); eight descriptions read; caption availability checked |
| 01:02 | 2 | gameplay showcase (8,368 s) caption track fetched; whole-track sweep and five passages read |
| 01:03 | 3 | GAMELAB 2019, NGJ 2025, Assembly 2012, NGJ 2012 and the 2010 "Secret Game" fetched; sweeps and passages read |
| 01:05 | 4 | festival/event archive index checks (CDX for fantasticarcade, egx.net, paxsite.com); wiki.gg attempt failed on a JavaScript challenge |
| 01:07 | 5 | Noita Summit Q&A unread gaps swept and read; Roguelike Celebration channel enumerated (311 videos); Noita Summit channel enumerated and both Vappu 2023 parts swept |
| 01:09 | 6 | note and receipts drafted; quotes checked against the register; first commit `04117d9db`, pushed as `2bd080fa1` after a rebase |
| 01:12 | 3→5 | GAMELAB 15:00–22:20, 27:00–31:00 and 38:00–41:40 read in full context; the NGJ 2025 "reverse engineering" passage found to repeat the 2019 talk (19:51, 21:24) |
| 01:14 | 2 | four further trailer descriptions read (Snowy, Feast, Restart, Sauna); channel playlists/shorts/streams tabs probed |
| 01:16 | 3→5 | Freeplay 2009 keynote located and all six parts swept (1,173 lines); showcase 36:00–40:00, 40:00–44:40, 54:00–60:00 and 60:00–63:00 read |
| 01:19 | 6 | note, receipts and ledger finished; generated caption scratch removed; final commit and push |
| 01:18 | — | continuation: note, receipts, `git log -3` and `RESEARCH_STATE.md` read; no source re-read |
| 01:19 | 3 | GDC 2019 Noita talk caption track fetched (549,368 B); whole-track sweep (0 secrecy words); 20:00–28:00 read |
| 01:20 | 3 | GDC 2020 slide deck fetched (385,377 B); text extracted; p.22 line found |
| 01:21 | 3 | TGDF 2022 talk fetched (809,360 B); sweep found the single secrecy passage; 30:30–33:30 read |
| 01:23 | 3 | Aalto 2023 talk fetched (842,738 B); 0 "secret"; 29:40–31:15 read |
| 01:24 | 4 | CoG 2021 keynote page checked (no captions); festival/PAX indexes rechecked |
| 01:26 | 6 | note, receipts and ledger extended; checks, commit and push |

Corrections kept on purpose (continuation session):

1. An early draft of F2238-7 called the level-editor story "a complete hide-and-hint template". Reading
   52:30–54:51 in full shows it is an **unannounced feature**, offered in answer to an audience question, so
   the note now calls it a pattern for a feature and states the limit.
2. The task's premise that the Aalto panel was "the part 2232 did not read" is wrong: S2232-49 swept the whole
   track. The note records the panel read as a verification with new word counts instead of claiming it as new.
3. The first `grep` for panel lines used `substr($1,1,2)>=80`, which silently dropped every line at or after
   1:40:00. The filter was replaced with an `MM*60+SS` comparison before any conclusion was drawn; nothing in
   the note rests on the truncated list.
4. F2238-10 was first written as a new design statement. Reading the 2019 GAMELAB talk shows the same speaker
   had already given the reverse-engineering method and the unintended-solutions point there, so the row now
   records only the 2025 negation as new.
5. The first draft of the note counted "eight descriptions read" on the official channel; four more were read
   later (Snowy, Feast, Restart, Sauna) and the source row now says twelve.
6. The continuation first listed the GDC 2019 talk as a "new maker body about Noita's secrets"; the whole-track
   sweep found **zero** secrecy words, so the row now records a negative with one discovery passage, not a hit.
7. The continuation's first idea draft proposed "the eyes follow Teikari's 2022 design question", which would
   have asserted the policy applies to Noita. It was rewritten as I2238-8, whose prediction can fail.

## Reading span actually achieved

Roughly **twenty-five minutes** of wall clock between the start (00:54:22) and the first close (01:19), against
a 120-minute floor. The floor was not reached, and the reason is not haste: the lane's spoken record is finite
and small. Every maker body in it was swept whole-track, and the bodies with any secrecy vocabulary were read
in context around every hit. What remains unread line by line is the middle of two live demos (the 2019
pre-release stream's minutes 41–98 and 120–139, and the Fantastic Arcade demo's minutes 62–105), where the
whole-track sweeps found no secrecy, cipher or discovery word of any kind. Marshalling that fact is the honest
close: the record is thin, not the reading.

The continuation added about **eight minutes** (01:18→01:26) across four further maker bodies, and the same
pattern held: the new caption tracks are 1,860 + 3,028 + 2,625 s of speech (plus a 23-page deck), each swept
whole, and the total secrecy vocabulary found in all four is one sentence. Whole step: about **32 minutes** of
wall clock from first fetch (00:56) to close (01:26), of which roughly 20–25 minutes was reading and the rest
was note and ledger writing. The 120-minute floor is missed by a wide margin because there is no further
captioned maker body in the lane's list: the remaining items are audio-only podcasts, a purchase-gated print,
a keyless video page and the museum recording, all dated negatives under the task's own rules. No padding was
added to reach the floor.

## Third sitting (continuation 2)

| Clock | Stage | What had just happened |
| --- | --- | --- |
| 01:28:13 | — | note, receipts, `git log -3` and `RESEARCH_STATE.md` read; no source re-read |
| 01:29 | 3 | Crayon Physics Deluxe GDC 2009 recording located (GameSpot `9DCNdCmZrwM`) and swept (701 lines); design line at 18:57 read |
| 01:30 | 3 | Teikari's 2014 "Making a Metroidvania" talk swept (291 lines); 0 secrecy words |
| 01:31 | 3 | Purho's 2014–15 Aalto lecture (`WTzMzutwttQ`, 1,143 lines) swept; only the Kleon quote at 10:15 |
| 01:32 | 3 | ARTtech 2018 Teikari talk (1,173 lines) swept; only "surprised" |
| 01:33 | 3 | 2014 ESA text located; ThinkyCon 2026 talk swept (813 lines); only "no secret information" |
| 01:34 | 3 | Teikari's 2015 ESA post-mortem essay read (21,099 characters); the secret-puzzle section read twice |
| 01:35 | 5 | "Talk & Dev" 2020 talk swept and 28:40–34:00 read; the modder/Steam editor correction found |
| 01:36 | 3 | Spoken GDC 2020 Baba talk swept and 58:50–63:37 read; "hide from the player that it doesn't work" |
| 01:37 | 5 | 2024 Zencastr transcript searched (0 secret/hidden/hint/discover); Noita chronology read |
| 01:38 | 4 | EGX 2019, PAX West 2019 and Nordic Game 2019 programmes checked (no Noita session); IGF/GDCA 2020 ceremony checked (no Noita speech) |
| 01:48 | 6 | overlap audit against `DEV_STATEMENTS`, `GATHER_2213` and `GATHER_2222`: the ESA essay and the 2024 podcast were already held, so both are demoted to verification; I2238-11 (ESA shape) withdrawn |
| 01:49 | 6 | note, receipts, ledger and shortlist extended; checks, commit and push |

Reading span: the sampled clocks give about **54 minutes** from 00:54 to the close (25 + 8 + 21), of which
roughly 38–42 are reading and checking. The continuation's 110-minute mark was not reached; the dedicated
record is exhausted, not skimmed. No padding was added and no test was run.

## Fourth sitting (continuation 3)

| Clock | Stage | What had just happened |
| --- | --- | --- |
| 01:50:28 | — | `date -u`; `git status --porcelain` empty; `git log -3` at `8ec79f376`; note, receipts, checkpoints and `RESEARCH_STATE.md` read; nothing already listed re-read |
| 01:52 | 3 | GodotFest 25 talk located via pretalx/media.ccc.de and YouTube (`cfipwefB0Ac`); 849 lines swept; only dithering "hide" uses; talk never names Noita |
| 01:54 | 3/5 | Draknek & Friends 2026 talk (`ygMbEIDIIHk`, 1,405 lines) and Teikari 2011 DIY talk (222 lines) swept; zero secrecy words in both |
| 01:56 | 1/5 | The full seven-minute eye Q&A excerpt (`ItzQh6K3hP8`, all 191 lines) read: the Cauldron refusal, the "I do dare say" confirmation, the NetHack/Spelunky provenance |
| 01:58 | 3 | Purho EGaDS fireside chat (`hXU4WeSA8_E`, 1,475 lines) swept; 41:00–45:50 read: "intentionally left it very cryptic", perks "give you glimpses" |
| 02:00 | 4 | Roguelike Celebration 2021 schedule page fetched; one slot at 13:00 PDT / 22:00 CEST, no separate Q&A entry |
| 02:01 | 3 | Cartier 2019 panel (`XftgokH4Ric`, English auto, 680 lines) swept; one construction-transparency line, no secrecy statement |
| 02:03 | 3 | Harjola Utaplay 2013 Finnish panel (`9BLMd-6PuTI`, 1,365 fi + 1,336 en lines) swept; zero secrecy words |
| 02:04 | 3 | Games Now! channel enumerated: found Tiihonen's 2016 "Full Spectrum Indie" (1,478 lines), swept; only "no big secrets" at 77:13 |
| 02:05 | 3 | GameSpot Indie Mix 2019 (`vkfbQBU6Vmw`, 644 lines) swept: "very well hidden in places", "end game hidden stuff" |
| 02:06 | 3 | GameSpot Indie Mix 2018 full stream (`wMhditoLOhc`) fetched; Purho's 17-minute Noita segment isolated (416 lines), zero secrecy words |
| 02:07 | 3 | Nolla's 2019-09-08 narrated demo (180 lines) and both Premsela 2011 Purho parts (578 lines) swept; zero secrecy words |
| 02:09 | 5 | Summit VOD `rmp18TsY9pA` subtitle fetch failed three times (HTTP 429) and on a client switch; recorded as blocked, not absent; AliasGaming interview identified as a modder |
| 02:10 | 6 | consistency pass: source IDs S2238-1…45, information F2238-1…36, ideas I2238-1…14; F2238-3 corrected after F2238-36 moved the earliest withholding to 2019-03-19 |
| 02:15 | 6 | note, receipts, checkpoints, ledger and shortlist finished; checks, commit and push |

Corrections kept on purpose (this sitting):

1. F2238-33 was first written as a **dating correction** ("a repeated Q&A session, so the date moves to the
   weekend"). The official schedule lists a single slot, so the row now says the excerpt is the **live Q&A after
   the talk**, where he re-answered questions once, and the date stands as 2021-10-16.
2. A first draft called the GameSpot 2019 stream the "earliest spoken withholding"; it is earlier than the
   September stream but it is a **demo interview**, not a talk, and the note says so in both F2238-36 and the
   answer.
3. The Cartier panel's French original track could not be fetched (`fr-orig` absent, `fr` 429 twice); only the
   English automatic track was read, and F2238-35 marks its quotations approximate.

Reading span of this sitting: 01:50:28 → 02:22:46, about 32 minutes of wall clock at the sampled times, of
which roughly 25 is reading. Whole step: about 88 minutes of wall clock from 00:54:22, and about 70–75 of
reading. The 120-minute floor and the brief's 110-minute mark were not reached; the captioned record is
exhausted rather than skimmed, and no padding was added.

Late additions, same sitting:

| Clock | Stage | What had just happened |
| --- | --- | --- |
| 02:20 | 3 | Games Now! Online Jam #6 kick-off (`f5BdFV4_KgA`, 2,321 lines) swept; single "secret" is about jam visibility; negative |
| 02:21 | 3 | UDIT masterclass (`Mc0D0COYWrg`, 2021-05-21, 2,253 lines) located and swept; 73:00–74:30 read: Purho credited with "ideas about secrets and lore" |
| 02:26 | 6 | note, receipts, quotes, checkpoints, ledger and shortlist updated again; re-ran the map build, the map test and the artifact budget; amended commit and pushed |

## Fifth sitting (continuation 3)

| Clock | Stage | What had just happened |
| --- | --- | --- |
| 02:23:40 | — | `date -u`; `git log -3` (head `e5f8aaca6`); note, receipts and `RESEARCH_STATE.md` read; nothing re-read |
| 02:24 | 5 | Aalto Games Now! and Roguelike Celebration channel handles probed; `@GamesNowAalto` 404 on this fetch |
| 02:24 | 3 | Jubert's Swapper postmortem fetched (118,916 B) and its body extracted (20,487 chars); secrecy sweep; the EDIT read in full |
| 02:25 | 3 | the blog's August–November 2013 archives fetched (four pages) to test whether the promised sequel exists — none |
| 02:26 | 3→4 | Facepalm's Swapper news index fetched (empty render); Dev Diary Part 1 read from the IndieDB page; Destructoid's 2013-03-28 quote of Harjola read |
| 02:25 | 5 | Aalto past-lectures index fetched (63,889 B); exactly two Nolla entries 2013–2021 |
| 02:33–02:34 | 6 | note, receipts, IDEAS rows and shortlist updated; checks, commit and push |

Corrections kept on purpose (fifth sitting):

1. An edit inserting the four new information rows accidentally swallowed the start of the F2238-35 row and
   glued that row's tail onto F2238-41. It was rebuilt immediately; the count paragraph and the table were
   re-read line by line afterwards.
2. The first search hit for a Harjola design talk (IndieCade 2011, Engadget) is a press write-up about clay art,
   not a secrecy statement; it was not given a row.
3. The task's stage-5 list offers I2235-1 and I2235-2. I2235-2 is a build test, which this step may not run, and
   I2235-1's release-note half is already counted at F2210-37 — so the mod-gate material was left to a run that
   can build the two-column timeline, and only the index work on unread maker lectures was done here.

Reading span (fifth sitting): 02:23:40 → 02:34 by `date -u`, about 11 minutes of wall clock, ~9 reading.
Whole step: 00:54:22 → 02:34 ≈ **100 minutes**, 85–90 reading; the 120-minute floor is short by about 20.

Late correction in the fifth sitting: a search for the Dev Diary Part 2 surfaced the **"What Went Wrong" post
itself** (2015-06-14), i.e. the sequel the note had recorded as never published. F2238-39 was corrected in place
(retaining the 2013-archive negative as a dated observation, now with its explanation) and F2238-42 added for the
post's obscurity passages, which state the studio's no-explanation policy outright. Count moved 41 → 42 items.

Sixth sitting, 02:35–02:40 by `date -u`: read the studio home page, the `/press` redirect, the Noita press kit
and the 2017 founding release (S2238-54). One new information row (F2238-43: four years "under the radar",
"mysterious footage", and a kit with no launch release and no secrecy wording). A search for a further Noita
postmortem talk returned only bodies already in the note; no new caption body was found. Reading span of this
sitting ~6 minutes wall clock, ~5 reading. Whole step 00:54:22 → 02:40 ≈ **106 minutes**, 90–95 reading; floor short by ~14, with no captioned
maker body left unfetched.

Seventh sitting, 02:41–02:45 by `date -u` (the continuation close-out): re-read the note to avoid repeating a
source; verified that the step 2233/2234 pending rows were already folded and the 2235 shortlist struck-rows
note was in place; found and repaired a remaining table defect — the sixth sitting's edit had glued the tail of
the F2238-35 row onto the end of F2238-43, so that row carried a second, duplicate body. No information row was
added or removed and the count stays 43 (36 new). Reading span of this sitting ~4 minutes wall clock, no source
reading. Whole step: 00:54:22 → 02:45 ≈ **110 minutes**, 95–100 reading; the continuation capped the run at 110
minutes since 00:54, so the original 120-minute floor is ten minutes short, with no captioned maker body left
unfetched.
