# Gathering 2235 · What the makers said in their own accounts and early posts

The makers' personal record is thin and its secrecy language is about **announcements, not about
inscriptions**. Olli Harjola's own development blog survives only as a removed Blogger site whose 48 archived
posts (2009-09-18 → 2012-01-05) are a shader-and-physics diary with **zero** occurrences of secret, hidden,
easter, cipher, alphabet or glyph; his 2014 Reddit account holds **13 comments** and his 2019 one **37**; his Mastodon account did not exist before 2024-10-21. His **Twitter handle, which no earlier step had identified, is `@facepalmgames`** — his own account, not only the studio's — and its 42 readable archived tweets (2018-11-03 → 2021-03-30) contain **no** secrecy, eye, glyph, cipher or modding word (F2235-18). That record nonetheless yields one maker
statement the register did not hold, from the 2019-09-21 AMA: Harjola says modding will open "after launch
when people have found some of the game's secrets" (F2235-6), the same policy Purho stated in the same thread
in the words we already held. Purho's early blog adds a small, dated correction of register emphasis: across
141 individual Kloonigames posts (128 of them 2006–2011) the words "easter" and "egg" **never** occur, and
every use of "secret" is a pre-announcement or a licence key — his 2007 "secret project" is Crayon Physics
Deluxe itself. The best new *design* statement is not from Noita at all: a 2014-10-24 @ESAdevlog tweet says
the "very final things to make the game a cohesive whole" were "all the secrets and other content", i.e.
secrets as a last-stage layer (F2235-11). Nothing readable appeared, and nothing here was run, measured or
fitted.

Lane 1, Tier 1, gathering only. Start recorded with `date -u` at **2026-12-01 22:49:15 UTC**; the first source
was opened at 22:52, the last was screened at **00:30**, and writing ran to **00:31**. The measured
reading span is **about 98 minutes, short of the task's 120-minute floor by roughly twenty**, and the shortfall
is stated rather than padded (the @ESAdevlog sweep itself consumed most of the middle: two paced processes,
50 minutes for 937 captures plus a 24-minute retry pass). No Eye input, no glyph work, no measurement, no fit,
no cipher trial. The private Finnish fixture and every historical answer artifact were not read or searched.

## Stage 0 — bookkeeping

| Check | Result |
| --- | --- |
| Clock | `2026-12-01 22:49:15` UTC. |
| Clone state | `main` at `3580313a4`; `git status -sb` empty; `git rev-list --left-right --count origin/main...HEAD` = `0 0`. |
| Pending rows | `notes/pending/` holds `step2233_IDEAS_ROWS.md` and `step2234_IDEAS_ROWS.md`. Both left untouched; **nothing folded**. |
| BOOST | Absent. |
| Shortlist | [GATHER_SHORTLIST](../GATHER_SHORTLIST.md) refreshed at the end of this step; 2233's and 2234's rows were not touched. |

## Stage 1 — Harjola's own channels

**The personal blog exists and is removed.** `harjola.com`, `www.harjola.com`, `olliharjola.com`,
`hillokon.com`, `harjola.net` and `olli.harjola.fi` do not resolve (DNS/connection failure,
read 2026-12-01). What survives is the studio's first weblog on Blogger: `facepalmgames.blogspot.com`, whose
live address returns "Blog has been removed". Its Wayback CDX holds **73 capture rows**, of which **67** are
post or month-archive URLs; **64** were readable (48 individual post pages and 16 month archives), the other
three returning error pages. The 38 individually dated posts run **2009-09-18 → 2012-01-05**. A word-bounded
scan of all 64 pages finds **0** occurrences of `secret`, `hidden`, `easter`, `cipher`, `alphabet`, `glyph` or
`riddle`; the only `lore` strings are inside "explore". The blog is a rendering diary: fog, depth of field,
ragdoll IK, post-processing, level editor, VRAM.

**Two dated statements are still in it.** The 2010-01-07 "IGF feedback" post publishes a competition judge's
criticism uncut, with the author's own inline notes. He judges his own spoiler risk in a way that is about a
prototype, not a shipped secret, and he withholds an unproven design idea in the same breath (F2235-2,
F2235-3). The same post's list of unglamorous work includes "modding support" — the earliest maker mention of
modding in this record, six years before ESA and nine before Noita (F2235-3).

**The 2013 studio blog adds no hidden-content account.** `facepalmgames.com`'s WordPress-era blog has four
captured 2013 posts (a "?!" screenshot, "Marching squares", promo artwork, and the release-week trailer); its
one long essay is a **guest** post by the narrative designer Tom Jubert about deriving a controlling idea from
mechanics, not a maker account of a secret ending. The Swapper's two final choices are documented by players
and by the game's own Wikipedia plot summary; the register already holds the Steam "Hidden Cipher Texts"
thread and the official FAQ. **No maker statement in this material calls any Swapper content hidden, secret or
an Easter egg** (F2235-4).

**His social accounts.** The 2014-08-06 r/IAmA introduces "Olli Harjola (hillokon)", which identifies his
Reddit account. Arctic Shift returns **13 comments, all from 2014, and no posts**. Mastodon
`@olli_harjola@mastodon.gamedev.place` was **created 2024-10-21** and holds **95 statuses, 2024-11-21 →
2026-12-01** — so there is no earlier Mastodon record to read, and the 72 statuses counted in the October pass
are 76% of the account. He has **no public GitHub** under `hillokon`, `olli-harjola`, `oharjola` or `harjola`
(API 404s). Two Mastodon posts touch the puzzle world: 2024-11-29 says his filter-bank synth "was used for the
music in some secret areas in Noita", and 2026-12-01 is a satire of AI-lab safety language that promises "a
sprawling post-game meta puzzle (ARG)" (F2235-9).

## Stage 2 — the archived @ESAdevlog timeline

The Wayback CDX for `twitter.com/ESAdevlog/status*` holds **1,483 capture rows**. Collapsed to unique tweet
URLs and filtered to those with at least one **200** capture, **937** remain. All 937 were swept in tweet-ID
order — earliest **2014-10**, latest **2023-03** — by two paced processes at about one request a second, with
one full retry pass over connection failures. **806** answered 200 and **778** carried the tweet text itself
(in the page title or `og:description`); the other 159 are redirects, Wayback shells, rate-limit pages or
connection failures and are counted as non-bodies, not as negative evidence.

The corpus is skewed late: 2014 (1), 2015 (3), 2016 (2), 2017 (5), 2018 (8), **2019 (58), 2020 (409), 2021
(234), 2022 (210), 2023 (7)**. That is a property of the crawl, not of the account: by 2020 @ESAdevlog had
become Teikari's paper-puzzle feed, and 57 of the readable bodies are paper-puzzle announcements.

Screening for `secret`, `hidden`, `eye(s)`, `glyph`, `cipher`, `alphabet`, `riddle`, `devlog`, `puzzle` gives
**63** hits: 57 are the word "puzzle", six are secrecy-shaped. All six were read in full: 2015-06-26 "Join if
you wanna see SECRET PROJECT STUFF!!" (a stream invitation for an unannounced project); 2020-04 a reply about
"abstract block-pu[zzle]" games; 2021-04 a joke reply "I can't believe you're trying to get your hands into
secret knowledge in such a blatant way!!"; 2022-04 "very beautiful to my eye in themselves" (the word *eye*
about in-progress pixel art); 2022-07 a retweet about a game jam; and 2022-08 a remark that a manual's "secret
tricks" list "ends with 'there are others, figure them out yourself'". **None mentions the eyes, a glyph
alphabet, a cipher or a hidden language, and only four tweets in the whole archive mention Noita at all**
(a roguelike_con talk announcement, its slides, and "Back to Noita!") — all promotion.

**Correction to 2225.** The account *was* captured as a profile, not only as single tweets: `twitter.com/
ESAdevlog` has 200 captures from **2014-12-14** onward. Three profile captures (2014-12-14, 2016-08-18,
2019-09-01) were read; each carries the bio and about a dozen recent tweets, and the 2014 one preserves the
2014-10-24 tweet quoted as F2235-11. The 2014 bio reads "ESA is a 2D adventure platformer currently under
development"; the 2019 one, "Developer of Baba Is You & ESA."

## Stage 3 — the makers' public Reddit histories

Pulled through the Arctic Shift archive API, one paced process at a time, year windows 2008–2026, every
record saved locally and screened with word boundaries for `secret`, `hidden`, `eye(s)`, `glyph`, `cipher`,
`alphabet`, `puzzle`, `lore`, `mod`, `mods`, `modding`, `workshop`, `easter`, `encode`, `decode`, `symbol`.

| Account | Who | Comments | Posts | Hits screened | First → last |
| --- | --- | --- | --- | --- | --- |
| `gummikana` | Petri Purho | 282 | 464 | 17 | 2009-01-10 → 2026-03-29 |
| `NollaOlli` | Olli Harjola | 37 | 0 | 5 | 2019-09-21 → 2019-09-22 |
| `Hempuli` | Arvi Teikari | 297 | 3 | 46 | 2014-11-14 → 2022-08-27 |
| `hillokon` | Olli Harjola (2014) | 13 | 0 | 0 | 2014-02-21 → 2014-08-06 |

Every hit was read in context. They are: the three 2019-09-21 modding answers in one AMA thread (Purho twice,
Harjola once), Harjola's easter-egg spell answer and his "hidden … TODO list" joke, a Teikari reply about how
modders will "figure out ways", and forty Baba Is You AMA answers where the keyword is only "puzzle". The two
new dated maker statements are Harjola's (F2235-6, F2235-7).

**The four named windows.** 2019-09 is the AMA month: 84 Purho records (73 comments, all with text, and 11
link posts, all read), 37 Harjola records (all read), 35 Teikari records (all read). 2020-10 is the 1.0 launch month:
25 Purho records, read in full — four substantive comments (engine name, Early Access length, a Cyberpunk
link, a physics joke) and no secrecy statement. **2024-04 and 2025-01 return zero records for all four
accounts**; that is an archive result, not proof of silence: Purho's last indexed item is 2026-03-29 and
Teikari's is 2022-08-27, so the archive is thin at the recent end (F2235-10).

## Stage 4 — Purho's early posts

The Kloonigames blog has no sitemap and its date archives render empty; the post list was therefore taken
from the Wayback CDX (`kloonigames.com/blog/*`, **1,542** captured URLs, **142** post-shaped URLs), cleaned to
**141** and fetched from the live site. **139** carry a visible date: 2006 (12), 2007 (43), 2008 (36), 2009
(24), 2010 (11), 2011 (2), 2012 (2), 2017 (2), 2019 (1), 2023 (4), 2024 (2). The 2006–2011 slice is **128
posts**, i.e. the individual release posts the earlier step left unread.

Word-bounded counts over the whole 141-post corpus: **`easter` 0, `egg` 0**, `secret`/`Secret` 5, `mystery` 2,
`hidden` 1, `puzzle` 5. Every "secret" is an announcement or a licence artefact: the 2007-10-12 Crayon
Physics announcement ("The secret project that I've been working on for a little while is called Crayon
Physics Deluxe"), the 2008-11-10 pre-order page ("a super secret key"), the 2006-09-15 "secret tools" post
releasing his time logger, and 2017's "very secret game" with Harjola and Teikari. The single "hidden" is the
2007-08-21 season overview's joke that "actually there's one hidden extra game" among the twelve he listed.
**No Crayon Physics Deluxe Easter-egg or secret-design statement exists in the individual posts**, which
agrees with the earlier finding that its only "secret" is the licence key (F2235-12, F2235-13).

## Stage 5 — lane 1's not-yet-visited list

| Route | Outcome |
| --- | --- |
| Four pre-1.0 podcast parts (*The Secret Lives of Games*, 2020-04 → 2020-05) | **Closed for text.** The five episode pages carry no transcript; the show's own libsyn feed holds **281 items and 0 `podcast:transcript` tags**; the episodes are audio files. No audio was downloaded and no transcription service was used. |
| Museum interview past 23:24 (Finnish, 1 h 56 min) | **No new translation.** The public wiki that linked the partial translation still labels it "Partial translation available"; the cut remains at 23:24. |
| EDGE, April 2018 print feature | **No free route.** Pocketmags sells the back issue (£4.99, account required); PressReader serves a login wall. Not read. |
| *Going Rogue* podcast, Noita episode (met during the search) | Transcript **is** public (95,627 bytes, `ScottBurger/going_rogue_podcast`). Read in full: **no maker appears** — the makers' names occur once, in a host's aside about interview questions. Dated negative. |

## Stage 7 — second sitting: Harjola's handle, his dead domains, and the founding baseline

The first sitting (98 minutes) left three routes unopened that its own "Found, not read" list did not name. They
are closed here.

**His personal domains have no archive at all.** The first sitting tested live DNS for `harjola.com`,
`olliharjola.com`, `harjola.net`, `hillokon.com` and `olli.harjola.fi` and got no resolution. That is a weak
negative, because a site can die without its DNS disappearing only if the archive kept it. The Wayback CDX
`matchType=domain` query returns **0 capture rows** for both `harjola.com` and `hillokon.com` — not one page, ever.
So the 2009–2012 Blogger blog (S2235-1) is the whole of his personal web writing that survives, and the live-DNS
failure is now backed by an archive-level zero (F2235-17).

**His Twitter handle is `@facepalmgames`, and it is his own account.** The CDX prefix query for
`twitter.com/facepalmgames` returns **74 rows, 54 with status 200**, collapsing to **43 unique status URLs**; 42
carry tweet text. The 2016-10-20 profile capture settles whose account it is: "Olli Harjola (@facepalmgames). An
indie game developer whatever it means. Co-creator of The Swapper. Finland." The 2013 capture is a bare **301**
redirect, so The Swapper's launch year has no archived tweets — the one window where a maker account of a "hidden
narrative" would have been most likely, and it is empty for archive reasons, not for silence. Word-bounded
screening of all 42 bodies for `secret|hidden|easter|eye(s)|glyph|cipher|alphabet|puzzle|lore|riddle|symbol|mod|
mods|modding|workshop|encode|decode|text` gives **0 hits**. The bodies are a 2018–2021 working diary: the Noita
Early Access announcement and launch, IGF congratulations, an immediate-mode-GUI experiment, eurorack builds, a
band gig, and the studio break-in joke. The nearest thing to a statement about what players will find is the
launch tweet's "Can't wait to see what kind of unplanned things people find among the emergent chaos!" — *emergent*,
not *hidden* (F2235-18).

**The founding press release is a baseline for the team's "secret" word.** Nolla's 2017-07-13 announcement
introduces the three makers. Two of the three blurbs use "secret", both as self-deprecation: Purho's board games
are "a secret" the reader is asked to keep, and Harjola "sometimes goes to game jams to fix bugs on his new,
secret programming language while he should be making games". At the moment the studio is founded and Noita is
public, the word means *side project* for two of the three makers (F2235-19). It is the same referent the 2006–2011
Kloonigames posts use (F2235-12).

**TIGSource hosts no maker devlog.** A search-engine rendering of the Kloonigames 2007-06 month archive carries the
line "The game was also featured on TIGSource, Binary Joy and on Mooktown" — i.e. TIGSource *covered* Crayon
Physics rather than hosting its development. The live month-archive page now renders empty (317 bytes, as the
first sitting found for all date archives), so that line is quoted from the index snippet and not from a page this
step could read; it is flagged accordingly. No thread authored by Purho or Harjola was located. The forum indexes
threads by numeric topic id with no author index, so this is a **bounded search negative, not a certified one**,
and it is recorded as such rather than as evidence (F2235-20).

## Sources

| ID | Body and scope actually read |
| --- | --- |
| S2235-1 | Harjola / Facepalm Games, **removed Blogger blog** `facepalmgames.blogspot.com`: Wayback CDX (73 rows) → 67 post and archive URLs → **64 readable pages** (48 post pages, 16 month archives), 2009-09-18 → 2012-01-05. Read 2026-12-01, 22:52–23:04 UTC. |
| S2235-2 | `facepalmgames.com` live site: [home](https://facepalmgames.com/), [presskit](https://facepalmgames.com/press/), [The Swapper](https://facepalmgames.com/the-swapper/), [press sheet](https://facepalmgames.com/press/sheet.php?p=the_swapper). |
| S2235-3 | `facepalmgames.com` 2013 WordPress posts via Wayback: [month index 2013-03](https://web.archive.org/web/2014id_/http://facepalmgames.com/2013/03/), [2013-04](https://web.archive.org/web/2014id_/http://facepalmgames.com/2013/04/), [2013-05](https://web.archive.org/web/2014id_/http://facepalmgames.com/2013/05/), [`?!`](https://web.archive.org/web/2013id_/http://facepalmgames.com/2013/03/498/), [artwork](https://web.archive.org/web/2013id_/http://facepalmgames.com/2013/05/the-swapper-artwork/), [Jubert guest essay](https://web.archive.org/web/2013id_/http://facepalmgames.com/2013/05/designing-narrative-to-fit-the-gameplay-part-1-controlling-idea/). |
| S2235-4 | r/IAmA 2014-08-06, ["Hi Reddit, we are Curve Studios … and Facepalm Games"](https://www.reddit.com/r/IAmA/comments/2css7o/), for the account identification "Olli Harjola (hillokon)". |
| S2235-5 | Arctic Shift archive API, `comments/search` and `posts/search` by author, year windows 2008–2026, `sort=asc`, `limit=100`, paced: **`gummikana` 282 comments + 464 posts; `NollaOlli` 37 + 0; `Hempuli` 297 + 3; `hillokon` 13 + 0**, 2026-12-01 23:06–23:12 UTC. |
| S2235-6 | Mastodon `@olli_harjola@mastodon.gamedev.place`: account lookup (created 2024-10-21, 95 statuses) and the public statuses API, **95 statuses, 2024-11-21 → 2026-12-01**. |
| S2235-7 | Wayback CDX for `twitter.com/ESAdevlog/status*`: **1,483 capture rows**, **937 unique status URLs with a 200 capture**; sweep results below. |
| S2235-8 | ▲ Wayback **profile** captures of `twitter.com/ESAdevlog` at 2014-12-14, 2016-08-18 and 2019-09-01: bio text and 13 parsed recent tweets per capture (2×13 distinct), read 23:20–23:21 UTC. This corrects 2225's "no profile capture at all". |
| S2235-9 | Kloonigames: Wayback CDX `kloonigames.com/blog/*` (1,542 captured URLs), **141** post URLs fetched live; 139 dated. Screened for `secret`, `hidden`, `easter`, `egg`, `mystery`, `puzzle`. |
| S2235-10 | ▲/new *The Secret Lives of Games*: five episode pages, and the show's libsyn RSS (`feeds.libsyn.com/130245/rss`, 281 items, **0** `podcast:transcript` tags). |
| S2235-11 | Noita wiki.gg, ["Noita - The Long Journey of a Game Idea"](https://noita.wiki.gg/wiki/Noita_-_The_Long_Journey_of_a_Game_Idea) and ["Official Interviews and Videos"](https://noita.wiki.gg/wiki/Official_Interviews_and_Videos): the interview entry still reads "NOTE: Partial translation available". |
| S2235-12 | EDGE April 2018: [Pocketmags back issue](https://pocketmags.com/edge-magazine/april-2018) (£4.99, login) and [PressReader](https://www.pressreader.com/australia/edge/20180426/281535111583242) (login wall). |
| S2235-13 | *Going Rogue* podcast Noita transcript, `raw.githubusercontent.com/ScottBurger/going_rogue_podcast/master/docs/transcripts/noita.txt`, 95,627 bytes, read and screened. |
| S2235-14 | ▲ Wayback CDX `matchType=domain` for `harjola.com` and `hillokon.com`: **0 capture rows each**. Read 2026-12-02 00:34 UTC. |
| S2235-15 | ▲ `@facepalmgames` on Twitter/X: Wayback CDX prefix query (74 rows, 54 status-200, **43 unique status URLs**), 42 bodies fetched through `web.archive.org/web/<ts>id_/` at one request a second, plus the 2016-10-20 profile capture for the bio. Swept 00:37 → 00:40 UTC. |
| S2235-16 | ▲ Nolla Games press release, "Crayon Physics Deluxe, The Swapper, Environmental Station Alpha developers announce a new studio", 2017-07-13, <https://nollagames.com/press/releases/20170713.html> (10,149 bytes), read in full. |
| S2235-17 | TIGSource: search-engine rendering of <https://www.kloonigames.com/blog/2007/06> and a direct fetch of that page and 2007-07/08 (317 bytes each, empty). No maker-authored devlog located. |

## Information

| ID | Source, date and short exact quote | What it establishes, and its limit |
| --- | --- | --- |
| F2235-1 | S2235-1: 64 readable pages (48 posts, 16 archives), 38 individually dated, 2009-09-18 → 2012-01-05; **0** occurrences of secret/hidden/easter/cipher/alphabet/glyph/riddle. | **Dated negative for Harjola's personal blog.** His own dev diary is a rendering log; it never discusses hidden content, text, alphabets or the idea of a cipher. The three unreadable captures are Wayback error pages, not bodies. |
| F2235-2 | S2235-1, 2010-01-07: "There are some sentences that could be considered spoilers but they mostly don't really matter as they are all about a prototype/early beta." | The earliest dateable Harjola statement about spoilers. He reasons about spoiler *harm* by audience state (prototype vs release), not about secrecy as a design value — six years before Noita's hiding policy. |
| F2235-3 | S2235-1, 2010-01-07: "I've just mostly been doing boring stuff (like data validation, modding support, level editor, polishing)" and, in his inline reply to a judge, "I'm not gonna reveal those until I've made sure they actually work." | Two facts: he was building **modding support for The Swapper in January 2010** (earliest maker modding mention in this record), and he withholds unproven design from the public by default. The withholding is about credibility, not about protecting a puzzle. |
| F2235-4 | S2235-2, S2235-3: presskit ("The Swapper … a game of exploration of a very personal nature"), Swapper page (credits, system requirements, reviews), four 2013 posts including Jubert's guest essay. | **Dated negative for Facepalm's own Swapper material.** No maker text calls any Swapper content hidden, a secret ending, or an Easter egg; the two-ending choice is described externally (Wikipedia plot summary), not by the makers. The register's Steam "Hidden Cipher Texts" thread remains the only place the word "cipher" attaches to Swapper, and it is player speculation. |
| F2235-5 | S2235-9: 141 Kloonigames posts, 128 of them 2006–2011; `easter` 0, `egg` 0, `secret` 5, `mystery` 2, `hidden` 1, `puzzle` 5. | **Dated negative with counts for the ~150 individual release posts** the earlier step skipped. The Crayon Physics Deluxe era contains no Easter-egg design talk at all; the earlier finding that the game's only "secret" is a licence key is now supported post by post. |
| F2235-6 | S2235-5, Harjola, `NollaOlli`, 2019-09-21: "We'll open modding support after launch when people have found some of the game's secrets. After that there's nothing stopping you from making custom dungeons/enemies/spells/etc." | **New dated maker statement, and the best of this step.** The second developer states the same gate as Purho in the same thread ([F2232-37](GATHER_2232.md#information) holds Purho's wording) and adds the trigger condition: modding opens when players *have found some of the secrets*. It is a policy about what players may see, keyed to discovery, and it names no eye. |
| F2235-7 | S2235-5, Harjola, 2019-09-21: "I added some 'baba is you spells' that could be used with the magic wands. >!Those spells will probably appear as an easter egg somewhere in the game.!<" | A maker announcing an Easter egg *in advance*, with spoiler markup — the opposite of hiding. It establishes that "easter egg" in this team's vocabulary means a cross-game in-joke, not the panels. |
| F2235-8 | S2235-5, Harjola, 2019-09-22: "There's a swapper spell hidden somewhere in the depths of my TODO list." | The word "hidden" used by the maker as a joke about unimplemented work. Together with F2235-7 it shows the register words (hidden, easter egg, secret) circulating in his own voice with non-cipher referents. |
| F2235-9 | S2235-6: account created 2024-10-21; 95 statuses 2024-11-21 → 2026-12-01; 2024-11-29 "It was used for the music in some secret areas in Noita"; 2026-12-01 "a sprawling post-game meta puzzle (ARG)". | **Dated negative for "earlier posts": there are none**, because the account did not exist. His only Noita-secrecy remark on Mastodon is about which areas got music; the 2026 line is satire of AI safety releases, not a puzzle claim. |
| F2235-10 | S2235-5: `gummikana` 282 comments + 464 posts (2009-01-10 → 2026-03-29); `Hempuli` 297 + 3 (2014-11-14 → 2022-08-27); `NollaOlli` 37 (2019-09-21/22 only); `hillokon` 13 (2014 only). Windows: 2019-09 = 84/37/35 (all read); 2020-10 = 25 (all read); 2024-04 and 2025-01 = 0. | The counts the task asked for, with their limit: the archive thins at the recent end, so the two empty windows are an archive result. Read in full at the named windows; every keyword hit read with context. |
| F2235-11 | S2235-8, @ESAdevlog profile capture 2014-12-14, tweet 525647263360876544, "6:57 AM - 24 Oct 2014": "Hey nice, added the very final things to make the game a cohesive whole. Like, all the secrets and other content is now accessible and works". | **The clearest maker statement about how secrets enter a finished game** in this record: as the last layer, made "accessible" once the whole coheres. It is Teikari on ESA in 2014, not Noita, and it says nothing about encoding. |
| F2235-12 | S2235-9: 2007-10-12 "The secret project that I've been working on for a little while is called Crayon Physics Deluxe"; 2008-11-10 "a super secret key"; 2006-09-15 "secret tools"; 2017-07-13 "a very secret game". | Purho's "secret" vocabulary is **announcement management and commerce**, at four dated points across eleven years. None refers to content hidden inside a game. |
| F2235-13 | S2235-9, 2007-08-21: "So that's all the games I got done in a year (actually there's one hidden extra game)." | The corpus's single "hidden": a counting joke about a thirteenth game, not hidden content in a game. It is the closest thing to a "hidden content" remark in eleven years of Purho's blog. |
| F2235-14 | S2235-10, S2235-11, S2235-12, S2235-13: RSS 281 items / 0 transcript tags; two free routes to EDGE both paywalled; the museum translation still labelled partial; *Going Rogue* transcript has one maker-name mention and no maker speech. | **Four dated negatives closing lane 1's remaining list**, so no route is silently skipped. The podcast route is closed for text, not merely unread. |
| F2235-15 | S2235-9 + S2235-1 + S2235-6: "already covered" check against [IDEAS](../IDEAS.md), [DEV_STATEMENTS](../DEV_STATEMENTS.md) and the gather notes. | Three items met here are **already held** and are not counted as new: Harjola's "It's a bit of a mystery thing, so we don't wanna spoil it too much" ([F2207-10](../IDEAS.md)), Purho's modding quote ([F2232-37](GATHER_2232.md#information)), and Harjola's "probably some secrets both above and below ground" ([DEV_STATEMENTS](../DEV_STATEMENTS.md)). |
| F2235-16 | S2235-7: 1,483 capture rows → **937** unique status URLs with a 200 capture; **806** answered 200 on the sweep, **778** carried tweet text; **63** keyword hits (57 = "puzzle", 6 secrecy-shaped, all read); **4** Noita mentions, all promotion. | The inventory the task asked for. The account is not a Noita channel at all: between 2020 and 2023 it is a paper-puzzle feed, and in eleven years of captured tweets it never mentions the eyes, a glyph alphabet, a cipher or a hidden language. Limit: 159 captures returned no body (redirects, shells, connection failures), so the negative is bounded by the archive's HTML, not by the account's whole life. |
| F2235-17 | S2235-14: `harjola.com` and `hillokon.com` return **0** Wayback captures under a domain-wide query. | **Dated negative, upgraded.** The first sitting's DNS failure could have meant a live-but-unindexed site; an archive-wide zero means no page under either domain was ever captured. Harjola's surviving personal web writing is the 2009–2012 Blogger blog (F2235-1) and nothing else. |
| F2235-18 | S2235-15: 43 unique `@facepalmgames` status URLs, **42 readable bodies**, 2018-11-03 → 2021-03-30, **0 keyword hits**; 2016-10-20 bio "Olli Harjola (@facepalmgames). An indie game developer whatever it means. Co-creator of The Swapper. Finland." | **The handle no earlier step had, and a dated negative for it.** The account is his own, not only the studio's, so the personal short-form record is now closed rather than unknown. Its only remark about what players would find is the 2019-09-24 launch tweet: "Can't wait to see what kind of unplanned things people find among the emergent chaos!" — *unplanned and emergent*, which is the opposite of a designed inscription. Limit: the 2013 capture is a 301, so The Swapper's launch year is unarchived. |
| F2235-19 | S2235-16, 2017-07-13: Purho "has also made a bunch of board games, but he hasn't told about it to anyone. So please keep it a secret"; Harjola "sometimes goes to game jams to fix bugs on his new, secret programming language while he should be making games". | A **founding-day baseline** for the team's word. At the moment the studio is announced and Noita is public, two of the three makers use "secret" for a side project. Same referent as the 2006–2011 blog (F2235-12): the word is a joke about private work, never a claim about hidden game content. |
| F2235-20 | S2235-17: no maker-authored TIGSource devlog located; the only TIGSource mention found is an index snippet of the Kloonigames 2007-06 archive saying the game "was also featured on TIGSource"; the live archive page renders empty. | **Bounded negative, explicitly not certified.** The forum has no author index and the month archives are empty, so "no maker devlog exists" cannot be asserted — only that none was located. Recorded so a later step does not re-spend time here without a new route (a forum-side search or a full thread crawl). |

## Ideas

| ID | Basis | Idea | Rough cost |
| --- | --- | --- | --- |
| I2235-1 | F2235-6, F2232-37 | **Date the modding gate against the eye disclosures.** Both makers tie modding to "the secrets" being out. Build a two-column timeline: the modding/Lua API's public dates (release notes, 2019-12 → 2020) against every community claim of an eye reading (2020-10 → 2026). If the API predates any claimed eye solution, then "the secrets" in 2019 cannot have meant the eyes, and the phrase must refer to a secret the makers expected found within months. Predicts a clean ordering, not a plaintext. | ~1.5 h, release notes and the community record only. |
| I2235-2 | F2235-11 | **"Last layer" test.** If secrets were added as the final content pass ("very final things … all the secrets"), then in the 2020 build record the panel assets should date later than the systems they sit on. Test against the dated branch/version table: find the earliest build whose release note adds an area that could carry them, and check whether any dated public asset list changes after it. This can bound *when* the panels could have entered, even without opening the depot. | ~2 h, public build records only. |
| I2235-3 | F2235-2, F2235-3 | **Harjola's spoiler calculus.** He judged spoilers by audience state in 2010 and withheld unproven design. Test whether Noita's own communication matches that rule: every pre-1.0 maker statement about a secret should either name the secret by category only, or be withheld until it works. A tally of the 2019–2020 makers' "we can't say" replies against released features would show whether the eyes were being withheld as *unproven* rather than *secret*. | ~2 h, AMA and devlog text only. |
| I2235-4 | F2235-7, F2235-8 | **Vocabulary map.** His words for hidden things are "easter egg" (cross-game joke) and "hidden … TODO list" (unbuilt). Test whether either referent ever attaches to the panels in the whole maker record; a clean zero would let future readings treat "easter egg" mentions as noise. Cheap screening rule, no glyph work. | ~1 h, text only. |
| I2235-5 | F2235-5, F2235-13 | **The thirteenth game.** The 2007 overview jokes about "one hidden extra game". Check whether a thirteenth 2007 Kloonigames release exists publicly (jam build, lost download). It is a maker-register curiosity, not an Eye lead, and should be run only if it costs minutes. | ~20 min. |
| I2235-6 | F2235-18 | **Split the voice before screening.** `@facepalmgames` carries both first-person ("I rarely use twitter") and studio-voice ("our roguelike") tweets, and the register already holds the studio voice. Re-classify the 42 saved bodies as I/we and re-run the secrecy screen on the first-person subset alone. Predicts zero first-person secrecy statements about Noita's content, which would let future sweeps treat the studio account as already covered. | ~30 min, bodies already saved. |
| I2235-7 | F2235-19, F2235-6 | **Founding baseline against the AMA.** The 2017 announcement describes each maker by prior work and uses "secret" only for side projects; the 2019 AMA is the first place "secrets" means the shipped game. Test the two-year gap: list every maker use of a content-secrecy word between 2017-07 and 2020-10 and check whether any predates the AMA. Predicts the AMA is the first, which would date the vocabulary shift rather than the puzzle. | ~1 h, text only. |

## Five-line summary

The makers' own writing is short and mostly technical, and it never discusses the eyes. Reading Harjola's
removed 2009–2012 development blog, his Twitter account (which turned out to be `@facepalmgames`, 42 archived
tweets), his 2014 and 2019 Reddit answers, his 2024–2026 Mastodon, Purho's 141 early Kloonigames posts and the
archived @ESAdevlog tweets turned up no cipher, alphabet or hidden-text statement, and no readable anything. The
one new policy sentence is Harjola's: modding would open "after launch when people have found some of the game's
secrets", and the best design remark is older and about another game — in 2014 Teikari said the "very final
things" were "all the secrets and other content". Every surviving personal domain of Harjola's is empty in the
archive, and at the studio's 2017 founding two of the three makers still used "secret" only to mean a side
project. Next is to date the modding gate against the public eye-solution claims, which the two 2019 quotes make
a one-hour check.

## Found, not read

- **The donated HTML development log** (museum drive, May 2021) — no public copy, unchanged.
- **The 75 title-only Noita devlog posts** — still no Wayback capture; unchanged.
- **The museum interview's 93 unread minutes** (Finnish, 23:24 → 1:56:00) — no new translation appeared.
- **EDGE April 2018 print feature** — paywalled at both routes tried.
- **The pre-1.0 podcast audio** — five parts are audio-only and no transcript exists; not downloaded.
- **@ESAdevlog captures that returned redirects or error pages** — not bodies; counted, not read.
- **`@facepalmgames` in 2013** — the only capture of that year is a 301 redirect, so The Swapper's launch-year
  tweets are unarchived. A link to a Twitter-archive dataset would be needed; none was sought.
- **`@facepalmgames` profile captures of 2019-10-14, 2022-05-16 and 2023-10-04** — the 2019 page is a 12 KB shell
  and the 2022 fetch was rate-limited (HTTP 429); not read, and no bio change is claimed.
- **TIGSource threads by the makers** — no author index; a full crawl was not attempted.

## Timing and scope

Measured with `date -u` at every stage boundary (see [CHECKPOINTS.md](../../results/gather_2235_20261201/CHECKPOINTS.md)).
Start **22:49:15**. Stage 1 (domains, Facepalm site, Blogger CDX and 67 capture fetches, the 2010 and 2013
readings) **22:52 → 23:06**; Stage 3 pulls **23:06 → 23:12**, screening and window reading **23:12 → 23:19**;
Stage 4 (Kloonigames CDX and 141 live posts) **23:12 → 23:16**; Stage 5 (podcast pages, RSS, wiki, EDGE,
Going Rogue) **23:19 → 23:26**; Stage 2 sweep **23:10 → 00:28** including the retry pass, with screening and
context reading **00:28 → 00:30**; note, receipts and ledger **00:30 → 00:31**. The second sitting opened at
**00:33** and ran to **00:44**: CDX for the two dead domains and five Twitter handles **00:34 → 00:36**,
the 43-status `@facepalmgames` sweep **00:37 → 00:40**, the Nolla 2017 release and TIGSource checks **00:41 →
00:43**, note and receipts from **00:43**. Net reading span across both sittings **≈ 108 minutes** (98 in the
first, about 10 in the second) inside a **115-minute** elapsed span, so the task's 120-minute floor is missed by
roughly twelve and that is stated rather than padded. No test, measurement,
solver, gate or long job was run; the eyes' data was not read. All scratch stayed inside the ignored
`results/gather_2235_20261201/generated/`.
