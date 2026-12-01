# Step 2219 receipts — tool version histories, 2021–2024

Read-only gathering. Nothing fetched here was executed; no repository script, solver or glyph computation was run.

## Request log (public APIs, generic client)

| Family | Requests | Notes |
| --- | --- | --- |
| `gh api repos/<owner>/<repo>` (metadata) | 28 + 12 | `gh` was already authenticated on this machine for read-only API use; no account action, post, star or clone was performed. |
| `gh api .../releases`, `.../issues`, `.../commits`, `.../commits?path=`, `.../contents/` | ~150 | Per-repository; contents calls were limited to the few files whose default or option value is quoted in the report. |
| GitHub search (`search/repositories`) | 5 | `noita eye`, `noita glyph`, `noita cipher`, `noita silma`, `noita trigram`; used only for inventory completeness. |
| GitLab API (project, commits, one raw file) | 3 | `realgonzogames/lymms-binoculars`. |
| wiki.gg API (`prop=revisions&rvprop=content`) | 2 | Returned all 60 revisions (50 + 10); scanned locally. `action=parse`/`raw` were not needed. |
| Fandom API (`prop=revisions`, `action=parse`) | 4 | Revision list, 2023-05-20 body, 2024-02-04 body, current wikitext. |
| GitHub wiki HTML (`_history`, two revision pages) | 4 | Silmat-Auki Home ×3, Lymm Reading Orders ×1. |
| Pinned Discord archive (raw GitHub, 2 files) | 2 | 5.35 MB and 3.37 MB, downloaded once to ignored `generated/`, machine-grepped, deleted at close. |
| Stack Exchange API (one question) | 1 | Question 119923 body only. |

No page was printed whole into the conversation; every fetched body was saved under `generated/gather2219/` and read with `grep`, `sed -n` or a short script, at most a few KB at a time.

## What was kept and why

- **Kept (small, quotable):** `CHECKPOINTS.md` (this directory) and the report `notes/gather/GATHER_2219.md` with its tables.
- **Deleted at close:** the downloaded archive threads, wiki JSON dumps, repository JSON listings, the 1.99 MB sums page, and all fetched source excerpts under `generated/gather2219/`, because the report quotes what is needed and the addresses are recorded.

## Clock

| Mark | UTC | Note |
| --- | --- | --- |
| start | 16:09:20 | clean clone at `6803aa71f`; origin/main identical |
| inventory closed | 16:19 | 28 rows, then 22 more from the repository search |
| release / issue / README / commit pass closed | 16:21 | all quotations in the report |
| wiki and Fandom scans closed | 16:40 | 60 wiki.gg revisions, 31 Fandom revisions |
| archive scan and corrections closed | 16:52 | tool-name reception, Fandom hex wording, ASCII display date corrected to 2021-10-15 |
| note and receipts written | 17:01 | 52 minutes of wall-clock reading; the 120-minute floor was not met |
