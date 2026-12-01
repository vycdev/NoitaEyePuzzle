# Developer statements about the Eyes

Updated 2026-11-30. This is a source register.
Spoken quotations below were checked against public automatic captions and
their surrounding context; audio was not independently checked. Recording,
publication and inferred event dates are distinguished. Coverage is incomplete.

**Helsinki lecture date:** Olli Sinerma's [course blog](https://pelikurssi2014.blogspot.com/2014/08/luennot-tulevat-tanne-kuhan-ne-on.html) lists Olli Harjola and Johannes Vuorinen in lecture IV. The [autumn 2014 university schedule](https://archive.cs.helsinki.fi/www-edit.cs.helsinki.fi/opinnot/syksy14opetus.html) makes September 25 the likely slot, assuming the published weekly sequence held. Tuomas Honkala's article describes their talks in that order and refers to September 2014 in its body, despite the page's January 20, 2014 header. His account of the discarded *Swapper* puzzles remains a reporter's account. [Step 2156 date check](gather/GATHER_2156.md#information)

**October16 supplied-video access:** the complete automatic captions of
[FuryForged's video](https://www.youtube.com/watch?v=RI9DDwTVcBI) are now read,
including the previously documented developer clips. Public page metadata
dates publication July14,2026 at17:23:43UTC. The alleged promotional glyph GIF
at28:41--48 remains uncorroborated: the original developer post/date was not
located. It adds no verified Eye key or authorship. [Access/locators/limits](FURY_VIDEO_ACCESS_20261016.md).
The user cannot access the original Discord comments; that gap stays unresolved.

**October16 historical localization lookup111:** Nolla's
[October16,2020 hotfix](https://nollagames.itch.io/noita/devlog/187588/hotfixes-oct-16-2020)
says "MODDING: Restored common.csv and common_dev.csv stuff". The displayed
version41 file is dated20:58UTC. This is primary evidence about localization
availability near launch, not an Eye cipher comment. The cached October15
executables separately name data/translations/common_new.csv; historical text
has not been obtained. [Exact sources, counts and limits](HISTORICAL_LOCALIZATION_LOOKUP_20261016.md).

**October16 visual follow-up90:** the loaded28:42 frame of the supplied video
shows a community rune-translation collage with an A--Z legend, not a visible
five-direction Eye known-plaintext example. No original giveaway post/date
or link appears there or in the description. The original GIF remains
unlocated; this visual observation adds no authenticated developer key/rule.
[Method and narrow scope](GIVEAWAY_VISUAL_SOURCE_20261016.md).

**November 2021 museum coverage locator:** The Finnish Museum of Games’ [creator interview recording](https://www.youtube.com/watch?v=-g7ecK9L7_c) describes its November 21, 2021 event and names Annakaisa Kultima, Arvi Teikari, Olli Harjola and Antti Tiihonen; the recording was published December 9. A [November 15 programme announcement](https://www.v2.fi/uutiset/pelit/35068/Suomen-pelimuseossa-sunnuntaina-Noita-paiva--luvassa-mm-pelintekijoita-pelimusiiikkia-ja-pikapelausta/) listed Petri Purho too, but a planned roster is not proof of attendance. The museum’s separate [mini-documentary](https://www.youtube.com/watch?v=WFKgUGQiuM8) was published November 9 and identifies Teikari, Harjola and Purho. These are locators for official coverage, not new verified Eye statements. [Step 2153](gather/GATHER_2153.md), [step 2204](gather/GATHER_2204.md).

## October 10 steering: programmer construction examples

Primary implementation examples give concrete vocabulary, but the checked
sources do not establish a preferred Eye cipher or individually assign the
Eyes/Cauldron to Purho or Harjola. These are recovered existing receipts,
not newly discovered code or accounts of solved Noita secrets.

| Source | Date / attribution | Observed construction and limit |
| --- | --- | --- |
| [Purho checksum](https://github.com/gummikana/poro/blob/f9bb870f01afc866dddc217f95c5b96a54e1cc86/source/utils/checksum/cchecksum.cpp), [header](https://github.com/gummikana/poro/blob/f9bb870f01afc866dddc217f95c5b96a54e1cc86/source/utils/checksum/cchecksum.h) | Petri Purho; [introducing commit](https://github.com/gummikana/poro/commit/f9bb870f01afc866dddc217f95c5b96a54e1cc86), 2011-10-11 16:43:38 UTC. | Mutable integer cells, squared-byte updates and a data-dependent cyclic pointer. Default nonempty output has 32 characters drawn from 94 ASCII values, rather than an 83-symbol reversible stream. No Eye interface or key selector. |
| [MemoBinTester](https://github.com/gummikana/MemoBinTester/blob/f0b8570541acefd1038e33fee57b3a3ec5d8187f/source/main.cpp) | Purho's public implementation; recorded commit day 2015-06-06, clock/timezone unverified here. | Samples three cyclic red/black bits from a 52-card deck; searches offsets giving eight distinct values over eight positions. Concrete card/offset construction, not an Eye decoder. |
| [CombinatorialsAbstractGame](https://github.com/gummikana/CombinatorialsAbstractGame/blob/f9efeee5380e44dc329dd3161fbb7ad1e2e160d6/run_me.py) | Purho's public implementation; recorded commit day 2015-01-18, clock/timezone unverified here. | Counts two-, three- and four-element subsets summing to a value in a small multiset. No authored 83-symbol or Eye connection. |
| [The Swapper Official FAQ](https://steamcommunity.com/app/231160/discussions/0/846954921843520167/) | `facepalmg` developer badge: “Hello! This is Olli, the developer here.” Posted 2013-05-30 17:59; edited 2014-02-20 01:51, site timezone unverified. | Support and general gameplay, with no cipher construction or key. A Vigenère claim encountered in a player review is not developer testimony. |

The local source trail is [AUTHOR_OPERATION_LEADS.md](AUTHOR_OPERATION_LEADS.md)
and [MECHANISM_SOURCES.md](MECHANISM_SOURCES.md). No code was executed or
re-audited for citation recovery. New targeted primary-source searches supplied
zero verified construction rules; repeated public Steam search errors were
stopped. No recording, private Discord, login or contact was used.

A bounded October archive **filename** preflight selected basenames containing
`cauldron`: zero among 12,144 validated index entries, so no payload was opened.
Archive size 34,614,072 bytes and its full SHA remain the recorded S04 pin;
the full hash was not recomputed. Header/index 654,784 bytes, computed SHA-256
`a68b903dfc76bc20401f0e10251b3eea4ac51a0ca737777f720a205e15f5aa83`.
This neither establishes absence of the scene nor a validated Cauldron solution.
Its construction under another asset name remains unlocated in this pass.

The [nineteen-question triage](UNCLEAR_TRIAGE.md) finds no evidenced user-only
blocker among those legacy screens. Separate useful source gaps are the full
original 2021 Q&A and the already linked Discord attribution message; their
unseen contents are unknown. Neither blocks the current literal-key trials.

### Targeted solved-secret construction pass — October 10

Six bounded search batches targeting official-site encoding terms and Noita
alchemy, tablets, music and crystal-key precedents verified **zero additional
first-party construction explanations** assigning a solved-secret encoder to
Purho or Harjola. Existing checksum/card examples were not re-audited. This is
incomplete source coverage, not evidence that no such explanation exists.

The [official Swapper page](https://facepalmgames.com/the-swapper/) gives gameplay
and collective credits, without a secret construction explanation. The public
[Hidden Cipher Texts discussion](https://steamcommunity.com/app/231160/discussions/0/846954921890218744/),
displayed June 1, 2013, has player observations on its accessible first page;
page 2 was inaccessible. No developer cipher statement was verified there.

**October 11 access update:** the public [page2](https://steamcommunity.com/app/231160/discussions/0/846954921890218744/?ctp=2)
now renders in an ordinary logged-out browser. Comments16–18 are player
pattern observations, a screenshot offer and an explicitly speculative
Python-like character construction. None displays a developer badge or
identifies its speaker as Purho/Harjola. The [speculative comment](https://steamcommunity.com/app/231160/discussions/0/846954921890218744/?ctp=2#c1470841715956325949)
does not authenticate a cipher, key or preferred developer style.
Page1 was also read, comments1–15. Displayed times differed between initial
and client-rendered views; their timezone/date normalization was not verified.
This resolves the page2 access gap while preserving the earlier inaccessible
receipt. It adds no verified developer cipher quotation. The bounded source
agent used one failed web-reader fetch and two successful public browser
navigations; no login, media download, contact or posting.

The publisher's [Yle Kupla, season 2 episode 12](https://areena.yle.fi/1-50991482)
identifies Petri Purho as guest, lists 35 minutes and displays publication
November 2, 2021; recording date is unknown. No transcript or encoding rule
was retrieved. A player's summary mentions a secret, but the recording was
not listened to or downloaded, so that statement remains unverified. This is
a public recording gap, not an evidenced Steam/login requirement or a blocker
for the literal-key trials. No external contact, posting or media download.

**October12 caption-access continuation:** the exact publisher page and its
public metadata expose no transcript/caption link. The [documented Kupla RSS
feed](https://feeds.yle.fi/areena/v1/series/1-50780980.rss) identifies the target
as35:29, published2021-11-02 at07:00 +02:00; its target item has no text-track
or transcript link. One declared play-control metadata request returned an
anonymous403 and was stopped. No media was played/downloaded or spoken quote
verified. The [bounded access note](Yle-caption-access-20261012.md) records
routes, source pins and limits. This new caption/metadata method is distinct
from the earlier publisher locator. It leaves spoken content unknown and adds
no Eye authorship, intended language or preferred-cipher claim. Recording
date remains unknown; no login or user-only access requirement is evidenced.

Neither this pass nor the archive basename preflight establishes a solved
Cauldron. We have no justified preferred-cipher inference or individual Eye
authorship to use as a key-selection constraint.

### Local implementation continuation — October 10

[Exact October source members](GAME_MECHANISMS_LOCAL.md) supply a concrete
game-deck precedent: a frame-seeded shuffle removes randomly selected cards
from a remaining list, then draws from the front and moves cards through hand
and discard. The Sampo source clamps orb count to 0..13 and selects fourteen
numbered localization keys. These are versioned implementation observations,
not developer speech, an individually attributed cipher style or accounts of
solved secrets. No source was executed. Native configuration/RNG behavior and
any Eye-to-input relation remain unestablished.

The same bounded pass found no LC/AP generator in twenty selected alchemy-name
members; five matched candidates, linked bases and native code were outside
scope. This does not establish absence or a native recipe algorithm. No new
download, login, contact or external post was needed.

October11 bounded source update: [69 linked October text members](GAME_MECHANISMS_LOCAL.md#october-11-literal-dependency-continuation)
include ordinary potion initialization, which selects finished materials rather
than LC/AP ingredient recipes. The ingredient generator remains unlocated.
The NOTE(Petri) override comment does not establish its author or a preferred
Eye cipher. Earlier source limits above remain historical; no individual
authorship or solved-secret encoding style follows from this continuation.

### October11 key-music implementation precedent

[One exact shipped October source member](../results/source_crystal_key_mechanism_20261011/FINDINGS.md)
implements progress through four music-machine flags. Within radius96,
a set flag whose `_done` flag is unset advances a stored integer; status below4
and status4orhigher select different particle/log assets. This file does not
specify a required visitation order or a note-to-letter decoder. The flag
setters, audio and final interaction were not followed. It is a concrete local
implementation precedent, without a developer quotation, individual authorship,
verified complete quest solution or preferred Eye cipher. This is separate
from the earlier five-note Kantele motif screen and adds0 cipher trials.

## Verified recorded statements

Speaker: **Arvi Teikari / Hempuli**, whose alias is confirmed on the
[official Nolla site](https://nollagames.com/).

| Statement | Exact short quotation | Primary recording and timestamp | Date and context |
| --- | --- | --- | --- |
| The Eyes contain a message. | “eye decorations do contain a message” | [Recorded Q&A excerpt, 5:44–6:09](https://www.youtube.com/watch?v=ItzQh6K3hP8&t=344s) | Clip published August 1, 2022. Arvi reports receiving confirmation and distinguishes the decorations from a bug. This does not specify plaintext, language or mechanism. |
| Difficulty estimate. | “square root of minus one” | [Same excerpt, 6:24.16](https://www.youtube.com/watch?v=ItzQh6K3hP8&t=384s) | A joke in response to a difficulty question. Immediately followed at 6:26.72 by “I don't know at all”; the rest of the answer says he does not know the method or complexity. Community non-solution informs his estimate. |

The excerpt's description identifies Roguelike Celebration. The
[official 2021 schedule](https://www.roguelike.club/event2021.html) places Arvi's
talk on **October 16, 2021, 13:00 PDT / 22:00 CEST**. That is the Q&A's inferred
event date, based on the publisher's identification and schedule. The original
complete Q&A was not located. The [official talk recording](https://www.youtube.com/watch?v=huMHQGr8PgM),
published October 23, does not contain matching Eye keywords in its captions.
The clip's exact publication metadata is 2022-08-01T13:39:39-07:00.

This passage matches the clips in the supplied
[FuryForged video](https://www.youtube.com/watch?v=RI9DDwTVcBI).
**The sqrt(-1) remark supplies no established complex-number instruction.**
Complex encodings remain a creative hypothesis, tested separately in S02.

## Developer's own written posts

| Statement | Source and displayed date | What it establishes |
| --- | --- | --- |
| Knowledge and authorship | [Hempuli's direct post](https://forums.somethingawful.com/showthread.php?goto=post&postid=537966622#post537966622), February 23, 2024, 19:54; site timezone unknown | “I literally do not know how the Eye messages work or what they say”. He identifies Sun Quest as his and Metal Egg as Antti's, with Cauldron/Eyes belonging to the other two programmers. This does not individually name the Eye author. |
| Possible future disclosure | [Follow-up post](https://forums.somethingawful.com/showthread.php?goto=post&postid=537979767#post537979767), February 24, 2024, 12:43; site timezone unknown | “I wouldn't count on it”, responding to whether other developers would eventually reveal their secrets. No promised reveal or deadline. |
| Eye insertion date | [The same February 23, 2024 reply](https://forums.somethingawful.com/showthread.php?goto=post&postid=537966622#post537966622), full context read November 30, 2026 | “I don't even know when exactly they were added.” Teikari recalls the informal secret-making arrangements and is unsure whether he was thinking of 1.0 or Epilogue. The [existing October build evidence](TYPOGRAPHY_AND_RENDER_TRACE_20261024.md) supplies the independent date. |
| Handcrafted puzzles during Early Access | [Teikari's archived AMA reply](https://web.archive.org/web/20200314091552id_/https://www.reddit.com/r/Games/comments/d7cqjz/we_are_nolla_games_the_team_behind_the_upcoming/#f0zf472), September 21, 2019, 19:24:43 UTC | He describes “some more hand-crafted bits that are almost like puzzles” and says he would like to add more during Early Access. |
| Surface and underground secrets | [Harjola's archived AMA reply](https://web.archive.org/web/20200314091552id_/https://www.reddit.com/r/Games/comments/d7cqjz/we_are_nolla_games_the_team_behind_the_upcoming/#f0za4dw), September 21, 2019, 18:23:55 UTC | “probably some secrets both above and below ground”. The reply discusses the surface generally, with no named panel. |

## Attributed written Q&A and solved-secret design

The [public written follow-up Q&A](https://docs.google.com/document/d/e/2PACX-1vTtEtWbrGG70sAl42Q89ypuqpbi6xBCYfXzvX2ZQ8ZZ-PZN-3wCAgJizJDY8CyDu5gaaXTkeVZgsMOd/pub)
is explicitly dated **April 30, 2021**. An attributed Arvi answer describes the
former diamond quest as “so obscure and random” and explains that added hints
should make it more reasonable. It also describes deliberate surprise through
the hidden open world. Original Discord messages were not retrieved, so this
is an attributed written reproduction rather than a verified direct post.

The separate [April Summit recording](https://www.youtube.com/watch?v=5T_DBlXL0YQ)
was published May 24, 2021; it is not established as the source of the Eye clip.
The written follow-up and official announcements place that event on April 30,
not the March 30 label found in a secondary index.

## Unverified claims and coverage limits

- No verified primary source yet for claims that everything needed is already
  present, that developers were surprised at continued failure, or that Petri
  individually authored the Eyes. Do not treat these as established constraints.
- The [known Discord attribution link](https://discord.com/channels/453998283174576133/626180507323072512/827647292805742683)
  remained inaccessible. No login or external message was attempted.
- This register covers the sources checked today and the supplied video's
  statement chain; it is not an exhaustive catalogue of every developer comment.

## Source receipts and continuation

### Bounded source continuation — October 10, 2026

No additional primary statement specifically about the Eyes was verified in the
second pass. Searches covered Teikari/Hempuli, Purho/gummikana,
Harjola/NollaOlli and Tiihonen; accessible Hempuli forum history pages1–2,
Nolla itch.io comments and indexed developer/social/Steam leads. Forum history
page3 was inaccessible and wiki.gg returned403. This remains incomplete coverage.
Clipless streamer-chat recollections do not establish solvability or a method.

One earlier primary design-context post was located:
[Hempuli post526493794](https://forums.somethingawful.com/showthread.php?goto=post&postid=526493794#post526493794),
displayed September24,2022 at10:52, timezone UNKNOWN. In response to a
**Cauldron** solvability question, he declines to discuss other developers'
secrets, identifies Sun Quest as his project and describes avoiding spoilers
for others' work. This adds no Eye solvability or individual-authorship claim.

The public [thread page165](https://forums.somethingawful.com/showthread.php?noseen=0&pagenumber=165&perpage=40&threadid=3899511)
verified the author/date/post element (`post526493794`, index6586). Direct
permalink retrieval failed in the web cache. Read-only HTML receipt:167,722bytes,
SHA-256 `9d53303423496ff155bb6a067efaf73a60f1a5194ea27d38da4412339f92e32b`.
No HTML bulk, new quotation, media download, login or external posting was saved.

### Finnish source continuation — October 10, 2026

The bounded Finnish-language pass verified **zero additional Eye-specific
developer statements**. Searches included Finnish Eye-word inflections,
secrecy/cipher terms, developer names/aliases, own-site filters and museum
sources. This is incomplete coverage, not proof that no such comments exist.

The [official museum mini-documentary](https://www.youtube.com/watch?v=WFKgUGQiuM8)
is14:10 long, published2021-11-09T00:02:28-08:00. Its description identifies
Teikari, Harjola and Purho as interviewees; recording date is UNKNOWN. No public
caption tracks were exposed, so its speech supplies no verified Eye claim here.
Read-only watch-HTML receipt:1,213,893 bytes, SHA-256
`ff4b38f958de9c1422c44c5382a0642ae03ea35715a14d810cb0a625ffcf4a53`;
Python3.12.10 standard-library urllib/re/json/hashlib, player metadata parsed
in memory. No media, captions or HTML bulk saved.

A [Finnish event notice](https://www.v2.fi/uutiset/pelit/35068/Suomen-pelimuseossa-sunnuntaina-Noita-paiva--luvassa-mm-pelintekijoita-pelimusiiikkia-ja-pikapelausta/)
dated November15,2021 at17:00 by Manu Pärssinen schedules a museum developer
interview for November21,13–15, with all four developers and a museum Twitch
stream. Matching this to the secondary index's longer2021 interview remains
an inference; the original recording URL and actual participation are unverified.
No Eye-specific statement appears in the notice.

The [official exhibition page](https://www.vapriikki.fi/nayttelyt/noita-peli-idean-pitka-matka/)
dates the exhibition September4–December12,2021 and describes discovering
secrets as central to play. This is museum narration, not individually
attributed developer speech. The [researchers' exhibition paper](https://acris.aalto.fi/ws/portalfiles/portal/165507727/06_-_Kultima_et_al_-_Noita.pdf)
(title-page August22,2024; repository cover August23) reports on PDFpage23 /
printed179 that developers withheld some secret-design history. It establishes
no named Eye author, encoding rule or solvability claim. The longer museum
interview remains a concrete source gap; no login or external contact was made.

### Harjola/Purho source continuation — October 10, 2026

A bounded 9.5-minute pass found **zero new primary Eye-specific statements**.
It checked the original 2019 AMA, author/alias and release/Q&A locators, Purho's
Noita blog category and public Mastodon keyword coverage. The latter included
189 non-boost Purho posts (2022-11-04 through 2026-09-23; account linked by his
blog) and 72 posts from a Harjola-named account (2024-11-21 through 2026-07-03).
The Harjola account's self-description alone does not verify its identity.
Replies without game/puzzle keywords and surrounding conversations were not
exhaustively read. Profile403s, one publisher403 and a timed-out request were
stopped; no access workaround, contact or media download was attempted.

One **general authored encoding example** was verified on the
[official devlog](https://devlog.noitagame.com/post/188006360798/huge-thanks-to-all-of-you-for-your-support-and-the),
dated **2019-09-28T18:43:53+00:00** in JSON-LD. The author metadata says
`nollagames`, collectively. The [official homepage](https://noitagame.com/)
directly links the devlog. The post ends with:

`00010-00001-00011-01011-00111-10010-01111-10101-01110-00100`

Literal binary integers are 2,1,3,11,7,18,15,21,14,4. Mapping 1..26 to A..Z gives
**BACKGROUND**. No group represents zero, so this establishes no zero/space
rule. The post thanks players and promises updates; it names neither the Eyes
nor an individual cipher author. This is a sourced Noita design convention,
not an Eye instruction or evidence of one shared mechanism for all secrets.
Its one-based alphabet motivates the separately logged A59 Tier 1 screen.

In the AMA on September 21, 2019 at 18:19:45 UTC, **Petri Purho / gummikana**
says mod support was initially disabled because “we want to keep some of the
secrets secret”. The introduction identifies his account. The timestamp comes
from [the archived AMA comment](https://web.archive.org/web/20200314091552id_/https://www.reddit.com/r/Games/comments/d7cqjz/we_are_nolla_games_the_team_behind_the_upcoming/#f0z9s5f).

Step 2156 also found the [original social post](https://web.archive.org/web/20190928184204id_/https://twitter.com/NollaGames/status/1178016734843936768)
with the known BACKGROUND line and a September 28, 2019 timestamp of 18:40:50 UTC.
The [January 2020 copy of the blog](https://web.archive.org/web/20200106131603id_/https://devlog.noitagame.com/post/188006360798/huge-thanks-to-all-of-you-for-your-support-and-the)
and the current blog give the same clock reading of 18:43:53 with different UTC offsets.
The [step 2156 note](gather/GATHER_2156.md#information) records both values.

[Into the Depths: Noita — Part5](https://thespelunkyshowlike.libsyn.com/into-the-depths-noita-part-5),
published **May 29, 2020**, names Harjola and Purho as guests.
[Apple metadata](https://podcasts.apple.com/us/podcast/into-the-depths-noita-part-5/id1435365252?i=1000476226442)
reports 22:22 UTC publication. No public transcript was found; recording date and
any Eye remarks remain UNKNOWN. This is a source locator, not testimony.

Read-only source receipt: Python 3.12.10 standard-library urllib/HTMLParser/
re/json/hashlib, anonymous GETs parsed in memory. No HTML bulk or media saved.
Homepage 25,345 bytes, SHA256
`4e1ee9cbad75b0a2acf7ca56461a56dd99aa138cdb22531f15e97b7a9a6274cf`;
devlog post 216,197 bytes, SHA256
`12aeb14447816b1eeba87785257d8b946cdfe3b2c00aeac0e9ed670da0b95030`.
Visible post date agrees with September 28; its unzoned 21:43:53 HTML time is not
used in place of explicit JSON-LD UTC. Individual Eye authorship and intended
language, solvability and authoring method remain unverified.

### Source context continuation — October 10, 2026

The current official BACKGROUND post was inspected visually in a background
browser tab. Its embedded video poster shows glyph-bearing stone panels in a
game scene. This makes the scene background a plausible referent; the intended
referent, a historical 2019 poster version and any connection to the Eyes remain
unverified. The recording was not played or downloaded. The site's current
header is a separate game screenshot. Static HTML inspection found two header
image URLs and ordinary theme styles, with no explicit Eye instruction.
Current response: 217,865 bytes, SHA256
`103f375a50de62c13c6574b6f02946cec182f0a14c4038af3ba4533f44c2a3e0`;
anonymous standard-library HTML parsing in memory, followed by browser
screenshots. Dynamic HTML differs from the earlier response; no historical
snapshot is claimed. This is source context, not a new statistical screen.

A bounded seven-minute Tiihonen/source pass found **zero new primary statements
about his Noita secrets, puzzles or Eyes**, and no primary PRNG implementation
or ordered enemy/achievement list. Name/alias and official-site queries plus
382 public Bluesky feed entries were checked (index bounds 2023-11-08 through
2026-10-07). That profile remains self-described; keyword-free conversations
were not exhaustively read. His official-linked X page exposed no readable
posts. No login, media download, contact or external posting occurred.

In Joel Couture's [original Road to the IGF interview](https://www.gamedeveloper.com/game-platforms/road-to-the-igf-nolla-games-i-noita-i-),
dated **March 13, 2019**, **Petri Purho** lists “Sean Barrett's Herringbone Wang Tile
Generator for procedural generation” among the tools used for Falling
Everything. His generation discussion describes the control this provides.
This verifies a world-generation tool; it supplies neither an Eye encoding
rule nor Noita's PRNG algorithm. A65 separately checks the shipped Wang assets.

The collective [Snowy Update release notes](https://nollagames.itch.io/noita/devlog/115620/noita-snowy-update-sale),
dated **December 19, 2019**, include “MODDING: Lua - added ProceduralRandomf()” and
“MODDING: Lua - added Randomf()”. Algorithms, constants and individual implementer
are unstated. The displayed 15:37 UTC timestamp is for a downloadable file, not
a verified post-publication time. The announcement links Antti Tiihonen's
`@antti_tiihonen` alias; [his Hapatus site](https://www.hapatus.com/) links the
same account. Own-site publication date and individual Eye authorship remain
UNKNOWN.

The [Lua documentation locator](https://github.com/NollaGames/noita-modding/wiki/Lua-scripting)
contains TODO and the shipped path `tools_modding\lua_api_documentation.txt`;
wiki edit February 28, 2020. Its
[pinned repository copy](https://github.com/NollaGames/noita-modding/blob/7fa7d225d137412d2ab6dc968831776219c12c21/Lua-scripting.md)
was committed 2020-03-20T18:33:44Z with author name Nolla Games. An independent
official-site crosslink to that GitHub account was not verified. No shipped
documentation file was read or downloaded during this pass.

Read-only receipt: Python 3.12.10 anonymous HTTP/HTML/JSON parsing in memory.
Snowy HTML 30,968 bytes, SHA256
`9be1b730c41b93766d840809fccfa0c41ec87e11b1bf89bbbcb2f8142f8fc13f`;
Hapatus HTML 11,379 bytes, SHA256
`1dd5311a4fe308598494fc6bf45962087730617f39c9e4829df5c66f4a69c5d8`.
These source findings receive no SIGNAL classification or Eye-author attribution.

### Existing caption retrieval method

Existing yt-dlp **2026.08.19**; Python `YoutubeDL` with caching disabled, no
cookies and no media download. Retrieve metadata using
`extract_info(url, download=False)`, select the English `en-orig` JSON3 caption
track, and fetch its URL with the reader's `urlopen`. No new installation,
media download or full transcript redistribution. Public ASR may change.

| Recording | Caption bytes | Text events | Last event | SHA-256 of retrieved JSON3 |
| --- | ---: | ---: | ---: | --- |
| ItzQh6K3hP8 Q&A excerpt | 118,131 | 191 | 415.12 s | a16edb956ba901295a79c1b5226259439da32613d50bfcda7a382dc16a99caee |
| huMHQGr8PgM official talk | 543,566 | 833 | 1824.64 s | d9d5553dc1c266e9279712578fd29620ea8a5cc7508f0b89cac374630127526d |

No full captions were written during this source check. Primary text establishes
the attribution/context above, not a validated cipher clue or a Tier 2 SIGNAL.

### October12 author-history DOM continuation

The selected logged-out browser route started from the already verified
[direct post537966622](https://forums.somethingawful.com/showthread.php?goto=post&postid=537966622#post537966622)
and followed only its visible author/history links. The observed
[author-filtered Noita thread](https://forums.somethingawful.com/showthread.php?threadid=3899511&userid=181987)
exposes pages1..2 at40 posts/page, with no page3 link. The observed
[Post History route](https://forums.somethingawful.com/query.php?action=posthistory&userid=181987)
requires registration/login; access stopped. No guessed author IDs, pagination
URLs, login, workaround or repeated failed requests.

This documents a new DOM access method beyond the earlier web-reader failure,
but does not resolve which earlier route was called page3 or exclude further
statements. Three public navigations,0 new developer quotes; existing quotes
receive0 novelty credit. The temporary tab closed; no media, contact, posting,
file/cache search or cipher work occurred. The sqrt(-1) statement remains the
verified joke/context above; this pass adds no key, authorship or solvability
constraint and does not block direct-decryption work.

### October16 public podcast audio: provisional locators

The publisher's [Into the Depths: Noita - Part5](https://eggplant.show/into-the-depths-noita-part-5)
page and [RSS](https://thespelunkyshowlike.libsyn.com/rss) name Purho/Harjola and
date publication May29,2020 at22:22:09UTC. Its declared public audio was retrieved
and locally transcribed:1,848 tiny.en segments over a measured7280.36s file.
This closes the earlier media-access gap, not the speech-verification gap.
[Exact acquisition, model/dependency pins and limits](DEVELOPER_AUDIO_ACCESS_20261016.md).

ASR-only verification targets, with no direct quotations or certain voices:

- 19:55--27:05: a guest connects magic/false solutions to apparent level and world
boundaries. This describes player expectations, not a preferred cipher.
- 1:51:17--1:53:35: a guest describes an image inside encrypted early-access game
files, a congratulatory/leaderboard arrangement for decryptors and a patch to
make that image discoverable. The image's identity and exact content remain
unverified; this is no evidence of an Eye encoding rule.

The full audio/transcript stays ignored; compact receipts retain hashes and
timestamp locators. No audio listening/diarization or independent review is
claimed. Missed ASR keywords do not establish absence. No new verified developer
Eye statement, individual Eye authorship, key or solvability claim is added.

### October16 archive-greeting artifact locator

[Dexter Castor Döpping's first-person extraction account](https://dexter.xn--dpping-wxa.eu/blog/decrypting-noitas-files.html)
(September18,2020) reproduces the archive's congratulatory image and reports AES
archive extraction. Root retrieved and visually read its declared image, rather
than using the alt text or podcast ASR. It addresses archive decryptors and
offers credit recognition for a spoiler delay through October11,2019. This
supports the anecdote's general topic, not individual voice attribution, exact
speech, original-image byte authenticity or an Eye method. No preferred Eye
cipher is inferred from the archive's encryption.

The exact filename is absent from the pinned May/October union inventory;
0 archive payloads were opened. The public JPEG is455,955 bytes/SHA256
`d939cb988c3851ddca31ba40486e1469042799aaf7c6a9ca167c56eb368fd61b`.
[Source/formatting limits and compact receipts](ARCHIVE_GREETING_SOURCE_20261016.md)
retain a short visually read opening and a public contact-localpart candidate;
neither is identified as Eye plaintext/key. No contact/email or external post.


## October16 public audio locators, speech still unverified

The [official Kupla/Purho episode](https://areena.yle.fi/1-50991482), published
November2,2021, advertises Petri Purho as guest. Following its public RSS MP3
resolves the earlier audio-access gap without the failed protected player API.
The [retained source note](YLE_AUDIO_ACCESS_20261016.md) records local Finnish
ASR in two preserved parts with8s overlap after an interruption. This provides
locators, not audio-verified quotations or voice attribution.

At26:42.94--27:48.06 the automatic text appears to discuss a story/ethics/moral
question, a secret/spoiler and two years. Exact wording and undiscovered versus
unrevealed meaning require audio verification; the passage does not identify
the Eyes. It establishes no cipher, intended plaintext, individual Eye author,
or verified developer surprise about the Eyes. Do not use an uncertain phrase
as an instruction or key.

The [separate English interview](DEVELOPER_AUDIO_ACCESS_20261016.md) also has
local ASR locators. Its archive-greeting anecdote led to a visually inspected
public image reproduction, with original-image/voice limits retained. Neither
source-access result supplies a preferred developer cipher style. No new
verified spoken quote or external post was added.

**Maker-side secret practice in the earlier games (other games, not the Eyes).**
Read 2026-12-01 in step 2213; kept here because it is dated maker speech about
secrets and hints, and because two of the three Noita makers authored those
games. It asserts nothing about the Eye messages and no Eye reading follows
from it. Sources and context: [GATHER_2213](gather/GATHER_2213.md).

- **2015-05-22, Arvi Teikari on Environmental Station Alpha:** he wanted "at
  least someone" to find "this secret crazy puzzle stuff", deliberately made the
  entry "a bit too easy", found players mistook the keys for normal progression,
  and "did rework some of the hints to be a bit more reasonable", resolving to
  separate "normal" from "hidden" endgame "next time"
  ([post](https://www.hempuli.com/blog/index.php?rule=id&ruleid=283)).
- **2015-07-14 and 2015-07-15, ESA Steam announcements:** "a new, secret room –
  we'll see who'll find it first"; "a secret easter egg… it contains a cool
  reward for those who manage to locate and access it! Happy searching".
- **2018-06-10, Teikari in a Steam thread:** answered a stuck ESA player with two
  directional hints ("located where you got level 2 access"; "try approaching
  the room from below").
- **2019-05-08, Teikari on Baba Is You:** he knew early he wanted "some kind of a
  meta structure"; the first idea was "some kind of a secret world"; "a tester
  actually convinced me to make the meta structure go one level deeper"
  ([interview](https://www.gamedeveloper.com/design/designing-i-baba-is-you-i-s-delightfully-innovative-rule-writing-system)).
- **2024-11-07, same, on a podcast (automatic transcript):** he wanted "some kind
  of a surprise lying under the hood", and it took "at least a year" to decide
  what the meta element would be before the systems for it were built.

Nothing here is an Eye hint, an authorship claim or a claim that Noita's makers
would hint the Eyes; the contrast that matters for the register work is that
these announcements name secrets while Noita's never do.
