# Gather 2238 — the makers' spoken record: designing, hiding, hinting and confirming secrets

Lane 1 (the makers and the game). **Gathering only.** Nothing was run, measured, fitted or counted; no Eye
input file was opened or hashed; no glyph was counted; no audio was downloaded, transcribed or listened to;
nothing was posted, logged in or purchased. Sources are public caption tracks, video descriptions and
archive indexes only. Full detail, hashes and the reading clock: [receipts](../../results/gather_2238_20261202/).

Clock: start 2026-12-02 00:54:22 UTC; hard stop 03:54:22 UTC; a 120-minute reading floor and a 180-minute
stop. Stage checkpoints are in `CHECKPOINTS.md`; minutes of reading by the wall clock are reported in the
final message. The step ran in three sittings: 00:54–01:19 (stages 0–5, the written record and the first ten
caption bodies), 01:18–01:26 (the first continuation: the GDC 2019 Noita talk, the GDC 2020 slide deck, the
TGDF 2022 and Aalto 2023 talks, plus two dated negatives), and 01:28 to the close in `CHECKPOINTS.md` (this
continuation: the Baba Is You "Talk & Dev" talk and its spoken GDC 2020 companion, Teikari's 2015 *Environmental Station Alpha*
post-mortem essay, the 2009 Crayon Physics postmortem recording, Purho's 2014–15 Aalto lecture, three further
Teikari talks, a 2024 interview transcript, and the nil returns for the 2019–2020 festival and award
programmes). The 120-minute reading floor was still not reached; "Reading span actually achieved" below gives
the sampled times and the reason.

## What the question was

In the makers' *spoken* and conference record, what do they say about designing, hiding, hinting at and
confirming secrets — and does any recorded talk name the eyes, a glyph alphabet, a cipher, or an expected
discovery time? Which statements are new against [DEV_STATEMENTS](../DEV_STATEMENTS.md), and where do they
contradict it?

## Answer in short

No spoken body in this record — 2009 to 2026, about eighteen hours of maker speech across twenty-one maker
tracks, plus fourteen and a half hours of community summit archive — names the eyes, a glyph alphabet, a cipher
or an expected discovery time. The nearest thing is the
already-held Aalto panel answer of 2019-12-09 ("there's one thing that I don't think even has been discovered
yet but don't spoil"), which this step re-read in full and which names nothing; the sentence that follows it
is about chainsaws. What the record *does* add is a **template** for how these makers hide a feature and how
they expect it found: Teikari's 2019 GAMELAB talk describes a finished feature that shipped unannounced, with
enablement instructions findable on a store page ("if you go into steam and look around a bit you might find
directions"), while he performs non-disclosure out loud ("so I didn't actually say that"). Two further
statements sharpen the shape: on the 2019-09-13 pre-release stream Purho declines to show area boundaries
"just to keep some secrets", and in the same GAMELAB talk Teikari says the difficulty of a puzzle can come
from "the rules that are **not** in the level".

None of this contradicts [DEV_STATEMENTS](../DEV_STATEMENTS.md). It dates the withholding norm eight days
earlier than the earliest written instance the register holds (2019-09-13 versus the 2019-09-21 AMA), and it
supplies the first description of a *hint route* rather than a hint refusal — but the route is Baba Is You's
level editor, not Noita, and the later 2020 talk shows the directions were documented by players (the
correction below). The eyes are never mentioned.

The continuation reading sharpens the same answer rather than changing it. Purho's own GDC 2019 Noita talk —
the single dedicated design talk the team gave — contains **no secrecy vocabulary at all** and locates
discovery in emergent physics ("you found something that the designers don't know", 20:46); it also contains
his warning that players "attribute more to the emergent system than actually might even be in there"
(26:01). Teikari's 2022 TGDF talk then states the design position in one sentence: he *wanted* secret content
in Baba Is You, and "how would the secret content be accessed … was a very big design question that took me a
long time to answer" (30:57–31:09). A 2023 Aalto talk adds that he does not police fan canon, only tasteless
content. So the record yields a consistent policy — design the access route as carefully as the secret, never
name it publicly, do not correct readers — and still no maker sentence about the eyes.

The third sitting changes one detail of that policy and adds no new design account. Teikari's 2020 "Talk &
Dev" talk says the hidden Baba Is You level editor was **found by modders** and that "if you go check the game
on Steam you can actually find how to unlock that editor" — so the instruction was documented by the
community, not necessarily planted by the maker, which weakens this note's earlier "maker-authored hint
route" reading of F2238-7. The 2015 *Environmental Station Alpha* post-mortem, which looked like a major find,
is **already in the register**: [F2213-16](GATHER_2213.md#information) holds its "secret post-endgame puzzle
section", the deliberate ease of entry, the "intentionally very obtuse" interior and the reworked hints word
for word, and step 2213 also holds the maker's 2018 Steam hints. So the ESA model — visible entry, obtuse
payload, community collaboration, tuned crumbs — is a *confirmation* of 2213's reading, not a new statement,
and it still names no eye, alphabet or date. The only substantive new design datum is the correction:
these makers hide a feature and leave the route to the community.

## Reading span actually achieved

Sampled with `date -u` at the start and close of each sitting: 00:54:22 start; first close 01:26; second
sitting 01:18–01:26 (overlapping the first close-out); third sitting 01:28:13 to the close recorded in
`CHECKPOINTS.md`. That is roughly **55 minutes of wall clock inside the step** (00:54:22 → 01:19, 01:18 → 01:26,
01:28 → 01:49), of which about 40–45 are reading and checking; the 120-minute floor was not reached, and
neither was the continuation's 110-minute mark. The reason is not haste: the captioned maker record is finite and this lane had already read its
principal bodies. The third sitting added every further captioned maker body it could locate (eight new
tracks or transcripts, about three more hours of speech) and swept them end to end; after that the only
remaining items were conference programmes, paywalled Vault pages and audio-only podcasts, which the task
itself classes as dated negatives. No padding was added and no test was run.

## Stage 0 — bookkeeping

`git status --porcelain` was empty at head `a725baa7a`. The two reviewed pending files were folded into
[IDEAS](../IDEAS.md) and deleted: `step2233_IDEAS_ROWS.md` minus I2233-10, and `step2234_IDEAS_ROWS.md` minus
I2234-2, -3, -6 and -8. In [GATHER_SHORTLIST](../GATHER_SHORTLIST.md) I2235-3…-7 were struck and I2235-1 and
I2235-2 kept. `notes/gather/GATHER_2236.md`, `GATHER_2237.md` and the other lanes' pending files were not
touched.

## Sources

| ID | Event, date, speakers, length actually read | Route |
| --- | --- | --- |
| S2238-1 | **Aalto University Games Now! lecture, "Making of Noita – The Pixel-Based Physics Roguelite", 2019-12-09**, Petri Purho, Olli Harjola and Arvi Teikari; 7,277 s video. Read: the **panel discussion 1:20:05 → 2:01:17** line by line, 826 caption lines (80:05–120:51), plus a whole-track word count over 2,169 events to 7,251.83 s. Automatic English captions, [`Mr3E_voEG8Y`](https://www.youtube.com/watch?v=Mr3E_voEG8Y), 1,719,098 bytes | Public caption track; no audio |
| S2238-2 | **Fantastic Arcade 2018, "Holedown and Noita"**, festival September 2018, uploaded 2018-12-29/30, 6,598 s. Read: the whole Noita segment 58:08 → 109:58, 821 caption lines, including the closing audience Q&A. Automatic English captions, [`kZsMZjzT0ZM`](https://www.youtube.com/watch?v=kZsMZjzT0ZM) | Public caption track; no audio |
| S2238-3 | **Nolla Games' own channel**, `UCOW-sQkfqvRU0Yn0aB9pS7g`: 32 public videos enumerated with dates and durations; **twelve descriptions read in full** (Reveal 2017-07-24, E3 2018-06-11, Early Access launch date 2019-08-29, "Explaining what every pixel is simulated means" 2019-09-08, gameplay showcase 2019-09-13, Snowy update 2019-12-19, Steam Workshop update 2020-02-24, Feast update 2020-04-28, 1.0 date 2020-09-22, Restart update 2020-06-24, 1.0 launch 2020-10-15, Sauna update 2020-11-24). The remaining twenty are soundtrack uploads and one logo sting | Channel listing and video metadata |
| S2238-4 | **Nolla Games, "Noita gameplay showcase", 2019-09-13**, 8,368 s (2 h 19 m), Twitch VOD `480892288` named in the description. Read: whole-track caption sweep over 2,427 events to 8,364.82 s, plus full passages at 21:40–27:10, 32:50–36:00, 98:40–100:20, 129:40–130:40. Automatic English captions, [`1pUItG5RUTM`](https://www.youtube.com/watch?v=1pUItG5RUTM) | Public caption track. **Not previously text-read**: [GATHER_2164](GATHER_2164.md) S2164-37 viewed sampled frames only |
| S2238-5 | **GAMELAB 2019, "#GAMELAB19: Making Baba Is You, what is this?"**, Arvi Teikari, uploaded 2019-07-19, 3,711 s. Read: whole-track sweep over 1,352 caption lines; passages at 05:29, 12:18, 14:59–16:28, 27:16, 28:56–29:22, 35:02–35:41, 42:51, 53:52–54:36 | Public caption track, [`8eTFea_UZcc`](https://www.youtube.com/watch?v=8eTFea_UZcc) |
| S2238-6 | **Nordic Game Jam 2025, "Development of Baba Is You"**, Arvi Teikari, uploaded 2025-05-30, 2,952 s. Read: whole-track sweep over 1,285 lines; passages at 08:30–09:37 and 28:31–29:45 | Public caption track, [`cmYlCRt460U`](https://www.youtube.com/watch?v=cmYlCRt460U) |
| S2238-7 | **Assembly Summer 2012, "Good tool / bad master: tech and game design"**, Olli Harjola, uploaded 2012-08-04, 1,995 s. Read: whole-track sweep over 811 lines; passages at 13:16–13:52 and 23:40–24:30 | Public caption track, [`tNTxiLfnh1E`](https://www.youtube.com/watch?v=tNTxiLfnh1E) |
| S2238-8 | **Nordic Game Jam 2012, "Why Being Poor and Having No Budget is Good For Making Games"**, Petri Purho, uploaded 2012-03-26, 2,474 s. Read: whole-track sweep over 611 lines; passage at 10:20–11:10 | Public caption track, [`WjuEnEuF9xI`](https://www.youtube.com/watch?v=WjuEnEuF9xI) |
| S2238-9 | **"Petri Purho presents his Secret Game"**, uploaded 2010-07-17 by Jens Bergensten, 315 s. Read: all 94 caption lines | Public caption track, [`Gvw81L5zJJU`](https://www.youtube.com/watch?v=Gvw81L5zJJU) |
| S2238-10 | **Noita Summit, "Questions for Creators with Arvi", April 2021** (published 2021-05-24), 3,426 s. Read: the four intervals [GATHER_2207](GATHER_2207.md) S2207-7 left unread — 14:30–20:15, 23:20–26:40, 33:00–44:50, 56:20–57:06 — 470 lines swept, hit passages read | Public caption track, [`5T_DBlXL0YQ`](https://www.youtube.com/watch?v=5T_DBlXL0YQ) |
| S2238-11 | **Roguelike Celebration channel**, `UCKv_QzXft4mD6TXmQBZtzIA`: 311 videos enumerated, title search for a Noita Q&A or day-stream archive, durations checked | Channel listing |
| S2238-12 | **Noita Summit channel**, `UCsaQ0osuNPeaLmuQO4nzmiA`: 16 videos enumerated; "Vappu 2023 (Part 1 of 2)" 26,418 s and "(Part 2 of 2)" 24,284 s swept whole-track (8,707 and 8,332 lines) | Public caption tracks |
| S2238-13 | **Archive indexes**: Wayback CDX for `fantasticarcade.com` (2018–2019), `egx.net` and `paxsite.com` filtered for "noita" | Public CDX API |
| S2238-14 | **noita.wiki.gg "Official Interviews and Videos"**: HTTP 200 but a JavaScript challenge page and a blocked API response to a normal user agent on 2026-12-02 | Dated negative |
| S2238-15 | **Freeplay 2009 international keynote, Petri Purho, October 2009**, published 2009-10-26 on tsumea: six parts (601, 601, 601, 601, 601, 619 s; 3,622 s). Read: whole-track sweeps of all six parts, 1,173 caption lines; no passage read in context because the sweep found no secrecy word | Public caption tracks, `0MPixfTPt-8` part 1/6 and five sibling uploads |
| S2238-16 | **GDC 2019, "Exploring the Tech and Design of 'Noita'"**, Petri Purho, Independent Games Summit, 2019-03-18…22; GDC's free upload 2020-01-02, 1,860 s. Read: whole 825-line track swept, then 20:00–28:00 in context (chapters "New Worlds", "Roguelite", "Communication") | Public caption track, [`prXuyMCgbTc`](https://www.youtube.com/watch?v=prXuyMCgbTc) |
| S2238-17 | **GDC 2020, "Reading the Rules of 'Baba Is You'"**, Arvi Teikari, 2020-08-04…06 (virtual); **free 23-page slide deck** | Public PDF, `media.gdcvault.com/gdc2020/presentations/Reading%20the%20rules_Teikari_Arvi.pdf` |
| S2238-18 | **TGDF 2022, "Baba Is You – Development & what's next"**, Arvi Teikari, talk delivered at the 2022 Taipei Game Developers Forum, upload 2023-01-04, 3,028 s. Read: whole 1,101-line track swept, 30:30–33:30 in context | Public caption track, [`OkWur1jKYe0`](https://www.youtube.com/watch?v=OkWur1jKYe0) |
| S2238-19 | **Aalto Games Now!, "Baba is You: What Now?"**, Arvi Teikari, delivered 2023-11-07 (event programme), uploaded 2023-11-28, 2,625 s. Read: whole 1,083-line track swept, 29:40–31:15 in context, including the audience Q&A | Public caption track, [`9Y6TiY8RABs`](https://www.youtube.com/watch?v=9Y6TiY8RABs) |
| S2238-20 | **GDC Vault and conference-video records**: GDC 2019 Noita session page (free video), GDC 2009 "(304) Crayon Physics Deluxe Postmortem" page (free listing, no transcript on the page), and the IEEE CoG 2021 keynote "The Design History of Noita" at `video.itu.dk/video/71884487` (page served 2026-12-02, no caption or transcript element) | Dated negatives for captioned bodies |
| S2238-21 | **Festival session indexes**: the full EGX Rezzed 2019 schedule as published by RPS on 2019-03-29, and the PAX West 2019 panel guide (2019-08-30/09-10) | Dated negatives for a Noita festival session |
| S2238-22 | **Destructoid's report of Purho's GDC 2009 postmortem**, 2009-03-23, quoting the talk's design line | Press quoting a talk, not the talk's own captions |
| S2238-23 | **Arvi Teikari, "Environmental Station Alpha – post-release thoughts"**, Hempuli's blog 2015-05-22, reposted by Game Developer 2015-05-26; 21,099 characters of body text. Read: the whole essay (73 extracted paragraphs), with the secret-puzzle section read twice | Maker-authored written essay; not a talk, marked as such wherever cited |
| S2238-24 | **"Talk & Dev: The making of Baba Is You"**, Arvi Teikari, uploaded 2020-03-18, 3,240 s. Read: whole 1,291-line track swept; 28:40–34:00 and the Q&A at 40:50–41:55 read in context | Public caption track, [`v7ICYHL5MD4`](https://www.youtube.com/watch?v=v7ICYHL5MD4) |
| S2238-25 | **"Reading the Rules of Baba Is You"**, Arvi Teikari, GDC virtual talk, video published 2020-04-02, 3,821 s (the spoken companion of the S2238-17 deck). Read: whole 1,627-line track swept; 58:50–63:37 read in context | Public caption track, [`Jf5O8S5GiOo`](https://www.youtube.com/watch?v=Jf5O8S5GiOo) |
| S2238-26 | **"GameSpot @ GDC 09: Crayon Physics Deluxe Panel"**, Petri Purho, GDC 2009, uploaded 2009-03-25, 1,744 s. Read: whole 701-line track swept; 00:00–00:40 and 18:50–19:50 read in context | Public caption track, [`9DCNdCmZrwM`](https://www.youtube.com/watch?v=9DCNdCmZrwM) |
| S2238-27 | **"Petri Purho: Creativity and the Game Design Process"**, Aalto Games Now! 2014–15 season (programme), uploaded 2016-09-01, 3,416 s. Read: whole 1,143-line track swept; 10:05–10:40 and the closing Q&A read | Public caption track, [`WTzMzutwttQ`](https://www.youtube.com/watch?v=WTzMzutwttQ) |
| S2238-28 | **Three further Teikari talks**: "Making a Metroidvania: What I Learned", uploaded 2014-08-03, 583 s (whole 291-line track read); "Inspirations from game jams: introducing Baba is You", ARTtech/Assembly, uploaded 2018-08-02, 1,695 s (1,173 lines swept, 1–450 read); "Variations on a Theme", ThinkyCon, uploaded 2026-11-10, 1,819 s (813 lines swept) | Public caption tracks, [`spREiS0e6W4`](https://www.youtube.com/watch?v=spREiS0e6W4), [`Vd_-4lp7hZk`](https://www.youtube.com/watch?v=Vd_-4lp7hZk), [`7DiarkNDI4g`](https://www.youtube.com/watch?v=7DiarkNDI4g) |
| S2238-29 | **"Episode 01: Arvi Teikari"**, Dracneck and Friends / Zencastr, published 2024-11-07, 104,493 characters of public transcript. Read: whole transcript searched; the Noita chronology and the two "mystery" passages read | Public transcript page, `zencastr.com/z/1skOmSFP` |
| S2238-30 | **Award and festival programmes**: IGF/GDCA 2020 ceremony video ([`7LU0h2mJEtc`](https://www.youtube.com/watch?v=7LU0h2mJEtc)) and its Teikari acceptance speech; EGX 2019 landing page (Wayback 2019-10-18); PAX West 2019 schedule (Wayback 2019-08-17); the Nordic Game 2019 printed programme | Public video transcript and archived programme pages |

## Information

Each row gives the event, date and timestamp. "Already covered" means the register holds the statement and the
row earns no credit, however many words it adds.

| ID | Passage, event and timestamp | What it establishes |
| --- | --- | --- |
| F2238-1 | S2238-1, Aalto panel read line by line, 2019-12-09. Whole track, 2,169 caption events: **0** occurrences of eye, glyph, cipher, alphabet, decode, encrypt, rune or tablet; **0** of message, puzzle and hint; 6 of "secret", 3 of "lore", 2 of "discover", 1 of "mystery". The panel's only secrecy passages are 99:56–100:23 (files hidden so people could not data-mine changes; players "really quick on the uptake" on "the lore and secrets") and 104:36–104:54 ("all my favourite details are spoiler related … one thing that I don't think even has been discovered yet") | **Verification, no credit.** Both passages are held (F2232-22, F2232-23); this step adds the whole-track word counts, which show the two-hour lecture's *complete* vocabulary contains no message, puzzle or hint word — a negative the earlier sweep of twelve secrecy-shaped lines did not state |
| F2238-2 | S2238-2, Fantastic Arcade, September 2018, Noita segment 58:08–109:58, 821 lines: **0** occurrences of eye, glyph, cipher, alphabet, message, secret, puzzle, hidden, discover, hint, lore or mystery. The segment is a live demo, then a closing Q&A about physics, education and chaos control | **Verification at line level, no credit** of F2232-47's one-hit-in-1,915 result. Worth stating as its own fact only because this is the **earliest spoken maker body** in this lane (twelve months before Early Access, twenty-five months before 1.0) and it is now read end to end, not sampled |
| F2238-3 | S2238-4, **Nolla Games pre-release stream, 2019-09-13**, three separate withholding statements in one body: 06:27–06:33 "we will be showcasing the kind of some early parts of the game but obviously **we don't want to spoil everything**"; 33:23–33:29 "I probably won't be showing the boundaries of the areas on the stream **just to keep some secrets** but I'll show you some"; 55:03–55:12 "I have kind of some plans of where I will stop this okay so that **you won't get spoiled too much**" | **New dated instance, earliest in this lane.** Eight days before Purho's written AMA sentence ("keep some of the secrets secret", 2019-09-21). The written policy is already held (F2232-37); this row supplies the earlier date and the fact that the withholding was performed live three times in one stream, framing scope, world structure and even the running time |
| F2238-4 | S2238-4, same stream, whole 2,427 events to 8,364.82 s: **0** of eye, glyph, cipher, alphabet, message, puzzle, hint, hidden, discover, rune, tablet or symbol; 3 of "secret". The three are 33:26 (area boundaries), 99:46 ("one kind of a secret thing about the poison is that it actually cannot kill you fully") and 22:52 (an unnamed feature "revealed closer to the release") | **New negative.** The longest pre-launch maker body (2 h 19 m, ten days before Early Access) never mentions the eyes, a hidden language or anything to be solved, and uses "secret" three times, twice about mechanics and once about a coming announcement |
| F2238-5 | S2238-4, 22:52–23:02: "Minna bonanni … that's something that will be kind of revealed closer to the release of the early access date" [ASR] | A dated instance of **scheduled disclosure**: the makers tell the audience that a named thing is being held back with a date attached. It is not a puzzle and names nothing withheld at present; it dates their habit of announcing deferrals openly |
| F2238-6 | S2238-3, Nolla Games channel, 32 videos 2017–2024: no anniversary stream, no launch-day stream, no developer Q&A archive. The only secrecy wording in any of the eight descriptions read is the Workshop trailer's **2020-02-24** "Other changes in the update include a new **Secret Reward**" | **New channel-level negative**, and one already-covered wording. The "Secret Reward" phrase is the same announcement as F2164-26/F2164-13 ("a new Secret Reward", "two new mysteries"); it earns nothing. The absence of any anniversary or launch stream archive on the official channel is what makes this lane's spoken record end in 2025 with an unrelated talk |
| F2238-7 | S2238-5, **GAMELAB 2019, 2019-07-19**, 54:10–54:42, in answer to an audience question about the level editor: "you can already [ASR garbled] this a secret but maybe I should like whisper into the microphone instead … if you play the game on PC the level editor is actually like as a unfinished unofficial thing that has bugs and stuff but it's still there … **if you go into steam and look around a bit you might find directions on how to enable the level editor in the game** … so I didn't actually say that … it's not officially available but … you might be able to have some experiences with the level editor" | **New, and the best find of the step.** A maker describes a *hide-and-hint pattern for an unannounced feature*: it ships without announcement, its enablement instructions sit in a public but unindexed place, discovery proceeds by "looking around", and he narrates his own non-disclosure as he does it ("maybe I should whisper … so I didn't actually say that"). It is the first maker-authored **hint route** in this register, as distinct from the many hint refusals. Limit, stated plainly: it is a feature (Baba Is You's level editor), not a puzzle, so it is evidence about a *style*, not about how the eyes were meant to be found — see I2238-1 |
| F2238-8 | S2238-5, same talk, 35:02–35:21: "things only have meaning if they have a rule attached to them, and in some situations the difficulty of a puzzle might not come from the rules that are in the level … but instead from the rules that are **not** in the level" | **New design statement** from Teikari about obscurity by omission: a puzzle may be hard because of what it does not tell you. It is a general design principle stated in 2019, five months before Noita's Early Access, and it is the closest spoken rationale the record offers for a puzzle whose rules are absent from its visible surface |
| F2238-9 | S2238-6, **Nordic Game Jam 2025, uploaded 2025-05-30**, 09:00–09:14: "I also worked on the game Noita, but because it was not under my own company, it was more a team project. I usually don't include it as an example of games I made because I have a very bizarre sense of ownership" | **New, minor, and an attribution nuance**: in 2025 Teikari describes Noita as a team project he does not count among "games I made". It supports the existing authorship picture (he is not the eye author by his own account) and dates it in his own spoken words after the puzzle's publication |
| F2238-10 | S2238-6, 28:31–29:45: "I would try to make a level where that has a bottleneck … start out from the crux of the puzzle and then work backwards … I don't want to claim that this was some kind of **secret magical trick** … it left the levels very open for unintended solutions" | **Mostly a restatement, one new word.** The reverse-engineering method and the unintended solutions are both already in the same speaker's 2019 GAMELAB talk (S2238-5 at 19:51 "I use the term reverse engineering" and 21:24 "unintended solutions"), so the 2025 passage adds no design idea; what is new is only the 2025 negation — he now explicitly refuses to call his method a secret trick. The practical use of the row is negative: this speaker's later talks recycle his earlier ones, so a 2022–2026 talk is unlikely to carry a *new* secrecy statement even if one is found (I2238-3) |
| F2238-11 | S2238-7, **Assembly 2012, 2012-08-04**, whole talk: 2 uses of "secret", both trivial — 13:33 "it's like super secret stuff for some [event]" and 24:01 "everybody thinks that it's some super complicated **secret thing** that's going on there, actually it's using nothing innovative" (about The Swapper's clay-based art) | **Dated negative for the Harjola line.** His only surviving long-form talk is a tools-and-tech lecture; it contains no statement about designing, hiding or hinting a secret, and it explicitly deflates the idea that his art technique hides something. It also dates his public discussion of The Swapper's look to 2012, before that game's release |
| F2238-12 | S2238-8, **NGJ 2012, 2012-03-26**, 10:40–10:46: "the secret to creativity is knowing how to [steal] your sources" (quoting Kleon); the whole 611-line talk has 1 "secret" and 1 "puzzle", both in that creative-reuse sense | **Dated negative for the Purho line.** No secrecy statement in his Crayon-era design talk |
| F2238-13 | S2238-9, 2010-07-17, all 94 lines: the title means an *unannounced game*, and the body is a five-minute live demo of a small shoot-'em-up prototype; no secrecy statement, no puzzle | **Dated negative**; the word "Secret Game" in a 2010 title carries no design content |
| F2238-14 | S2238-10, Noita Summit April 2021, the four intervals S2207-7 left unread: 0 secrecy words in 14:30–20:15, 23:20–26:40 and 33:00–44:50 (470 lines); the only "secret" in the gap is 14:55 "here's a secret, I don't think I've ever eaten [it]", a joke about food | **Closes a reading gap without adding a statement.** F2207-2's hint policy ("lore hook … slightly mean but not overly mean … I've tried to add some more breadcrumbing") remains the best maker hint policy in the register; the unread minutes add nothing to it |
| F2238-15 | S2238-11, Roguelike Celebration channel, 311 videos: no Q&A recording and no day-long stream for 2021 (the longest video is 7,257 s); the only Noita body is the 30-minute talk `huMHQGr8PgM`, already swept | **Dated negative.** DEV_STATEMENTS' note that "the original complete Q&A was not located" stands: the organisers' own channel does not carry it, so no further reading can recover the Q&A context behind the eye-decorations clip |
| F2238-16 | S2238-12, **Noita Summit "Vappu 2023", 14.5 hours** across two parts: no occurrence of Nolla, Arvi, Petri or a developer introduction; 8 and 6 uses of "eye", all about the in-game All-Seeing Eye, a polymorphed eye, the "eye room" at 312:55 and player speculation at 166:30 ("eye around which will reveal the secrets") | **Dated negative for maker speech.** The largest community summit archive contains no maker voice; its eye talk is player talk, which is community material and earns nothing here |
| F2238-17 | S2238-13 and S2238-30: **no** archived `egx.net` or `paxsite.com` URL contains "noita"; `fantasticarcade.com` has a single 2018–2019 capture and it is a 301; the direct programme checks also come back empty — the **EGX 2019** landing page (Wayback 2019-10-18) names no Noita session, the **PAX West 2019** schedule capture (2019-08-17) contains 0 occurrences of "Noita" or "Nolla", and the **Nordic Game 2019** printed programme has no Noita session; the **IGF/GDCA 2020** ceremony has Teikari's Baba Is You acceptance speech (no secrecy content) and no Noita speech, because Noita was only a nominee for Best Technology | **Dated negatives for the festival-session and award-speech route.** A session page titled by session name rather than by game would not be caught by a URL filter, so this is evidence that no *game-named* session page survives, not that no Noita session existed. The award-speech negative is stronger: the ceremonies are archived whole and the makers did not speak at them |
| F2238-18 | S2238-14, 2026-12-02: noita.wiki.gg serves a JavaScript challenge to a normal user agent and refuses its own API; the page text is not retrievable from this Mac | **Dated negative.** The community's own "Official Interviews and Videos" catalogue was used by step 2232 (F2232-27) and cannot be re-read here, so this step's completeness claim rests on the two channel enumerations (S2238-3, S2238-11) rather than on that list |
| F2238-19 | S2238-5, GAMELAB 2019, 39:35–39:43, and S2238-6, NGJ 2025, 48:11–48:52: "I intentionally wanted to make it so that Baba the creature is kind of nothing specific" / "the fan community has also been very interested about some details that I maybe wouldn't have considered myself … sometimes it goes maybe further than I'm ready to think about" | **New, and the closest thing in the record to a maker stance on readers exceeding intent.** He deliberately leaves a design under-specified, then reports that the audience's readings go past what he intended. It is about his art, not the eyes, and it cuts both ways: it makes "the community reads too much into the panels" a natural expectation, and it removes any guarantee that an unintended reading is wrong |
| F2238-20 | S2238-3, **Snowy Update trailer description, 2019-12-19**: "This update adds a whole slew of new features, including 5 entirely new magical liquids, a New Game+ mode, new spells, new creatures and more! **Over the upcoming days players will notice additional festive spirit within the game**…" | **New, small, and about timing.** A maker sentence that released content would be *discovered over the following days* rather than announced at once: a dated instance of staggered, unlabelled content inside a live build, ten months before 1.0. The press rewriting of the same update ("new secrets are also part of the new content update", 2019-12-20) is already held at F2232-65 |
| F2238-21 | S2238-15, **Freeplay 2009 international keynote, Petri Purho, October 2009**, six parts, 3,622 s total: whole-track sweep of 1,173 caption lines — **0** of secret, hidden, easter, discover or mystery; 2 of "puzzle", both about Crayon Physics being a puzzle game | **New dated negative at the far end of the record.** The makers' earliest surviving spoken body (a year before Crayon Physics Deluxe shipped) contains no secrecy vocabulary at all, so the withholding language of 2019 is not inherited from the Crayon years; it enters the record later, and nothing in this talk hints at hidden content in his games. The register separately records that Crayon's only "secret" is a licence key (F2213-31) |

| F2238-22 | S2238-16, **GDC 2019, the makers' only dedicated Noita design talk** (1,860 s, 825 lines): **0** occurrences of secret, hidden, hint, eye, glyph, cipher, alphabet, rune, tablet, lore or mystery. The only discovery passage is 20:34–20:50: "as a player like finding this drill and then figuring out how to use it … you found something that the designers don't know and it's kind of like an exciting moment" — about emergent physics, not hidden content | **New negative and a new stance.** The one talk where Purho tells the design story of Noita to other developers contains no withheld-content language at all, and the discovery he values is mechanical emergence. It is the sharpest test yet of the "the eyes were a design topic they discussed publicly" reading: at GDC 2019, four months after the eyes were demonstrably in the build, they are not part of the story |
| F2238-23 | S2238-16, 24:35–26:05, closing on 26:01: "it's really about communication to the player … you as a player sort of attribute more to the emergent system than actually might even be in there", illustrated by the wet/oil status icons (26:06–27:10) | **New, and a caution with a maker's name on it.** Purho's own account is that once a system is legible, players infer rules it never had. It is not about the eyes, but it is the closest maker-side statement to "the community may be reading more into the panels than was authored", and it cuts against treating a coherent community reading as evidence of design |
| F2238-24 | S2238-18, **TGDF 2022**, 30:57–31:09: "if the game is going to have secret content which I wanted what kind of secret content would it have **how would the secret content be accessed** that was a very big design question that took me a long time to answer"; whole 1,101-line track: this is the **only** secrecy passage, and 0 of eye, glyph, cipher or alphabet | **New.** Teikari says in his own words that he *wanted* secret content and that the **access route** — not the content — was the hard, long-studied problem. Dated 2022 and about Baba Is You, but it is the same designer and it makes the hide-and-hint pattern (F2238-7) a settled design position rather than a one-off anecdote: secrets are designed together with how they are reached |
| F2238-25 | S2238-19, **Aalto Games Now! 2023**, 29:56–31:12: fans build "background lore … and they start applying their own fan canon"; of the one fan level set he removed he says "those are the only levels that I've actually deleted from the online database because I thought they were too tasteless". Whole track: 0 "secret" | **New, small.** A maker states his moderation line: tasteless content is removed, but invented canon is not policed. It dates (2023-11-07) the tolerant side of F2238-19 and implies that no community eye theory would ever have been contradicted by him — silence is not assent |
| F2238-26 | S2238-17, **GDC 2020 slide deck**, p.22 (conclusions): "Possibility of limiting player access to hide the worst issues", beside "However: releasing a Baba Is You level editor in 2020". **Extended by the spoken companion, S2238-25, 59:37–60:20**: "I just tried to hide from the player that it doesn't work at all … I still had the option of not giving the player the tools to break the rules … to kind of see the weaknesses of the system, which was kind towards the players, I feel" | **New, small.** A slide, not speech, but it is a dated maker statement that *hiding* a part of a game from players is a legitimate remedy for rough edges — the same instinct as withholding content, applied to quality control. The spoken passage adds the **motive** (kindness to players, not mystique) and makes explicit that what is hidden is a *system weakness*, not a secret or a message. It also shows the hall published this deck free, which answers stage 3's "which halls publish slides" question for GDC 2020 |

| F2238-27 | S2238-23, **Teikari's Environmental Station Alpha post-mortem, 2015-05-22** (written, not spoken), the secret-puzzle section: "I decided to implement a secret post-endgame puzzle section … I really really love those kinds of obscure ARG-ish puzzles that the community has to collaborate on to fully solve … I wanted to make sure that at least someone would find out about this secret crazy puzzle stuff, and while doing so made it a bit too easy to get started with it … only to find some intentionally very obtuse puzzles … After realizing this I did rework some of the hints to be a bit more reasonable" | **Already covered — no credit.** [F2213-16](GATHER_2213.md#information) and the register's [DEV_STATEMENTS](../DEV_STATEMENTS.md) section "Maker-side secret practice in the earlier games" hold the same passage word for word (via S2213-7/S2144-8), including the deliberate ease of entry and the reworked hints; step 2213 also holds the maker's 2018 Steam hints (F2213-25). Re-reading it adds only the "some secrets easier to hide" sentence about a future metroidvania, which is a design aside, not a statement about Noita. The row is kept as a verification and as the reason the ESA model is **not** new in this step; any idea resting on it must cite 2213 |
| F2238-28 | S2238-24, **Talk & Dev, 2020-03-18**, 32:19–32:55: "the game will get a level editor next year … because modders found the kind of debug level editor already within the game during the release; if you go check the game on Steam you can actually find how to unlock that editor" [ASR] | **New, and a correction of this note's earlier reading.** In 2019 (F2238-7) Teikari described the editor's enablement instructions as something "you might find" by looking around Steam; the 2020 account says the debug editor was **found by modders**, and the Steam page is where the *community's* instructions are. The hiding was the maker's; the documentation was the players'. This weakens "the makers plant breadcrumbs" and strengthens "the makers hide a feature and leave discovery to the community" — a materially different prior for the eyes (I2238-11) |
| F2238-29 | S2238-26…S2238-29, six further maker bodies read to the end: the **Crayon Physics Deluxe postmortem** (S2238-26, 2009; sole "secret" at 00:25 is "what's the secret at winning at the IGF"), Purho's **2014–15 Aalto lecture** (S2238-27; sole "secret" is the Kleon "hide your sources" quote at 10:15), Teikari's **2014 metroidvania talk** (S2238-28; 0 secrecy words), his **2018 ARTtech talk** (0 secrecy words in 1,173 lines), his **2026 ThinkyCon talk** (the only "secret" is "no secret information" at 18:53, about perfect-information two-player games), and the **2024 Zencastr interview transcript** (0 of secret, hidden, hint or discover; its two "mystery" uses are about Finnish candy; the "surprise lying under the hood" sentence is already held in [DEV_STATEMENTS](../DEV_STATEMENTS.md), so this body is listed for completeness, not credit) | **One dated negative, six bodies.** Across 2009–2026, in roughly three further hours of maker speech, no design talk outside the Baba Is You pair says anything about designing, hiding or hinting a secret. The negative is worth a row because it is the far end of the record: the withholding language of 2019 is not a lifelong habit visible in the Crayon and ESA years, and the 2026 talk shows the maker still answering questions about his games without mentioning hidden content |
Information items counted: **29**, of which **22 are new** (F2238-3…F2238-10, 15, 16, 17, 18, 19, 20, 21,
22, 23, 24, 25, 26, 28, 29) and seven are verifications, already-covered quotations or negatives at line level
that add no statement (F2238-1, -2, -11, -12, -13, -14, -27 — F2238-27 is a full re-read of the ESA essay and
is **already covered** at F2213-16). Nothing in the count rests on a re-read of a page already summarised for
credit. The count is four over the task's "about 25": F2238-26 ("hiding rough edges", a quality-control instinct) is a
different claim from "hiding a secret"; F2238-28 is a correction of the editor-hint reading, not a
restatement; F2238-29 is the only end-to-end negative across six further bodies, which dates the silence at
both ends of the record; and F2238-27 is kept as a verification row precisely because it is **not** new and a
future reader would otherwise re-fetch it as one.

## Contradictions with the register

- **None.** [DEV_STATEMENTS](../DEV_STATEMENTS.md) states that the eyes' authorship, mechanism and expected
  discovery time are unestablished; nothing here supplies any of the three, and one row (F2238-9) is
  consistent with Teikari not being the author.
- **One correction of scope**: the 2019-12-09 Aalto panel was described in the task as "the part 2232 did
  not read". It was in fact swept whole by that step (F2232-57, 2,169 events to 7,251.83 s). This step's Aalto
  reading is therefore a line-by-line verification with new word counts, not a first read; the note says so
  rather than claiming the panel as new.
- **One near-contradiction worth flagging**: Teikari's GAMELAB hint-route story (F2238-7) and his 2021 hint
  policy (F2207-2) both imply the makers *do* leave breadcrumbs for their secrets. Neither statement covers
  the eyes — he says elsewhere the eyes and the Cauldron are not his — so the policy is evidence about the
  team's style, not about this puzzle.
- **A tension, not a contradiction**: the same designer who says the access route for secret content was "a
  very big design question" (F2238-24) gave a dedicated Noita design talk, four months after the eyes were in
  the build, in which no secret of any kind appears (F2238-22). Either the eyes were not "secret content" in
  that sense, or his 2019 Noita talk was scoped to the engine. The record cannot tell the two apart; the note
  records the tension instead of resolving it.
- **One correction of this note's own earlier reading**: F2238-7 called the Baba Is You editor story a
  maker-described hint route. The 2020 account (F2238-28) says modders found the debug editor and the Steam
  page holds the instructions, so the route was documented by players. The pattern is "hide the feature and
  let the community find and document it", not "plant a breadcrumb". The 2019 talk still shows the maker
  *performing* non-disclosure, which is a real style datum, but it is not evidence that the makers left
  directions for the eyes.
- **A tension between two maker models (the 2015 half already held)**: in 2015 Teikari says he made the *entry*
  to ESA's hidden section "a bit too easy" because he feared nobody would find it and then reworked hints
  (F2213-16, re-read as F2238-27); in 2022 he says
  the access route was "a very big design question" (F2238-24); in 2019 the Noita talk has no hidden content
  (F2238-22). If the eyes follow the ESA model, the entry should be visibly easy (the panels are) and the
  interior deliberately obtuse (the cipher is). That is consistent with what players report, but it is a
  *shape* argument, not a maker statement about the eyes, and it does not date the panels.

## Ideas

Unrun. Each predicts something about the published glyphs or about when the panels could have entered, and
each names a rough cost. None was tested.

| ID | Hypothesis | Prediction | Cost |
| --- | --- | --- | --- |
| I2238-1 | If the eyes follow Teikari's own hide-and-hint template (F2238-7, corrected by F2238-28), the reading route is *not* absent: some public text names how to read or enable it, though the 2020 account says the Baba editor's text was written by players rather than planted by the maker. | A search of the makers' own public surfaces (store page text, patch notes, in-game strings) for an instruction-shaped string about the panels should find at most a handful of candidates, and a true one should reference a *procedure* rather than a key. If no such string exists in any shipped text, the template does not apply and the eyes are a different kind of secret. | 2 h, text only; the shipped-strings step needs the owner's data approval |
| I2238-2 | The spoken record dates the eyes' *absence*, not their arrival: if no maker mention exists before 2019-09-13 and none after 2019-12-09 until the puzzle was public, the panels cannot have been a topic of pre-release talks. | A complete talk list 2019-01 to 2020-10 (S2238-3, S2238-11 and the museum/Summit channels) should contain zero additional bodies; any newly found talk in that window is a candidate to contradict the "added late" reading of the build evidence. | 1.5 h |
| I2238-3 | The registered talk catalogue is incomplete after 2022: NGJ2025 (S2238-6) appears in no lane-1 note before this step. | Enumerating Nordic Game Jam, GAMELAB, Assembly, Aalto Games Now! and Roguelike Celebration channels for 2022–2026 should yield two or more unread maker appearances, and any Noita remark in them would be the first post-1.0 spoken body. | 2 h |
| I2238-4 | "Difficulty from the rules that are not in the level" (F2238-8) predicts a **deferred-hint** design: help appears only after failure, not at the point of confusion. | If the panels use this pattern, a hint object or string should be gated on an attempt counter or a prior discovery, so a fresh save should expose no panel-adjacent help. A count of hint-gated strings per area in shipped text would separate "deferred" from "absent". | 2 h; shipped strings |
| I2238-5 | "Slightly mean but not overly mean … I've tried to add some more breadcrumbing" (F2207-2) dates an *addition*, April 2021, and implies that any breadcrumbs for the eyes postdate that date. | Comparing hint strings between a 2020-10 build and a 2021-05+ build should show the added crumbs; if the eye panels gain nothing across that window, then either they are not "his" secrets — which he says — or the crumbs were never added for them. | 3 h; needs two builds |
| I2238-6 | The makers' *announcement* style is open (F2238-5: "will be revealed closer to release"), so if a solution were intended to be confirmed by the makers, the confirmation would be a dated public announcement rather than a silent patch. | No maker announcement of an eye solution exists in the channel or press record; if a future one appears it should be dated and explicit, which gives a cheap check on any "the devs confirmed it" claim in the community threads. | 1 h, index only |
| I2238-7 | The makers stagger hidden content inside live builds (F2238-20), so a secret need not enter with a named version. | If the eyes follow that practice, their first appearance sits between two dated builds rather than at a feature boundary, and a bisect over the August–November 2020 notes and build assets should catch the switch inside a patch whose copy names nothing. If instead they appear exactly at 1.0 with no earlier build, the practice does not apply to them. | 3 h; needs dated builds or asset manifests |
| I2238-8 | If Teikari's "how would the secret content be accessed was a very big design question" (F2238-24) applies to Noita, the eyes have a **designed access route** — a place, object or sequence that reveals them — rather than a cipher that must be broken in place. | A search of shipped strings and room/entity names for an access-shaped object (a gate, a trigger, a one-use key) near the panel site should return a short list; a genuine route should be a *location and condition*, not a key or alphabet. Finding nothing instruction-shaped anywhere weakens the transfer of the policy to Noita. | 2 h, text only; shipped data needs the owner's approval |
| I2238-9 | Purho's warning that players "attribute more to the emergent system than actually might even be in there" (F2238-23) predicts that the coherent community readings of the panels are partly projected onto a generated artefact. | If the panels are an easter-egg object rather than a message, their symbol statistics should match a procedural placement rule (repeated motifs, generator-shaped frequencies) rather than a designed near-flat distribution; the check is a comparison against the game's other decorative glyph sets, not against language. A designed flat histogram would argue the opposite. | 3 h; needs at least one other glyph set from shipped data |
| I2238-10 | The absence of any secret in Purho's GDC 2019 Noita talk (F2238-22), despite the eyes being in the build, means the panels were not part of the team's told design story and so entered without a design rationale on the record. | If that reading is right, the panels should appear in build chronology with no accompanying note, feature line or talk mention at any point, and their first appearance should fall in a patch whose public copy is about something else. A maker sentence anywhere that dates them to a named feature would refute it. | 2 h; index work over notes already read |
| I2238-11 | The hidden Baba editor's route was found by modders and documented on Steam (F2238-28), so for the eyes the relevant instruction may be **community-authored**: a guide, wiki page or forum post that predates the cipher work and describes a procedure at the site. | If such a text exists, its date should precede the first cipher theory and its author should not be a maker; it would describe *where to stand, what to carry or what to do*, not a key. If every instruction-shaped text is post-hoc cipher theorising, the "community documents the route" pattern does not apply either. | 1 h; index only |

A first draft of I2238-11 proposed that the eyes follow the ESA "easy entry, obtuse interior" shape. It is
**withdrawn, not run**: [F2213-16](GATHER_2213.md#information) and [I2213-2](GATHER_2213.md#ideas) already
hold the ease-of-entry account and the receipt argument, so the idea would repeat 2213. The surviving I2238-11
is the editor-route correction, which is new.

## Found, not read

- The Twitch VOD `twitch.tv/videos/480892288` named in S2238-4's description (the same 2019-09-13 stream; not
  fetched, since the YouTube copy was read).
- `media.assembly.org/vod/2012/Seminars/1363_Good_tool_-_Bad_master.mp4`, the high-quality copy of S2238-7
  (not fetched; no audio work in this step).
- **The GDC 2009 Crayon Physics Deluxe postmortem video itself**: a captioned copy *was* found and read in the
  third sitting (S2238-26, GameSpot's recording), so the earlier "no transcript on the page" note applies only
  to the GDC Vault session page, not to the talk. The design line is spoken at 18:57–19:05 and matches the
  press report; there is no secrecy statement (F2238-29).
- **The published EGX 2019 developer-session list**: the Wayback index has no 200 capture of an
  `egx.net/egx/2019/developer-sessions` path, so only the landing page could be checked (F2238-17).
- **RPS's "Let's Play Noita live at EGX 2019" stream**: a press gameplay stream (Astrid and Matthew), not a
  maker talk, and no captions were fetched; it is outside the spoken-maker scope.
- **GRTV's GDC 2019 Noita interview** (Gamereactor, 2019-04-25) and the several PAX 2012–2013 Facepalm
  interviews: spoken press interviews, not talks; no captions fetched, no row claimed.
- **Antti Tiihonen, "Less is More: Modern Approaches to Low-Fi Visuals"**, GodotFest 2025: a Nolla co-founder's
  2025 talk page was seen in a programme listing, but no captioned video was located in scope; it stays a link,
  not a source.
- **Baba Is You's level-editor release**: the editor shipped in November 2021 (S2238-18, 36:38–37:15); its
  release notes were not read here, since they are written patch text, not spoken record.
- **IEEE CoG 2021 keynote, "The Design History of Noita"** (`video.itu.dk/video/71884487`, served 2026-12-02):
  the page has no captions or transcript, and the task forbids ASR, so it stays a dated negative.
- **The two Games Now! 2020 recaps** ("Spellcrafting in Noita", "Falling Sand Simulation in Noita") are excerpts
  of the 2019 Aalto lecture already swept (S2238-1); [GATHER_SHORTLIST](../GATHER_SHORTLIST.md) records the
  spellcrafting recap as word-for-word identical, so neither was re-read as a new body.
- **TGDF 2022's published slides** were not located; only the captioned talk was read.
- The 2021 museum interview past 23:24 in Finnish — read to the end at [GATHER_2164](GATHER_2164.md) S2164-24,
  so not a gap, listed here only because the index still shows it as one.
- The audio-only podcast parts (2020) and the EDGE April 2018 print: dated negatives by the task's own rule;
  no ASR and no paywall route was attempted.
- The wiki.gg "Official Interviews and Videos" page (S2238-14, blocked).
- Two GDC Vault items that require a purchase or login were not approached at all: no Noita or Swapper talk
  page was opened beyond the free session record already held (F2232-6) and the free 2019 Noita video (S2238-16).

## Plain summary

1. I read the makers' spoken record from end to end: the 2019 Aalto panel, the 2018 Fantastic Arcade demo,
   the official channel's descriptions, a two-hour pre-release stream, all the surviving Noita talks, the
   Baba Is You talks from 2019–2026, Purho's Crayon and Aalto lectures, Teikari's ESA and jam talks, his 2015
   ESA post-mortem essay and a 2024 interview transcript, plus the festival and award programmes.
2. No talk anywhere names the eyes, a hidden alphabet, a cipher or a date by which a secret should be found;
   the closest line is still the December 2019 panel sentence about "one thing that I don't think even has
   been discovered yet", which was already in the register and which names nothing — the next word is
   chainsaws.
3. Teikari's 2015 account of the secret section he built in Environmental Station Alpha — the deliberately
   easy entry, the obtuse interior, the reworked hints — looked like the big find, but it is already in the
   register at F2213-16, so it confirms the earlier reading instead of adding a new one.
4. The one new design detail corrects the Baba editor story: the hidden debug editor was found by modders and
   documented on Steam, so the makers hide a feature and leave the route to the community rather than
   planting directions; Purho separately warns that players "attribute more to the emergent system than
   actually might even be in there", and his GDC 2019 Noita talk has no secrecy words.
5. No readable text appeared and nothing was tested; the next step in this lane should be to look for a
   visible entry and a community-authored procedure — a place, object or condition — rather than another key,
   because that is what the makers' own design statements now predict.
