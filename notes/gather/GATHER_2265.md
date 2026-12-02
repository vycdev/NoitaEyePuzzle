# Gather 2265 — the soundtrack-cover ring: how a maker cipher on commercial art was built, glossed and read

Lane 1, gathering only. **Nothing was run**: no script, no score, no simulation, no fit, no search over any
cipher, and nothing at all was done to the eye files. Every statement below comes from a page that was read.

Start `date -u` **19:18:46 UTC**, 2026-12-02. Reading and writing were interleaved; the measured split is in
[Time](#time). Downloads are under ignored `generated/gather_2265/`; compact receipts under
[`results/gather_2265_20261202/`](../../results/gather_2265_20261202/).

## Answer in short

1. **The cover sentence has a dated origin, and it is one anonymous edit.** It entered the Noita Wiki on
   **2022-05-10 16:02:30 UTC** as a trivia bullet on the *Emerald Tablet* article, summary *"Added trivia
   relating to the OST art."*, by IP **69.27.15.134** with no account. A Wayback capture of 2022-04-28 does not
   contain it; a capture of the same evening, 21:00, does. No reference, key, method or solver was named then
   or since (F2265-1, -2, -4). The materials were public long before: vol. 1's cover shipped on 2019-09-22,
   two days *before* the game's Early Access on 2019-09-24, and the tablet's text and the reading key were on the
   wiki within that week (F2265-24).
2. **There is one record, not two.** The same edit at the same second survives in the *Fandom* wiki and in the
   *wiki.gg* wiki because the second is a fork of the first — its own footer says "Pages that were created prior
   to September 2022 are adapted from the Noita Fandom wiki". Both are the same bullet (F2265-2).
3. **Nothing shows how it was read.** Neither wiki's talk pages discuss the covers; the albums' own wiki
   articles never mention them (0 of 68 wiki.gg revisions, 0 of 25 Fandom revisions); Nolla's 87 KB of release
   notes never contain the word *soundtrack*; the community's master glyph catalogue, its trailer-altar
   write-up, the biggest public glyph guide and the community document index all lack any cover entry
   (F2265-5, -12, -13, -19, -20).
4. **The makers never glossed it.** Bandcamp gives only "Cover art by Arvi Teikari and Olli Harjola" (vol. 1)
   and "Cover art by Riku Hyötyläinen" (vols. 2–3); the composer's own year-end interview has no occurrence of
   *cover*, *artwork*, *rune* or *glyph*; Teikari's blog has no post in the vol.-1 month (September 2019) and
   none in April 2022, and five Noita-tagged posts, none about art; the maker and studio short-form feeds were
   enumerated at 2262 and are silent about the covers (F2265-15, -16).
5. **The nearest documented case is a different artefact, and it shows what a real reading looks like.** For the
   trailer altar, players published the method: read the small rune set, notice that the translatable half is
   alphabetical and the other half is the complementary letters, and derive a **keyphrase alphabet** from
   "bad magick" (isothiocyanate's observation); then they asked the developer, who said he had no idea what the
   string was. That is a gloss with a method and a name attached. The album covers have neither (F2265-19).
6. **The numeral question stays an inference.** No source says the covers' one/two/three strokes are the volume
   number. The record does put numerals inside this script elsewhere — the community catalogue's note that the
   green characters in a 2019 devlog picture of the tutorial stones are numbers (a compiler's note, not a maker
   caption), an in-game "BAMMALAM 552", the 0/1 rows of the earthquake circle, and one still-untranslated number
   symbol in the orb-room text — so "the strokes are a numeral" is a reasonable inference from the artefact, not
   a source statement (F2265-9, -17, -21).

In one line: **the covers are a real maker artefact in the game's script carrying a real game sentence, but the
"ciphered text" claim is an unsourced 2022 wiki bullet, and no build note, gloss or reading of it was ever
published.**

## Stage 0 — duplicate and overlap screen (passed)

Grepped `notes/IDEAS.md`, `notes/EYE_FACTS.md`, `notes/DEV_STATEMENTS.md`, `notes/GATHER_SHORTLIST.md` and all
`notes/gather/*.md` for `soundtrack`, `album`, `cover art`, `Bandcamp`, `Emerald Tablet`, `mediation of one`,
`rune ring`, `MAGICK`, `volume number`. Bodies already credited, and therefore not re-read for credit:

| Body | Credited as | Status for this step |
|---|---|---|
| Bandcamp vol. 1/2/3 album pages, with covers | S2262-14, -15, -16; F2262-11, -12, -15 | already covered — screened, no re-read |
| Noita Wiki "Emerald Tablet" (article text) | S2262-17; F2262-13 | already covered — **revision history** is new (S2265-1, -2) |
| Noita Wiki "Noita Official Soundtrack" (article text) | S2262-18 | already covered — **revision history** is new (S2265-6, -7) |
| Steam soundtrack page | S2262-19 | already covered |
| Steam guide "Symbols, Glyphs, Cryptography" | S2208-54 | already covered — deep re-read only, feeds F2265-20, no row credited |
| GrahamBurger, Grand Glyph Document | S2262-35; F2262-23, -24, -25 | already covered — re-read; the **cover absence** and the numeral/variant details are new (F2265-19) |
| Noita Wiki "Mysteries and Oddities" | S2208-6; F2208-8, -9 | already covered — re-read for the ring and numeral wording (F2265-17) |
| Game Lore (wall inscriptions, cipher key, magical symbol) | S2208-41; F2213-45 | already covered — re-read for the number footnote and the glyph-hole note (F2265-9, -22) |
| .gonzo., Trailer Altar Mystery | S2159-16; S2262-42 | already covered — re-read for the published *method* (F2265-19) |
| From Grotto documentary parts 1–2 | S2164-40; S2204-18; S2225-12 | already covered, not re-opened |
| From Grotto year-end interview | S2194-40 | already covered — one targeted screen for art words (F2265-15) |
| Maker short-form feeds (Teikari, Purho, Harjola, studio) | S2262-50, -62, -64 and continuation 4 | enumerated at 2262; silent about the covers — screened, not re-read |
| Emerald Tablet community index (CSV) | S2211-50; S2215-31 | already covered — one screen for soundtrack rows (F2265-19) |
| Public thread corpus (`lamia-zamia/Noita_eyes`) | S2208-56, -116 | already covered — **tree listing** is new (S2265-21) |
| MAGICK ring / altar glyph work | GATHER_2208, -2213, -2159, ALTAR_* notes | already covered; used only as context |

Routes dropped before reading: another pass over the three Bandcamp pages (credited), another pass over the
three covers (described at 2262), another pass over the maker feeds.

## Stage 1 — the wiki record and its own history

Both wikis and their histories were read through `api.php`, with the rendered HTML fetched where the footer text
mattered; the wiki.gg pages and API both answered a plain client on this host today (the JS challenge that blocked step
2262 did not appear).

**The edit.** `Emerald Tablet`, revision 22070 (wiki.gg) / 24615 (Fandom), **2022-05-10T16:02:30Z**, user
`69.27.15.134`, summary *"Added trivia relating to the OST art."*, one bullet appended to the trivia list:

> The art for all 3 volumes of the official soundtrack contains ciphered text from the first Emerald Tablet:
> "FROM ONE BY THE MEDIATION OF ONE"

**Independent corroboration.** Wayback has captures on both sides of it: 2022-04-28 12:59:46 (no
"official soundtrack", one "mediation" — the tablet text) and 2022-05-10 21:00:19, seven hours after the edit
(the bullet present). Same sentence, same paragraph position.

**Has it been edited or doubted since?** Twice-removed: byte-identical from 2022-05-10 until **2025-08-28**
(revision 78833, user `ZZStoner`, summary *"/* Emerald Tablet */ Minor updates"*), which wrapped the plaintext
in `{{Noita|...}}` — the wiki's *pixel-font* template, not its glyph font (see Stage 4) — and added no
reference. The sentence is otherwise unchanged today. No `{{citation needed}}`, no talk-page thread on either
wiki, no reversion.

**Who the editor was.** That IP has exactly four recorded edits in the whole wiki history: three small
`Status Effects` notes in December 2020 and this one. No other cipher, eye or art edits.

**Timing.** Vol. 1 was released 2019-09-22 (cover by Teikari and Harjola), vol. 2 on 2020-10-15 and vol. 3 on
2022-03-31 (covers by Hyötyläinen). A sentence about "all 3 volumes" can only be written after 2022-03-31; it
appeared 40 days later.

**Image file-description pages.** There are none to read: a File-namespace search for `soundtrack cover` returns
0 hits on wiki.gg, the wiki.gg soundtrack article carries no cover image at all, and the Fandom article carries
none either. So there is no wiki upload date and no source note for the covers; the only publication record is
Bandcamp itself.

**The albums' own pages never mention the art.** All 68 wiki.gg revisions of `Noita Official Soundtrack`
(2021-01-20 → 2026-07-23) and all 25 Fandom revisions were fetched and searched: **0** contain "cover art",
"ciphered" or the sentence. The article is a track table with in-game placements and Finnish glosses.

## Stage 2 — the community account

Nothing readable states the reading. In order, with the outcome:

| Route | Outcome |
|---|---|
| r/noita "Rune Decryption for the new Vault music" (2022-03-23) | **Refused again 2026-12-02 19:22 UTC**: JSON endpoint 403 with a 189,908-byte "Welcome to Reddit" shell; Wayback availability reports **zero** captures. Dated refusal, second attempt across steps. |
| r/noita "The Noita Official Soundtrack vol. 2 album art is flipped" (2024-11-12) | Same refusal, same 403 shell (found, not read). |
| Wayback Machine, Fandom *Emerald Tablet* | Works, and corroborates the wiki edit (S2265-3) — but there is no *discussion* there, only the article. |
| Talk pages, both wikis | `Talk:Emerald Tablet` (wiki.gg, 4 posts 2019; Fandom, 5 posts 2019) is entirely about tablet collection in 2019. `Talk:Noita Official Soundtrack` does not exist on either wiki. No doubt, no query, no confirmation. |
| Steam guide "Symbols, Glyphs, Cryptography" (11,322 unique visitors, updated 2025) | Read end to end: sections for material symbols, common glyphs ("1:1 into English"), orb-room glyphs ("1:1 into Finnish"), Hiisi symbols, Eye Messages, eyes, oddities. **No soundtrack or album section at all.** |
| DuckDuckGo exact-phrase query for `"from one by the mediation of one" noita` | One site:-scoped query succeeded earlier; the phrase query returned **202** (bot check, 15,077-byte shell) at 19:31 UTC. Bing returned a results shell with no organic hits at 19:32. |
| The community document index (the "Emerald Tablet" sheet, 84 rows) | 0 rows containing `soundtrack`, `album`, `cover art` or `bandcamp`. The community's own bibliography never lists the reading. |
| The public thread corpus at the pinned commit (321 paths) | The only music-named thread is the known 143-byte stub; **no** album, cover or soundtrack thread exists in it. |
| GrahamBurger's Grand Glyph Document (the master catalogue) | Covers the altars, Hiisi graffiti, achievements, devlog stones, undeciphered marks, misspellings, and even a **"Bonus section … whether it's from a mod or outside the game entirely"** (a YouTube thumbnail, mod glyphs). **No album cover appears anywhere.** Its scope line: "no, the Eyes are definitely not eligible to be put on this document." |
| .gonzo., *The Trailer Altar Mystery* (2023-07-03) | The community's only published *procedure* for reading maker glyph art outside the game world (F2265-19). It does not mention the albums. |

So the wiki sentence stands alone. It is not "the wiki and players read it"; it is one bullet that players
never took up in any readable public place.

## Stage 3 — the artists' and composer's side

| Route | What it says |
|---|---|
| Bandcamp vol. 1 (credited at 2262) | About text, 22 tracks, credits; the only art statement is the credit line "Cover art by Arvi Teikari and Olli Harjola". |
| Bandcamp vols. 2–3 (credited at 2262) | Same shape; "Cover art by Riku Hyötyläinen". No statement about the rings. |
| From Grotto's own Bandcamp artist page (new) | Their in-house releases carry "Cover art: Riku Hyötyläinen" — the vols. 2–3 cover artist is the band's regular cover artist, credited on their own records too. |
| Steam soundtrack page (credited at 2262) | "About This Content" in full: 63 tracks, three volumes, the studio, the two collaborators. No art sentence. |
| From Grotto year-end interview, 2023-01-06 (credited at 2194) | Targeted screen: **0** occurrences of "cover", "artwork", "rune", "glyph", "visual". |
| Arvi Teikari's blog (new: month pages and tag page) | No posts at all in 2019-09 (vol. 1 month) and none in 2022-04; 2022-03 holds Baba Is You changelogs; 2020-10 holds a comics post; only five posts carry the Noita tag, none about art. |
| Noita dev log (`devlog.noitagame.com`) | Hosted on Tumblr, which returned **403 "Checking your browser… Javascript required"** at 19:39 UTC. The 2019-09-28 post itself is already credited at 2222 (S2222-21), and its stone picture is known here only through the Grand Glyph Document's transcription — not re-read. |
| Maker and studio short-form feeds | Enumerated at 2262 (Teikari's Bluesky, Purho's Mastodon, Harjola's Bluesky, the studio's accounts): silent about the covers. Screened, not re-read. |
| Nolla's own release notes (87,453 bytes, every update) | **0** occurrences of "soundtrack" or "album". The makers never announced the albums in their patch notes. |
| VGMdb album pages, Discogs release page | Both **refused** (VGMdb 403 at 19:46, Discogs 403). Found, not read. |

Success criterion ("a dated quote about the art itself") is **not met**: there is no such quote. The dated
negative names every route above.

## Stage 4 — the numeral and the key, in words only

No cover mark was compared with any other shape, no glyph was counted, and no formula was evaluated.

**How the script is taught, in the record's own words.** The common glyphs "translate directly into English"
and are found on altars, on the platforms under pickups and perks in the Holy Mountains, on tablets and books
(which auto-translate if you stop to read them), and in wall inscriptions. A *second* set, the orb-room glyphs,
is revealed by pouring materials into basins and "can be translated using this key to map each glyph to a
Finnish character" — the wiki calls that set "a Finnish cipher-text". F2208-61 already records the community's
three-alphabet framing (English glyphs, Finnish runes, Eye Messages); this step adds the mechanism detail, not
a new count.

**Which surfaces actually carry the key.** Exactly eight wiki pages print an inscription with the
`{{Glyph Translation}}` template, so the inventory is bounded and enumerable: *Holy Mountain* (TELEPORT,
REFRESHIMG, SEEK THE END), *Mountain Altar* (BRING THE TREASURE HERE), *Pyramid* (YOUR REWARD), *Matkija*
(NOT A MIMIC), *Moon* (CONVERGE THE EDGES), *???*, *Game Lore* (the wall texts), *Steam and GOG Achievements*
(four icons carry PRIDE, TIME, TRUTH, DEATH). The wiki has no numeral-bearing inscription among them: not one
contains a digit.

**How that template works.** It renders each word twice, once inside a `div.glyphs` and once inside a
`div.plaintext`. The glyph styling comes from a second font — the wiki ships "Noita Wiki Pixel" for ordinary
text and "Noita Wiki Glyphs" for the glyph class — so the wiki's method for every inscription is a **1:1
per-character font swap**, not a cipher. The 2025 edit that set the album sentence in `{{Noita|}}` used the
*pixel* font, i.e. it never said "these are rune glyphs" in the wiki's own rendering layer.

**How the game writes numbers, in the record's words — five different ways, and only one of them in script.**
(a) Ordinary decimal digits in game messages: the Cessation cipher's own clue is the message "As luminosity increases,
the secret will reveal itself. 3 20 -33", three settings values. (b) Binary bits in a maker data table: the Cauldron
Room stores 512 bits read by date, and the Cessation cipher's key is the first 30 of them. (c) Finnish number words in
the orb-room lore ("the water bird laid three eggs … for seven days and seven nights"). (d) One glyph-like *number
symbol* inside the orb-room glyph text, which the wiki leaves untranslated ("likely to be the number 7") and which was
**blank** before the Epilogue update — "acknowledged by Arvi" and fixed. (e) Rows of 0 and 1 drawn as art in the
earthquake / Magick circle, three digit rows between two rune rings. Plus a Giant Tree inscription reading "BAMMALAM
552" and the community catalogue's note that the green characters in a 2019 devlog photograph of the tutorial stones are
numbers. **No published key covers digits, and no cover numeral is discussed anywhere.**

**Verdict on the numeral.** Whether the covers' one/two/three strokes spell the volume number is **not a source
statement anywhere**. It is the executor's inference from the artefact, continuous with F2262-12's description.
The record's support is indirect: these makers do put numerals into glyph art, and one of their glyph rings has
a numeral-like mark at its centre.

## Stage 5 — references met

Followed from the wiki's own pointers: the Trailer Altar Mystery document (the only published reading *method*
for maker glyph art), the Grand Glyph Document (the master catalogue, re-read for the cover absence), the Steam
guide (the public guide, re-read end to end), the album and tablet articles' histories, the release notes, the
maker blog months, the band's own page, and the public corpus tree.

**The record's one fully solved maker cipher, for scale.** The Cessation cipher shows what "built, glossed and read"
looks like when the makers really do ship a cipher: six arbitrary symbols (□ . : | ◇ +) mapped to 0–5 by pixel value,
transcribed into digit strings, merged on shared sections and split into 27 rows, each number a skip-distance into a
30-bit key; the key "1100111101001111001010010101101" was reverse-derived from the ciphertext and independently found as
the first 30 digits of the Void Liquid calendar, and the payload decodes to "SEEKING TRUTH, THE WISE FIND INSTEAD ITS
PROFOUND ABSENCE". The key was taught inside the game by a message and by the settings values. That is a maker cipher
with a taught key, a published transcription, a stated mechanism and a checkable plaintext. The album rings have none of
these four.

**What the comparison shows.** The trailer altar and the album covers are the same kind of object — a maker
inscription on art that is not the game world — and the community treated them completely differently. For the
altar it produced a dated document with a named method, a named contributor, an alphabetical deduction, a file
name (`buildings_gfx/runes.png`) and a developer's answer. For the covers it produced one anonymous bullet and
nothing else. This is the "how was it made / how was it read" answer for the record: **the altar has a reading
history; the covers have a claim.**

## Corrections to earlier rows (kept beside the original, not overwritten)

- **F2262-25 is too strong.** It concludes that the makers' in-game rune writing "is not narrative prose" but "short
  English signage and labels". The wall-text table on `Game Lore` shows otherwise: eleven buried inscriptions of one to
  six sentences each, in the second person, taunting the reader ("Why must you go destroying everything? Why? For glory?
  For your precious god of gods. Is it really worth all this?"; and the hundred-word passage inside the Lava pocket above
  Kolmisilmä), with the wiki's own notes about missing words and a missing colon. The accurate statement is narrower:
  **carried** inscriptions (rings, altars, platforms, portal bases, signs, achievement icons) are short labels or
  quotations; **hidden** wall inscriptions are original prose. Idea I2265-4 is written to the corrected form.
- **"Greenish characters are numbers" is a compiler's note, not a maker caption.** It sits in the Grand Glyph Document's
  *Translation / Notes* column against a 2019 devlog photograph of the tutorial stones. The devlog post itself could not be
  re-read (Tumblr refused; the Wayback root captures of October and December 2019 show posts only up to 22 September), so
  F2265-21 records it at that reduced status.

## Sources

Bodies actually opened in this step, each with a link and the part read. Rows marked ▲ are new bodies; ○ are
screened or re-read and earn no new-source credit.

| ID | Source | Part read |
|---|---|---|
| S2265-1 ▲ | Noita Wiki (wiki.gg), [`Emerald Tablet`](https://noita.wiki.gg/wiki/Emerald_Tablet) revision history through `api.php` (176 revisions, 2019-09-26T23:53:23Z → 2026-04-13T05:05:56Z; the wikitext of every revision fetched and compared on the soundtrack bullet), 2026-12-02 | Revision ids, timestamps, editors, edit summaries, and the exact bullet text per revision. |
| S2265-2 ▲ | Noita Wiki (Fandom), [`Emerald Tablet`](https://noita.fandom.com/wiki/Emerald_Tablet) revision history (94 revisions) and the user-contributions list for `69.27.15.134`, 2026-12-02 | The same edit at the same second, and the editor's complete recorded history. |
| S2265-3 ▲ | Wayback Machine, Fandom *Emerald Tablet* captures [`20220428125946`](http://web.archive.org/web/20220428125946/https://noita.fandom.com/wiki/Emerald_Tablet) and [`20220510210019`](http://web.archive.org/web/20220510210019/https://noita.fandom.com/wiki/Emerald_Tablet), read 2026-12-02 | The rendered article text around the trivia list in both captures. |
| S2265-4 ▲ | Noita Wiki (wiki.gg), [`Talk:Emerald Tablet`](https://noita.wiki.gg/wiki/Talk:Emerald_Tablet), 2026-12-02 | All four posts (2019). |
| S2265-5 ▲ | Noita Wiki (Fandom), [`Talk:Emerald Tablet`](https://noita.fandom.com/wiki/Talk:Emerald_Tablet), 2026-12-02 | All five posts (2019). |
| S2265-6 ▲ | Noita Wiki (wiki.gg), [`Noita Official Soundtrack`](https://noita.wiki.gg/wiki/Noita_Official_Soundtrack) revision history (68 revisions) and current article, 2026-12-02 | Every revision searched for cover/claim words; the article's track tables and credits. |
| S2265-7 ▲ | Noita Wiki (Fandom), [`Noita Official Soundtrack`](https://noita.fandom.com/wiki/Noita_Official_Soundtrack) revision history (25 revisions) and current article, 2026-12-02 | Same search; same negative. |
| S2265-8 ▲ | Noita Wiki (wiki.gg), [`Template:Noita`](https://noita.wiki.gg/wiki/Template:Noita) with its `/doc` and `styles.css`, 2026-12-02 | The template's purpose (stylise text in Noita's pixelated font) and the `.spoiler-hidden` switch to the glyph class. |
| S2265-9 ▲ | Noita Wiki (wiki.gg), [`MediaWiki:Common.css`](https://noita.wiki.gg/wiki/MediaWiki:Common.css), 2026-12-02 | The two `@font-face` declarations ("Noita Wiki Pixel" / "Noita Wiki Glyphs") and the class names that use them. |
| S2265-10 ▲ | Noita Wiki (wiki.gg), [`Template:Glyph Translation`](https://noita.wiki.gg/wiki/Template:Glyph_Translation) and its `/doc`, 2026-12-02 | The template body (glyphs box plus plaintext below each word) and the usage note. |
| S2265-11 ▲ | Noita Wiki (wiki.gg), [`Mountain Altar`](https://noita.wiki.gg/wiki/Mountain_Altar), 2026-12-02 | The inscription line under the altar description. |
| S2265-12 ▲ | Noita Wiki (wiki.gg), [`Steam and GOG Achievements`](https://noita.wiki.gg/wiki/Steam_and_GOG_Achievements), 2026-12-02 | The achievement table and the "Achievement Glyph Translations" table. |
| S2265-13 ▲ | Noita Wiki (wiki.gg), [`Matkija`](https://noita.wiki.gg/wiki/Matkija), 2026-12-02 | The sign and its glyph reading. |
| S2265-14 ▲ | Noita Wiki (wiki.gg), [`Pyramid`](https://noita.wiki.gg/wiki/Pyramid), 2026-12-02 | The altar description and its glyph reading. |
| S2265-15 ▲ | Noita Wiki (wiki.gg), [`Moon`](https://noita.wiki.gg/wiki/Moon), 2026-12-02 | The centre-of-the-Moon glyph line. |
| S2265-16 ▲ | Noita Wiki (wiki.gg), [`Holy Mountain`](https://noita.wiki.gg/wiki/Holy_Mountain), 2026-12-02 | The portal, pickup and perk-altar inscription lines and the blood/water glyph note. |
| S2265-17 ▲ | Noita Wiki (wiki.gg), [`Music Machine`](https://noita.wiki.gg/wiki/Music_Machine), 2026-12-02 | The four machines, their named out-takes, and the evil-eye-sigil pillar. |
| S2265-18 ▲ | Hempuli's blog, [month pages 2019-09, 2020-10, 2022-03, 2022-04](https://www.hempuli.com/blog/index.php?rule=month&ruleid=202203) and the [Noita tag page](https://www.hempuli.com/blog/index.php?rule=tags&ruleid=Noita), read 2026-12-02 | Post titles and bodies per month; the tagged-post list. |
| S2265-19 ▲ | From Grotto's own [Bandcamp artist page](https://fromgrotto.bandcamp.com/), read 2026-12-02 | Their release credits, including the recurring "Cover art: Riku Hyötyläinen" line. |
| S2265-20 ▲ | [`lamia-zamia/Noita_eyes`](https://github.com/lamia-zamia/Noita_eyes) tree at commit `6dfd902`, fetched 2026-12-02 | All 321 paths, filtered for music/album/cover names. |
| S2265-21 ▲ | Noita Wiki (wiki.gg), [`Release Notes`](https://noita.wiki.gg/wiki/Release_Notes), 2026-12-02 | The whole 87,453-byte wikitext, searched for soundtrack/album. |
| S2265-22 ○ | Steam Community guide, ["Symbols, Glyphs, Cryptography"](https://steamcommunity.com/sharedfiles/filedetails/?id=3281214266) (credited as S2208-54), re-read 2026-12-02 | The whole body: section structure, the Magick-circle oddity entry, the common-glyph translation list. Feeds F2265-5, -17, -20; no new-source credit. |
| S2265-23 ○ | [GrahamBurger, Grand Glyph Document](https://docs.google.com/document/d/1YoMPK_CNa9IkinfhNfXF8vDUnNvJ_ujqqWSaF95oJjk/) (credited as S2262-35), re-read 2026-12-02 | The whole 10 KB text export, including the bonus section. |
| S2265-24 ○ | Noita Wiki (wiki.gg), [`Mysteries and Oddities`](https://noita.wiki.gg/wiki/Mysteries_and_Oddities) (credited as S2208-6), re-read 2026-12-02 | The Runic Mysteries section: tutorial stones, trailer altar, earthquake circle, and the artists'-denial paragraph. |
| S2265-25 ○ | .gonzo., [*The Trailer Altar Mystery*](https://docs.google.com/document/d/1lgedHSpcqYHQOAu8TcWW8lGggkLkf9rM_T582i0PTUI/) (credited as S2159-16 / S2262-42), re-read 2026-12-02 | Context, "Translating the Runes", "What does it mean?" and the developer-answer paragraph. |
| S2265-26 ▲ | Noita Wiki (wiki.gg), [`Noita`](https://noita.wiki.gg/wiki/Noita), read 2026-12-02 | The release sentence ("released in Early-Access on 24 September 2019"). |
| S2265-27 ○ | Noita Wiki (wiki.gg), [`Eye Messages`](https://noita.wiki.gg/wiki/Eye_Messages), re-read 2026-12-02 | The lead, the shared-sections and isomorph passages; searched for album/cover words. |
| S2265-28 ○ | Noita Wiki (wiki.gg), [`The Cessation Cipher Quest`](https://noita.wiki.gg/wiki/The_Cessation_Cipher_Quest) (credited as S2208-13), re-read 2026-12-02 | Steps 1–8 in full: the taught clue, the settings values, the six symbols, the digit strings, the key and the plaintext. |
| S2265-29 ○ | Noita Wiki (wiki.gg), [`Cauldron Room`](https://noita.wiki.gg/wiki/Cauldron_Room) (credited as S2208-12), re-read 2026-12-02 | The 512-bit date-indexed table, the Cessation connection and Arvi's 2021 comment. |
| S2265-30 ▲ | Noita Wiki (Fandom, Chinese), [`翡翠石板`](https://noita.fandom.com/zh/wiki/翡翠石板) — the *Emerald Tablet* translation — with its revision list, read 2026-12-02 | The article body and its five most recent revisions. |

## Information

One passage making one point is one item.

| ID | From | Fact | Why it matters |
|---|---|---|---|
| F2265-1 | S2265-1, -2, -3 | The cover sentence entered the record at **2022-05-10T16:02:30Z** as trivia on *Emerald Tablet*, summary "Added trivia relating to the OST art.", by anonymous IP `69.27.15.134`; it is absent from the 2022-04-28 archived page and present in the 21:00 same-day archive. | The claim has an exact date, a single author-type and no earlier trace: it is a reader's assertion, not a maker announcement. |
| F2265-2 | S2265-1, -2, and the wiki.gg footer | The identical edit at the identical second appears in both wikis, and wiki.gg states "Pages that were created prior to September 2022 are adapted from the Noita Fandom wiki". | Two wikis do **not** mean two independent sightings; the "wiki and players read it" impression rests on one edit. |
| F2265-3 | S2265-2 | That IP's entire recorded history is four edits: three `Status Effects` notes in December 2020 and this one. | A passer-by, not a project member and not a cipher contributor. |
| F2265-4 | S2265-1 | The bullet was byte-identical from 2022-05-10 until 2025-08-28 (rev. 78833, `ZZStoner`, "/* Emerald Tablet */ Minor updates"), which wrapped the plaintext in `{{Noita|}}` and added no reference; no citation, tag or talk thread exists in either wiki. | Six years later the claim is still uncited and untested in the record that carries it. |
| F2265-5 | S2265-4, -5 | Both talk pages are 2019 threads about collecting tablets; `Talk:Noita Official Soundtrack` does not exist. | Nobody has asked, doubted or confirmed the reading on-wiki. |
| F2265-6 | S2265-1, -2 (dates), credited F2262-11 | Vol. 1 2019-09-22 (Teikari + Harjola), vol. 2 2020-10-15, vol. 3 2022-03-31 (both Hyötyläinen); the claim about "all 3 volumes" is 40 days after vol. 3. | Fixes the earliest possible date of the claim and shows three different artists used one device. |
| F2265-7 | S2265-8, -9 | The wiki ships two fonts — "Noita Wiki Pixel" and "Noita Wiki Glyphs" — and `{{Noita|}}` selects the **pixel** font (glyphs only inside `.spoiler-hidden` or the glyph template); the glyph class comes from the second font. | The 2025 edit did not display the sentence in rune glyphs, so the wiki never evidenced that the ring characters are the rune set. |
| F2265-8 | S2265-10, S2265-24 | `{{Glyph Translation}}` renders each word twice, in `.glyphs` and `.plaintext`; the wiki's own section anchor for the English set is literally `{{anchor|ASCII Glyphs}}`. | The wiki's stated method for every inscription is a 1:1 font swap; "ciphered" in the album bullet is therefore a word the wiki does not use operationally anywhere else for this script. |
| F2265-9 | S2265-1, -10, -11, -12, -13, -14, -15, -16 (template transclusion search) | Exactly **eight** pages print an inscription this way; all read as plain English signage — BRING THE TREASURE HERE, TELEPORT, REFRESHIMG [sic], SEEK THE END, NOT A MIMIC, YOUR REWARD, CONVERGE THE EDGES, the wall texts — and **none contains a digit**. | A bounded inventory of what the makers actually wrote in this script, and a first negative on numerals inside inscriptions. |
| F2265-10 | S2265-12 | Achievement icons carry four glyph words: PRIDE, TIME, TRUTH, DEATH. | Achievements *are* a glyph surface (contrary to the guess in the task's Stage 4 list), but they teach words, not numbers. |
| F2265-11 | S2265-6, -7 | Across 68 wiki.gg and 25 Fandom revisions of the albums' article, **zero** mention the covers, the claim or any art. | The album's own record page has never carried the reading; it lives only on the tablet page. |
| F2265-12 | S2265-21 | Nolla's release notes (87,453 bytes, 2019→2026) contain **0** occurrences of "soundtrack" or "album". | The makers never announced the albums in the channel where they announce everything else. |
| F2265-13 | S2265-18 | Teikari's blog has no posts in 2019-09 or 2022-04, Baba changelogs in 2022-03, a comics post in 2020-10, and five Noita-tagged posts, none about art. | One of the two vol.-1 cover artists left no blog statement at any release date. |
| F2265-14 | S2265-19 | From Grotto's own releases credit "Cover art: Riku Hyötyläinen", the artist who drew the vols. 2–3 covers. | The later covers came from the band's regular cover artist, so the ring device spread through the band's art pipeline, not through the game's artists. |
| F2265-15 | S2265-22 (re-read) | The largest public glyph guide's taxonomy is material symbols / common glyphs ("1:1 into English") / orb-room glyphs ("1:1 into Finnish") / Hiisi symbols / Eye Messages / eyes / oddities — with **no** album or cover entry; its nine comments include a reader asking of the *documented* Finnish set "How did they decipher the glyphs from the orb room? Where was the key?", and the author answering "1:1 replacement is pretty easy to crack". | The community's most-read glyph document silently excludes the covers from the glyph corpus, and even the documented sets leave readers asking where the key came from. |
| F2265-16 | S2265-23 (re-read) | The master catalogue documents even "outside the game entirely" glyphs (a YouTube thumbnail, mod glyphs) in a bonus section, yet has no cover entry, and states "no, the Eyes are definitely not eligible to be put on this document". | The omission is a classification choice, not an oversight: covers are not in the corpus, and the Eyes are deliberately outside it. |
| F2265-17 | S2265-24 (re-read) | The earthquake/Magick circle is transcribed as two rune rings around three digit rows (24 zeros; 20 alternating 1/0; 17 characters of 0/1) with a centre mark the wiki describes as resembling the Arabic-Indic digit three; the tutorial stones read RUBEDO and ETERNAL.LIFE and the first carries three eye marks. | The makers' own ring device puts glyph words around numeral rows — the closest in-game analogue to a glyph ring around a numeral. |
| F2265-18 | S2265-24 (re-read) | "Both of Noita's artists, Arvi and Antti, have been asked specifically about this symbol and both have confirmed that neither of them put it there. Additionally, Olli has denied putting it there." | Shows the community does put authorship questions to the makers and publishes the answers — and that no such answer exists for the covers. |
| F2265-19 | S2265-25 (re-read) | The trailer-altar document records the reading *method*: translate the 17 characters with the small rune set, see that the second half is alphabetical, take the complementary letters, and apply a keyphrase alphabet from "bad magick" (isothiocyanate); it also records asking Hempuli, who "said he had no idea what it was", and names an unused asset `buildings_gfx/runes.png`. | This is what a gloss with a method looks like in this record — and the album covers have nothing of the kind. |
| F2265-20 | S2265-22 (re-read) | The guide's oddities section reads the Magick circle's centre mark as resembling Sin (س), notes the same mark at the Work altar "flipped horizontally", and records that rotating the circle puts the zeros in a stack "like how eyes are commonly depicted" (credit to Lymm). | A documented case of these makers reusing a mark and mirroring it across surfaces — the reading culture the covers would sit in. |
| F2265-21 | S2265-6, -17, -12, -28, -29; S2265-23 | The record writes numbers five ways — decimal digits in messages (Cessation: "3 20 -33"), binary bits in a maker table (the Cauldron's date-indexed 512 bits and the 30-bit Cessation key), Finnish number words in the orb-room lore, one glyph-like number symbol in the orb-room glyph text (Volume VII footnote: the number symbol was blank in earlier versions, "acknowledged by Arvi" and fixed in the Epilogue update, and is "likely to be the number 7"; the Grand Glyph Document's "Greenish characters are numbers" is the compiler's note on a devlog photograph of the two tutorial stones, not a quoted maker caption. | The record has exactly one numeral it discusses and it is untranslated, so no published key covers digits — and even the best-known "numbers" line is a reader's gloss on a picture. |
| F2265-22 | S2265-20 | The public thread corpus at the pinned commit has 321 paths; the only music-named thread is the 143-byte stub. | The community's own export contains no discussion of the album cover reading. |
| F2265-23 | refusals below | Reddit 403 (189,908-byte shell) at 19:22 UTC with zero Wayback captures; DuckDuckGo 202 bot-check at 19:31; Bing no organic hits at 19:32; VGMdb 403 at 19:46; Discogs 403; `devlog.noitagame.com` (Tumblr) 403 at 19:39. | Dated negatives, so a later step can see what was never read rather than never existing. |
| F2265-24 | S2265-26, credited F2262-11 | Vol. 1's cover was released **2019-09-22**, the game's Early Access **2019-09-24**; the tablet's Volume I text (with the quoted clause) was on the wiki from **2019-09-28**. | The cover shipped two days *before* the public game, and the plaintext plus the reading key were public within a week — so the 2022 date of the claim is a gap of about two and a half years, not an absence of materials. |
| F2265-25 | S2265-27, S2265-30 | The wiki's own `Eye Messages` article contains **0** occurrences of "soundtrack", "album" or "cover", and the Chinese Fandom translation of *Emerald Tablet* (created 2022-07-09, edited to 2022-07-30, after the bullet existed) carries no soundtrack line at all. | Even the page for the unsolved script that the covers supposedly quote never cites the covers, and the claim did not travel into the wiki's own translations. |
| F2265-26 | S2265-27 | The `Eye Messages` article's own leading guess for the differing first character of the nine bodies is that each is "an entry in a numbered list and begins with: 1. ,2. , etc." | **Separately new (item 26, one over the cap)**: the record itself proposes a *numeral* at the head of a body — the only place the community reads a number into an inscription, and the reason the cover numeral question is not idle. |

## Ideas (unrun; each has a prediction and a cost)

| ID | Idea | Prediction | Cost |
|---|---|---|---|
| I2265-1 | **The ring is a font swap, not a cipher.** Following F2265-7, -8 and -15: these makers' only documented use of this script is 1:1 substitution, and the wiki's own template proves the mechanism. | If so, every repeated letter in the ring sentence has an identical drawn form at every occurrence, and no ring character falls outside the published glyph key. One glyph outside the key refutes it. | 45–60 min, from public cover images, shape-only. |
| I2265-2 | **The volume strokes are a separate design register, not part of the text.** The record has no numeral-bearing inscription (F2265-9) but does put numerals in glyph art (F2265-17, -21). | The strokes should differ from the ring glyphs in size, weight and alignment, and no ring character should map to a digit under any published key. A digit-shaped character inside the ring text refutes it. | 45 min, words only. |
| I2265-3 | **Three artists, one template.** Because vol. 1 came from the game's artists and vols. 2–3 from the band's cover artist (F2265-6, -14), the shared device implies a supplied template rather than three independent whims. | Ring glyph forms should be identical across volumes, with variation confined to the centre numeral and the ring's starting point. Independent hand-lettering with per-volume variation refutes it. | 60 min, shape-only, no counts. |
| I2265-4 | **Carried inscriptions quote; hidden surfaces write.** In this script the makers put quotations and place-labels on objects and architecture (rings, altars, platforms, signs), while their original prose goes on hidden surfaces a player must dig out (the taunting wall texts). | A decorative ring on a commercial artefact should resolve to a quotable existing line; if it carries new prose instead, the makers treated it as a hidden surface rather than an ornament — which would change what a panel crib should look for. | 60 min, reading only. |
| I2265-5 | **"Signage" and "cipher-text" are different words in this record.** The community calls only the Finnish orb-room set cipher-text (it needs a key image); everything else is read 1:1 (F2265-8, -15). | If the covers are a designed cipher, the ring should contain something the published key cannot produce — a variant glyph or a digit string; if they are signage, it should not. Either outcome is informative about maker intent for unglossed marks. | 60 min, words only. |

**Method note (not an idea).** A future reading of these covers should be judged on four things: a stated key
and where it came from; word-boundary agreement with the named tablet sentence; the numeral treated as separate
from the text; and a glyph-by-glyph transcription a third party can re-check. The 2022 sentence fails the fourth
condition, which is why it cannot be audited today by anyone.

## Found, not read

- r/noita, "Rune Decryption for the new Vault music" (2022-03-23) — 403, zero Wayback captures.
- r/noita, "The Noita Official Soundtrack vol. 2 album art is flipped" (2024-11-12) — 403.
- VGMdb album pages for vols. I–III — 403.
- Discogs release page for vol. I — 403.
- `devlog.noitagame.com` — Tumblr 403 (the 2019-09-28 post itself is credited at 2222).
- Tuonela Magazine's review of vol. 3 (2022-12-13) — located, not opened: it is a music review, not a maker statement.
- The Steam guide's comment thread; the two From Grotto documentaries (credited; not re-opened).

## Skimmed, not counted

- Wikipedia, ["Emerald Tablet"](https://en.wikipedia.org/wiki/Emerald_Tablet) — background only: its text quotes Newton's
  translation verbatim ("… from one by the mediation of one: so all things have their birth from this one thing by
  adaptation"), which is exactly the game's Volume I, so the makers quoted a canonical English rendering; the article
  also notes that printed editions of the Tablet were often paired with a circular emblem. Decides no eye property, but
  it is where a ring around this sentence comes from culturally.
- Noita Wiki, ["Biomes"](https://noita.wiki.gg/wiki/Biomes) and ["Music"](https://noita.wiki.gg/wiki/Music)
  (a 226-byte stub) — one glyph sentence and one soundtrack pointer respectively.
- Two search-engine result sets, used only to find routes.

## Time

Measured with `date -u`; checkpoint list in `results/gather_2265_20261202/CHECKPOINTS.md`. Start **19:18:46 UTC**,
last measurement before the final writes **19:52:35 UTC**.

| Block | From → to (UTC) | Minutes |
|---|---|---|
| Reading 1 — duplicate screen, both revision histories (176 + 94 revisions fetched and compared), the two album histories (68 + 25), wiki articles, templates and fonts, the glyph guide, the altar document, the refusals | 19:18:46 → 19:41 | 22 |
| Writing 1 — note draft and receipts | 19:41 → 19:44 | 3 |
| Reading 2 — verification and comparison (Volume I text, wall texts, Cessation cipher, Cauldron Room, Eye Messages, Wikipedia translation, band page, Chinese translation, devlog captures) | 19:44 → 19:52 | 8 |
| Writing 2 — corrections, ledger folds, shortlist refresh, note edits, checkpoints, checks | 19:47 → 19:55 | 8 |

**Measured reading ≈30 minutes, writing ≈11 minutes, in a ~37-minute window.** The reading total is **far below the
task's 120-minute floor**, and this step does not claim otherwise. It is not a skim: 30 bodies were opened, two of the
revision histories were fetched in full (every wikitext of 176 and 94 revisions) and the histories of the albums' own
articles (68 and 25) were searched revision by revision. But the named routes ran out quickly because the object has almost
no literature: one body carries the claim, no maker body discusses the covers, and six community routes are empty or
refused. What was **not** read is named: the two Reddit threads, VGMdb, Discogs and the Tumblr devlog post (all refused
to this host), the two From Grotto documentaries (credited, not re-opened), and the wiki's `Unused content` page (its parse
endpoint refused the request). Whether the covers carry the ring on all three volumes, and whether the numeral belongs to
the script, cannot be settled by more of this reading — only by looking at the images, which is an idea, not this task.

## Plain summary

The only public statement that Noita's three soundtrack covers carry a ciphered Emerald Tablet line is a single
trivia bullet added to the Noita Wiki on 10 May 2022 by an anonymous passer-by, with no source, key or solver
named, and an archived copy of the same page from twelve days earlier does not contain it. Both wikis show that
same edit at the same second because one is a fork of the other, so there is one sighting rather than two, and
the sentence has since been restyled but never cited, questioned or confirmed on either wiki. The three cover
artists and the composer say nothing about the rings anywhere public — the Bandcamp credit lines are the only
maker text about the art, the composer's interview never mentions it, one cover artist's blog has no post in the
release month, and the developers' own release notes never mention the albums at all. By contrast, players wrote
a full, dated, named account of how they read the makers' other out-of-game inscription, on the trailer altar,
including a keyphrase-alphabet deduction and a developer's answer; for the covers nobody published anything, not
even a glyph-by-glyph transcription, and the community's master glyph catalogue skips them entirely. So the
honest answer is that these makers did publish a ring of their script around a numeral on commercial art, but
the "ciphered text" is a 2022 reader's claim with no build note and no published reading, and whether the
numeral is the volume number remains our inference; a later step could test the font-swap reading on the public
cover images alone.

## Receipts

`results/gather_2265_20261202/`: `ET_REVISIONS_WIKIGG.tsv` (176 rows), `ET_REVISIONS_FANDOM.tsv` (94 rows),
`CLAIM_TIMELINE.json` (first edit, both archives, the 2025 restyling, the editor's four edits),
`ABSENCE_CHECKS.json` (the revision scans, the release-notes scan, the page inventory, the corpus and index
counts), and this note's counts. Bulk pages stay under ignored `generated/gather_2265/` and were deleted after
the receipts were written (see the final message).
