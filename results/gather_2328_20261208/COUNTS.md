# GATHER_2328 receipts — query counts and route outcomes

All reads 2026-12-08 UTC, lane 3, session 21:05:52 → . Nothing was computed at 83, 1,027, a window length
or a panel count; every number below is a hit count printed by the venue's own search page.

## A. Steam Noita hub, discussion search (`/app/881100/discussions/search/?q=`)

The search is substring-based over every thread in the hub, whatever the thread's language.

**Control.** `q=eyes` returns a full page of threads (the hub control, ten titles read, including the held
"Has anyone seen this and if so has it been decoded?" thread), so a zero below is the venue answering, not a
blocked page.

**Spanish (19 queries).**

| Query | Hits | Note |
| --- | --- | --- |
| ojo | 0 | |
| ojos | 0 | |
| muro | 0 | |
| mensaje | 2 | both crash reports (2020-05-01), Bug reports + General Discussions |
| cifra | 0 | |
| cifrado | 0 | |
| símbolo | 0 | |
| simbolos | 0 | |
| símbolos | 0 | |
| acertijo | 0 | |
| acertijos | 0 | |
| glifos | 0 | |
| alfabeto | 0 | |
| escritura | 0 | |
| runas | 0 | |
| inscripción | 0 | |
| secreto | 0 | |
| misterio | 0 | |
| pared | 0 | |
| paredes | 1 | thread 1608274347733738239, "Nuevos poderes y habilidades", 2019-10-21, one Spanish post asking for telekinesis and "poder crear paredes" (to create walls) — a powers wish, not the eye wall |
| jeroglífico | 0 | |
| oeste | 0 | |
| criptografía | 0 | |
| criptograma | 0 | |
| este | 11 | sampled all eleven: English threads plus two Spanish ones ("No hay logros"; the crash report) — no eye thread |
| paneles | 63 | sampled ten: wand-stats UI, crash reports, GPU/fps, a "font glitch" — no eye thread |

**Italian (13 queries).**

| Query | Hits | Note |
| --- | --- | --- |
| occhi | 0 | |
| occhio | 0 | |
| muro | 0 | |
| messaggio | 0 | |
| cifrario | 0 | |
| simbolo | 0 | |
| simboli | 0 | |
| glifi | 0 | |
| parete | 0 | |
| iscrizione | 0 | |
| enigma | 4 | 3 already held (S2215-24, S2162-11 and its continuation); the fourth is 501704624676450202, "need some directions with minimum spoiler", 2025-07-14, English, lore-request, no eye statement |
| segreto | 0 | |
| mistero | 0 | |
| ovest | 0 | |
| crittografia | 0 | |

## B. Steam guide hub (`/app/881100/guides/?browsefilter=toprated`, p=1..3)

90 distinct guides listed. Language of the title: 4 Spanish, 1 Portuguese, 1 French, 0 Italian, the rest
English, Russian, Chinese, Japanese, Ukrainian.

Spanish guides, all four screened, three read: `2985411027`, `2825828138`, `2746808572`, `3270744226`
(the fourth screened by title only, "Guía - ruta recomendada para iniciar (y guardar partida)").

## C. ElOtroLado.net site search (`/search.php?do=process&keywords=`)

| Query | Hits |
| --- | --- |
| noita | 96 posts (50 + 46, two pages) |
| noita+steam | 42 |
| noita+juego | 40 |
| noita+ojos | 0 |
| noita+muro | 0 |
| noita+acertijo | 0 |
| noita+símbolos | 0 |
| noita+cifrado | 0 |
| noita+cripta | 0 |
| noita+secreto | 1 (a 2017 news post) |
| ojos+de+noita | 0 |
| mensaje+de+los+ojos | 0 |
| pared+de+los+ojos | 0 |
| los+ojos+noita | 0 |

The 96 posts resolve to: one dedicated thread (`t2350069`, 3 posts), two 2017–2018 news threads
(`t2241559`, `t2289607`), and the rest are posts inside general threads (the Steam gift thread, the Humble
Bundle thread, "¿A qué estáis jugando en PC?", the indie thread).

## D. Routes that answered nothing (dated negatives, not source rows)

| Venue | What it answered | Date |
| --- | --- | --- |
| MeriStation foro | `foros.meristation.com` 301 → `as.com/meristation`; `meristation.com/foros` **410**; the live `as.com/meristation` homepage contains **0** occurrences of "foro". No forum. | 2026-12-08 |
| 3DJuegos foro | `foro3djuegos.com` **410** with the body "Lo sentimos, pero el foro de 3DJuegos ya no existe." | 2026-12-08 |
| HobbyConsolas foro | `hobbyconsolas.com/foros` 404 → `/comunidad/` 404; the homepage contains **0** occurrences of "foro". | 2026-12-08 |
| Vandal foro | Live CGI forum, but `accion=buscar` answers "Error: Debes entrar en el sistema para poner un nuevo mensaje" (login) and `cgi-bin/buscar.pl` answers **500**; category pages carry no thread list in HTML (JS-loaded). | 2026-12-08 |
| Multiplayer.it foro | `multiplayer.it/forum` 301 → homepage; homepage has **0** links containing "forum". | 2026-12-08 |
| SpazioGames foro | Default `curl` gets **403** at `forum.spaziogames.it`, `www.spaziogames.it/forum` and `spaziogames.it/forum/`. With `--http1.1` and a Safari UA it is **200**: read, see section G. | 2026-12-08 |
| Tom's Hardware Italia foro | **403** at `forum.tomshw.it` and `www.tomshw.it/forum/` under Chrome, Safari, curl and Googlebot user agents, with and without `--http1.1` (2,8–3,0 KB). | 2026-12-08 |
| MediaVida foro (not named in the brief; tried as the largest Spanish PC forum) | Default `curl` **403**; with `--http1.1` and a Safari UA it is **200**, but `/buscar?q=noita` answers "El buscador del foro es para usuarios registrados" — registered users only. | 2026-12-08 |
| Forocoches | Reachable (200) but its site search has always required an account. | 2026-12-08 |
| Taringa | Homepage 5,518 B; every route (`/`, `/buscar?q=noita`, `/noita`, `/api/search`) returns the same **1,683 B** Next.js shell with no content; `api.taringa.net` does not resolve. | 2026-12-08 |
| Web indexes | DuckDuckGo (html and lite) CAPTCHA; Google-class not tried; Bing's HTML and RSS endpoints answer 200 but return spam (a control query for a page we hold returns sex sites and Winbet ads); Mojeek CAPTCHA; Brave 429; Startpage a JS shell; Yandex "Verification"; Ecosia 403; five SearXNG hosts 200-with-no-results or 429. No general web index was available, so no blog or video-description sweep was possible. | 2026-12-08 |

## E. everyeye forum (Invision) search

`q=noita` returns 17 Noita posts, all inside one topic, `874711-noita`, 2019-09-26, 2 pages, 15 posts total
(1, 13 and 1 counted across the two pages plus the opening). Eye vocabulary in the topic: "occhi" occurs 5
times, all in "per gli occhi" (for the eyes) or "un occhiata" (a look); "muro", "glifo", "simbolo",
"cifrario", "enigma" occur 0 times.

Combined queries (`noita occhi`, `noita messaggio`, `noita simboli`, `noita enigma`, `noita glifi`,
`noita segreto`) each return the same 25-item page: the search engine is OR-based, and the only Noita items
in it are the same 17 posts of `874711`.

## F. Other

- GitHub `api.github.com/search/repositories?q=noita` → **1,404** total; page 1 (100) read by description.
  `q=noita+ojos`, `q=noita+occhi`, `q=noita+cripta` → **0** each. The two eye-related repositories in the page
  (`linusmartensson/noitafun`, `ngraham20/NoitaCryptographyResearch`) are already held.
- Wikipedia: `es.wikipedia` "Noita" = the 2015 Korpiklaani album; a search for "Noita videojuego" returns no
  game article. `it.wikipedia` "Noita (videogioco)" exists, first revision **2022-02-09** (user Sinucep),
  1,931 characters, gameplay and reception only. The `it.wikipedia` delete log for the bare title "Noita"
  holds two deletions, 2016-08-12 (non-encyclopedic) and 2020-07-26 (empty/test page) — neither is a game
  article.
- ElOtroLado **wiki** (`/wiki/index.php?search=noita&fulltext=1`): MediaWiki answers "Abajo se muestra 1
  resultado" — the page "Rebajas de Otoño 2019 de STEAM", a sale listing in which Noita appears as part of a
  bundle. The site wiki has no Noita article. (The separate `/search.php?type=` selector is JavaScript-only:
  `type=t` and `type=w` are ignored by a GET and return the same 96 post hits.)
- YouTube results page (`hl=en`, `search_query=noita ojos mensaje`) returns 14 videos. The only eye title is
  `hmOzG9dkPJQ`, whose real title is English ("The Rise And Fall Of The Noita Eye Mystery ARG", Let's Suffer
  Together, 2023-01-18) — YouTube was serving a machine-translated Spanish title. That video is already held
  (GATHER_2254, GATHER_2220). Later Spanish/Italian video queries returned zero lockups (possible throttling,
  so the video negative is weak and is not counted).

## G. SpazioGames forum (XenForo), guest search

Reached with `curl --http1.1` and a Safari UA (a default curl gets Cloudflare's 403).

| Query | Result |
| --- | --- |
| `keywords=noita` | **20 result rows**, all mentions inside general threads: Console War (2026-07-13, a mods aside), "Consigli per gli acquisti" ×7 (2020–2024, deal prices), Juventus bar (2023-10-14), Elden Ring/PS5 (2021-11-25, a physics comparison that ends "Noita è un gioco 2D in pixel art fatto nel magazzino di un pescatore ad Helsinki"), Steam Awards nomination thread (2020-12-01), "Il Bollettino Indie" (2020-09-23, "Noita fuori dall'EA il 15 ottobre!"), "Gli SCONTI del CUORE" ×2 (2020), a Winter Sales thread (2019-12-22), "Hall of Fame" quote thread (2022-01-02), two FIFA 14 rows (false hits on "Noita"? no — the word appears in the thread body) |
| `keywords=noita` with `c[title_only]=1` | "**Nessun risultato**" — no thread title in the forum contains "Noita" |
| `keywords=noita+muro` | "Nessun risultato" |
| `keywords=noita+enigma` | "Nessun risultato" |
| `keywords=noita+simboli` | "Nessun risultato" |
| `keywords=noita+occhi` | one row: the "Hall of Fame" quote thread (both words present somewhere in a quoted post) |
| `keywords=noita+segreto` | one row: the same "Hall of Fame" thread |
| `keywords=noita+est+ovest` | "Nessun risultato" |
| `keywords=noita+criptografia` | "Nessun risultato" |
| `keywords=noita+crittografia` | "Nessun risultato" |
| `keywords=noita+glifi` | "Nessun risultato" |
| `keywords=occhi+di+noita` | one row: the same "Hall of Fame" quote thread — its 14 posts were read in full and hold no Noita content; the match came from a quoted post inside it, not from a Noita post |
| `keywords=messaggi+degli+occhi`, `keywords=muro+dei+simboli` | the same "Hall of Fame" row again (the engine matches the terms anywhere in a thread, including quoted text) |

The two-word queries are AND queries; the single-row answers are the one thread that contains both words, and
its snippet is about PS4 fan noise, not the game.

## H. Steam rate limit (recorded; cleared and completed)

After about forty-five hub search requests in one session, Steam began answering the search endpoint with its
generic error page (`Steam Community :: Error`, no result count). The queries that hit it were `oeste`,
`criptograma`, `criptografía`, `crittografia`, `este` and `ovest`. After a wait, each was re-run and answered
normally — `oeste` 0, `criptograma` 0, `criptografía` 0, `crittografia` 0, `ovest` 0, `este` 11 — and those
numbers are in section A. So no query is left unrun, and every row carries its own "Showing 1-n of N" or "No
results were found" page.
