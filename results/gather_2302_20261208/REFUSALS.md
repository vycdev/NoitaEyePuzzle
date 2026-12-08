# Step 2302 refusals and route limits

- **GameStar live pages**: Cloudflare 403 on 2026-12-08; the 2017 article was read through its 2017-07-27
  Wayback capture. The 2024 sale note and 2022 physics-list page 2 remain title-only.
- **Famitsu site search**: client-rendered shell; `/api/search` returns count 0 even for ゼルダ. The 2018-11-14
  body was located by a one-day Wayback CDX enumeration of `famitsu.com/news/201811/14*` (138 captures, 29 bases).
- **denfaminicogamer WordPress API**: timed out after 30 s with zero bytes; its held tag page remains the route.
- **Wayback CDX**: timed out or returned "Temporarily Offline" on prefix queries for `ixbt.games`, `cubiq.ru`,
  `33bits.es`, `ppe.pl`, `vkplay.ru`; these are route refusals, not bodies.
- **IGN Russia / GamePro / Gry-Online / IGN Brasil / Vandal search / 3DJuegos search**: shells with no Noita item.
- **indienova**: 404/405; **游研社** and **GCORES API**: zero Noita items.
- **VK Play**: 901-byte bot block; review not read.
- **33bits**: Cloudflare block; review not read.
- **DuckDuckGo / Bing / Mojeek / Google / Yahoo Japan**: bot challenges, consent shells or unrelated regional
  results; not used for discovery after the first attempts.
- **Google News article links**: resolved through the public `batchexecute` endpoint for the items whose bodies were
  read; no login or account was used.
