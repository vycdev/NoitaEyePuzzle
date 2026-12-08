# Step 2299 dated refusals and route failures (2026-12-08 UTC)

Yle (broadcaster), 04:46-04:48: /haku?query=, /search?query=, /uutiset/haku?query=, /aihe/noita,
  /api/search?query=, /haku/?haku= -> all the site 404 page (10,859 B); /uutiset?query=noita -> 632-KB news
  front page with the query ignored. Route refusal, not an absence of coverage; matches 2287's pair of 404s.
Google News RSS, 04:50: four queries (noita / noita yle / noita site:v2.fi / noita site:pelaaja.fi) each return
  zero <item> elements; endpoint not serving this client, so not counted as a date-scoped negative.
Wayback Machine, 04:06-04:40: CDX 504 on four broad queries; "Temporarily Offline" page on six narrower ones;
  only the queries cited in the note answered.
Dome.fi, 04:44: no response on either scheme (curl 000, exit 28) - host gone.
Gamereactor Suomi search, 04:52: /haku/?search=noita and /etsi/?q=noita both 404.
Vapriikki site search, 05:00: ?s=noita serves the results shell with no Noita result rows.
Suomen Pelinkehittajat Ry, 04:58: ?s=noita and ?s=nolla both an empty result page of identical size (51,825 B).
gamedev.place anonymous status search: zero statuses (held limitation, unchanged).
Not bypassed: Helsingin Sanomat paywall (held), Instagram, Facebook, Steam post history (all held).
io-tech site search, 2026-12-08: 100 hits for 'noita', none of them the game (all the ordinary Finnish word).
Mikrobitti, 2026-12-08: mikrobitti.fi 301-redirects to iltalehti.fi/bitti, so its archive is unaddressable.

Continuation session, 2026-12-08:
Yle, 04:50: /haku?q=, /haku/?query=noita&page=1, /api/search?query=noita&limit=20, /search?query=noita -> 404.
Yle topic ids 18-265134 and 18-274059 -> children's-television topics (Sanapyramidi, Missä päin?), not the game.
DuckDuckGo lite, 04:51: one site:yle.fi noita query answered (ten results: children's character, witch history,
  archive pages; no game article); next four queries got a bot challenge, so only one query is claimed.
Skrolli, 04:52: skrolli.fi/?s=noita -> one 2018 BBS-history article, ordinary word; no game body.
Tamperelainen, 04:52: tamperelainen.fi/?s=noita -> 200 page, zero Noita hits.
Konsolifin, 04:52: konsolifin.net/haku?q=noita -> 403.
Nifflas, 04:56-04:57: nifflas.com does not resolve; nifflas.lp1.nl serves a login form and was not entered;
  Bluesky archive 4,161 posts, oldest 2024-10-01 -> cannot hold the 2023-12-19 parent.
Gamereactor Suomi, 05:02-05:06: site search still 404, so the WordPress sitemap index was used instead (an index,
  not a refusal); the 2019 "Noita - Arvi Teikari haastattelussa" page is video-only (title + related videos, no
  transcript or blurb) and video is out of scope; two 2017 notes and two weekly video-show pages carry no design
  text. No source row for any of those four.

## Continuation three, 2026-12-08 05:09–05:20 UTC (one measured span)

| Route | Date | Result |
| --- | --- | --- |
| Aamulehti `?q=noita` | in span | 308 → 200, 513 KB, results client-rendered, no result markup |
| Turun Sanomat `?q=noita` | in span | 301 → 200, 542 KB, same shell |
| Kaleva `?q=noita` | in span | 200, 89 KB, only the query echo |
| Iltalehti `?q=noita` | in span | 200, 346 KB, no *noita* string at all |
| `vapriikki.fi/search/noita/` | in span | 200, 325 KB, result list script-loaded, empty in HTML |
| Bing, three Finnish maker-interview queries | in span | "no results" page for all three: endpoint not serving this client |
| Mojeek `"Nolla Games" haastattelu` | in span | 403 |
| searx.be | in span | anti-bot interstitial |
| Pelaaja/Muropaketti WP search `noita silmä`, `noita salaisuus` | in span | 20 recent unrelated posts, no Noita URL; OR-matching, unusable |
| `youtube.com/@NollaGames` | in span | serves a "SnoopSniper" feed, zero entries (wrong target, not a refusal) |

| `vapriikki.fi/noita-pelipaiva-vapriikissa/` and `tapahtumat/noita-paiva-pelimuseossa/` | in span | both 404 live; archived captures (2021-12-05, 2021-11-02) hold the event programme only, no design text (○, S2299-35) |
| `journal.fi` `/index/search` phrase `"Nolla Games"` and `"Environmental Station Alpha"` | 05:29-05:31 | zero articles in the federation metadata (S2299-36); metadata search, not full text |
| `theseus.fi` simple-search / discover / DSpace REST / oai | 05:31-05:40 | Angular shell or Cloudflare 403 challenge |
| `finna.fi`, `api.finna.fi` | 05:40 | 403 Cloudflare challenge |
| `is.fi/haku/?query=noita` | 05:44 | 552 KB Next.js shell, only the query echo; results client-fetched |

## Session six (2026-12-08, 05:37–05:45 UTC)

No refusal and no new negative route: the sixth session's requests all answered 200 (the blog's front page and five
year listings, the devlog's front page and pages 2–3). Its only negative is a coverage negative, not a refusal — the
language screen of the two maker text surfaces (F2299-28) — and both surfaces are held works, so it earns ○ rows.
The devlog's one five-bit string is the held `BACKGROUND` line and not a new find; IDEAS A59 already tested that
convention against the eyes (600 readings, best 10.714, p = .855, NOTHING).

Session eight (05:50–05:53), the two route families the first six sessions left untouched, both refused:
- Wayback CDX domain enumeration, 05:50–05:51: `pelit.fi` with the `noita` filter timed out after 30 s with 0 bytes;
  `pelaaja.fi` answered with the "Internet Archive services are temporarily offline" page (11,832 B). Same service
  degradation as 04:06–04:40; not a coverage negative.
- National Library digitised press, 05:51–05:53: `digi.kansalliskirjasto.fi/search?query=noita` serves a 4,041-B
  Angular shell with no *noita* string; `/api/search`, `/api/v1/search` and `/search/noita` each return the same
  3,597-B 404 shell. No body addressable anonymously; not a coverage negative.
