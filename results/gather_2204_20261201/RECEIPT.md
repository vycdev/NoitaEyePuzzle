# Receipt, gathering step 2204

Lane 1, Tier 1 gathering, 2026-12-01 UTC. Two clock intervals: 01:08–02:39 UTC (first session) and 10:32–11:07 UTC (continuation). The continuation is shorter than the 120-minute request; the two intervals together are about 126 minutes of wall clock, and reading time inside them is less because retrieval and drafting overlap. This file records the second interval only; the first interval is logged in `CHECKPOINTS.md`.

No cipher experiment, measurement, fit or family narrowing was performed. No Eye input, sealed work, private fixture or historical answer artifact was opened. All downloads went to the ignored `generated/` directory of this results folder.

## Reading blocks (clock readings from `date -u`)

| UTC | What was read |
| --- | --- |
| 10:32–10:34 | Prior notes and state brief; blocked Myyrmäki and Finna probes; no bypass. |
| 10:34–10:37 | Capital of Game Art *Pelien Vapaakaupunki* programme, 2022 and 2023 sections. |
| 10:37–10:39 | Vantaa event-calendar structured record; Vapriikki past-exhibition list. |
| 10:39–10:41 | Museum exhibition page; 2021 annual report, printed p.16. |
| 10:41–10:44 | 2022 annual report p.19; 2023 annual report p.24; Kultima’s 2022 review and exhibitions page. |
| 10:44–10:47 | 2023 DiGRA streaming paper, project and reflections; 2024 paper pp.166–172 and 178–179. |
| 10:47–10:52 | Album photographs: LORE sheet, 2018 envelope, space-version concept art, devlog printout, two framed notes, logo sheet, Wizard Physics station, 2016 genre sheet, 2020 timeline. |
| 10:52–11:07 | Official release notes 2020-06-24; archived English Studio page; Poikilo notice; Vantaan or CoGA calendars; 2024 paper pp.173–177; 2023 paper pp.4–10; 2021 report pp.15–18. |

Intervals include retrieval, image decoding and drafting. Reading time was not separately measured.

## Source bodies fetched (HTTP 200 unless stated)

| Body | Bytes | SHA-256 (first 16 hex) |
| --- | --- | --- |
| Kultima, “2021 – A Very Noita Year” (HTML) | 153,437 | `ef29043ccd996e59` |
| Kultima, “Exhibitions” (HTML) | 145,882 | `d09222d970722b6e` |
| Capital of Game Art, “Pelitaiteen pääkaupunki päättyy” (HTML) | 192,155 | `8ff833c0dc34a36e` |
| Capital of Game Art, *Pelien Vapaakaupunki* programme (HTML) | 296,175 | `f8cdfdb38a9e28d9` |
| Vantaa event calendar, tour record (HTML) | 827,480 | `9784358a3e88ddfc` |
| Vapriikki, Noita exhibition page (HTML) | 317,369 | `36de6dfff9ad10df` |
| Archived English Studio page, capture 2023-05-29 (HTML) | 79,779 | `e49a37487a6f2607` |
| Tampere museums, 2021 annual report (PDF) | 12,505,414 | `129657905a48e204` |
| Tampere museums, 2022 annual report (PDF) | 19,765,763 | `f054f0e23348508e` |
| Tampere museums, 2023 annual report (PDF) | 2,581,618 | `d5f7f5247d589a26` |
| Nolla Games, release notes 2020-06-24 (HTML) | 3,927 | `c5a6018a9b0fd8d4` |

Photographs read at full resolution (i.imgur.com, distinct files): LORE sheet `NyKY7Lp.jpg` 401,658 B `0a9329967da6541e`; 2018 envelope `xAtIgA3.jpg` 437,266 B `0515ba27da3e4959`; space-version art `2DWTQ31.jpg` 4,296,143 B `c10060b89aa7accd`; devlog printout `wAMnsqG.jpg` 3,366,998 B `573a13191c384f4a`; Wizard Physics station `cmwBIZ4.jpg` 2,494,527 B `b89cef5c492864bf`; logo sheet `tvh28sx.jpg` 2,604,401 B `b21884d69a2a8a7e`; sketchbook spread `FoTf6J0.jpg` 3,058,633 B `6d19e2da1daf9e78`; 2020 timeline `km4LzW7.jpg` 3,239,269 B `fd117952e33c6d76`; hacker-message panel `4uw4jYC.jpg` 511,935 B `47028c19d4c1938f`; pathfinding note `by9ywBs.jpg` 2,490,614 B `a67ba60b3b3b3157`.

## Blocked or absent

- `https://www.helmet.fi/...Noita__Peliidean_pitka_matka_nayttely(269126)` redirects to `helmet.finna.fi` and returns a Cloudflare challenge (403). Wayback CDX returned no capture for the Noita event.
- `https://api.finna.fi/v1/search` and `https://www.finna.fi/Search/Results` return Cloudflare challenges (403).
- `https://research.aalto.fi/en/persons/riina-ojanen` and publication searches return 403.
- `https://www.vapriikki.fi/en/pelimuseo/studio/` currently returns 404; the 2023 archive capture was used.
- The Vantaa calendar HTML is a scripted application; only its embedded `schema.org` block and indexed description were readable.
- These are access limits, not evidence that other photographs or pages do not exist.

## Generated material

The `generated/` directory held video downloads, frame dumps and full-resolution photographs used for the reads above. It is ignored by Git. After the note and this receipt were written, the large media files were deleted; the retained text and JSON bodies are listed above with their hashes. No bulk output is committed.
