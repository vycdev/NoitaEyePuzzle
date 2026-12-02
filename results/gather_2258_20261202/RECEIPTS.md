# Receipts — step 2258 (public code and data repositories)

Fetched anonymously on **2026-12-02** with a generic `research-reader/1.0` UA, a few requests at a time. No login,
account, star, fork, issue, comment, vote or contact. Bodies were kept in the ignored `generated/gather2258/` and are
listed in `MANIFEST.md`; nothing is reprinted here beyond one short line per body.

## New bodies (S-numbers as in the note)

| ID | URL | HTTP | Visible dates | Kept files | Short quote |
| --- | --- | --- | --- | --- | --- |
| S2258-1 | https://github.com/muddykat-tech/TheEyeRoom | 200 (page), 200 (raw files) | created 2021-03-23, pushed 2021-03-25 | `eyeroom/*.gml` (20 files), `ayeroom` tree JSON | "2 will trigger Isolation Mode which blacks out non-repeating eyes" |
| S2258-2 | https://gitlab.com/LaytonGB/noita-eye-message-tool | 200 (API), 200 (raw), 200 (live page) | created 2023-01-21T15:47:00Z, activity 2023-02-09T15:13:12Z | `laytongb_notes.txt`, `laytongb_process.ts`, `laytongb_data.ts`, `laytongb_page.svelte`, `laytongb_live.html` | "You can also try asking @Alias_Zed#7140 who first came up with the idea." |
| S2258-3 | https://github.com/fortunesfavored/noitadiamondletters | 200 | created 2023-02-24, pushed 2023-02-24 | `ff_eyedata.json`, letter/eye scripts (read in place) | `'0,1': "O", '1,0': "E", '0,0': "T"` |
| S2258-4 | https://github.com/baegll/noitapastebinbruteforcer | 200 | created 2023-01-18 | `pastebin.py` (718 B, read in place) | `requests.get("https://pastebin.com/" + path)` |
| S2258-5 | https://github.com/tomster12/analysis-sandbox | 200 | created 2024-08-14, pushed 2026-01-23 | `tomster_sandbox.ts`, `analysis-sandbox` README/index.html | "Small site built to test a more sandbox approach to analysing the Noita eye messages." |
| S2258-6 | https://gitlab.com/vclavreul/noita-eye-solver (**404**) → SWH origin `https://gitlab.com/vclavreul/noita-eye-solver.git` | 404 (GitLab), 200 (SWH) | SWH visits 2022-02-03, 2022-08-10, 2023-06-19; last commit 2022-06-28 | `vclav_README.md`, `vclav_main.rs`, `vclav_trigram_mod.rs`, `vclav_builder.rs` | "// Raw messages from https://docs.google.com/document/d/1s6gxrc1iLJ78iFfqC2d4qpB9_r_c5U5KwoHVYFFrjy0/edit#" |

## Closed bodies re-read for new facts

| Body | Already credited | Kept file | The one fact taken |
| --- | --- | --- | --- |
| Chris Mzz PDF (2023-05-03) | S2157-9 | `chrismzz_math_models.pdf` (414,420 B, sha256 d94b861a2c…), text extract `chrismzz_math_models.txt` | "the missing 42) is specific enough that positions 1 and 2 of a trigram never hit both left or both down" |
| defektu "Noita - Community Tools" | S2157-28 | `defektu_tools.html`, text extract `defektu_tools.txt` | "CheatEngine script gives player and eye coordinates (17-08-22)" |

## Query sets and their answers

| Query | Endpoint | Answer |
| --- | --- | --- |
| `noita eye`, `noita eyes`, `noita eye puzzle`, `noita glyphs`, `noita cipher` × {stars, updated} | `api.github.com/search/repositories` | 51 / 19 / 12 / 9 / 7; union 56; saved as `gh_*.json` |
| README-scoped: `"eye messages" noita in:readme`, `noita glyph in:readme`, `"eye glyph" in:readme` | same | 21 / 48 / 97, same population plus unrelated lists |
| 33 owner pages | `github.com/<owner>?tab=repositories` | four eye repos that the queries miss (two forks, two new) |
| gists `noita`, `noita eyes`, `noita glyph`, `noita cipher` | `gist.github.com/search` | 8 / 10 / 3 / 2; all eye bodies already known |
| GitLab projects `noita`, `eye messages`, `silmä`, `eyes` | `gitlab.com/api/v4/projects` | 39 / 3 / 0 / 100; one new eye body |
| Zenodo `noita`; OSF title; DataCite; Figshare; Hugging Face; npm; PyPI; archive.org; SWH; Gitee | see note table | all negative or unrelated except SWH's deleted repository; Gitee answers `[]` |

## Refusals (dated, not bypassed)

| Route | Answer |
| --- | --- |
| `codeberg.org/api/v1/repos/search?q=noita` | 429 "high influx of requests" (twice, 14:45 and 14:52) |
| `codeberg.org/explore/repos?q=noita` | 200 with a JS "Cookie monster" challenge |
| `grep.app/api/search?q=201013223304` | 429 |
| `searchcode.com/api/codesearch_I` | 404 (retired endpoint) |
| `api.bitbucket.org/2.0/repositories?q=name~"noita"` | 404 |
| `gitlab.com/api/v4/snippets/public` | 401 |
| `pypi.org/search/?q=noita` | JS client challenge |
| `html.duckduckgo.com/html/?q="Alias_Zed" noita trigrams` | anti-bot CAPTCHA page |
| `psbdmp.ws` | DNS does not resolve |
| `api.github.com` (core/commits) | "API rate limit exceeded" on roughly a third of calls |
