# Gather 2265 — the soundtrack-cover ring: how a maker cipher on commercial art was built, glossed and read

Lane 1, gathering only. **Nothing was run**: no script, no score, no simulation, no fit, no search over any
cipher, and nothing at all was done to the eye files. Every statement below comes from a page that was read.

Start `date -u` **19:18:46 UTC**, 2026-12-02, in seven sessions with idle gaps between them (see [Time](#time)). Downloads
are under ignored `generated/gather_2265/`; compact receipts under
[`results/gather_2265_20261202/`](../../results/gather_2265_20261202/).

## Answer in short

1. **The cover sentence has a dated origin, and it is one anonymous edit — but the reading behind it is older and
   has a named author.** The wiki bullet entered on **2022-05-10 16:02:30 UTC** as trivia on the *Emerald Tablet*
   article, summary *"Added trivia relating to the OST art."*, by IP **69.27.15.134** with no account; a Wayback
   capture of 2022-04-28 does not contain it, a capture of the same evening does (F2265-1, -2, -4). **The reading
   itself was published 48 days earlier**, on **2022-03-23 17:25 UTC**, as a r/noita post titled *"Rune Decryption
   for the new Vault music"* by **Kuzono**; the archived thread shows the method in the post at 17:25, the phrase as
   the poster's own comments by 20:30 that evening, and the translation link beside them (F2265-27, -28, -45). The
   materials were public long before: vol. 1's cover shipped on
   2019-09-22, two days *before* Early Access, and a community key table credited to "Mills" was on the wiki by
   2021-03-23 (F2265-24, -31).
2. **There is one record, not two.** The same edit at the same second survives in the *Fandom* wiki and in the
   *wiki.gg* wiki because the second is a fork of the first — its own footer says "Pages that were created prior
   to September 2022 are adapted from the Noita Fandom wiki". Both are the same bullet (F2265-2).
3. **How it was read is on the record after all, in one place.** The 2022-03-23 post states the method: use the
   game's rune key as it appears on the shop altar, the perk altar and the tree, read the ring one character at a
   time, and match the resulting clause to an English translation of the Emerald Tablet — linked by the poster and
   qualified by him as uncertain ("it looks like it might be saying this but I'm not too sure"). Nothing else
   shows it: neither wiki's talk pages discuss the covers, the albums' own wiki articles never mention them (0 of 68
   wiki.gg revisions, 0 of 25 Fandom revisions), Nolla's 87 KB of release notes never contain the word *soundtrack*,
   and the community's master glyph catalogue, trailer-altar write-up, biggest public glyph guide and document index
   have no cover entry (F2265-5, -12, -13, -19, -20, -29). A whole-wiki census now fixes the size of that footprint
   exactly: the phrase "mediation of one" occurs on **one** page of the wiki, the album article never mentions the
   covers, and no cover image was ever uploaded to either wiki (F2265-41).
4. **The makers never glossed it.** Bandcamp gives only "Cover art by Arvi Teikari and Olli Harjola" (vol. 1)
   and "Cover art by Riku Hyötyläinen" (vols. 2–3); the composer's own year-end interview has no occurrence of
   *cover*, *artwork*, *rune* or *glyph*; Teikari's blog has no post in the vol.-1 month (September 2019) and
   none in April 2022, and five Noita-tagged posts, none about art; the maker and studio short-form feeds were
   enumerated at 2262 and are silent about the covers (F2265-15, -16). The devlog likewise: its RSS shows 20 posts
   ending 2019-10-06, no soundtrack word, and its thanks post carries an unglossed five-bit message of its own
   (F2265-44).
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
   a source statement (F2265-9, -17, -21). The last body read does say it in words — the 2024-11-12 restatement quotes
   the ring as "From one by the meditation of one - volume I, or II or III respectively" (F2265-47) — but that is a
   reader paraphrasing the first reader, so it dates the claim without making it a maker's.

In one line: **the covers are a real maker artefact in the game's script carrying a real game sentence; the reading
has a named author and a stated method from March 2022, but it was published as an uncertain recollection, the wiki
copy two months later is unsourced, and no build note, gloss or maker statement about the rings exists anywhere.**

> **Continuation note.** This step ran in seven sessions (19:18–19:57, 19:55–20:25, 20:24–20:48, 20:48–21:05,
> 20:57–21:06, 21:04–21:06 and 21:08–21:13 UTC, 2026-12-02). The first session concluded that no community account of the reading
> existed; **the second session found one**, through a Wayback capture that the first session had reported as missing,
> and the fourth dated its first hours from earlier captures of the same thread. The sixth retried the one remaining
> maker-adjacent route and was refused a second time. Corrections are carried in the sections
> "Continuation — the reading found", "Continuation 4" and the Corrections list; the earlier wording is
> left in place where it is merely superseded, struck through where it is wrong.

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

**How the second alphabet is taught.** The orb-room set is not readable on sight: only Emerald Tablets found in
Orb Rooms reforge, on the anvil at the bottom right of Hiisi Base, into Stone Tablets whose text names a material
("The essence of life and death" for Blood, "from what is the west created of" for Snow); pouring that material into
a basin instead of water reveals the glyphs, which then decode 1:1 into Finnish. Volume I, the tablet the albums
quote, is **not** reforgeable and has no orb-room set of its own.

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

## Continuation — the reading found (session 2, 19:55–20:24 UTC)

Session 1 closed Stage 2 with "nothing readable states the reading", after Reddit's live host refused with 403 and a
Wayback availability call for two threads returned zero captures. **Session 2 retried the archive and found captures
of both threads.** One of them is the reading. This is the single largest change to the step and it inverts the
Stage 2 verdict:

| Question | Session 1 answer | Session 2 answer |
|---|---|---|
| Is there a community account of the reading? | No; the wiki sentence stands alone | **Yes, one, dated 2022-03-23, with a named author and a stated method** |
| Is the wiki bullet the earliest trace? | Yes, 2022-05-10 | **No; it is 48 days later and adds nothing but the correction of one word** |
| How was the ring read? | Unrecorded | The game's altar key, character by character, then matched to a linked English tablet translation |
| What does the numeral say? | Unstated; inference only | A reader's recollection: the centre says the **words** "Volume I / II / III" |

**The thread.** r/noita, *"Rune Decryption for the new Vault music \*Spoilers Ahead!\*"*, flair Discussion, posted by
**Kuzono** at **2022-03-23T17:25:18Z** (id `tl2sz4`; Wayback capture `20241203094124`). The body, quoted in part:

> "I'm currently in the process of decoding it, it appears to be using the same runic key as found on things like the
> shop altar, perk altar, left of tree, etc. I've been using the second image's key. Just to note all of the rings
> contain the same text.
> Edit: it looks like it might be saying this but I'm not too sure • From One By The Meditation Of One Volume 3"

It then links `gurdjieff.org/hermes.htm` and quotes: *"And all things have proceeded from One, by meditation of One,
so all things are born from this One Thing, by adaptation."* The poster's own hedge ("not too sure") is part of the
record. Comments that day: one reader guesses "Ob is meant to be Of"; another notes the resemblance to "all things
are born from this one thing, by adaption"; the poster reports taking the tablet to the meditation cube "and no
results"; one commenter states "It's the same text as on the other volumes' covers, except the III ofc." **No
developer replied** (zero occurrences of "Nolla" in the capture).

**The second account.** r/noita, *"Did anybody translate the text of the OST album covers? It may contain clues to
the unsolved mysteries, maybe."* (id `wvmk93`, posted 2022-08-23; archive of 2022-08-24), one comment, written from
memory, which says the differing section "just say Volume I, Volume II, or Volume III", that "each ring is a repeat
of the same text btw!", and that "from memory the glyphs on the first album art were mirrored/reversed". It ends
"The glyph translation keys are on the wiki."

**What that settles and what it does not.** It settles *that* players read the rings, *when* the reading entered the
record, *who* first published it, and *with what key*. It does not settle the art itself: both accounts are
recollections, neither prints a glyph-by-glyph transcription, and the mirroring note is explicitly "from memory".
One discrepancy is left open: the thread is dated **eight days before vol. 3's public release** (2022-03-31 on both
Bandcamp and Steam), so the poster saw the art somewhere the record does not name — a pre-order page is the obvious
possibility, but no source says so, and the thread itself does not say where the images came from.

**What the key was.** The 2022 reader's "glyph translation keys … on the wiki" is a fan-made table, and the wiki's
own file-description page says so: `File:NoitaGlyphTable.png`, uploaded **2021-03-23T00:24Z** by `Quiddity-wp` with
the summary **"Created by Mills"** — the Noita Discord's chart. The `Game Lore` revision history shows the section
appear that same week: "ASCII Glyphs" with that image at 2021-03-23T01:11Z, and the `{{Glyph Translation}}` method by
2021-03-25. So the ring was readable with a published key from March 2021, a year before anyone is recorded reading
it.

**Maker side (continued).** The makers *did* announce the albums, just not in the release notes: the game's Steam
news feed carries three soundtrack posts — **2020-04-15** "Noita Soundtrack Vol. 2 coming soon, OST price increase
imminent" ("finished and will be released in a few weeks time"), **2020-06-24** "Restart Update & Soundtrack Vol. II"
("Today also marks the release of Noita Soundtrack Volume 2!"), and **2022-03-31** "Full Noita Soundtrack out now, on
50% sale!" ("the third and last part"). **None of the three mentions the cover art, a cipher, a rune or a puzzle.**
There is no vol. 1 soundtrack post in the feed (101 items checked back to 2018).

Two credit facts close the "who drew it" question in a way the earlier rows did not. First, **the official credit
roll names no cover artist at all** — album art is credited only on the store and upload pages. Second, **Riku
Hyötyläinen, who is credited with the vols. 2–3 covers, is a member of From Grotto** — the band's line-up in the
album credits and in the game's credit roll is Antti Pasonen, Joonas Turner, Pekka Takalainen and **Riku Hyötyläinen
(bass, flute, percussion)**. The "outside cover artist" of F2265-14 is therefore in the band; vol. 1's two credits
(Arvi Teikari and Olli Harjola) are the game's own developers. The vol. 1 full-album upload description repeats the
line verbatim: "Cover art by Arvi Teikari and Olli Harjola."

**Dates, corrected on the maker's own pages.** Bandcamp gives vol. 1 **2019-09-22**, vol. 2 **2020-10-15**, vol. 3
**2022-03-31**. Steam's feed puts **vol. 2 out on 2020-06-24**, four months before the Bandcamp date — the album
shipped on Steam first. Both dates are right for their store; the single date in the earlier draft was the Bandcamp
one.

**More surfaces, in words.** The game translates its own script for the player: an Emerald Tablet "will at first
show their text in glowing green glyphs, slowly morphing the characters into readable text". Beyond the altars and
platforms already listed, three further glyph-bearing surfaces were read this session: the **??? rooms**, whose
diamond walls read KNOWLEDGE THROUGH PAIN / WISDOM THROUGH SACRIFICE; the **Meditation Cube**, "black with a gold
inscription on the face" that "reads MEDITATE"; and **books**, whose prose hints are shown in translation and one of
which carries the musical notes "G D# G E A / E C B G# F". And the makers use at least two further real-world
notations beside the runes: **alchemical symbols** on the Nullifying Altar ("those for: Blood, Whiskey, and
Silver", which the wiki expects to "match up to alchemical symbols from real life"), and **picture-glyphs** — the
Watchtower's engraving "depicting a structure in the sky above the Pond" is a drawing, not a word.

**Which translation the ring matches.** The game's Volume I is Newton's English: "From one by the mediation of one".
The page the 2022 reader linked is the 1541 Latin-derived English: "by meditation of One". The Latin itself reads
"ab uno **meditatione** et consilio unius" — *meditatione*, meditation — so the two English renderings differ by one
letter's worth of meaning that the Latin resolves one way. The reader used the "meditation" text and the wiki
bullet later used the "mediation" wording, the game's own.

**A dated negative from the maker's own community channel.** The Noita Summit's public Q&A document ("Further
Questions for Creators with Arvi", 2021-04-30 / 2021-03-30 listing) contains **zero** occurrences of *album*,
*cover*, *soundtrack*, *rune*, *glyph* or *cipher*: the community had a direct question channel to a developer and
never asked about the rings.

## Continuation 3 — the census (session 3, 20:24–20:48 UTC)

Session 3 could not reuse the two readable community threads (the archive that held them went offline mid-step), so
it did the one thing sessions 1–2 had only done page by page: it asked the wiki itself how much of it carries the
claim, and then checked the two general references that sit outside the wiki.

**A whole-wiki census.** `noita.wiki.gg` text search, 2026-12-02:

| Query | Hits | What they are |
|---|---|---|
| `"mediation of one"` | **1** | `Emerald Tablet` — the 2022 trivia bullet, and nothing else on the wiki |
| `"cover art"` | **0** | the bullet says "the art for all 3 volumes", not "cover art" |
| `ciphered` | 9 | `Emerald Tablet` (the bullet) plus the makers' real ciphers: `The Cessation Cipher Quest`, `Cessation`, `The Cessation Quest`, `Cauldron Room`, `Eye Messages`, `Quests`, `Game Lore`, `Mysteries and Oddities` |
| `soundtrack` | 49 | the album article, 40-odd biome pages listing which track plays, `Music Machine`, `Noita`, `Kolmisilmän silmä` |

And the file namespace has nothing under it: `allimages` prefix searches for `OST`, `Album`, `Soundtrack`, `Cover`
return **no files at all**, so no cover was ever uploaded to the wiki with an upload date and a source note (the
Stage 1 conclusion, now checked by name prefix as well as by search).

**The general reference.** English Wikipedia's *Noita (video game)* (22,366 bytes of wikitext) knows the puzzle well: its Secrets section names the Eye Messages as unsolved, names the Cauldron Room beside them, notes that both are
engine-generated and vanish under mods, and quotes the decoded Cessation sentence. It also credits the soundtrack to
From Grotto and Niilo Takalainen. It contains **0** occurrences of *album*, *cover*, *rune* or *glyph* in that sense,
so the widest-read summary of the game carries the unsolved script and not the album-ring claim (F2265-42).

**The discography.** MusicBrainz dates the three albums as Bandcamp does (2019-09-22, 2020-10-15, 2022-03-31), adds a
Steam-day entry for vol. 2 (2020-06-25) and a separate Steam edition of vol. 3 whose date is inconsistent between its
search record and its release record, and records **no artwork credit at all** — its only relation for vol. 1 is a pointer to VGMdb album 90962, which is
still refused to this host (F2265-43). The Cover Art Archive would hold the upload dates, but it answers with a
redirect into `archive.org`, which was offline. So the credit line on the store page remains the only artwork record.

**Checked and empty.** The Steam guide's own comment area: the page (195,940 bytes, comment nodes present) contains
no occurrence of *album*, *soundtrack* or *cover*; the guide's 11,000-odd readers left nothing about the rings.

**One link between the covers and the game's first altar.** The tablet the rings quote, Volume I, is the one the wiki
places *beneath the Mountain Altar* above the starting mountain — the altar the community's trailer-altar document
reads with a keyphrase alphabet. So the album rings and the trailer inscription quote two different texts that sit on
one object, and only the trailer one has a published reading procedure (F2265-30).

**One maker channel opened at last, and it answers with a cipher of its own.** `devlog.noitagame.com` refused HTML
(403, "JavaScript required") in session 1, but its **RSS feed answers 200** to a plain client. The feed holds
**20 posts, 2019-06-22 → 2019-10-06, and then stops** — so the makers' devlog ended three weeks after vol. 1 shipped
and could never have announced vols. 2–3; it contains **0** occurrences of *soundtrack*, *album*, *cover*, *rune* or
*glyph* (F2265-44). And the **2019-09-28** "Huge thanks" post ends with

> `00010-00001-00011-01011-00111-10010-01111-10101-01110-00100`

ten hyphen-separated five-bit groups. Read as binary with A=1 … Z=26 they spell **BACKGROUND** — a maker cipher on a
public artefact, in vol. 1's release week, shipped without a gloss, a hint or a puzzle claim, in exactly the register
the album rings belong to. The other nineteen posts contain no bit string.

**Refused today, for the record** (all 2026-12-02): Wayback CDX answered `503 Internet Archive services are
temporarily offline` at 20:28, so the 2024 "album art is flipped" thread stayed unread; `noita.fandom.com` answered
**403** (Cloudflare challenge) at 20:33; `vgmdb.net/album/90962` **403**; `vgmdb.info` **503**; `coverartarchive.org`
**307** into the offline archive; Mojeek served a JavaScript captcha; `lite.duckduckgo.com` **202** bot check;
`tuonelamagazine.com` timed out; TV Tropes and PCGamingWiki both answered **403**; Common Crawl's index holds no
`r/noita` URLs; three Reddit front-ends returned 429, 410 and an empty result page. No search engine
on this host would answer a text query today, so the flipped-art thread could not be located by name either. The
Tumblr devlog's HTML stayed refused but its RSS did not (above); Common Crawl's index holds no `r/noita` URLs at all.

## Continuation 4 — the reading's first hours (session 4, 20:48–21:05 UTC)

The Internet Archive answered again at 20:49 (the availability endpoint returned 200 and the CDX index returned rows),
so the thread's **capture list** could be read for the first time: besides the 2024-12-03 capture already used, Wayback
holds a capture of the **post at 2022-03-23T17:50:03Z**, twenty-five minutes after it was submitted, and captures of
the **comment permalinks from 20:30Z that evening**. Those two states date the reading's first hours.

| State | Capture | What it contains |
|---|---|---|
| The post, 25 minutes old | `20220323175003` | The method paragraph only — "I've been using the second image's key. Just to note all of the rings contain the same text." **No phrase, no translation link, no edit line**, body behind a spoiler tag, and **0 comments**. |
| The poster's own comment chain, that evening | `20220323203040` (comment permalink `i1u9hjg`) | The phrase appears as **comments**, not as the post: "it looks like it might be saying this but I'm not too sure", "• From One By The Meditation Of One Volume 3", "Also volume 3 might be referencing to the actual emerald tablet, as many texts in Noita do", and the `gurdjieff.org/hermes.htm` link. A second reader's comment already sits beside them: "I was reading into the real emerald tablet and i noticed that as well. I tried bringing the tablet (volume 3) to the meditation cube and no results". |

So the order is: **post the method at 17:25 → post the reading as uncertain comments by 20:30 → consolidate it into the
body as an "Edit" later** (the body seen in the 2024 capture carries the edit line). The reader read the rings against
the real tablet's text first and the translation second, and the volume number was part of what he took the differing
section to say. This refines F2265-28 rather than adding a new body: the same thread, an earlier state of it.

Two routes closed in this session. The archive would not run a text-filtered CDX scan for the 2024 "album art is
flipped" thread (the request timed out), so that thread stays in "Found, not read". And the reader's archived profile
page (`20250217004129`) is a JavaScript shell with **no post list and no occurrence of "Noita", "soundtrack", "rune"
or "album"**, so it shows nothing about whether he later stood by or withdrew the reading — it is not a source.

**The eight-day gap, checked and still open.** The 2022-03-23 post predates vol. 3's release. The archive's earliest
capture of vol. 3's Bandcamp page is **2022-03-31T16:31:25Z**, release day itself, and the CDX list for that URL holds
no earlier capture; so the record still does not say where the poster saw the art, and the "pre-order page" guess in
the continuation section above remains a guess (a dated negative, not a source).

## Continuation 5 — the last route and a critic's list (session 5, 20:57–21:05 UTC)

The continuation allowed reading to 21:08; two routes were left on the list. The **flipped-art thread** was tried
again through the archive first: a Wayback CDX prefix scan over `reddit.com/r/noita/comments/*` filtered on "flipped"
**timed out at 40 s with no bytes at 20:58** — the second dated failure of that route in this step (the first, a
text-filtered scan, timed out at 20:51). **It then came through a third way**: a search engine returned the URL, which
gave the thread ID `1gpuxjc` the archive had never been asked for, and the post's body and score line were read from that
render at 21:03 (S2265-56). That is the one route this step had called still open, and it closed.

What it adds is the step's last substantive item. A player writing on **2024-11-12** restated the reading in a single
sentence naming **all three volumes** — "From one by the meditation of one - volume I, or II or III respectively" —
credited Kuzono's post, and reported that **vol. 2's ring is flipped**, a mirror image of vols. 1 and 3 (F2265-47). So
the centre is, on the only restatement that itemises it, the **word "volume" plus a numeral**, which is closer to a
source statement about the numeral than anything else in the record and still not a maker's. And the rings are not all
identical, which qualifies the 2022 poster's "all of the rings contain the same text". The post drew 7 points and no
comments: the reading is documented, dated twice, and has no discussion.

The other route that answered was the **music press**, named in "Found, not read" as a review rather than a maker
statement, and it is worth one item: Tuonela Magazine's review of vol. 3 (2022-12-13) describes the album, its twenty
tracks and its players and never mentions the ring, the runes or the cover design; its editor's picks of 2022-12-30
then put that same cover third in a "Top 5 Album Covers" (F2265-46). Marked ▲ because the direct fetch returned only
the page shell and the body was read through the search render of the same URL.

What this adds is a reception fact and nothing about the glyphs: the cover was looked at closely enough by a music
editor to be ranked as design, in the same year the reading was published, and it read to him as a picture. That is
the mirror image of the makers' silence — the art was seen, and seen as art. A band interview on the same site
(2023-01-06) was requested once and timed out; it is listed, not read.

A third route closed without content: **VGMdb album 101692** (the vol. 1 entry, with its cover submissions dated
2020-07-20 in the search index) answered a 5,488-byte Cloudflare bot check at 21:03, its third refusal in this step — a
dated negative, not a source. So the images' public upload dates remain known only from the search index, and every
storefront that could date them (VGMdb, Discogs, MobyGames) is closed to this host.

No shape was compared, no glyph counted and no number evaluated in this session.

## Session 6 — one last maker route, refused (21:04–21:06 UTC)

The continuation was resumed at **21:04:48** and the reading cutoff (21:08, 110 minutes after the start) was already
in sight. One route named in "Found, not read" was retried because it is the only remaining candidate that could
carry a **maker** sentence about the art: the From Grotto band interview on Tuonela Magazine (2023-01-06), which the
previous session requested once and which timed out. It **timed out again**, 25 s, zero bytes, at **21:05:24** — a
second dated refusal of the same URL, not a new body. No other route on the task's list was reachable: the lane's
own "not yet visited" list in the loop state says the lane's territory "holds only gated places" (print, podcasts,
museum minutes, dated builds, `data.wak`), all barred by this step's rules, and every reference met has been either
read or is listed above as refused. Reading therefore closed at the cutoff with **no new body** in this session.

That refusal leaves a precise gap for a later reading step: the band gave one interview to a music magazine after
vol. 3, and its body has never been seen by this host. If it exists and discusses the cover, it would be the only
maker-adjacent gloss of the rings; until then the dated negative at F2265-23 stands and the note's answer is
unchanged. No shape was compared, no glyph counted and no number evaluated.

## Session 7 — resume after the cutoff (21:08–21:13 UTC)

The step was resumed once more at **21:08:30** because the previous session had ended before its close-out, and the
note and receipts were read first as the continuation required. The 110-minute reading cutoff, **21:08:46**, had
arrived by the time of that first `date -u` check, so this session read **no new body** and made no request: the
reading total is unchanged at 73 minutes. The note's tables (56 source rows, 47 items, 8 ideas), the stage-0 screen,
the "Found, not read" list and the epoch times were re-checked against the receipts, the three repository checks
were run, and the close-out commit was made. Nothing in the answer changed, and no shape was compared, no glyph
counted and no number evaluated.

## Corrections to earlier rows (kept beside the original, not overwritten)

- **F2265-1 and the Stage 2 verdict are superseded (session 2).** The claim's earliest public trace is **not** the
  2022-05-10 wiki edit; it is Kuzono's r/noita post of **2022-03-23T17:25:18Z**. The wiki bullet is a later,
  unsourced paraphrase. Stage 2's "the wiki sentence stands alone" is wrong as written; the accurate statement is
  "one dated community post, then one wiki bullet that does not cite it".
- **F2265-23 is wrong about the captures.** Live Reddit did refuse this host (403), but Wayback holds captures of
  both threads: `tl2sz4` (capture 2024-12-03) and `wvmk93` (captures 2022-08-23/24, including a comment permalink).
  The first session's "zero Wayback captures" came from an availability call that timed out or answered empty for
  the two URLs it tried; it should have read the CDX index.
- **F2265-6 conflated two stores.** Vol. 2 on Steam was released **2020-06-24** (Steam soundtrack announcement that
  day); on Bandcamp it is **2020-10-15**. The earlier single date was the Bandcamp one.
- **F2265-14 is refined, not wrong.** The vols. 2–3 cover artist is the band's regular cover artist *because he is in
  the band*: Riku Hyötyläinen plays bass, flute and percussion in From Grotto.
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
| S2265-31 ▲ | r/noita, ["Rune Decryption for the new Vault music \*Spoilers Ahead!\*"](https://www.reddit.com/r/noita/comments/tl2sz4/rune_decryption_for_the_new_vault_music_spoilers/), posted 2022-03-23T17:25:18Z by `Kuzono`, read through Wayback captures [`20241203094124`](http://web.archive.org/web/20241203094124/https://www.reddit.com/r/noita/comments/tl2sz4/rune_decryption_for_the_new_vault_music_spoilers/), plus the same-day captures `20220323175003` (post) and `20220323203040` (comment permalink `i1u9hjg`), 2026-12-02 | Post body in full, the edit, and the whole visible comment tree (nine comments); then the post at 25 minutes old and the poster's comment chain that evening. **The reading, its method and its first hours.** |
| S2265-32 ▲ | r/noita, ["Did anybody translate the text of the OST album covers?"](https://www.reddit.com/r/noita/comments/wvmk93/did_anybody_translate_the_text_of_the_ost_album/), posted 2022-08-23, read through Wayback captures [`20220824113533`](http://web.archive.org/web/20220824113533/https://www.reddit.com/r/noita/comments/wvmk93/did_anybody_translate_the_text_of_the_ost_album/) and the comment permalink `20220823191241`, 2026-12-02 | The post title and its single comment in full (the "Volume I/II/III" and "mirrored" recollection). |
| S2265-33 ▲ | Gurdjieff International Review, ["The Emerald Tablet of Hermes Trismegistus"](https://www.gurdjieff.org/hermes.htm) (translation from the Latin, 1541), read 2026-12-02 | The translation's opening paragraph, the one the 2022 reader linked and quoted ("by meditation of One"). |
| S2265-34 ▲ | Indiana University, Newton manuscript [`ALCH00017`](https://webapp1.dlib.indiana.edu/newton/mss/norm/ALCH00017), read 2026-12-02 | Newton's English ("by the mediation of one") beside the Latin ("ab uno meditatione et consilio unius"). |
| S2265-35 ▲ | Steam news feed for Noita (appid 881100), `ISteamNews/GetNewsForApp` with full contents, 2026-12-02 | All 101 items' titles and dates; the three soundtrack posts of 2020-04-15, 2020-06-24 and 2022-03-31 in full. |
| S2265-36 ▲ | From Grotto / Niilo Takalainen, ["Recording The Noita Soundtrack (making of - 1/3)"](https://www.youtube.com/watch?v=1TmYvYkLZhE) and ["(making of - 2/3)"](https://www.youtube.com/watch?v=88-ecdOAvs8), video descriptions read 2026-12-02 | The full description text of both uploads (band line-up and studio credits). |
| S2265-37 ▲ | From Grotto / Niilo Takalainen, ["Noita Official Soundtrack Vol. I — Full A-side"](https://www.youtube.com/watch?v=MoHI3A4v_Ag) and ["vol. III"](https://www.youtube.com/watch?v=VtBuRl7iN0c), video descriptions read 2026-12-02 | The description text: the "Cover art by Arvi Teikari and Olli Harjola." line and the vol. III track list. |
| S2265-38 ○ | Bandcamp, Niilo Takalainen's [vol. 1](https://niilotakalainen.bandcamp.com/album/noita-official-soundtrack-vol-1), [vol. 2](https://niilotakalainen.bandcamp.com/album/noita-official-soundtrack-vol-2) and [vol. 3](https://niilotakalainen.bandcamp.com/album/noita-official-soundtrack-vol-3) pages (credited as S2262-14…-16), one targeted screen for release dates and the cover-credit line, 2026-12-02 | `datePublished` and the "Cover art by …" line on each page. ○ — re-read, no new-source credit. |
| S2265-39 ▲ | Noita Wiki (wiki.gg), [`Credits`](https://noita.wiki.gg/wiki/Credits), read 2026-12-02 | The main credit roll and the third-party asset table. |
| S2265-40 ▲ | Noita Wiki (wiki.gg), [`Meditation Chamber`](https://noita.wiki.gg/wiki/Meditation_Chamber), read 2026-12-02 | The cube's description and its gold inscription. |
| S2265-41 ▲ | Noita Wiki (wiki.gg), [`???`](https://noita.wiki.gg/wiki/%3F%3F%3F), read 2026-12-02 | The diamond rooms' two-line inscription and their locations. |
| S2265-42 ▲ | Noita Wiki (wiki.gg), [`Game Lore`](https://noita.wiki.gg/wiki/Game_Lore) revision history (155 revisions) with the wikitext of revisions 11911, 11931, 11951, 11971 and 11991, plus [`File:NoitaGlyphTable.png`](https://noita.wiki.gg/wiki/File:NoitaGlyphTable.png) and `File:Glyphs translation regular.png` file-description pages, 2026-12-02 | When the "ASCII Glyphs" section and the key image entered; the image upload dates, uploaders and summaries. |
| S2265-43 ▲ | Noita Wiki (wiki.gg), [`Books`](https://noita.wiki.gg/wiki/Books), read 2026-12-02 | The list of 16 books with their texts, one carrying musical notes. |
| S2265-44 ▲ | Noita Wiki (wiki.gg), [`Nullifying Altar`](https://noita.wiki.gg/wiki/Nullifying_Altar), read 2026-12-02 | The three engraved alchemical symbols and the materials they name. |
| S2265-45 ▲ | Fandom, ["Official Interviews and Videos"](https://noita.fandom.com/wiki/Official_Interviews_and_Videos) and the public document ["Further Questions for Creators with Arvi"](https://docs.google.com/document/d/e/2PACX-1vTtEtWbrGG70sAl42Q89ypuqpbi6xBCYfXzvX2ZQ8ZZ-PZN-3wCAgJizJDY8CyDu5gaaXTkeVZgsMOd/pub) (Noita Summit, April 2021), read 2026-12-02 | The interview list in full; the Q&A document's 229 lines searched for art and music words. |
| S2265-46 ▲ | Noita Wiki (wiki.gg), [`Quests`](https://noita.wiki.gg/wiki/Quests) and [`Puzzles`](https://noita.wiki.gg/wiki/Puzzles), read 2026-12-02 | The quest and puzzle inventories, searched for album or cover entries. |
| S2265-47 ▲ | r/noita, ["Noita Runes font"](https://www.reddit.com/r/noita/comments/n7tsb7/noita_runes_font/), posted 2021-05-08, read through Wayback capture `20210508172239`, 2026-12-02 | The post text: a player-made font offered in two versions, "one has got the eye runes instead of number 0,1,2,3 and 4". |
| S2265-48 ▲ | Steam store, [Noita Official Soundtrack, app 1161410](https://store.steampowered.com/app/1161410/Noita_Official_Soundtrack/), read 2026-12-02 | The release date line ("24 Sep, 2019") and the whole "About This Content" text. |
| S2265-49 ▲ | Nolla Games, [press kit](https://noitagame.com/press/index.html), read 2026-12-02 | Factsheet dates and the "Team & Repeating Collaborators" roles. |
| S2265-50 ▲ | Noita Wiki (wiki.gg) search and file-list API — `list=search` for `"mediation of one"`, `"cover art"`, `ciphered`, `soundtrack`, `glyph`, `rune`, `alphabet`; `list=allimages` prefix `OST`/`Album`/`Soundtrack`/`Cover`; `list=search` in `srwhat=text`, 2026-12-02 | Hit counts and titles for each query; the file-prefix result sets. **The whole-wiki census.** |
| S2265-51 ▲ | English Wikipedia, [`Noita (video game)`](https://en.wikipedia.org/wiki/Noita_(video_game)) wikitext (22,366 bytes), read 2026-12-02 | Lead, Development, Gameplay and the whole `Secrets` section; searched for album/cover/rune/glyph words. |
| S2265-52 ▲ | MusicBrainz release entries for the three albums — `da98da43…` (vol. 1), `80ad1870…` and `0b267221…` (vols. 2 and 3), `e962af27…` (vol. 3, 2022-05-12), each via `/ws/2/release/<mbid>?inc=annotation+artist-credits+labels+url-rels`, 2026-12-02 | Dates, status, label, annotation field, and external relations (Bandcamp, Steam, VGMdb). |
| S2265-53 ○ | Steam Community guide ["Symbols, Glyphs, Cryptography"](https://steamcommunity.com/sharedfiles/filedetails/?id=3281214266), page HTML including comment nodes (195,940 bytes), re-read 2026-12-02 | Searched for album/soundtrack/cover in the body and the comments. ○ — the guide body is credited as S2208-54. |
| S2265-54 ○ | Noita Dev Log (`devlog.noitagame.com`), read through its **RSS feed** `https://devlog.noitagame.com/rss` (24,871 bytes, 20 items) after the HTML answered 403, 2026-12-02 | Every item's title, date, link and body text; the binary string in the 2019-09-28 post. ○ — the 2019-09-28 post is credited as S2222-21; the feed as a route is new. |

| S2265-55 ▲ | Tuonela Magazine, [review of *Noita (Official Soundtrack) vol. 3*](https://tuonelamagazine.com/review-from-grotto-noita-official-soundtrack-vol-3/) (2022-12-13) and its [2022 staff picks](https://tuonelamagazine.com/tuonela-magazines-annual-staff-picks-2022-bear-wisemans-edition/) (2022-12-30), read 2026-12-02 | The review body, tracklist, lineup, label line, and the staff-pick list's "Top 5 Album Covers". The direct fetch returned only the page shell (5,447 bytes), so the body text came from the search render of the same URL. |

| S2265-56 ▲ | r/noita, ["The Noita Official Soundtrack vol. 2 album art is flipped"](https://www.reddit.com/r/noita/comments/1gpuxjc/the_noita_official_soundtrack_vol_2_album_art_is/), posted by u/IsopodPuzzles 2024-11-12T20:43:14Z, read 2026-12-02 | The post's whole text, its score line (7 points, 0 comments) and its three image captions. Live Reddit refused this host with 403; the ID was recovered through a search engine and the body was read through that search render of the same URL. |

### Screened, no new source

The following were opened and are not counted as new bodies (either credited re-reads, or too thin to stand alone):
`Emerald Tablet` current article (credited S2262-17), `Noita Official Soundtrack` current article (credited
S2262-18), `Giant Tree`, `Runestones`, `Achievement Pillars`, `Orb of True Knowledge`, `Tabula Smaragdina` /
`Secretorum Hermetis` / `Emerald Tablet of Thoth` (all three are redirect stubs), `Glyphs` (redirect), `Orb Room`
(redirect), `Meditation Cube` (redirect), `Language` (a disambiguation page that only routes to `Game Lore`),
the Finnish Wikipedia article on the game (a stub with an empty artist and composer field and no soundtrack line),
the English Wikipedia article on the Emerald Tablet (no occurrence of *Noita* — the canonical article does not link the game),
`noitagame.com` itself (a one-page site with screenshots and the press-kit link, no music section), Teikari's
[homesite](https://www.hempuli.com/) (a personal front page with a games-and-art line, no Noita album mention) and
Harjola's facepalmgames.com (a 1 KB landing page), the four talk pages checked for a cover mention (`Talk:Eye
Messages`, `Talk:Game Lore`, `Talk:Mysteries and Oddities`, `Talk:The Cessation Cipher Quest` — one lore theory, one
Cyrillic-O aside, two editorial threads, nothing about the albums), Fandom
`Noita Wiki/Section 2` (a navigation box) and the 80.lv 2019 interview (no rune, glyph, cover or album word in the
body).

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
| F2265-27 | S2265-31, -32 | The earliest public reading of the covers is r/noita `tl2sz4`, **2022-03-23T17:25:18Z**, by `Kuzono`, 48 days before the wiki bullet; a second thread (`wvmk93`, 2022-08-23) restates it. | Replaces F2265-1's "earliest trace": the claim is a reader's post first, a wiki paraphrase second. **Separately new** because it moves the date and names an author. |
| F2265-28 | S2265-31 | The stated method is the game's rune key "as found on things like the shop altar, perk altar, left of tree", read one character at a time, then matched to a linked English tablet translation; the poster hedges ("might be saying this but I'm not too sure") and a commenter corrects "Ob" to "Of". | The only published reading procedure for the covers, and it is the 1:1 key of F2265-8, not a cipher. **Separately new**: method is a different fact from existence. |
| F2265-29 | S2265-31, -32 | Readers describe the ring as "each ring is a repeat of the same text", with one differing section read as the words "Volume I / II / III"; the same commenter recalls that "the glyphs on the first album art were mirrored/reversed". | Answers the numeral question at the reader level: the centre is read as a **phrase**, not a bare digit — and vol. 1 may be mirrored. **Separately new**; no earlier row carries either claim. |
| F2265-30 | S2265-33, -34, credited S2262-17 | The game's Volume I is Newton's English, "from one by the mediation of one"; the 1541 Latin-derived English the 2022 reader linked reads "by meditation of One"; the Latin is "ab uno meditatione et consilio unius". The wiki's tablet table cites Volume I to Newton's manuscript and places that tablet **high in the air above the starting Mountain, inside the floating island, beneath the altar** — the Mountain Altar whose other inscription the community decoded with "bad magick". | The ring's one contested word distinguishes two published translations, which is a check a future transcription can use; and the sentence the ring quotes is the tablet kept at the game's first altar. **Separately new**: no earlier row compares translations or locates the tablet. |
| F2265-31 | S2265-42, S2265-50 | The wiki's key is a fan table: `File:NoitaGlyphTable.png` was uploaded **2021-03-23T00:24Z** with the summary "Created by Mills", and `Game Lore` gained its "ASCII Glyphs" section with that image at 01:11Z the same day and the glyph template by 2021-03-25. The whole key furniture is that week's work — `Glyph map.png` (Vexx32) and `Glyph styles.png` (Quiddity-wp) also date from 2021-03-23 — and the **Finnish orb-rune key is later**: `Glyphs translation orb runes.png` was uploaded 2022-01-23 by `Breezebuilder` ("Simplified design"), two months before the album reading. | The key the 2022 reader used is a named community chart, a year older than the reading; the Finnish key, by contrast, is younger than the game's release and appears only weeks before the covers were read. **Separately new**: dates the key's publication and shows which key came first. |
| F2265-32 | S2265-42, credited S2262-17 | An Emerald Tablet "will at first show their text in glowing green glyphs, slowly morphing the characters into readable text"; books behave the same way. | The alphabet is taught *in-game* by the makers' own translation animation, which is why the community table could be built at all. **Separately new**: it is a statement about the game's mechanism, not the wiki's. |
| F2265-33 | S2265-35 | The makers announced the albums in Steam news three times (2020-04-15, 2020-06-24, 2022-03-31) and none of the three mentions cover art, a cipher, a rune or a puzzle; there is no vol. 1 post at all. | The makers did have a channel for the albums and used it — and still never glossed the rings. **Separately new**: F2265-12 covered release notes only. |
| F2265-34 | S2265-38, S2265-35, S2265-48 | Vol. 2 shipped on Steam on 2020-06-24 and on Bandcamp on 2020-10-15; vols. 1 and 3 agree across stores (2019-09-22, 2022-03-31); the **Steam OST app itself** dates from **2019-09-24**, the game's Early Access day, so vol. 1 existed two days earlier on Bandcamp only; vol. 2's Bandcamp date is also the game's 1.0 release day. | Every store date is now fixed and the earlier single date is explained; the album and the game shared release days twice. **Separately new**: store-by-store correction. |
| F2265-35 | S2265-37, S2265-38 | The vol. 1 upload description ends "Cover art by Arvi Teikari and Olli Harjola."; the Bandcamp pages add "Cover art by Riku Hyötyläinen." for vols. 2–3. | A second maker-owned surface repeats the vol. 1 credit, and the later credits name one person for both later volumes. **Separately new**: surface, not content, of the credit. |
| F2265-36 | S2265-36, S2265-39, S2265-38, S2265-49 | The official credit roll names **no cover artist**; the band line-up is Antti Pasonen, Joonas Turner, Pekka Takalainen and **Riku Hyötyläinen** (bass, flute, percussion), i.e. the vols. 2–3 cover artist is a band member; the studio's press kit lists **Arvi Teikari — Visuals**, **Olli Harjola — Programming**, **Antti Tiihonen — Visuals / Gameplay**. | The later "outside" cover artist is inside the band, and vol. 1's cover pairs the studio's artist with one of its two programmers. **Separately new**: identity and role, not the credit line. |
| F2265-37 | S2265-40, -41, -43 | Three further glyph surfaces: the Meditation Cube's gold inscription reads MEDITATE; the ??? diamond rooms read KNOWLEDGE THROUGH PAIN / WISDOM THROUGH SACRIFICE; books carry prose hints in translation and one carries the notes "G D# G E A / E C B G# F". | Completes the in-game inventory in words and shows the script carries both labels and prose outside the eight templated pages. **Separately new**: three surfaces not in the earlier eight. |
| F2265-38 | S2265-44, -46 | Beside the runes the makers use **real alchemical symbols** on the Nullifying Altar (Blood, Whiskey, Silver, expected to "match up to alchemical symbols from real life"), **musical note names**, and **picture-glyphs** (the Watchtower engraving depicts a structure, not a word). | The makers' notation practice is plural: borrowed symbol systems with named antecedents, plus drawings. **Separately new**: no earlier row lists more than one notation. |
| F2265-39 | S2265-45 | The community's public Q&A document for Arvi (Noita Summit, April 2021) contains **zero** occurrences of album, cover, soundtrack, rune, glyph or cipher. | The community had a direct question channel and never asked about the rings — a dated negative, not an absence of opportunity. **Separately new**: a maker-access route never before screened. |
| F2265-40 | S2265-47 | A 2021-05-08 player-made "Noita Runes font" is offered in two versions, "one has got the eye runes instead of number 0,1,2,3 and 4". | A player's own choice to put the eye marks in digit slots — evidence that the eye/numeral association is a community habit, not a maker statement. **Separately new (item 40, over the cap)**: community artefact about numerals, which no other row has. |
| F2265-41 | S2265-50 | Whole-wiki census: `"mediation of one"` occurs on exactly **1** page (`Emerald Tablet`); `"cover art"` on **0**; `ciphered` on 9, of which 8 are the makers' real ciphers; `soundtrack` on 49 (album article, biome track lists, `Music Machine`, `Noita`, `Kolmisilmän silmä`); `allimages` prefix searches for `OST`/`Album`/`Soundtrack`/`Cover` return no files. | The claim's entire footprint in the community record is one bullet on one page, and the wiki otherwise reserves "ciphered" for ciphers that have a key and a plaintext. **Separately new**: a census of the whole wiki, not a read of named pages, and it is the first count rather than an impression. |
| F2265-42 | S2265-51 | English Wikipedia's *Noita (video game)* names the Eye Messages as unsolved, names the Cauldron Room, says both are engine-generated and suppressed under mods, and quotes the decoded Cessation sentence — and contains no album, cover, rune or glyph discussion at all. | Reach: the widest-read summary of the game carries the unsolved script and never the album-ring claim, so the claim has not become general knowledge even where the puzzle is described. **Separately new**: a general encyclopedia article no earlier row used. |
| F2265-43 | S2265-52, S2265-53 | MusicBrainz dates the albums as Bandcamp does (2019-09-22; 2020-10-15; 2022-03-31), adds a Steam-day vol. 2 entry (2020-06-25) and a separate "Steam" vol. 3 entry whose date reads **2022-05-12** in the search index but **2022-03-31** at the release endpoint (an index inconsistency, not a second edition), records **no artwork credit**, and points at VGMdb album 90962 (still 403); the Cover Art Archive holds the upload records but redirected into the offline archive. | An independent discography confirms the dates and shows that even a credit-oriented database records no cover artist — the store line stays the only artwork record. **Separately new**: the discographic record, never consulted in this step. |
| F2265-44 | S2265-54 | The makers' devlog, reachable only through its RSS, holds 20 posts from 2019-06-22 to 2019-10-06 and stops there; it never mentions the soundtrack, an album, a cover, a rune or a glyph, its 2019-09-22 post (the day Bandcamp first carried vol. 1) is a kick-feature screenshotsaturday with no album word, and its 2019-09-28 thanks post ends with ten hyphen-separated five-bit groups that read A=1 to spell **BACKGROUND**. | The team's one maker-owned long-form channel ended before vols. 2–3, so no maker gloss of those covers could exist there — and in vol. 1's week the same team shipped an unglossed binary cipher on a public post, which is the nearest maker habit to the album rings anyone has published. **Separately new**: a channel closed to this step until the RSS route worked, and a string no earlier row decoded. |
| F2265-45 | S2265-31 (the 17:50:03 and 20:30:40 captures of 2022-03-23) | The reading was posted as **comments**, not as the post's claim: at 17:50Z the post held only the method and had zero comments; by 20:30Z the poster's comments carried the phrase, the hedge "not too sure", the "Volume 3" reading and the Gurdjieff link, with a second reader already reporting the meditation-cube test. | The only published reading of a maker ring was assembled in public over about three hours, phrase last, with the source text and the hedge visible — which is why it names a key but never a glyph-by-glyph transcription. **Separately new (item 45, over the cap)**: a dated internal sequence of the thread no earlier row had, and the only evidence of how fast the reading formed. |

| F2265-46 | S2265-55 | A Finnish music magazine reviewed vol. 3 on 2022-12-13 with no mention of runes, glyphs, a cipher or the cover design, and sixteen days later its editor ranked the same cover **third in his "Top 5 Album Covers" of 2022** | The cover circulated for nine months in the music press as *art* — praised as design, never described as carrying writing — which corroborates the one-page wiki footprint (F2265-41) from a non-wiki direction and makes "the ring is decorative" the default reading of every outlet that was not a player. **Separately new (item 46, over the cap)**: the only non-gaming review route read in this step, and the only reception evidence for the cover as design rather than as text. |

| F2265-47 | S2265-56 | On **2024-11-12** a player restated the reading in one sentence — "The glyphs translate to 'From one by the meditation of one - volume I', or II or III respectively" — crediting u/Kuzono's post, and reported that **vol. 2's ring is flipped** (a mirror image) compared with vols. 1 and 3; the post drew 7 points and **zero comments**. | Four things the record did not have: a second dated restatement (two and a half years after the first, and the only one that names all three volumes), the **strongest in-public statement that the centre is the word "volume" plus a numeral** rather than a bare figure, a claim that the three rings are not identical (contradicting the 2022 poster's "all of the rings contain the same text" unless that meant the same clause), and a measure of reach — no discussion at all. It stays a reader's claim: no transcription, no key, no maker. **Separately new (item 47, over the cap)**: the one route the step had listed as still open, now read, and the only body that reports a per-volume difference in the ring. |

**Item count.** Forty-seven items against the task's cap of about 25. The twenty-two over the cap are F2265-26 … -47,
and each is named "separately new" above because it rests on a body the first twenty-five did not use: the two
Reddit threads, the two translation editions, the Steam feed, the three upload descriptions, the credit roll, the
three new glyph surfaces, the key's file history, the alchemical altar, the Summit Q&A, the rune-font post, the
whole-wiki census, the encyclopedia article, the discography, the devlog feed, the music-press review and the 2024 flipped-art restatement. They are not restatements or later
sections of an already-counted body.

## Ideas (unrun; each has a prediction and a cost)

| ID | Idea | Prediction | Cost |
|---|---|---|---|
| I2265-1 | **The ring is a font swap, not a cipher.** Following F2265-7, -8 and -15: these makers' only documented use of this script is 1:1 substitution, and the wiki's own template proves the mechanism. | If so, every repeated letter in the ring sentence has an identical drawn form at every occurrence, and no ring character falls outside the published glyph key. One glyph outside the key refutes it. | 45–60 min, from public cover images, shape-only. |
| I2265-2 | **The volume strokes are a separate design register, not part of the text.** The record has no numeral-bearing inscription (F2265-9) but does put numerals in glyph art (F2265-17, -21). | The strokes should differ from the ring glyphs in size, weight and alignment, and no ring character should map to a digit under any published key. A digit-shaped character inside the ring text refutes it. | 45 min, words only. |
| I2265-3 | **Three artists, one template.** Because vol. 1 came from the game's artists and vols. 2–3 from the band's cover artist (F2265-6, -14), the shared device implies a supplied template rather than three independent whims. | Ring glyph forms should be identical across volumes, with variation confined to the centre numeral and the ring's starting point. Independent hand-lettering with per-volume variation refutes it. | 60 min, shape-only, no counts. |
| I2265-4 | **Carried inscriptions quote; hidden surfaces write.** In this script the makers put quotations and place-labels on objects and architecture (rings, altars, platforms, signs), while their original prose goes on hidden surfaces a player must dig out (the taunting wall texts). | A decorative ring on a commercial artefact should resolve to a quotable existing line; if it carries new prose instead, the makers treated it as a hidden surface rather than an ornament — which would change what a panel crib should look for. | 60 min, reading only. |
| I2265-5 | **"Signage" and "cipher-text" are different words in this record.** The community calls only the Finnish orb-room set cipher-text (it needs a key image); everything else is read 1:1 (F2265-8, -15). | If the covers are a designed cipher, the ring should contain something the published key cannot produce — a variant glyph or a digit string; if they are signage, it should not. Either outcome is informative about maker intent for unglossed marks. | 60 min, words only. |
| I2265-6 | **The ring's centre is a phrase, not a numeral.** The only published reading treats the differing section as the words "Volume I/II/III" (F2265-29), and the record has no numeral-bearing inscription at all (F2265-9) while it does use real alchemical symbols and note names as separate registers (F2265-38). | If so, the centre should resolve to a word plus a mark, and the ring text on either side of it should be the same string on all three covers. A centre with no word-length structure, or rings that differ beyond the centre, refutes it. | 45 min, public cover images, shape-only, no counts. |
| I2265-7 | **The vol. 1 ring is mirrored by design.** A 2022 reader recalls the first cover's glyphs as "mirrored/reversed" (F2265-29), and these makers do mirror a mark across surfaces (F2265-20). | If vol. 1 is a deliberate mirror, every glyph there should be the reversed form of its vols. 2–3 counterpart with the reading order reversed; a vol. 1 glyph that matches without reversal refutes a whole-ring flip. | 30 min, public cover images, shape-only. |
| I2265-8 | **The makers' ring convention repeats its text.** The one in-game glyph ring with a published reading is the Magick circle: outer ring "MGICK" repeating, inner ring "MAGICK" repeating, centre a mark read as a digit (F2265-17, -20). | If the covers use the same convention, each ring is one sentence that wraps and repeats to close the circle, so some segment must recur within the ring, and the centre must be a separate register. A ring with no repeated segment refutes it. | 30–45 min, public cover images, shape-only, no counts. |

**Method note (not an idea).** A future reading of these covers should be judged on five things: a stated key and
where it came from (the game's altars or the Mills table); word-boundary agreement with the named tablet sentence;
which English translation the ring's contested word matches, "mediation" (Newton, the game) or "meditation" (1541,
the 2022 reader); the centre treated as a separate register; and a glyph-by-glyph transcription a third party can
re-check. The 2022 sentence fails the last condition, which is why it cannot be audited today by anyone.

## Found, not read

- r/noita, "The Noita Official Soundtrack vol. 2 album art is flipped" (2024-11-12) — 403 live; **read at 21:03 on
  2026-12-02 through a third route** (search render; ID `1gpuxjc`), so it is now S2265-56 and no longer unread. The two
  archive scans failed (text-filtered CDX, 20:51; prefix scan, 20:58) and the archive was never asked for the ID because
  the ID was unknown until the search engine returned the URL.
- VGMdb album 90962 (vol. 1), the ID now known through MusicBrainz — 403.
- Discogs release page for vol. I — 403.
- MobyGames *Noita* credits page — 403/blocked shell (5.8 KB), so the studio's third-party credit listing is unread.
- `devlog.noitagame.com` — Tumblr 403; the CDX index for its `/post/` URLs answered "Internet Archive services are
  temporarily offline" twice.
- The two cover images posted inside the 2022-03-23 thread (`preview.redd.it/286wzrah36p81.png`,
  `cmbpxbcw36p81.png`) — located, deliberately not opened: this step does no shape comparison.
- Tuonela Magazine's review of vol. 3 (2022-12-13) — **read at 21:00** (now S2265-55), so no longer unread; the band
  *interview* on the same site (2023-01-06) is the unread one: requested 20:59 (timeout 25 s) and retried 21:05:24
  (timeout 25 s, zero bytes). Two dated refusals; if it discusses the cover it would be the nearest maker-adjacent gloss.
- The Steam guide's comment thread; the two From Grotto documentaries (credited; not re-opened).
- r/noita ["Visual Runic Alphabet"](https://www.reddit.com/r/noita/comments/kncbiq/visual_runic_alphabet/)
  (2020-12) — the post is a single image; its six comments were read and say only that the chart is used for
  tablets and lore.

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

Measured with `date -u` at every checkpoint (`results/gather_2265_20261202/CHECKPOINTS.md`). Session 1: start
**19:18:46**, close **19:57**. Session 2: first check **19:55:04**, close **20:24** (last commit 20:23:41).
Session 3: first check **20:24:23**, close **20:48** (last commit 20:47:50). Session 4: first check **20:48:23**,
close **20:59**. Session 5: **20:57:49** → **21:06**. Session 6: first check **21:04:48**, close at writing
**21:06**. Session 7: first check **21:08:30** (after the cutoff), close **21:13** — no request, no new body
(see "Session 7").

| Block | From → to (UTC) | Minutes |
|---|---|---|
| Session 1 reading — duplicate screen; both *Emerald Tablet* histories (176 and 94 revisions fetched and compared); both album histories (68 and 25 revisions searched); wiki articles, templates, fonts; the public glyph guide; the trailer-altar document; the refusals; the Chinese translation | 19:18:46 → 19:41, 19:44 → 19:47 | 25 |
| Session 1 writing — first draft, receipts, two corrections, ledger folds, shortlist refresh, checks, commit | 19:41 → 19:44, 19:47 → 19:57 | 13 |
| Session 2 reading — the two Reddit captures and their comments; both translation editions; the Steam news feed and store page; three upload descriptions; the press kit; the credit roll; `Game Lore` revision history and file pages; `???`, Meditation Chamber, Books, Nullifying Altar, Quests, Puzzles; the Summit Q&A; the rune-font post; archive and search-engine refusals | 19:55 → 20:20 | 22 |
| Session 2 writing — the continuation section, four corrections, seventeen sources, fourteen items, two ideas, the summary, receipts, ledger rows, checks, commit | 20:15 → 20:24 | 10 |
| Session 3 reading — the wiki census queries and file-prefix lists; `Language`; `Game Lore` miscellaneous-glyph, Magick and orb-room sections; four talk pages; English and Finnish Wikipedia; MusicBrainz release entries; Cover Art Archive; the Steam guide's comments; the devlog RSS, all 20 posts and its binary string; the two cover artists' personal sites; nine refused search, archive and discography routes | 20:24 → 20:39 | 15 |
| Session 3 writing — the census and devlog sections, three items, one idea, six source rows, the time and summary edits, receipts, ledger row, checks, commit | 20:39 → 20:48 | 9 |
| Session 4 reading — the thread's capture list and its two same-day states (post at 25 minutes, comment chain at 20:30); the reader's archived profile shell; the wiki `AllPages` check for an unused-content page; the vol. 3 Bandcamp capture list; one timed-out CDX scan | 20:49 → 20:56 | 4 |
| Session 4 writing — the first-hours section, one item, the source-row and time corrections, receipts, checks, commit | 20:56 → 20:59 | 3 |
| Session 5 reading — the second CDX attempt on the flipped-art thread (timed out, 40 s, zero bytes); the Tuonela vol. 3 review and the 2022 staff picks, searched for cover/rune/glyph; one band interview requested and refused | 20:57:57 → 21:03 | 5 |
| Session 5 writing — this continuation, one source row, one item, the receipts, checks, commit | 21:03 → 21:06 | 3 |
| Session 6 — one retry of the Tuonela band interview: timeout at 25 s, zero bytes, second refusal; reading cutoff reached | 21:04:48 → 21:05:24 | 1 (refused, no body) |
| Session 6 writing — the Session 6 section, the time and receipt edits, checks, commit, push | 21:05 → 21:06 | 1 |
| Session 7 — resume after the reading cutoff: note and receipts read, tables and receipts re-checked, no request, no new body | 21:08:30 → 21:10 | — |
| Session 7 writing — the Session 7 section, time and checkpoint edits, checks, commit, push | 21:10 → 21:13 | 3 |

**Measured reading 73 minutes (25 + 22 + 15 + 4 + 7), writing 42–45 minutes (13 + 10 + 9 + 3 + 3 + 1 + 3), window
19:18:46 → 21:13 (≈ 114 minutes).** The reading total is **below the
task's 120-minute floor** and this step does not claim otherwise; the continuation set a wall-clock reading cutoff of
21:08, i.e. 110 minutes after the start, and the reachable new routes were exhausted at 20:56 (the archive's own text
search would not run, every search engine on this host refused or answered a bot check, and the remaining wiki bodies
are disambiguation pages, redirect stubs or track tables). Session 6 spent its one remaining minute on the only
maker-adjacent route left and was refused. It was not a skim: **57 bodies** were opened, **368 revision wikitexts**
were fetched and compared, plus five captured Reddit pages (the two threads and three same-day states), and session 3
added the first whole-wiki census. What was **not** read is named in "Found, not read": the flipped-art thread was
read at 21:03 (S2265-56) after three earlier archive attempts, VGMdb, Discogs, MobyGames, the Tumblr devlog's HTML,
the Tuonela band interview (refused twice), the two cover images posted in the 2022 thread, and any unused-content
page (the wiki `AllPages` list has none). Whether all three covers carry the ring, and whether the centre is a
numeral or the word "volume", cannot be settled by more reading of this record — only by looking at the images,
which is idea I2265-1/-6 and was not run.

## Plain summary

Noita's three soundtrack covers really do carry a ring of the game's rune letters around the volume number, and
players read that ring as the line "from one by the mediation of one" plus "volume three" or "one" or "two" in the
middle. The reading is not anonymous after all: it was posted on the Noita subreddit on 23 March 2022 by a player
called Kuzono, who said he used the same rune key the game shows on its altars; the archived thread shows he posted
the method first and the phrase itself as comments a few hours later, hedging that he was "not too sure" about the
result. Six weeks later an unregistered wiki editor pasted the same claim onto the Emerald Tablet
page as a trivia bullet with no source, and that bullet is what most people would find today, because the two Noita
wikis show the same edit only because one copied the other. The makers never explained the rings anywhere: the
composer's interview never mentions the art, the band's only art statement is a one-line credit, and the three
Steam posts announcing the albums say nothing about a puzzle, though the game's own credit roll does not credit the
cover artists at all. So the honest answer is that this is a documented reader's reading of a real maker artefact —
with the key named, the method stated, and one word of it corrected in the comments — but there is still no
glyph-by-glyph transcription, the "ciphered" wording is the wiki's, and whether the centre is a numeral or the word
"volume" is a reader's recollection rather than a source statement (the one 2024 restatement that itemises it quotes
"volume I, or II or III", and reports that the second volume's ring is a mirror image of the other two). A census of the whole wiki afterwards put a
number on how little of the record carries the claim: the phrase occurs on exactly one page, no cover image was ever
uploaded there, and the encyclopedia article that does describe the unsolved eye puzzle never mentions the album art.

## Receipts

`results/gather_2265_20261202/`: `ET_REVISIONS_WIKIGG.tsv` (176 rows), `ET_REVISIONS_FANDOM.tsv` (94 rows),
`CLAIM_TIMELINE.json` (first edit, both archives, the 2025 restyling, the editor's four edits),
`THREAD_FIRST_STATES.json` (the post at 25 minutes, the comment chain at 20:30, the profile shell),
`ABSENCE_CHECKS.json` (the revision scans, the release-notes scan, the page inventory, the corpus and index
counts), `SESSION5_ROUTES.json` (the two timed-out archive scans, the flipped-art thread's recovery through a search render, and the one music-press body with its render caveat),
and this note's counts. Bulk pages stay under ignored `generated/gather_2265/` and are deleted after
the receipts are written (see the final message).
