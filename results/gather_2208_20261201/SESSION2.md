# Step 2208, second session (12:30–12:59 UTC 2026-12-01)

Continuation of the 74-minute first session. Every route below was fetched read-only, without login, from the public MediaWiki `api.php` or from the pinned `lamia-zamia/Noita_eyes` clone already present in the ignored `generated/gather_2208/corpus/`. No HTML page bodies were fetched in this session: `noita.wiki.gg` answered a browser-style user agent with a "Just a second..." interstitial, and the same host answered the descriptive agent `NoitaPuzzleResearch/1.0 (local study)` normally on `api.php`.

## Requests

| # | Route | Purpose | Result |
| --- | --- | --- | --- |
| 1 | `noita.wiki.gg/api.php?meta=siteinfo` | connectivity | MediaWiki 1.43.6 |
| 2 | `noita.wiki.gg/api.php?list=search&srsearch=secrets&srlimit=12` | is there a Secrets page? | no such title; Progress, Achievement Pillars, Books, Game Lore, Toveri, Power Plant, Release Notes |
| 3 | `noita.wiki.gg/api.php?titles=Talk:Mysteries and Oddities\|Talk:Cauldron Room\|Talk:Unused content\|Talk:Progress\|Talk:Secrets\|Category talk:Unused content&prop=revisions` | talk coverage | only Talk:Cauldron Room (1 rev) and Talk:Progress (1 rev) exist |
| 4 | `noita.wiki.gg/api.php?titles=Talk:Eye Messages …` | has the talk page changed? | single revision, Dmide 2026-07-22T10:58:47Z, unchanged |
| 5 | `noita.fandom.com/api.php?list=categorymembers&cmtitle=Category:Unused content` | older-wiki cut inventory | `"categorymembers":[]` |
| 6 | `noita.fandom.com/api.php?list=search&srsearch=unused` / `cut+content` | older-wiki page search | no cut/unused page |
| 7 | `noita.fandom.com/api.php?list=categorymembers&cmtitle=Category:Secrets` | older-wiki secret inventory | 72 members |
| 8 | clone: `corpus/threads/*.md` (9 channel bodies + 7 headers) | cut/purpose talk | see receipts below |

## Talk:Cauldron Room (only revision, verbatim)

> **Cauldron full of solid rock** — I have been playing on this save for about a week without mods. I had made it to the Temple of the Art and had killed the Alchemist and Dragon bosses and charged the hell-key (which was in my inventory). I finally entered the cauldron room on 28 November 2026 by tunneling in from the bottom-right via chain black hole. The room and background loaded/formed correctly, but the cauldron was filled with EDR for some reason. I am unaware of a cause for this. — Orladdin, 16:19, 28 November 2026 (UTC)

## Fandom Category:Secrets, 72 members

5 wand glitch, ???, Achievement Pillars, Biomes, Books, Broken Spell, BULLET???, Buried Eye, Cauldron Room, Celestial Scale, Cheese, Cloud, Crystal Key, Dark Cave, Dark Moon, Endings, Essence Eater, Essences, Extra modifiers, **Eye Messages**, Fast Travel Room, Flags, Friend Room, Fungal Reality Shift, Game Lore, Gate Guardian, Glitch - Infinite wands and spells, Great Treasure Chest, Halo, Hell Slime, Holidays, Holy Mountain, Homebringer Teleport Bolt, Kauhuhirviö, Kolmisilmä, Kolmisilmän koipi, Kolmisilmän silmä, Limatoukka, Maps, Meditation Chamber, Mestarien mestari, Moon, Music Machine, Musical Curiosity, New Game Plus, Noita Wiki/zh/Biomes, Nuke, Omega Black Hole, Orb of True Knowledge, Parallel Worlds, Peaceful Ending Guide, Progress, Racetrack, Rainbow Trail, Sampo, Single cast and instant recharge trick, Stevari, Summon Portal, Sun Quest Guide, Suomuhauki, Syväolento, The End of Everything, The Gold, The Hourglass Chamber, The Tower, The Vault, The Work (End), Toveri, Toxic Gold, Unohdettu, Uusi Aurinko, Wand Refresh.

## Channel bodies read (pinned clone, 96 threads)

| Channel | Bytes | Messages | Dates |
| --- | --- | --- | --- |
| what-if-eye-message-is-not-a-puzzle-but-the-key-itself | 2684 | 2 | 2025-05-30 |
| cauldron-forecast | 3213 | 11 | 2025-12-31 |
| mysterious-rail | 7465 | 15 | 2025-12-03 |
| eye-message-reflection | 2658 | 3 | 2025-05-07 |
| maps-fungal-pentagram-cauldron-and-portal-intersection-axes | 3821 | 12 | 2025-09-06 – 2025-12-06 |
| silmä-introduction | 724 | 1 | 2025-12-23 |
| gun-names-the-eye-messages-and-the-number-23-oh-my | 1326 | 2 | 2026-02-19 |
| community-tools-compilation | 122 | 0 | — |
| trailer-altar-mystery, cauldron-function, decompiled-eye-functions-in-python, eye-analysis-site, the-eye-progress-doc, shared-sections | 110–129 | 0 | — |

## Key quotes verified in the saved bodies

- Lymm, 2025-05-30: "Since there is no reference to the eye data anywhere, nor any place the data is repeated, there can't be any kind of in-game feedback from following them as directions, so even if you did it, nothing would happen." Same message: "People have tried going to this location interpreted as coordinates in pixels or chunks, but unsurprisingly it's way up in the sky and there is nothing there".
- sdlwdr, 2025-12-31: "the first month of the binary was used as a key for the cessation cipher. Aside from that, there's been a bit of analysis done on the entirety of the calendar data but not a ton. No significant patterns have been discovered. The 512-bit data blob used to generate the calendar is perhaps more suspicious than the calendar binary itself — could be used as an AES key or something".
- Treeways, 2025-12-31: "some information left inside of that void liquid calendar that has gone unused".
- Lymm, 2025-12-03: "The line width being 83 is a bit of a red herring and has nothing to do with the cipher here."
- sirreldar, 2025-05-07: "east/west imparity breaks a lot of the really interesting patterns we've found, like shared sections and isomorphs".
- Luc, 2026-02-19: "Triangular Enne Facticity … This is probably nothing and just a fluke of 'throw enough stuff at the problem and you'll find something'".
- hämis248, 2025-12-23: Lymm "has written much of the most important findings in the following GitHub wiki".

No experiment, measurement, glyph work or fit was performed. No Eye input was read.
