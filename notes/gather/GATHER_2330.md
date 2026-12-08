# GATHER_2330 — the Turkish and Brazilian-Portuguese community record on the eye wall

Reading only, lane 1, step 2330. Clock read with `date -u` at the start (**2026-12-08 21:48:33 UTC**) and
at every stage boundary quoted below. **No test, solver, fit, statistic, glyph count, render, measurement
or program of any kind was run**, and no arithmetic was done at 83, 1,027, a window length or a panel
count. Every number below is either quoted from a body, copied from a capture or page date, or a count of
rows on a page a reader can re-open. Machine translation is mine and is marked. No Eye input file was
read, hashed or searched; the two zero-row pending row files left by steps 2326 and 2327 were folded and
deleted as the standing housekeeping rule requires, and no other step's row file was edited; nothing was
posted, logged in to, contacted, or downloaded that needs a login; no image was read and no video watched
(three video *descriptions* were read, which the brief allows). No archive paging was done: the Internet
Archive answered "Temporarily Offline" to the one CDX call tried and returned no snapshot for the one URL
asked about (`eksisozluk.com/noita`), so no archived copy of anything is cited here.

**Corner.** Turkish and Brazilian-Portuguese community bodies: does either language hold a dated,
checkable statement about the eye wall — a claimed solution or partial reading, the nine panels, glyph
counts, the East/West split, or the makers' puzzle habits — and does any of it predict something testable
about the published glyphs?

**Controls, run first (all four passed).**

1. `grep -ril` over `notes/` for `donanimhaber`, `technopat`, `merlininkazani`, `eksisozluk`,
   `gamevicio`, `uol.com.br`, `adrenaline`, `tecmundo`, `outerspace`, `pt.wikipedia` → **no file** for
   each of the ten.
2. `grep -rl fandom.com/tr notes/` → `notes/gather/GATHER_2251.md` only. The Turkish Fandom hub is a
   re-read and was not opened again; nothing in this note comes from it.
3. `grep -c -i "turkish\|portuguese" notes/gather/GATHER_2325.md` → **0**, so that note's Steam-hub sweep
   used neither language. Confirmed by reading it: it swept English, Russian, German, French, Polish and
   Korean.
4. `notes/pending/step2330_IDEAS_ROWS.md` did not exist.

**What "read" required here.** Both corners turned out to be *venue* corners more than *text* corners: the
Turkish and Brazilian discussion forums that would hold a long thread are behind a Cloudflare challenge
for this reader, and the two dictionary-style long-form venues that are reachable hold the Finnish word
and a 2015 album rather than the game. The reachable bodies are therefore a localisation mod, a handful of
hardware-and-purchase threads, two forum threads seen only through a search index, two Wikipedia
sentences, two Steam guides in Portuguese, and three video descriptions. That is what is read below, with
the walls named at the point they were hit rather than summarised away.

## Five-line summary

1. I read the Turkish and Brazilian-Portuguese community record looking for anything about the eye wall,
   because those were the two large languages no note in this repository had ever opened.
2. The Turkish side is a price-and-hardware conversation: eight forum threads on whether the game is worth
   buying or will run on a laptop, a dictionary heading that turns out to be a 2015 folk-metal album, an
   encyclopedia with no article at all, and — the one real find — two fan translation projects that say
   exactly what the game's text consists of: thousands of translated lines, a pixel font extended by hand,
   and one kind of text baked into image files that no translation can touch.
3. The Brazilian side is thinner still: no Wikipedia article, no Fandom wiki, no forum left to read, no
   dictionary entry, and exactly two Portuguese Steam guides, one a video and one about alchemy, both
   silent on the panels.
4. The places that would have held a long thread — the Turkish dictionary site's game page, a 2020 Turkish
   forum thread and the old Brazilian forums — are behind a bot check or gone, and the only Portuguese talk
   about the eyes is a machine translation of English Reddit posts.
5. Nothing readable appeared, I accepted one fact about how the game's text is built and no ideas, and the
   corner is closed because the two languages simply do not discuss the panels.

## Stage 1 — screen (21:48–22:05 UTC)

Screening used three public layers only: the Steam Noita hub's own discussion and guide search (public,
server-rendered, already used by `GATHER_2325` for Russian), a public web search for in-language
phrasings, and the two Wikipedias' public APIs. No candidate list was built from a scrape; every hit
named below was opened.

## Stage 2 — the Turkish record

### 2a. The Steam hub, swept in Turkish

Twelve Turkish keyword queries and, for contrast, eleven Portuguese ones were put to
`steamcommunity.com/app/881100/discussions/search/?q=…` on 2026-12-08 between 21:50 and 21:55 UTC. The
Turkish set was `göz`, `gözler`, `duvar`, `şifre`, `gizem`, `sembol`, `bulmaca`, `mesaj`, `yazı`,
`türkçe`, `türk`, `gizli`. **Every one returned zero threads.** The page echoed the query (so the
encoding was accepted: `value="göz"` is in the returned HTML) and answered "No results".

Two checks were run so that a zero could not be a broken search: the English word `cipher` on the same
endpoint returns **7** distinct threads, and the Portuguese set returns **1** and **3** threads for
`parede` and `enigma` — but the `parede` thread is a Spanish post ("No puedo llegar a imaginar que seria
del juego si pudieses tener Telequinesis…") and the `enigma` threads are English ones using the English
word (two of the three are threads the record already holds: `3883849064705096960` and
`4700161534027181070`). So the zero for Turkish is a zero for Turkish *text*, not a dead endpoint.

**A label trap worth recording.** Steam exposes `?l=turkish` and `?l=brazilian` on any thread URL; that
parameter localises the *interface*, not the posts. A search hit titled
"[Go in blind or read wiki? :: Noita Genel Tartışmalar](https://steamcommunity.com/app/881100/discussions/0/6039921111954588232/?l=turkish)"
looks like a Turkish thread and is not one: the page was opened and its opening post is English ("Much
later, I started using the 'Tinker wand always' mod just because I think this is how Noita should actually
work out-of-the-box"), with **zero** occurrences of `eye`, `glyph`, `göz` or `duvar` on the page. Likewise
the PT-BR hit "[BIG SPOILERS] General secrets thread" (`?l=brazilian`, thread `1630790506918218477`) is an
English thread; opened, it carries **zero** occurrences of `eye`, `glyph`, `olho` or `parede`. Nothing was
counted from either as a Turkish or Portuguese body; the pair is recorded because it is the trap a later
keyword sweep can fall into.

The guide layer is the same. `guides/?searchText=` with `türkçe`, `gizem`, `rehber`, `sırlar` returns
**0** guides each; `guia` returns **5**, of which two are Portuguese and one Spanish (3c below).

### 2b. Turkish forums and dictionaries

- **Technopat Sosyal** — eight Noita-titled threads appear in the public index; **seven were opened**
  (`noita-alinir-mi.3299589` 2024-07-07, `noita-16-tl.2407998` 2023-02-24,
  `noita-50-indirimle-16-tl.2851134` 2023-10-04, `r5-3400g-sistemin-noita-performansi-nasil-olur.2721461`
  2023-08-01, `i3-5005u-sistem-noita-kaldirir-mi.2382559` 2023-02-11,
  `r5-m330-laptop-noita-kaldirir-mi.2210342` 2022-10-23, `noita-mi-alinmali-gta-iv-mu.2850650`
  2023-10-03), plus a general sale thread ("Steam'de bazı popüler oyunlar indirimde", 2023-10-02) that lists
  the game. Every one is a purchase, price or "will my laptop run it" thread: "Noita oyunu nasıldır?
  Sizce alınır mı?" ("What is the game like? Would you buy it?"), "İşlemci: AMD Ryzen 5 3400G … acaba
  sistemim Noita oynatır mı? Kaç FPS alırım sizce?" ("…will my system run Noita? How many FPS?"), "Bana
  çok zor geldi. İade etmiştim mecbur" ("it was too hard for me, I had to refund it"), "Noita oynanabilirliği
  çok yüksek bir oyun. Tavsiye ederim" ("Noita is a game with very high playability. I recommend it").
  One reply asks "Türkçe yaması var mı?" ("is there a Turkish patch?") — the only route out of these
  threads, and it leads to 2c and 4a. **Zero** occurrences of `duvar`, `şifre`, `sembol`, `bulmaca` in any
  of the eight pages; the few `göz` hits are the idiom "göz at(ın)" ("have a look"), a browser-warning
  boilerplate and a meta description, and the `gizem` hits are the slug of an unrelated thread title.
  **Technopat's own search does not answer this reader**: `/sosyal/search/?q=noita` returns the XenForo
  search *form* with no rows, and posting to its `/sosyal/ara/search` action with the guest token carried
  in that page returns a Cloudflare challenge.
- **Donanımhaber forum** — thread pages are readable; the site's search is an in-app form with no public
  query URL (three guessed paths 404). A web-index pass returns three DH pages mentioning Noita, all
  incidental: a font-troubleshooting thread, a Steam-account sale, and a "best hit-feel" list thread. The
  list thread's page 2 was opened: Noita appears once, as "Noita (diğerleri kadar olmasada iyi bir
  bağımsız oyun bu da keyif veriyor ancak diğerleri gibi değil)" — "Noita (not as good as the others, it
  is a fine indie game and it is enjoyable, but not like the others)". Nothing about the game's content.
- **Donanım Arşivi forum** — the only Turkish *review* thread found
  (`forum.donanimarsivi.com/konu/esi-benzeri-gorulmemis-oyun-noita.271141/`, "An unprecedented game:
  Noita") is **Cloudflare-walled**: direct fetch and a reader proxy both return "Performing security
  verification". Only its index sentence is visible: "Noita, canavarlarını Fin Mitolojisinden esinlenerek
  oluşturuyor" ("Noita builds its monsters on Finnish mythology"). Not counted as a body.
- **Strategyturk forum** — a Noita thread exists, opened **11 Kas 2020** by a user signing "Yasin Ahmet"
  (`forum.strategyturk.com/threads/noita.17697/`). Walled identically (Cloudflare, direct and proxy).
  Index sentence only: "Noita'da bir büyücüsünüz ve elemental şeyler de dahil birtakım özelliklere sahip
  asalar ile güçlenmeye çalışıyorsunuz." ("In Noita you are a witch and try to grow stronger with wands
  that have properties including elemental ones.") Not counted.
- **Ekşi Sözlük** — the game's heading is `noita--4727419` (opening line in the index: "steam'de yeni
  çıkmış an itibariyle erken erişime açılmış rogue-lite türünde piksel grafikli uzun zamandır gördüğüm en
  acayip oynanışa/mekaniğe sahip oyun" — "a pixel-graphics rogue-lite that just came out on Steam in early
  access, the strangest gameplay/mechanics I have seen in a long time"). **This is the one body the step
  most wanted and it is walled**: `eksisozluk.com`, `eksisozluk1923.com`, `eksisozluk111.com` and
  `eksisozluk.com.tr` all answer HTTP 403 with the interstitial "ekşi sözlük - lütfen bekleyiniz", a reader
  proxy gets as far as "Verification successful. Waiting for eksisozluk.com to respond" and no body, and
  the Internet Archive holds **no** capture of the URL (`archived_snapshots: {}`), its CDX answering
  "Temporarily Offline". Only index excerpts are quotable, and excerpts are not a body; nothing is counted.
  The same walling means the neighbouring Ekşi headings cannot be read either: the index shows `noita`
  used in its Finnish sense in film entries ("noita palaa elämään (cadı, 52)" — "The Witch Returns to
  Life, 1952"), which is a name fact, not an eye fact.
  **What the index does show of the heading's own entries** (excerpts, not a body): the first is the album
  ("1 mayısta çıkacak 9. korpiklaani albümü" — "the ninth Korpiklaani album, out on 1 May", signed
  `heroicfolk`, 18.03.2015); the rest are dated first impressions of the game from 2019 on —
  `herospower` 25.09.2019 ("steam'de yeni çıkmış … rogue-lite türünde piksel grafikli … en acayip
  oynanışa/mekaniğe sahip oyun", "just out on Steam in early access … the strangest gameplay/mechanics"),
  `ccckutluhanccc` 27.09.2019, `sirmamileus` 04.10.2019, `rogamurai` 11.10.2019, two undated-author entries
  of 21.10.2020 and 28.01.2021, `hintlibilgisayarci` 27.06.2023 ("fince cadı, şaman anlamına gelen
  kelime" — "the Finnish word meaning witch, shaman") and `lamer pan` 01.10.2023. Every visible entry is
  about physics, difficulty, price or the word itself; **none mentions the panels, a cipher, a wall or a
  glyph**, and the one entry that uses `duvar` uses it for "a wall you can blow a hole in" in the physics
  sense. This is the closest the Turkish record comes to a long-form game thread, and it is a general
  impressions heading.
- **Uludağ Sözlük** — `uludagsozluk.com/k/noita/` is public and readable, and it is **not the game**: the
  heading is the 2015 Korpiklaani album. Three entries, dated 28.02.2015, 30.04.2015 and 12.06.2015, list
  its tracks — "1. Viinamäen Mies … 10. Sen Verran Minäkin Noita … 11. Antaja [Bonus track]" — and call it
  "headbang dergisi tarafından 3 puana mahkum edilen muazzam albüm" ("the tremendous album condemned to 3
  points by Headbang magazine"). The related heading `noita-oyunu` is a 404. So in the Turkish
  dictionary-style layer the word "noita" resolves to the Finnish folk-metal album whose tenth track is a
  Kalevala line, and the game has no heading at all.
- **Merlin'in Kazanı** — in-site search answers "noita için sonuç bulunamadı" ("no result found for
  noita") across Haber 0 / İnceleme 0 / Yazı 0 / Künye 0. **IDC Games TR** — the Noita guide section is an
  empty state: "Bu bölümde henüz yayınlanmış bir içerik bulunmamaktadır" ("nothing has been published in
  this section yet"). **Oyungezer** — `?s=noita` returns a page with no Noita item and no result text.
  **Turkmmo** is Cloudflare-walled; **r10.net** and **oyunfor.com** answer 404 on every search path tried.

### 2c. The Turkish text layer: a fan localisation that says what it could not touch

The one Turkish body that says something structural is the Steam Workshop item **"Noita Turkish
Translation – Noita Türkçe Çeviri"** (`sharedfiles/filedetails/?id=2953553747`, posted 2023-03-27, updated
2024-04-12, author's latest comment 2025-05-19). Its description, quoted whole because every clause
matters:

> "Türkçe karakterlerle birlikte kapsamlı bir Noita Çevirisi. Toplam 3553 3704 satır İngilizceden
> Türkçeye Çevrildi. Türkçe karakterler için yeni font oluşturuldu. Fince özel hayvan isimleri ve özel
> adlar olduğu gibi bırakıldı. Çevrilemeyenler: Durdurma ekranındaki kontroller oyunun resim dosyası
> olduğundan çevrilemedi. Zümrüt Tabletlerin çevirilerinde Türkçe karakterler kullanılamadığından İngilizce
> karakterle çevirildi."

("A comprehensive Noita translation with Turkish characters. A total of 3,553 [of] 3,704 lines were
translated from English to Turkish. A new font was created for the Turkish characters. Finnish special
animal names and proper nouns were left as they are. Untranslatable: the controls on the pause screen
could not be translated because they are the game's image file. In the Emerald Tablet translations,
Turkish characters could not be used, so they were translated with English characters.")

Three things follow, and only three: the game's localisable text is a counted string table; the Turkish
translator had to build a *new font* to reach it; and the one thing named as untranslatable is text
**drawn into an image file**. In the record's own terms the eye panels are of that second kind, and this
body was read for it; the translator never mentions them, which is an absence, not a statement, and the
body is recorded as a source, not as a fact on that point. The item's ten visible comments are install questions ("ya bu türkçe yi nasıl kuracaz" — "how do we
install this Turkish", "güncel mi" — "is it current"), none about the eyes.

### 2d. Turkish video descriptions (descriptions only, no video watched)

- `youtube.com/watch?v=UPkmACxlxHI`, "BAKALIM NEYMİŞ | NOITA TÜRKÇE İNCELEME" (a Turkish review), upload
  date visible on the page, description only: channel boilerplate plus a chapter list starting "00:00
  Noita türkçe inceleme"; tags `#Noita #türkçe #oyun`.
- `youtube.com/watch?v=RxJkDcVMv5M`, "BEN BU OYUNU BOZDUM! – Noita Nasıl Oyun?" ("I broke this game! –
  what is Noita like"), description: "Noita, oyundaki her pikselin patlayabileceği vaadiyle ilgimi çeken
  roguelite bir oyundu. Bu ilk bakış videosunda Noita nasıl oyun? göz atarken oyunu bayağı bozmayı da
  başardım." ("Noita was a roguelite that caught my interest with the promise that every pixel can
  explode…") — the `göz` here is the idiom "göz at" (take a look).

### 2e. The Turkish encyclopedias

`tr.wikipedia.org/wiki/Noita` is a **redlink**: the article does not exist (the `allpages` prefix list
returns only `NoitaminA`), and the API's search for `Noita` returns 1,256 fuzzy hits, none of which is the
game. The game is nevertheless *referenced* twice, always as a redlink to the missing article
`Noita (video oyunu)`: once in the alchemy-in-art list of "Sanat ve eğlencede simya"
(`*''[[Noita (video oyunu)|Noita]]'' (2019)`) and once as a **nominee** in the "Steam Ödülleri" table for
the "En Yenilikçi Oynanış" award (Most Innovative Gameplay), beside Death Stranding, Control, Superliminal
and Teardown. The Turkish encyclopedia layer therefore has no sentence about Noita at all, only two links
to nothing.

## Stage 3 — the Brazilian-Portuguese record

### 3a. The Steam hub, swept in Portuguese

The eleven Portuguese queries (`olho`, `olhos`, `parede`, `mensagem`, `cifra`, `cripta`, `símbolo`,
`enigma`, plus `português`, `brasileiro`, `tradução`) returned **no Portuguese-language thread**. The two
non-empty results are the Spanish and English ones already described in 2a. As on the Turkish side, the
guide layer returns nothing in language: `segredos` and `olhos` → 0 guides; `português` → 1.

### 3b. Brazilian forums and newsdesks

- **GameVício** — `?s=noita` returns the results frame with **no items** ("Resultados da Pesquisa por:"
  and nothing under it); `/forum/`, `/forums/` and `/comunidade/` are all 404. The forum that Brazilian
  players used for Noita discussions is not at any path the site publishes.
- **Adrenaline** — `?s=noita` renders "Você pesquisou por noita" with no results; `forum.adrenaline.com.br`
  answers Cloudflare's "Attention Required!".
- **Outerspace** — `?s=noita` likewise empty; `forum.outerspace.com.br/search.php` is Cloudflare-walled.
- **UOL Jogos** — the old games portal is gone: `jogos.uol.com.br` now serves a casual-games page ("Jogos
  do UOL | Games online, quizzes e desafios diários"), and the forum host
  `forum.jogos.uol.com.br` fails TLS (certificate does not match the host), i.e. it no longer exists.
- **Hardware.com.br** — search path 404; **Clube do Hardware** — Cloudflare.
- **Dicionário inFormal** — `dicionarioinformal.com.br/noita/` has **no definition**: "ainda não possui
  nenhuma definição cadastrada!" ("still has no registered definition"). The Brazilian informal dictionary
  does not know the word.
- **GitHub** — a public repository search for `noita` (30 most recently updated) returns no
  Portuguese-language tool, transcription or secrets repository; the PT-looking names in the list
  ("JoaquimSF/Noitade-de-jogos") are unrelated ("noitada de jogos", a games night).
- **Reddit** — the only Portuguese *discussion* of the eyes the index can find is machine-translated
  r/noita (`?tl=pt-br`), e.g. "Olhos? … Ouvi dizer que havia um segredo dos olhos ou algo…" and
  "os desenvolvedores confirmaram que os olhos significam algo". Reddit answers this reader with HTTP 403
  (as recorded at 2325), and the brief excludes it besides. So the PT eye conversation that exists is a
  translation *shadow* of the English one, not an independent body.

### 3c. The two Portuguese Steam guides, and one false lead

`guides/?searchText=guia` returns five; three matter.

- **`2402159490`, "Noita – Guia Iniciantes e básico (Vídeo)"** by Thiago Kadooka, posted 2021-02-20. A
  video guide; the page body is "Vídeo guia" plus nine comments, all Portuguese and all encouragement
  ("vídeo realmente excelente amigo, parabéns!"; "bom demais o vídeo, valeuu"; "pô, poe um video em
  bus…"). No eye word in the page.
- **`3475986864`, "alquimia"** by godiniz, posted 2025-05-04. A Portuguese alchemy guide (mixtures,
  flasks, Ambrosia, Pheromone, Lively Concoction, worm blood). Its one vision reference is the worm's:
  "Beber o líquido concede visão de minhoca" ("drinking the liquid grants worm vision"). No eye word.
- **`2985411027`, "Introduccion a Noita para bobos"** — listed under `guia` but **Spanish, not
  Portuguese** (voseo: "tenes que recagarte a tiros", "tranqui que vos llegaste"). Worth naming so the
  record does not count it as a Portuguese body; it is a long beginner guide whose whole text was scanned
  and which never mentions the panels. Its twenty-six `ojo` hits are the idiom "ojo" ("watch out") and
  the perk name "El ojo que todo lo ve" (the all-seeing eye), which is why an eye-word grep matches it.

### 3d. The Portuguese encyclopedia sentence

`pt.wikipedia.org/wiki/Noita` is a 404 and the API search for `intitle:noita` returns 640 pages, all
"Noite"/"Noites". An `insource:"Noita"` search returns 11 pages; the only one that describes the game is
**"Jogo de queda de areia"** (falling-sand game), whose table row reads:

> "|''Noita'' |2020 |Windows |Um híbrido de jogo estilo "areia caindo" com um Roguelike."

("A hybrid of a 'falling sand' style game with a roguelike.") That is the entire Portuguese Wikipedia
statement about Noita: a genre classification, no puzzle, no eyes. The other insource hits are the album
("Korpiklaani"), "Steam Awards" tables and unrelated words.

### 3e. A Portuguese video description (description only)

`youtube.com/watch?v=wqxFjah5Cts`, "Noita – Guia iniciante" (SN / Somos Nerds), description is a chapter
list: "0:00 Introdução / 1:07 Movimentação / 1:49 'Acidentes' / 2:09 Líquidos / 3:26 Holy Mountain /
5:24 Wands (Varinhas) / 17:13 Spells / 20:57 Combos". No eye chapter, no eye word.

### 3f. The Portuguese wiki layer

`noita.fandom.com/pt-br/api.php` returns **404**: there is no Brazilian-Portuguese Fandom wiki for the
game at all, so the question "does the PT wiki translate the eye article" has no object. The English
Fandom API does hold `Eye Messages` (pageid 4725), which the record already has in English.

## Stage 4 — two Turkish translation projects, read at length

Late in the pass a second, older body class turned up that neither `GATHER_2220` nor `GATHER_2251` had
swept: the Turkish *localisation* projects, which are the only Turkish bodies that describe the inside of
the game's text rather than the outside of the game's price.

### 4a. Workshop `2953553747` — "Noita Turkish Translation"

Read whole (2c). Its full claim set: 3,553 of 3,704 lines translated; a **new font** built for Turkish
characters; Finnish animal names and proper nouns left; pause-screen controls untranslatable because they
are an **image file**; Tablet translations written in ASCII because Turkish characters were unavailable
there. Ten comments, all install help.

### 4b. GitHub `bhctsntrk/notia-gpt-based-turkce-ceviri` — "Noita — GPT Tabanlı Türkçe Çeviri"

A Turkish README, read whole (7,061 bytes). It dates its source to **Steam build `17130612`** and states:

> "3.686 dolu kaynak satırındaki yinelenen anahtarlar son kayıtları esas alınarak 3.610 anahtara
> indirgenmiştir." ("The duplicate keys among 3,686 filled source lines were reduced to 3,610 keys,
> taking the last records as base.")

and, on the mechanics of a language pack:

> "Dil paketi `is_translation=\"1\"` mekanizmasını kullanır." ("The language pack uses the
> `is_translation=\"1\"` mechanism.")
> "Fontlar kendi oyun kurulumundan hazırlanır. Depoda yalnız eksik `ğĞıİşŞ` harflerinin ek glifleri
> bulunur. Tam font atlasları ve özgün İngilizce metin sütunu dağıtım kaynaklarına eklenmemiştir."
> ("Fonts are prepared from the game's own installation. The repository carries only the extra glyphs of
> the missing letters `ğĞıİşŞ`. Full font atlases and the original English text column are not added to
> the distribution sources.")

It also says the package preserves puzzle hints and mechanics: "Bulmaca ipuçları ve mekanik bilgiler
korunur; espriler seçili açıklamalardadır." ("Puzzle hints and mechanical information are preserved; the
jokes are in selected descriptions.")

Two independent Turkish projects, three years apart, therefore agree on the shape of the text layer: a
counted string table, a bitmap font that must be extended glyph by glyph, and one class of text —
**baked into image files** — that a text mod cannot reach. Neither project mentions the eye panels.

### 4c. Workshop `2984836733` — "Türkçe Resimler (Turkish Images)"

The complementary project: posted 2023-06-04, description one line, "Noita için Türkçe resimler.
(Turkish images for Noita.)" — a *texture* swap rather than a string swap, i.e. the Turkish community did
produce the second channel. Its page carries no statement about which images were replaced, one unrelated
comment, and no mention of the eye panels or of any glyph wall. Nothing was read from its images.

### 4d. The Workshop "Translations" tag, as a language census

The tag index (`workshop/browse/?…&requiredtags[]=Translations`) lists **30 items on page one**, and the
titles name the target language. Counting by title: Chinese **5** (including rival "better/worse"
versions, plus one Chinese-named spell mod), Russian **4**, Japanese **3**, Ukrainian **2**, Finnish/English
round trips **3** ("Complete English", "Complete English Translation (With Finnish)", "English to Finnish to
English"), Vietnamese 1, Esperanto 1, Toki Pona 1; the rest are four CJK/JP pixel-font items and four that
are not translations ("Less Inaccuracies", "English Enemy Names", an ultrawide patch and two unlabelled
mods). **Turkish appears once** (`2953553747`, read in 4a). **Portuguese appears zero times** — not one
Brazilian or European Portuguese translation of the game exists on the Workshop, which matches the GitHub
search (S2330-24) and means the Portuguese side has no localisation body at all, in contrast to the Turkish
side's two.

### 4e. The Turkish string table itself, and the guide browse

Two further Turkish bodies were read at length. First, the same repository's `src/translation.csv`
(191,880 bytes, 3,610 keys), whose first column is a **key**, not English prose (`booktitle00`,
`bookdesc00`, `item_mcguffin_*`, `input_xboxbutton_*`, `status_satiated`…). Its eleven `booktitle`/`bookdesc`
pairs are the Turkish rendering of the Emerald Tablet volumes (`booktitle00`–`booktitle10`, Volume I to
Volume X, all eleven present), and the first one carries the Hermetic line
the record's tablet discussions cite: "Aşağıdaki, yukarıdakine benzer / ve yukarıdaki, aşağıdakine benzer;
/ tek bir şeyin mucizelerini gerçekleştirmek için." ("That which is below is like that which is above, and
that which is above is like that which is below, to accomplish the miracles of one thing."). The table's other sections are menus (`menu_paused` → "DURAKLATILDI",
`menu_continue` → "Devam"), item descriptions (`itemdesc_spell_refresh` → "Bütün büyüler yenilendi. Mesaiye
devam.", "all spells refreshed, back to work") and statuses (`status_satiated`, `*_mcguffin_*`), all in the
dry-humour register the README advertises. That is a Turkish body of the game's *lore and interface text* —
and it shows the pairing the localisation describes: the tablets and the menus are **keyed strings**,
reachable by a translator, while the eye panels are not among the keys a Turkish translation table
addresses. Second, the Steam guide browse page (30 guides by trend) was read as a
list: its languages are English, Russian (many), Spanish, Chinese and French, with **no Turkish and no
Portuguese guide** in the thirty — the same absence the guide search showed, now from the other direction.

## Table 1 — Sources

Every row was opened on 2026-12-08 UTC. "Walled" means the page returned a challenge page to this reader
and no body was obtained; such rows are listed for coverage and carry no content claim.

| # | Source | Date | Lang | Read |
|---|--------|------|------|------|
| S2330-1 | Steam Noita hub, [discussion search](https://steamcommunity.com/app/881100/discussions/search/), twelve Turkish keyword queries | 2026-12-08 | tr (query) | Endpoint live; query echoed; **0** threads for every Turkish word; contrast queries `cipher` 7, `parede` 1 (Spanish), `enigma` 3 (all English) |
| S2330-2 | Same endpoint, eleven Portuguese keyword queries | 2026-12-08 | pt (query) | **0** Portuguese threads; the two non-empty hits are Spanish and English |
| S2330-3 | [Noita Turkish Translation – Noita Türkçe Çeviri](https://steamcommunity.com/sharedfiles/filedetails/?id=2953553747) | posted 2023-03-27, updated 2024-04-12, author comment 2025-05-19 | tr | Whole description and all ten comments: counts, new font, image-file text named untranslatable, Tablets in ASCII |
| S2330-4 | [bhctsntrk/notia-gpt-based-turkce-ceviri](https://github.com/bhctsntrk/notia-gpt-based-turkce-ceviri) README | source build `17130612`; read 2026-12-08 | tr | Whole README: 3,686 → 3,610 keys, `is_translation="1"`, fonts from the install plus six letters, puzzle hints preserved |
| S2330-5 | [Türkçe Resimler (Turkish Images)](https://steamcommunity.com/sharedfiles/filedetails/?id=2984836733) | posted 2023-06-04 | tr | Whole description (one line) and its single comment |
| S2330-6 | Technopat Sosyal, seven Noita threads (`.3299589` 2024-07-07, `.2407998` 2023-02-24, `.2851134` 2023-10-04, `.2721461` 2023-08-01, `.2382559` 2023-02-11, `.2210342` 2022-10-23, `.2850650` 2023-10-03) plus the sale thread `.2849105` (2023-10-02) | 2022-10-23 … 2024-07-07 | tr | Posts of all eight: purchase, price, hardware, one "Türkçe yaması var mı?"; no `duvar`/`şifre`/`sembol`/`bulmaca` |
| S2330-7 | [Donanımhaber, "Vuruş Hissi En İyi Olan Oyun", p. 2](https://forum.donanimhaber.com/vurus-hissi-en-iyi-olan-oyun--143346403-2) | page undated in HTML | tr | Whole page; Noita appears once in a list of games with good hit-feel |
| S2330-8 | [Uludağ Sözlük, "noita"](https://uludagsozluk.com/k/noita/) | entries 28.02.2015, 30.04.2015, 12.06.2015 | tr | All three entries: the 2015 Korpiklaani album, track list incl. "Sen Verran Minäkin Noita" |
| S2330-9 | [Ekşi Sözlük, "noita"](https://eksisozluk.com/noita--4727419) | heading live, walled | tr | **Walled** (403 on four hosts, proxy stops at the challenge, no archive capture); index excerpts only, not counted |
| S2330-10 | [Donanım Arşivi, "Eşi Benzeri Görülmemiş Oyun: Noita"](https://forum.donanimarsivi.com/konu/esi-benzeri-gorulmemis-oyun-noita.271141/) | walled | tr | **Walled** (Cloudflare, direct and proxy); index sentence only ("Noita, canavarlarını Fin Mitolojisinden esinlenerek oluşturuyor") |
| S2330-11 | [Strategyturk, "Noita"](https://forum.strategyturk.com/threads/noita.17697/) | opened 2020-11-11 | tr | **Walled** (Cloudflare, direct and proxy); index sentence only |
| S2330-12 | [Merlin'in Kazanı search](https://www.merlininkazani.com/arama?q=noita) | 2026-12-08 | tr | Search page: "noita için sonuç bulunamadı", Haber 0 / İnceleme 0 / Yazı 0 / Künye 0 |
| S2330-13 | [IDC Games TR, Noita guides](https://idcgames.com/tr/noita/guides/) | 2026-12-08 | tr | Empty section: "Bu bölümde henüz yayınlanmış bir içerik bulunmamaktadır" |
| S2330-14 | Turkish YouTube descriptions: `UPkmACxlxHI`, `RxJkDcVMv5M` | read 2026-12-08 | tr | Descriptions and chapter lists only; no eye word; no video watched |
| S2330-15 | [tr.wikipedia](https://tr.wikipedia.org/wiki/Noita): redlink; "Sanat ve eğlencede simya", "Steam Ödülleri" | 2026-12-08 | tr | No article; two redlinks to `Noita (video oyunu)`; API search 1,256 fuzzy hits, none the game |
| S2330-16 | [pt.wikipedia](https://pt.wikipedia.org/wiki/Noita): redlink; "Jogo de queda de areia" | 2026-12-08 | pt | No article; one table row defining Noita as a falling-sand/roguelike hybrid; article body read |
| S2330-17 | [GameVício search](https://www.gamevicio.com/?s=noita) and `/forum/`, `/forums/`, `/comunidade/` | 2026-12-08 | pt | Zero results; all three forum paths 404 |
| S2330-18 | [Adrenaline search](https://www.adrenaline.com.br/?s=noita) and `forum.adrenaline.com.br` | 2026-12-08 | pt | Zero results; forum Cloudflare-walled |
| S2330-19 | [Outerspace search](https://www.outerspace.com.br/?s=noita) and `forum.outerspace.com.br` | 2026-12-08 | pt | Zero results; forum Cloudflare-walled |
| S2330-20 | [UOL Jogos](https://jogos.uol.com.br/) and `forum.jogos.uol.com.br` | 2026-12-08 | pt | Portal replaced by a casual-games page; forum host fails TLS (no longer exists) |
| S2330-21 | [Dicionário inFormal, "noita"](https://www.dicionarioinformal.com.br/noita/) | 2026-12-08 | pt | "ainda não possui nenhuma definição cadastrada" — no definition |
| S2330-22 | Steam guides: [`2402159490`](https://steamcommunity.com/sharedfiles/filedetails/?id=2402159490) (Kadooka, 2021-02-20), [`3475986864`](https://steamcommunity.com/sharedfiles/filedetails/?id=3475986864) (godiniz, 2025-05-04), and the Spanish `2985411027` | 2021-02-20 / 2025-05-04 | pt | Both Portuguese guides read whole (video guide + nine comments; alchemy guide ~2,000 characters); Spanish one named and excluded |
| S2330-23 | [Noita – Guia iniciante](https://www.youtube.com/watch?v=wqxFjah5Cts) description | read 2026-12-08 | pt | Chapter list only; no eye chapter |
| S2330-24 | GitHub repository search `noita` (30 most recent) and `noita+turkce|türkçe|traducao|portugues|pt-br` | 2026-12-08 | — | One Turkish translation repo (`bhctsntrk`); **0** Portuguese translation, tool or secrets repositories |
| S2330-25 | [Reddit r/noita PT-BR index pages](https://www.reddit.com/r/noita/search.json?q=olhos&restrict_sr=1) | 2026-12-08 | pt | **HTTP 403** for this reader (as at 2325); the PT eye threads the index shows are `?tl=pt-br` machine translations of English posts |
| S2330-26 | [Steam Workshop, Noita "Translations" tag, page 1](https://steamcommunity.com/workshop/browse/?appid=881100&requiredtags%5B%5D=Translations) | 2026-12-08 | multi | 30 items; titles name the languages: Chinese 5 (+1 Chinese-named mod), Russian 4, Japanese 3, Ukrainian 2, Finnish/English 3, Vietnamese 1, Esperanto 1, Toki Pona 1, 4 pixel-font items, 4 non-translations — **Turkish 1, Portuguese 0** |
| S2330-27 | [Game World](https://www.gameworld.com.br/?s=noita) and [Nintendoblast](https://www.nintendoblast.com.br/search?q=noita) searches | 2026-12-08 | pt | Both Blogger search pages: query echoed, **no posts** |
| S2330-28 | tr/pl Wikipedia `allpages` with prefix `Noita` | 2026-12-08 | tr/pt | tr: `NoitaminA` only; pt: `Noitada` and album pages only — no game article in either |
| S2330-29 | Steam hub threads reached through the `?l=turkish` and `?l=brazilian` index hits: [`6039921111954588232`](https://steamcommunity.com/app/881100/discussions/0/6039921111954588232/) and [`1630790506918218477`](https://steamcommunity.com/app/881100/discussions/0/1630790506918218477/) | read 2026-12-08 | en (localised chrome) | Opening posts read: both English; **0** occurrences of `eye`/`glyph`/`göz`/`olho` on either page |
| S2330-30 | [Steam guide browse, page 1 (30 by trend)](https://steamcommunity.com/app/881100/guides/?browsefilter=trend) | 2026-12-08 | multi | 30 titles screened for language: English, Russian (many), Spanish, Chinese, French — **no Turkish, no Portuguese** |
| S2330-31 | [bhctsntrk/…/src/translation.csv](https://github.com/bhctsntrk/notia-gpt-based-turkce-ceviri/blob/main/src/translation.csv) and `src/mod.xml` | read 2026-12-08 | tr | 3,610 keyed strings; 11 `booktitle`/`bookdesc` pairs = the Turkish Emerald Tablets (Volume I's Hermetic line quoted in 4e); `mod.xml` declares `is_translation="1"` |

## Table 2 — Information

One statement was accepted. Everything else this pass met was either a named route's wall, an inventory
of a page's contents, or a fact about the game's *price*, *hardware requirements* or *genre label* —
none of which decides a named eye property, so none is promoted.

| # | Source | Date read | Original + translation | Why it matters |
|---|--------|-----------|------------------------|----------------|
| F2330-1 | S2330-3 (Workshop `2953553747`, S2330-4 agrees independently) | 2026-12-08 | "Çevrilemeyenler: Durdurma ekranındaki kontroller oyunun resim dosyası olduğundan çevrilemedi." — "Untranslatable: the controls on the pause screen could not be translated because they are the game's image file." Together with "Türkçe karakterler için yeni font oluşturuldu" — "a new font was created for the Turkish characters" | It splits the game's text into exactly two channels from the *inside*: strings, reachable by building a new bitmap font (3,553 of 3,704 lines), and text baked into an image file, which no string mod can reach. The eye panels belong, in the record's own terms, to that second channel; so the fact bounds where a Turkish or Portuguese "reading" of the wall could ever come from — not from the localisation table, and not from either Turkish project. It predicts nothing about the glyphs themselves. |

## Table 3 — Ideas

**None.** The one accepted fact is architectural: it says which channel the panels are *not* in. It forces
no prediction about the published glyphs, their order, their counts, the East/West split or the makers'
habits — and the step forbids counting a record check, a route note or a test design as an idea. Two rows
that could have been read together (F2330-1 and the record's held note that the panels are rendered as
textures) would only restate F2330-1 with the record's own premise.

## Close of the corner

**Fewer than three accepted facts: one fact, no idea, so this corner is closed here and will not be
reopened.** The corner's value is a *negative map* rather than a claim: in both languages the eye wall is
absent from the dictionary layer (Uludağ has the album, Ekşi's game heading is walled), from the forum
layer that is reachable (purchase and hardware chatter only), from the encyclopedias (two redlinks and one
genre row), from the guide layer (two Portuguese guides, zero Turkish), and from the localisation projects
(which describe the string table and the image channel and never mention the panels). The two long
Turkish and Brazilian discussion venues that would hold a real thread — Ekşi Sözlük's game heading and the
Brazilian forums — are walled or gone, and the Portuguese eye conversation that does exist is a
machine-translated shadow of r/noita.

## Limits, audit and clock

**What was read, and what a later step can rely on.** Thirty-one sources are listed in Table 1. Of them,
**twenty-three pages across twelve rows were read as bodies**: the Turkish translation mod and its ten comments
(S2330-3), the Turkish GitHub README and its rights file (S2330-4), the Turkish-images mod (S2330-5), eight
Technopat threads (S2330-6), the Donanımhaber page (S2330-7), the three Uludağ entries (S2330-8), both
Portuguese Steam guides with their comments (S2330-22), the Portuguese Wikipedia article (S2330-16), the
Workshop translation census (S2330-26), the two localised-chrome Steam threads (S2330-29), and the
Turkish string table with its `mod.xml` and the guide-browse list (S2330-30, S2330-31). **Three were read as index excerpts only** — the
Ekşi Sözlük opening line, the Donanım Arşivi review's first sentence and the Strategyturk thread's first
sentence — because the pages themselves are walled; they are labelled as excerpts where they appear and
nothing is counted from them. The remaining rows are search or API result sets with zero rows, or walls.

**Quotes.** Every quotation in the body of this note greps in a file listed in `FETCHED.tsv`, except the
three index excerpts named in the paragraph above, which cannot (their pages return a challenge). One
quotation was corrected after the check: the Donanımhaber sentence is "olmasada", not "olmasa da", and the
note now carries the page's spelling. The two Wikipedia sentences were re-fetched as **wikitext**, because
the plaintext extract drops tables and lists and would not have shown the rows cited.

**What was deliberately not read.** No press article in either language (all press is closed, and the
Brazilian and Turkish outlets that answered — GameVício, Adrenaline, Outerspace, UOL, Merlin, IDC, Webtekno
— were consulted only for their search result counts). No Reddit (403 here, and excluded by the brief). No
image, screenshot or video; three YouTube **descriptions** were read and no watch page was played. No
Fandom Turkish edition (control 2). No archive paging: one `/available` call and one CDX call, both of
which found the archive offline or empty, and nothing is cited from an archived copy.

**What was not claimed.** Nothing here is a statement about the eyes. No glyph was counted, no window
measured, no frequency computed, no text decoded. The single accepted fact is about the game's text
architecture and explicitly predicts nothing about the panels. The corner is closed by the step's own rule
and no later pass should reopen Turkish or Brazilian Portuguese on the strength of this note.

**Clock, and the reading floor.** `date -u` was read at the start (**21:48:33 UTC**) and at fourteen stage
boundaries (21:56, 21:58, 22:00, 22:02, 22:06, 22:09, 22:12, 22:15, 22:18, 22:20, 22:22, 22:24, 22:26 and
**22:27:10** at the close); the full list is `results/gather_2330_20261208/CLOCK.md`. That is **about 39
minutes of wall clock, of which about 29 were reading** — well short of the step's 120-minute floor, and
the shortfall is recorded rather than padded. The corner was exhausted: every Turkish and Brazilian body
that answered was read whole (they are listed above), and every other named venue answered with a
Cloudflare challenge, a 404, a 403, an empty index or a wiki that does not exist. Re-reading a page already
read would be padding, which this step forbids, so the pass closed with the record it had.
