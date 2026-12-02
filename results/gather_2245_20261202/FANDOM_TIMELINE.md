# Step 2245 receipts — Gamepedia/Fandom `Eye Messages` history and the split with wiki.gg

Read 2026-12-02 05:47–06:02 UTC (revision list 05:30). Revision list: `noita.fandom.com/api.php`,
31 revisions (`FANDOM_REVISIONS.tsv`). Revision bodies fetched only for the four events
below. Wayback: `web.archive.org/cdx` for `noita.gamepedia.com/Eye_Messages` returns **0
captures**; the earliest archived copy is on the renamed host, 2021-05-07 (read).

The two histories carry the same edit events through 2022-08-14 (identical timestamps,
editors and byte sizes, but **different revision ids** — the wiki.gg import renumbered, so
revid equality must not be used as identity), and then diverge: wiki.gg continues with
edits dated 2022-12-30 onward, while Fandom's next edit is 2023-03-03. So the fork is
bounded to **2022-08-15 … 2022-12-29**, and every technical addition of December 2022 –
January 2023 went only to wiki.gg.

| date (UTC) | revid (Fandom) | editor | what happened | one-line evidence |
| --- | --- | --- | --- | --- |
| 2021-05-07 | (archived) | — | earliest archived copy, on `noita.fandom.com`; page is still the 2021 stub | archived HTML contains "All information below is from FuryForged's video description"; 0 occurrences of `trigram`, `isomorph`, `83` |
| 2022-08-14 | 25063 | IP 122.148.144.148 | last edit event present on both hosts (the "Location" text) | same 2022-08-14T09:07 timestamp and 2,142 B size on both revision lists |
| 2023-01-03 | (archived) | — | archived Fandom page four days after wiki.gg's rewrite: still the stub | archived HTML has 0 occurrences of `trigram`, `isomorph`, `83`, `Pyry`, 1 of `FuryForged`, 2 of `Current Progress` |
| 2023-03-03 | 25857 | Wikiggdirect | inserts a migration banner: "WE'VE MIGRATED: This wiki contains outdated information. … Refer to the new Wiki here" | banner text in the revision body (2,336 B) |
| 2023-03-09 | 26127 | Saunt3D | reverts the banner; page back to 2,139 B stub | edit summary "Reverted edits by Wikiggdirect" |
| 2023-05-20 | 27768 | FortunesFavored01 | **replaces the stub with a new 8,194 B article — not a copy of wiki.gg** | new sections "Pair Generation", "Engine Value Generation", "3D Projection"; wiki.gg's trigram/Pyry/CodeWarrior sections absent |
| 2024-02-04 | 32185 → 32352 | Teurnia, Trustharri | style cleanup reverted the same day | "Reverted edits by Teurnia" |
| 2026-02-18 | 33100 | Neon Fox77 | inserts a 2-line Russian claim: take **West-4 as the key** and all messages can be read, plus a Google-Drive link | +384 B at the end of the Discord-instructions list |
| 2026-02-19 | 33101 | AvgRus | reverts it with "you got the wrong language wiki, go here <ru link>" | +/− the two lines |
| 2026-02-22 | 33102 | AvgRus | final state; adds `[[ru:Eye Messages]]` | page now 8,213 B, claim gone |

**What the 2023-05-20 Fandom article added that wiki.gg never had** (dated 2023-05-20,
author FortunesFavored01, 6 days after the wiki.gg page's 2023-05-13 revision):

- "The messages are **rendered using the engine, and do not have any sprites** associated" —
  the sentence our record traced to Fandom (F2208-31); its first dated appearance is this
  revision.
- "**Engine Value Generation**": messages "written originally in Hexadecimal", each pair
  concatenated, "repeatedly divided by 7 … the remainder … the zero at the end is dropped,
  and then each value … subtracted by 1", giving values 0–4; worked example
  `'a':'5634505c','b':'acf68674'` → `[2,0,1,0,1,3,2,2,3,3,0,4,0,4,1,1,3,0,2,3,2,1]`.
  The article calls this "confirmed … the process that the engine uses".
- "**83 unique trigrams have been identified**" (the article's wording; it lists isomorphs,
  Vigenère and frequency analysis as "theories").
- A symbology catalogue: reward diamonds "resemble what could be Morse code", the
  "i!i" pattern, "Triple Circles", boss glyphs "do not have any known transcription",
  the Earthquake spell to "create a cypher wheal".

The 2021 stub, for contrast, contains no number larger than the seed constant and no
structural claim at all: it is a link page to the community Google Doc.

**Method correction, kept with the record.** The first fetch of the 2023-01-03 capture was
stored gzip and decoded as text, which made every phrase count read 0. Re-fetched with
`curl --compressed`; the counts above are from the decoded body (3,684 visible characters).
No claim in this note uses the pre-correction counts.
