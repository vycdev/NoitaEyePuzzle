# Step 2258 — the public code and data repositories

Read-only gathering, lane 3. **Nothing was run, fitted, scored, simulated or decoded.** No eye input file was read,
hashed or searched; no glyph, trigram, window or panel was counted or measured; nothing was computed at 83, at 1,027 or
at any window length. Every number below is quoted from a source, is a repository or API date, is a count of pages or
files, or is hand arithmetic on numbers a source prints (each such case is labelled). No readable eye text appeared and
none was expected. No ledger, map, README or AGENTS file was touched; nothing was posted, starred, forked, created,
logged in to or contacted.

**Question.** What do public repositories actually hold about the eyes — transcriptions, glyph tables, solvers, OCR or
font work, dataset dumps, dated claims — and does any of it give a body, a date or a structural fact the record lacks?

**Five-line summary.**

1. The code layer is already nearly drained: five public GitHub queries return 56 repositories in total, every
   eye-relevant one is either already read in the record or trivially empty, and the continuation's extra routes
   (topic pages, author gists, sourcehut, Hugging Face, npm, Bitbucket, GitLab user pages, one archive) added one
   more body, so this step's harvest is seven bodies and not a new population.
2. The seven are a March 2021 GameMaker visualiser (TheEyeRoom), a January 2023 GitLab "read-order/rotate/reflect"
   helper, a February 2023 "diamond-walk" frequency-letter tool, a January 2023 crash-dump pastebin-path brute forcer,
   a 2024 node-graph text sandbox, one GitLab repository that no longer exists anywhere except the Software Heritage
   archive, and a two-day July 2026 solver workbench whose eye document restates the author's already-read `Eyes` repo.
3. The dates move two record facts: a working trigram constructor was committed on 2021-03-25, about four weeks before
   the earliest named trigram generator in the record, and a five-note "music mode" (one note per eye direction) exists
   five months before the July 2021 method folders the record already knows.
4. One provenance sentence is new to the record: a 2023 GitLab note attributes the "rotate or mirror trigrams until they
   point the same way" convention to a Discord user, `@Alias_Zed#7140` — a name the record has never carried.
5. Nothing readable appeared; the only structural claim worth testing is a 2023 document's positional remark that a
   trigram's first two eyes are "never both left or both down", which would explain ten of the 42 absent trigrams.

## Clock (`date -u`)

| sample (UTC) | stage | measured |
| --- | --- | --- |
| 14:14:17 | start; inventory of committed data files, the export index and the closed-repository screen | — |
| 14:19:20, 14:31:14 | GitHub query sets (five queries, two orderings), gist menu, gist and repository trees for the new candidates | 12 min |
| 14:45, 14:57:06 | other hosts: GitLab (39 + three extra queries), Codeberg, Zenodo, OSF, DataCite, Figshare, Hugging Face, npm, PyPI, archive.org, Software Heritage, Gitee | 29 min |
| 15:06:31, 15:13:01, 15:16:12 | reading: the six bodies the first pass found in full, the ChrisMzz PDF (a closed body) and the tool directory (a closed body) | 16 min |
| 15:16–15:33:10 | writing: the note, receipts, the pending rows, the artifact-budget check, four commits; interleaved quote verification and the novelty check against 2245's information rows | 17 min |
| 15:33:58 | continuation session starts; reads this note, the receipts, the manifest and the last commits | — |
| 15:35–15:51 | reading pass 2 (continuation): the shared-repo name sweep, the `Null-H3x` owner page and solver repository, the GitHub `noita`/`noita-eye` topic pages, sourcehut, Hugging Face models and spaces, npm, Bitbucket, GitLab `trigram` and the two GitLab user pages, five authors' gist pages, one grep.app retry, one Wayback attempt | 16 min |
| 15:51–15:55 | writing pass 2: this clock correction, the Stage 5 section, S2258-9, the receipts, the artifact-budget check, commit and push | 4 min |
| 15:55–16:04 | continuation 2: final route controls — GitHub `silmä noita`, `noita silmä`, `noita eye glyph`, `noita eye in:name`, `noita eyes in:readme`, `created:>2026-01-01`, topic `noita-eyes`; GitLab `noita eyes`; Codeberg retry; Kaggle dataset index | 9 min |
| 16:04–16:12 | writing pass 3: this row, the Stage 5 control paragraph, the receipts, the artifact-budget check, commit and push | 8 min |

Measured wall time **14:14:17 → 16:12Z (118 minutes)**. Across the three sessions roughly **82 minutes** were spent reading
pages or result lists (57 in the first session by its own count, 16 in the 15:34 continuation, 9 in the 15:55 one), about
20 minutes went to fetching and screening, and about 34 to writing; the split is approximate because fetching and reading
interleave, and
quote verification overlapped the writing. The reading floor of 120 minutes was **not** reached; the continuation's
stopping rule (110 minutes since 14:14) was, and the two agree to within the session gap. The reason is recorded rather
than smoothed over: the code layer closed after seven bodies, and every further route tried in the continuation — topic
pages, author gists, sourcehut, Hugging Face, npm, Bitbucket, two GitLab user pages, one full-text code index and one
archive — answered with a closure, a refusal or an unrelated result, and the final 15:55 pass of query variants added
only names already in the record. Stages 1–5 of the programme were completed; Stages
3 and 5 produced closures, not bodies, which is what the material supports.

## Stage 1 — inventory and duplicate screen (passed)

**What is already committed in this clone.** `data/raw/` holds unchanged public-source bytes (wiki snapshots, the
community sheets' exports, `ngraham_eyes.json`, `toboter_progress.txt`, `codewarrior_analytical.txt`, `lymm_alignments.txt`,
`mvelzel_*.md`, `xkeeper_noita_eyes.php`); `data/derived/` holds the lossless message rows and the trigram table. A "new
body" therefore has to add something those do not: an independent transcription, a dated claim, a document about the
eyes that the record has never read, or a tool whose *text* says something not yet in the record. A byte-for-byte second
copy of the same digit strings adds nothing; a copy with a different tail convention adds a provenance fact.

**Closed bodies screened against.** `notes/IDEAS.md`, `notes/EYE_FACTS.md`, `notes/DEV_STATEMENTS.md`,
`notes/GATHER_SHORTLIST.md` and all 126 `notes/gather/*.md`, with particular attention to S2131 (the pin comparisons),
S2200 and S2224 (`Azertinv/cipher_fuzzer`), S2219 (the repository-and-commit census), S2245 (the repository census and
its 93 sources), S2157 (the PAM5 line and the tool directory) and S2251 (the discussion layers). The decisive control is
`results/gather_2159_20261130/REPOSITORIES.md`, which already gives a disposition for each of the 51 repositories in the
`noita eye` search, including the three that look like leads and are not (`loganmcbroom/loganmcbroom.github.io`,
`Gijo2468/eye-config-noita` and `otbshs/Maples-…-trigram-Inverter`, the last two empty).

**The screen, run before any edit.** `grep -ril` over the record for every candidate name:

| candidate | hits in the record | verdict |
| --- | --- | --- |
| `TheEyeRoom`, `noitadiamondletters`, `noitapastebinbruteforcer`, `analysis-sandbox`, `noita-eye-message-tool`, `noita-eye-solver` | 0 | **new bodies** |
| `Lymm37/isomorph-viewer` | 0 by that name; the tool is `tomster12/isomorph-viewer` (S2159-28 lineage, S2229-47) and this repo is a **fork** of it (`fork: true`, created 2025-12-23) | **duplicate** (fork of a closed body) |
| `LaytonGB/eyeGlyphs` | 0 by that name; the repository is a **fork** of `lastCoyotes/eyeGlyphs` (S2157-29/30), same file list and description | **duplicate** (fork) |
| `loganmcbroom/loganmcbroom.github.io`, `Gijo2468/eye-config-noita`, `AnthonyP1992/1`, `otbshs/…` | already dispositioned in the 2159 receipt | **unrelated / empty** |
| `kaliuresis/cessation_generator` | the Cessation cipher, not the eyes; already in the record via `DEVELOPER_PRIOR_PUZZLES` | **unrelated** |
| `mvelzel/valimc` | a 21 MB Minecraft server; the search description is stale | **unrelated** |
| `turing-system/pipeline` | "A simple of use multithread python library" | **unrelated** |
| `pedro-la-goncalves/noita-eyes-braille`, `…/noita-eyes-mystery` | the 2159 receipt already records "Two Pedro tool links … returned 404" | **deleted, already recorded** |

## Stage 2 — GitHub, by query set and by author

**The query sets.** `api.github.com/search/repositories` with each query sorted by `stars` and by `updated`, 100 rows
per page, on 2026-12-02: `noita eye` **51**, `noita eyes` **19**, `noita eye puzzle` **12**, `noita glyphs` **9**,
`noita cipher` **7**. The union is **56** distinct repositories; `noita eye` alone already contains every repository the
other four add except `kaliuresis/cessation_generator`, `FortunesFavored/noitadiamondletters` and
`baegll/noitapastebinbruteforcer`. Three README-scoped queries (`"eye messages" noita in:readme`, `noita glyph in:readme`,
`"eye glyph" in:readme`) returned the same population plus unrelated `awesome-*` and vibecoded-game lists.

**Author pages, which name-search misses.** For 33 known eye-repository owners the repository list at
`github.com/<owner>?tab=repositories` was read (the public HTML page, not the API). Four eye-named repositories were
found that the five queries never return because they have no description: `Lymm37/isomorph-viewer` (a fork),
`LaytonGB/eyeGlyphs` (a fork), `muddykat-tech/TheEyeRoom` and `FortunesFavored/noitadiamondletters`. The rest of the
sweep was ordinary Noita modding, audio and Rust projects. This is the census's known weakness: name-and-description
search cannot see a repository whose name and blurb say nothing.

**Disposition.** 56 repositories = 6 new bodies, 2 forks of closed bodies, 4 empty or title-only, 1 unrelated-name
collision (`loganmcbroom`), 43 already read. No repository that carries eye text was left unclassified, and a
name sweep in the continuation matched all 56 names in the record. The seventh new body, S2258-9, sits **outside**
this population: it is a general solver repository with no eye word in its name or description, reached from the
`Null-H3x` owner page, which is the census weakness this step documented.

**Interface note.** The unauthenticated GitHub API answered `API rate limit exceeded` on roughly a third of the calls
(this host is shared with other lanes) and the repository *commits* endpoint was refused for the whole session; the
public HTML pages and `raw.githubusercontent.com` were used instead, which is why some dates here are the repository's
creation and last-push stamps rather than per-commit dates.

## Stage 3 — the other hosts close by list

| host and route (2026-12-02) | answer | result |
| --- | --- | --- |
| GitLab `api/v4/projects?search=noita` | 200, **39** projects | one eye body: `LaytonGB/noita-eye-message-tool` (new); `realgonzogames/lymms-binoculars` already S2219-17; `wuote` mirrors of the build-data repositories |
| GitLab searches `eye messages`, `silmä`, `eyes` | 200, 3 / 0 / 100 | no further Noita eye project; the `eyes` page is other people's eyes |
| GitLab snippets search | **401 Unauthorized** | refused (needs an account); no read |
| Codeberg API `repos/search?q=noita` | **429** "high influx of requests" | refused |
| Codeberg HTML `explore/repos?q=noita` | **200 with a "Cookie monster" JS challenge** | refused, not bypassed |
| GitHub gists `noita`, `noita eyes`, `noita glyph`, `noita cipher` | 200; 8 + 10 + 3 + 2 hits | only `Xkeeper0`'s and `sdlwdr`'s and `Lala5th`'s known gists are eye bodies; the rest are save wrappers, `xmonad` configs and one 3,153-line "1024 PROMPTS" gist |
| Zenodo `q=noita` | 200, **2** records | both SMASH-HCM cardiac-modelling deliverables; no eye dataset |
| OSF `filter[title]=noita` | 200, **1** node | an unrelated quick-files node |
| DataCite `query=noita`; `noita eye messages` | 99 / **0** | the 99 are Finnish folklore archive items (*noita* = witch) and SMASH-HCM; the phrase query is empty |
| Figshare article search `noita` | **0** | empty |
| Hugging Face datasets `search=noita` | 200, 2 | `wuote/noita-seeds-stats` (seeds) and an unrelated anime dataset |
| npm `text=noita` | 19 packages | Noita Together, noita-ts, a map viewer, a Chinese wiki bot; none about the eyes |
| PyPI `pypi/noita/json`; search page | **404**; JS client challenge | no package; the search page is a challenge, not a result |
| archive.org `"noita eye"`; `noita` | **0**; 158 items | streams and Finnish texts; no eye upload |
| Software Heritage origin search `noita-eye`, `noita`, `noita-glyph`, `noita-cipher` | 16 / 49 / 2 / 1 origins | adds one body: `gitlab.com/vclavreul/noita-eye-solver`, **deleted upstream** but archived |
| Gitee `api/v5/search/repositories?q=noita` | 200, **`[]`** | no public Gitee repository named for Noita; the Chinese community's code is on GitHub/Bilibili |
| grep.app code search for the canonical digit string (twice, 14:52 and 15:26) | **429** | refused; the only full-text code route tried |
| searchcode.com API | **404** (endpoint retired) | no route |
| Bitbucket repository search | **404** | no route |
| DuckDuckGo HTML (one query, for the `Alias_Zed` handle) | CAPTCHA/anti-bot page | refused; not retried |

The three "found, not read" items are the two deleted `pedro-la-goncalves` repositories (no Wayback capture either) and
the Chinese Tencent study sheet already recorded by S2251. Nothing else was refused except by login, CAPTCHA or quota,
and none was bypassed.

## Stage 5 — continuation: the remaining routes, and one more body

The continuation session (15:34Z onward) ran the routes the first pass named but had not finished, and the duplicate
screen over all 56 query repositories as a control.

**The name sweep.** Every one of the 56 repository full names returned by the five GitHub queries occurs somewhere in
`notes/` (one `rg -F -f` pass, 2026-12-02), so no query hit was left unclassified by the first pass; the census claim
holds on the record's own text.

**GitHub, second routes.** The `noita` topic page (`github.com/topics/noita`, 200) lists twenty repositories, all map,
save, multiplayer, patcher or spell-editor projects and none about the eyes; the `noita-eye` topic page is **empty** (no
repository cards). `Null-H3x`'s user page lists ten repositories, two of them eye-relevant: the already-credited
`Eyes` (S2245-50) and `h3x-cipherops`, which is new and is S2258-9. Five new-body or new-tool authors' gist pages
(`FortunesFavored`, `muddykat-tech`, `Null-H3x`, `tomster12`, `LaytonGB`) show **no public gist list** — 200 with an
empty list, so no snippet body.

**GitLab, second routes.** A `trigram` project search returns **12** projects, all NLP, code-search, diagram or
statistics projects and none about Noita. The two eye-project owners' user pages give the full project lists:
`LaytonGB` **13** projects (one eye project, the tool already read) and `vclavreul` **5** projects (the eye solver is
**absent**, confirming that the repository is deleted upstream and survives only in Software Heritage).

**Other hosts, second routes.** `sr.ht/projects?search=noita` answers 200 but renders the generic featured-project page
(no filtered result list), so the route yields nothing. Hugging Face **models** `search=noita` returns **5** unrelated
models (a game-joke model, a Japanese anime model, a toxicity classifier and two handles containing "noit"); Hugging
Face **spaces** returns **2** (`Nova-school/Noita-Fooling-Around`, `wuote/NoitaGPT`) whose `NoitaGPT` README (407 B) has
no eye, glyph or cipher mention. npm `text=noita eyes` returns **2,167** packages, the first page all Applitools
`eyes-*` tooling and unrelated. Bitbucket's repository search answers **302** to a location with no result page, so it
is a route closure, not a read. `grep.app` again answers **429** (third attempt, 15:50Z), and the Internet Archive's CDX
API answers **503 "Temporarily Offline"**, so the `neocities-eyesofnoita.zip` the 2023 Farewell page offers (S2215-17)
remains unread.

**What is new.** One body, `h3x-cipherops` (S2258-9). Its eye document is a summary of the author's own `Eyes` record,
so only the repository's separate existence, its stated intent and its "Ruled Out" table are new; no new information
item is counted from it (the model and the corpus source are already in the record through S2245-50 and S2215-17).

**Continuation 2 (15:55–16:04) — the last query variants, all closures.** Six further GitHub API queries were run to
test whether the census missed a differently named body: `silmä noita` and `noita silmä` return **0/0**; `noita eye
glyph` returns **10** repositories, all already read (`SirCapybar/NoitaEyeGlyphResearch`, `ToboterXP/EyeGlyphs`,
`codewarrior0/noita-eye-glyph-analyses`, `Azertinv/cipher_fuzzer`, `lastCoyotes/eyeGlyphs`, `FortunesFavored/
NoitaEyeGenCompiler`, `ChrisMzz/noita-math-models`, `Robert-Crabtree/EyeCrypt` and two empty titles); `noita eye in:name`
returns **31** and `noita eyes in:readme` **46**, and every eye-relevant name on both first pages (`dshebib/
noita-eyes-vectorized`, `ThePhoenix78/Noita_Eyes_Tool`, `FortunesFavored/NoitaEyesComplete`, `–/NoitaEyePy`,
`luna-niemitalo/NoitaEyeMystery`, `CptButtocks/NoitaEyes`, `Null-H3x/h3x-cipherops`) is already in the record; the
`created:>2026-01-01` slice returns **369** repositories sorted by update, whose only eye item is the already-read
`kylegrover/eyeyeye` (pushed 2026-11-30); and the `noita-eyes` topic page answers **200 with no repository cards**, as
`noita-eye` did. GitLab `noita eyes` returns **`[]`**. Codeberg's search answers **429** again (the fourth route
refusal). Kaggle's public dataset index returns **10** Noita datasets, all Dheerov's 2024-04-07 spell, perk and alchemy
sheets and none about the eyes. No new body, so no source, information or idea row is added by this pass; it is the
control that closes the naming variants the census could plausibly have missed.

## Sources

Distinct bodies read on 2026-12-02. ▲ marks a body already credited in the record: it earns no second source credit, and
only new facts from it are counted below.

| ID | Body, owner, dates visible on the page | What it contains |
| --- | --- | --- |
| S2258-1 | [`muddykat-tech/TheEyeRoom`](https://github.com/muddykat-tech/TheEyeRoom), created 2021-03-23, last push 2021-03-25, 4 stars, no description; whole tree read — `README.md`, `TheEyeRoom.yyp`, all 20 `.gml` files (27,339 B of script) | A GameMaker Studio 2 visualiser for the nine messages. Its own words: "Source code for the 'TheEyeRoom' program, a way to visualize the data set of (0,1,2,3,4)" and "The main purpose behind this tool is to make it easier to compare integer data in the form of the eye symbols." Ships the nine digit strings; features are message cycling, overlay-all, per-symbol selective overlay, an "Isolation Mode which blacks out non-repeating eyes", a numeric summation view, a direction-drawing mode and a **music mode**. No cipher claim and no result. |
| S2258-2 | [`LaytonGB/noita-eye-message-tool`](https://gitlab.com/LaytonGB/noita-eye-message-tool), created 2023-01-21T15:47Z, last activity 2023-02-09T15:13Z, 0 stars, no description; `README.md`, `notes/mäyrämestari help.txt` (818 B), `src/scripts/data.ts`, `src/scripts/process.ts`, `src/routes/+page.svelte`, plus the live page `laytongb.gitlab.io/noita-eye-message-tool` | A Svelte "Noita Visual Configurable Eye Trigram Helper": read-order numbers for up- and down-pointing trigrams, reflect and rotate with a target ("Up-pointing / Down-pointing / All"), output base, and a display of unique values and contiguous ranges. Its README calls it "a fast way to test simple ideas about the eye messages". Contains **two** panels only (`e1`, `w1`). The notes file quotes a Discord correspondent's three-step method and credits the idea's origin. Rotation/reflection is unfinished (`TODO fix rotation and reflection as per mayra's notes`). No result. |
| S2258-3 | [`FortunesFavored/noitadiamondletters`](https://github.com/fortunesfavored/noitadiamondletters), created 2023-02-24, 0 stars, no README; all nine files read (`main.py`, `eyeFuncs.py`, `letterMap.py`, `letterMapGenerator.py`, `vernierEye.py`, `cleanEyeData.json`, one `.pyc` set) | A "diamond walk": each trigram's five direction values are added as unit steps to a 2-D lattice position, and 21 lattice positions are mapped to the 21 most frequent English letters, in frequency order, with a Vigenère pass on top using key `RUBEDO` over the alphabet `BDMAGICKEFHJKLNOPQRSTUVWXYZ`. Ships its own nine-array transcription. No result; the commented-out "message" lines are unreadable strings. |
| S2258-4 | [`baegll/noitapastebinbruteforcer`](https://github.com/baegll/noitapastebinbruteforcer), created 2023-01-18, 0 stars; `pastebin.py` (718 B) read whole | A fifteen-minute script whose description is "potential noita eyes dmp pastebin finder thing". It reads a `.dmp` file and requests `pastebin.com/<every substring>` of its contents, printing any 200. It contains no eye data and no result; it is a hypothesis about where an answer would be published. |
| S2258-5 | [`tomster12/analysis-sandbox`](https://github.com/tomster12/analysis-sandbox), created 2024-08-14, last push 2026-01-23; `README.md`, `index.html`, `index.ts` (80,149 B) read in the entity and world-manager sections | "Small site built to test a more sandbox approach to analysing the Noita eye messages", linking the wiki page. A node-graph workspace with four panel types (`User Input`, `Preview`, `Split`, `Process`), draggable bezier connections, save/load and per-message delimiters; `Process` offers only case and space removal. No transcription, no statistic, no claim. |
| S2258-6 | [`vclavreul/noita-eye-solver`](https://gitlab.com/vclavreul/noita-eye-solver) — GitLab now answers **404 Project Not Found**; recovered from the Software Heritage archive (origin visits 2022-02-03, 2022-08-10, 2023-06-19; snapshot `8d8cc8d`, last commit 2022-06-28 "wip"); all seven files read (`README.md`, `Cargo.toml`, `src/main.rs`, `src/eye.rs`, `src/messages.rs`, `src/utils.rs`, `src/trigram/{mod,builder}.rs`) | A Rust skeleton that parses the nine digit strings, builds interleaved trigrams with an alternating top/bottom rule, converts a trigram to `first*25 + second*5 + third`, and offers a histogram helper. Its `messages.rs` credits the community Google Doc `1s6gxrc…` as its data source. No claim, no output, and the inverse conversion is arithmetically wrong (`second_num = value % 25 - third_num`). |
| S2258-9 | [`Null-H3x/h3x-cipherops`](https://github.com/Null-H3x/h3x-cipherops), created 2026-07-01T00:05:51Z, last push 2026-07-02T11:57:30Z, 1 star, 0 forks, no description; `README.md` and `docs/math-formulas/noita-eye.md` (3,468 B) read whole | An HTML "cipher ops" workbench: "77+ reversible cipher implementations", constraint propagators and an eye input mode. Its README says "The primary stress test is Noita Eyes … nine unsolved multi-message ciphertexts with a shared depth keystream" and "Solving Eyes is the byproduct of building a solver robust enough to handle arbitrary puzzle inputs". The eye document states a "Leading Cryptanalytic Model" (a message-independent position-indexed keystream, `C_i[t] = (P_i[t] + K[t]) mod N`) and a "Ruled Out" table. It cites `noita-eyes.neocities.org` as its corpus source and prints nine lengths (99, 103, 118, 102, 137, 124, 119, 120, 114; hand sum 1,036). No solved message, no output. Its eye text restates the author's already-read `Null-H3x/Eyes` (S2245-50), so only the repository's separate existence and its intent are new. |
| S2258-7 ▲ | [Chris Mzz., *About a Mathematical Model of the Eye Glyphs*, 2023-05-03](https://github.com/ChrisMzz/noita-math-models/blob/0177a4f0eaf9a9692d88bc3878b3930014bf8194/mathematical-model-eye-glyphs.pdf) — already **S2157-9**; re-read whole this step (15 pages) for its two structural remarks | Already credited; only new facts are counted (F2258-1, -2, -3). |
| S2258-8 ▲ | [defektu, "Noita - Community Tools" directory](https://docs.google.com/document/d/1oSY46-WCmytHvI-BtD0X2UkGX6jg9DFJ9oeFGsMKd1g/export?format=html) — already **S2157-28**, re-read for its date column | Already credited; one new fact (F2258-5). |

## Information

Ten items counted; four further readings are recorded as background in the limits. Each quote is exact as served.

| ID | Source, date read; exact excerpt | Why it may matter |
| --- | --- | --- |
| F2258-1 | S2258-1 (`Create_0.gml`): `enum EYE_POSITIONS { center = 0, up = 1, right = 2, down = 3, left = 4, newline = 5 }`, beside `enum MESSAGE_ID { E1, W1, E2, W2, E3, W3, E4, W4, E5 }` and a hard-coded constructor that pairs adjacent lines into trigrams; repository created 2021-03-23, committed 2021-03-25. | The record's earliest named trigram generator is Luucid's, dated **2021-04-22** (F2245-58; the repository's first commit is 2021-04-14, S2219-25). This tool's committed code constructs trigrams about **three weeks earlier**, so the "trigram tooling" start date moves back; the numbering and the E1…E5 label order are already the ones the record uses. |
| F2258-2 | S2258-1 (`scripts/drawUI/drawUI.gml`): "1 will trigger selective isolation of eye types", "2 will trigger Isolation Mode which blacks out non-repeating eyes (turns overlay mode on)", "0 will show summations of overlayed numbers"; objects `object_overlay_checker`, `object_trigram_checker`, `object_summation_checker/finisher` implement them. | Dates the overlay/repeat workflow to March 2021 in code, not just in later prose: a per-symbol overlay filter, a repeat highlighter and an addition view already coexist in one tool. The record treats these as community practice; this is an artefact with a date. |
| F2258-3 | S2258-1 (`scripts/getNoteFromData/getNoteFromData.gml`): `case 0: return "C"; case 1: return "D"; case 2: return "E"; case 3: return "F"; case 4: return "G"; case 5: return " "` with "purple" note glyphs drawn at line breaks (`drawEyeMessage.gml`). | A **one-note-per-direction** mapping on a five-note scale, dated **2021-03-25** — five months before the July 2021 method folders in S2159-1 and a different mapping from any of the three that record describes. The record's earliest *musical* idea is older, but it reads the trailer altar's arm marks (2020-12-15, F2245-15), not the eye messages; for the messages this is the earliest dated note mapping seen. |
| F2258-4 | S2258-1 (`Create_0.gml`): the nine messages are stored as concatenated digit strings ending each line in `5`, e.g. `"2010132233040411302321143130330040240005"`, with no source, capture date or credit anywhere in the repository. | The corpus lineage (interleaved digits, `5` as line end) reaches a 2021-03-25 tool with **no** citation, while the same symbols already carry four named credits in the record (Ninji + FuryForged 2021-03-25, RotBC + ToboterXP, ngraham20, the decompile match; F2245-24). The repository was created two days before the founding document's date, so this is a fifth uncredited copy of the same format — a provenance instance, not a new transcription. |
| F2258-5 | S2258-8 (tools directory, re-read): "GrandpaGameHacker#1172 : CheatEngine script gives player and eye coordinates (17-08-22)." The row links a Discord message, not code. | The record's dated coordinate route is the 2024-01-13 seed-based web tool (S2219-18); this entry puts memory-read eye coordinates **17 months earlier** (2022-08-17) and makes clear the coordinates were obtainable directly, not only by seed reconstruction. Nickname-only and login-walled, so it is a date, not a body. |
| F2258-6 | S2258-2 (`notes/mäyrämestari help.txt`, 818 B): "You can also try asking @Alias_Zed#7140 who first came up with the idea." and "The idea is that you try to transform (rotate or mirror) enough trigrams so that they have the same orientation." | The normalised ("make them all point up") reading is the convention every tool in the record applies; this is the only text seen that names an originator, `@Alias_Zed`, relayed by a Discord correspondent in a file committed 2023-01/02. The record has never carried that name, so the convention's provenance is one step less anonymous. |
| F2258-7 | S2258-2 (`src/scripts/data.ts`, `+page.svelte`): only `e1` and `w1` are present, and the live default view prints "Unique Values: 57" with a non-contiguous range list. | 57 is E1's per-message support as CodeWarrior0 prints it (F2245-43: "57, 57, 62, 61, 67, 65, 62, 68, 63"), so the tool's headline number is a per-panel count, not the corpus 83. Worth recording because a reader could mistake "Unique Values: 57" for a contradiction of the 83-value claim. |
| F2258-8 | S2258-3 (`letterMap.py`, `letterMapGenerator.py`, `vernierEye.py`): `heatMapLetter` pairs 21 lattice coordinates with letters in the order `O E T U Y R I N S H A W D L G F K M V C P`; `baseKey = ["R","U","B","E","D","O"]`; `modAlphabet = ["B","D","M","A","G","I","C","K","E",…]` with the comment `# 'BDMAGICKEFHJLNOPQRSTUVWXYZ'`; a commented-out `# baseKey = ["U","N","D","E","C","I","P","H","E","R","E","D"]`. | A dated (2023-02-24) instance of two record themes used together: the altar-derived keyword alphabet and an alchemical keyword (`RUBEDO`), on a letter assignment whose only justification is English frequency rank. No result is claimed; it is a method inventory entry, not a lead. |
| F2258-9 | S2258-3 (`cleanEyeData.json`): the nine arrays have lengths 98, 102, 118, 102, 136, 124, 118, 120, 114. Hand comparison with two printed sets: four equal the record's canonical 98, 102, 117, 101, 136, 123, 118, 119, 113 and five equal CodeWarrior0's printed 99, 103, 118, 102, 137, 124, 119, 120, 114 (F2245-43; re-read here in `data/raw/codewarrior_analytical.txt` line 81, whose nine figures sum to 1,036 by hand). | The file's nine lengths are a **mixture of the two published conventions** (E1, W1, E3, E4 canonical; E2, W2, W3, W4, E5 with one more), and the two conventions differ by exactly one character per panel (1,036 − 1,027 = 9), so the mixture is a per-panel keep/drop of the first symbol, not a different reading. No single source in the record prints this mixed set; it is a provenance fact about how such transcriptions were assembled, not a new reading of the panels. |
| F2258-10 | S2258-4 (`pastebin.py`): `path_list = [file_string[i: j] for i in range(len(file_string)) for j in range(i + 1, len(file_string) + 1)]` then `requests.get("https://pastebin.com/" + path)`; repository description: "potential noita eyes dmp pastebin finder thing i scraped together in 15 minutes". | The only dated statement in the code layer that someone believed the answer would appear as a public paste whose id is embedded in a local crash dump. It decides no eye property, but it dates a rumour the record's retraction tables do not carry. |

**Background, not counted.** (a) Chris Mzz's document argues the community numbering "does not satisfy a group structure"
("two rights don't make a left") and proposes `U∗U = R, U∗R = D, U∗D = L, U∗L = C` instead — a caution about reading the
labels as a group, with no glyph consequence. (b) The same document, on its 3-D projection, reports that "the set of
missing trigrams (the missing 42) is specific enough that positions 1 and 2 of a trigram never hit both left or both
down" (the source hyphenates "po-sitions" across a line; quoted de-hyphenated) and that four of 27 projected vectors are
absent (`(−1,−1,−1)`, `(−1,−1,0)`, `(−1,−1,1)`, `(−1,1,−1)`) — this is the one testable remark, carried as I2258-1
rather than as a finding, because it is the author's own scan and was not re-checked here. (c) Five of the 56
repositories are forks of closed
bodies (`Lymm37/isomorph-viewer`, `LaytonGB/eyeGlyphs`), empty (`Gijo2468`, `otbshs`, `AnthonyP1992/1`) or an
audio-project wiki with a stale description (`loganmcbroom`). (d) The 2024 "braille approach" is already in the record as
a thread and as ThomasElvangMoeller's implementation (S2133-27, S2219); the deleted `pedro-la-goncalves` repositories are
its GitHub-era remains and earn only a found-not-read row. (e) The TheEyeRoom author's later tool, `Silmat-Auki`
(initial commit 2022-12-17, S2219-3; already credited), keeps the trigram grouping, a selection view and an isomorph
view in Java (`scenes/TrigramView.java`, `scenes/IsomorphView.java`, `scenes/SelectionView.java`) but drops the 2021
music and summation features, so the 2021→2022 line is one of continuity in the overlay/trigram workflow, not of a
maintained music reading. (f) Both GitLab eye projects have **0 issues and 0 merge requests** (checked 2026-12-02),
matching the record's "ten repositories have 0 issues and 0 pull requests" (F2245-37) on a second host. (g) The
community's own canonical tool index ("The Emerald Tablet", re-read as CSV) lists thirteen tool rows and omits every
body found here — TheEyeRoom (2021), `noitadiamondletters` (2023), LaytonGB's helper (2023) and `analysis-sandbox`
(2024) are all absent from it — so the index is not exhaustive and a census built from it alone would miss exactly the
population this step had to reach through author pages. (h) S2258-9's "Ruled Out" table asserts that monoalphabetic
substitution, simple transposition, short-period Vigenère and per-message autokey are refuted by flat unigram and "no
coset-IoC lift"; these restate tests the record already holds, so only the dated (2026-07-01) community position is
noted, not a new finding; the workbench itself was not run.

## Ideas

Unrun. Each names its source, its prediction and a rough cost. Checked against `notes/IDEAS.md` and every gather note.

| ID | Idea, source, prediction, cost |
| --- | --- |
| I2258-1 | **The positional exclusion test.** [Chris Mzz's document, F2258 background (b)] predicts that no trigram has both of its first two eyes pointing left, and none both pointing down. Test the published 83 trigram support for `L`-`L` and `D`-`D` in components 1–2, then repeat for components 1–3 and 2–3, and for the same pairs under the up/down orientation split the record already uses. **Prediction:** if the claim holds, the absent 42 include ten specific trigrams (five `L L x`, five `D D x`) and the remaining absentees are not positionally explained; if it fails, the document's only checkable structural remark is withdrawn. Naming-free, ~15 min including a hand re-count of the printed support. Not in the record and not the same as the known absent all-centre trigram (CHECK_2251 I2251-15). |
| I2258-2 | **The diamond-walk letter map against a frequency-matched null.** [S2258-3] Map the 21 reachable lattice positions of the "sum the three direction vectors" walk to the 21 most frequent English letters, read all nine messages, and score the letter stream against a null that keeps the letter multiset and shuffles which position gets which letter. **Prediction:** if the lattice is a designed letter space, the observed assignment will beat, say, 95% of 1,000 shuffles on an English tetragram score; a flat result closes the "sum to a point, read the point" family at letter level. ~60–90 min, own null, no naming assumptions. Not in `notes/IDEAS.md` (the word "diamond" appears there only in unrelated rows). |
| I2258-3 | **Provenance of the normalised reading.** [S2258-2] The "rotate or mirror until all trigrams point the same way" convention is applied by every tool in the record; this note finds its only named originator (`@Alias_Zed`) in a 2023 file. Trace the convention through public, dated material — the 2022-12-30 wiki text that first carries the five orientations and the reading orders (F2245-4, F2245-49), the sheet's help cells, tool defaults, the 2021 Luucid commits — and ask whether any 2020–2021 artefact already states it. **Prediction:** if a 2021 tool already normalises orientation, the wiki's 2022-12-30 text is downstream and the "reading order" debate is a solver invention rather than a design fact; if not, the wiki (or the 2023 note) is the origin and every normalised tool inherits a late choice. Reading only, ~45 min. Related to but distinct from I2245-23 (which dates *generators*, not the convention). |

**Already covered, not counted.** Dating trigram generators is **I2245-23**; this note's F2258-1 is the fact that would
update it. Music mappings are covered by S2159-1/F2159-2–3. The PAM5 line is covered by S2157-21, -28, -29 and F2157-3,
-5, so the two PAM5-adjacent repositories found this step (`LaytonGB/eyeGlyphs` fork, `vclavreul/noita-eye-solver`'s
subtitle "attempt") add nothing. The braille idea is S2133-27/S2219. The "83 versus 57" question is F2245-43.

## Found, not read

| Item | Route and date | Why it is not a source |
| --- | --- | --- |
| `pedro-la-goncalves/noita-eyes-braille` (directory date 2024-09-04) and `…/noita-eyes-mystery` (2024-09-30) | GitHub **404** on 2026-12-02; Wayback CDX for both URLs returns `[]`; Software Heritage has no origin for either | Deleted with no archive; the names and dates survive only in the tool directory (S2157-28) |
| `sirreldar` "Earthquake Circle Manipulator" (2024-09-04) | The directory links `sirreldar.github.io/`; the record already read it as S2159-77/78 with no eye transcription | Kept as a link, not re-read |
| Tencent study sheet `神秘眼睛密文彩蛋研究` | script shell only, per S2251 | Already found-not-read |
| `GrandpaGameHacker` CheatEngine eye-coordinate script (2022-08-17) | Discord message link; no public code | Login-walled; recorded as a date only |
| `Alias_Zed` | no GitHub user answers to the handle; DuckDuckGo refused with a CAPTCHA | The name cannot be followed from this network |
| `neocities-eyesofnoita.zip` (offered by the 2023 Farewell page, S2215-17) | Wayback CDX API answered **503 "Temporarily Offline"** on 2026-12-02; the live neocities host is retired | No archive route this session; the site's text is already credited |

## Limits

- **Nothing was measured on the eyes.** The only arithmetic is on printed numbers: the nine array lengths of
  `cleanEyeData.json` compared with two printed length sets (F2258-9, hand), and the repository counts (5 queries, 56
  distinct). No glyph, trigram, window, period or panel was counted, and no formula was evaluated.
- **Dates are page dates, not commit dates.** The shared host hit the GitHub API quota repeatedly and the commits
  endpoint was refused for the session, so repository `created_at`/`pushed_at` (from the public pages) stand in for
  commit dates. A repository's creation date is not proof that its code was public then; only the SWH snapshot
  (S2258-6) carries commit-level dates.
- **Software Heritage is a recovery route with a known blind spot.** The archived `vclavreul` repository is only
  reachable because SWH crawled it; `RotBC/noita-eyes` (404 since the record's earlier note) has no SWH origin under
  either URL form, so its loss is confirmed rather than reversed.
- **The census is name-and-description bounded.** Author-page sweeps recovered four repositories that the queries miss,
  but a repository with no description, no eye-word in its name and no eye-word in its README remains invisible to every
  route tried; grep.app, the one full-text code index attempted, answered 429.
- **The `Alias_Zed` attribution is second hand.** The file quotes a Discord correspondent quoting an earlier Discord
  exchange; neither participant's words were read at source, and no date inside the file fixes when the convention
  started.
- **Forks were checked, not read.** `Lymm37/isomorph-viewer` and `LaytonGB/eyeGlyphs` carry `fork: true` and the same
  file lists as their parents; the rules treat a fork as covered, and no fork-specific commit text was read.
- **The continuation's closures are route-level, not population-level.** A 429 (grep.app, Codeberg), a 503 (Internet
  Archive), a 302 with no result page (Bitbucket) and a generic page (sourcehut) each close one route; a body reachable
  only through those routes would still be invisible. The GitHub topic pages were the closest thing to a second naming
  system and they add nothing.
- **No readable eye text appeared**, so the first-sentence rule does not apply; the step stops at reading.
