# Step 2299 dated refusals and route failures (2026-12-08 UTC)

Yle (broadcaster), 04:46-04:48: /haku?query=, /search?query=, /uutiset/haku?query=, /aihe/noita,
  /api/search?query=, /haku/?haku= -> all the site 404 page (10,859 B); /uutiset?query=noita -> 632-KB news
  front page with the query ignored. Route refusal, not an absence of coverage; matches 2287's pair of 404s.
Google News RSS, 04:50: four queries (noita / noita yle / noita site:v2.fi / noita site:pelaaja.fi) each return
  zero <item> elements; endpoint not serving this client, so not counted as a date-scoped negative.
Wayback Machine, 04:05-05:12: CDX 504 on four broad queries; "Temporarily Offline" page on six narrower ones;
  only the queries cited in the note answered.
Dome.fi, 04:44: no response on either scheme (curl 000, exit 28) - host gone.
Gamereactor Suomi search, 04:52: /haku/?search=noita and /etsi/?q=noita both 404.
Vapriikki site search, 05:00: ?s=noita serves the results shell with no Noita result rows.
Suomen Pelinkehittajat Ry, 04:58: ?s=noita and ?s=nolla both an empty result page of identical size (51,825 B).
gamedev.place anonymous status search: zero statuses (held limitation, unchanged).
Not bypassed: Helsingin Sanomat paywall (held), Instagram, Facebook, Steam post history (all held).
io-tech site search, 2026-12-08: 100 hits for 'noita', none of them the game (all the ordinary Finnish word).
Mikrobitti, 2026-12-08: mikrobitti.fi 301-redirects to iltalehti.fi/bitti, so its archive is unaddressable.
