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
- **VK Play**: 901-byte bot block; review not read, and on 2026-12-08 the Wayback availability API has no snapshot
  for the review URL, so no archived substitute exists.
- **33bits**: live page Cloudflare-blocked; the 2026-08-08 Wayback capture was read in full in the fourth sitting
  (this now stands as a read body, not a refusal).
- **GameStar 2024 sale note**: live page Cloudflare-blocked; the same-day 2024-04-09 Wayback capture was read in the
  fourth sitting (a read body now).
- **DuckDuckGo / Bing / Mojeek / Google / Yahoo Japan**: bot challenges, consent shells or unrelated regional
  results; not used for discovery after the first attempts.
- **Google News article links**: resolved through the public `batchexecute` endpoint for the items whose bodies were
  read; no login or account was used.

## Continuation-session refusals (all dated 2026-12-08)

- **4Gamer site search** (`/search/?q=Noita`) returns a 209-byte shell; the game page's article list remains the only
  route to 4Gamer bodies.
- **Wayback CDX** prefix query for `4gamer.net/games/423/G042319/*` returned the archive's "Temporarily Offline" page.
- **GCORES `gapi/v1/search?keyword=Nolla`** returns `record-count: 0`; **indienova `/search?q=Nolla`** returns a
  1,167-byte shell with no result list.
- **Google News interview-term queries** in Japanese, Chinese and Russian (ten queries) return zero non-English maker
  interview; English controls return only bodies the register already holds.
- The two 4Gamer "Access Accepted" IGF round-ups (2019-01-21, 2019-03-18) are not indexed by the news feeds and are
  screened by title only.
- **Gry-Online's game URL** returns a 404 page (1,245 bytes); **3DJuegos' news tab** returns a 301 shell (293 bytes);
  **Vandal's game page** serves a hub with no preview or article list; **Kanobu's catalogue page** was reachable and
  read (no eye term).

## Third-sitting refusals and dated negatives (2026-12-08)

- **GamePro (`gamepro.de`)**: the Wayback availability API returns no snapshot for `gamepro.de/*noita*` or
  `gamepro.de/spiele/noita*`, and a domain-wide CDX filter on `noita` returns no rows. The outlet has no archived
  Noita body, so the earlier "no body" verdict now rests on archive evidence as well as a broken site search.
- **GAME Watch, Inside, gamebiz, Dengeki Online**: `/search/?q=Noita` returns 404 shells (651, 25,070, 32,119 bytes)
  and one 308 redirect; no Noita body is served.
- **Google News, `Noita entrevista` (es, pt), `Noita Interview`/`Noita Intervall` (de), `Noita wywiad` (pl)**: 53, 76,
  0 and 1 results; none is a Noita item. The Spanish and Portuguese sets are dominated by the homograph *noite*.
- **Gamereactor 中国 (`gamereactor.cn/video/439393`)**: reachable (200, 78,672 bytes) but carries only the held
  English interview's two-sentence Chinese blurb and clip catalogue — a localised duplicate, not a second source.

## Fifth-sitting refusal and close-out (2026-12-08, 07:50–07:56 UTC)

- **Google News, Japanese `ノイタ インタビュー`**: 100-item RSS (56,751 bytes) dominated by アニメ「ノイタミナ」
  interviews — the anime block's name begins with the same three katakana — plus one GameWith 4,966-hour player
  review. No Noita maker interview; the homograph mirrors the Spanish/Portuguese *noite* result. Reading stopped at
  the brief's 110-minute mark (07:53 UTC); the 120-minute floor was not reached for the reasons already listed, and
  no title-only item was counted.
