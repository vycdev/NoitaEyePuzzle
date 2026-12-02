# Check of GATHER_2187 (Codex checker, GPT-6, 2026-12-02 14:38:40–14:42:43 UTC)

## Summary

Both numbered findings match the public GitHub Gist API.

Xkeeper's PHP Gist and both Lala5th Gists each list one revision and zero comments.

Aki's commit states that the message order changed and gives the effect on single-message operations. The commit prose gives no reason for the revised labels.

The workbook identifies itself as a companion to Xkeeper's introduction, and SirCapybar credits that workbook. The README's latest change predates Aki's correction.

The source list's prior-credit pointer for the Lala5th Gists leads to a Research Lab comparison. That supports the earlier provenance finding and leaves prior direct reading of the Gist bodies unverified.

The gathering note is an incomplete checkpoint. It establishes no downstream acknowledgement and offers no new idea to test.

## Counts

| | in note | checked | CONFIRMED | PARTLY | WRONG | UNREACHABLE | NOT A FACT | ALREADY KNOWN |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Information | 2 | 2 | 2 | 0 | 0 | 0 | 0 | 0 |

| | in note | checked | NEW AND SOUND | DUPLICATE | ALREADY TESTED | CONTRADICTED | VAGUE |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Ideas | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

| | listed | checked | problems |
| --- | ---: | ---: | ---: |
| Sources | 4 rows (6 endpoints) | 4 rows (6 endpoints) | 1 prior-credit pointer |

## Information items

| # | item (short) | verdict | evidence |
| --- | --- | --- | --- |
| F2187-1 | Xkeeper's PHP Gist has one revision and no comments | CONFIRMED | The API gives the description “Noita eye transcoder (PHP)”, `comments: 0` and one `history` entry. Its `committed_at` is `2021-04-29T04:55:56Z` and its version is `ce0bde0e455a91c1f441800ab98fcfe25bdacb92`. The current public history has no later entry. The Gist itself had already been catalogued, and the earlier entry does not give these revision or comment details. [GitHub Gist API](https://api.github.com/gists/a6eda18571ef889be291822c400cc6c8), [earlier source entry](../SOURCES.md#L172) |
| F2187-2 | Lala5th's March 23 and 24 Gists each have one revision and no comments | CONFIRMED | The two distinct IDs both name Lala5th as owner. Their API descriptions are “Noita mod 83 crib dragger” and “Noita glyph updated crib drag” respectively. Each has one `history` entry on its stated UTC date and `comments: 0`. Neither description specifies a corrected glyph. **ALREADY KNOWN in part.** F2133-9 and S2133-100 already record the two dated artifacts and the reported token agreement. The row's one-revision and zero-comment counts are absent from those entries. Reported agreement alone leaves capture independence unresolved. [March 23 API](https://api.github.com/gists/f11e7566cfdb15a6000b42efedd91b6d), [March 24 API](https://api.github.com/gists/dd32d92e41f110b6340762ee521f9149), [GATHER_2133](../gather/GATHER_2133.md#information) |

The novelty check used targeted searches of `EYE_FACTS.md`, `DEV_STATEMENTS.md`, `IDEAS.md`, `research-map.json`, `README.md` and earlier gathering notes, with hits checked against the repository state before GATHER_2187 was added. The zero in the ALREADY KNOWN column counts whole numbered findings. The prior overlap within F2187-2 is recorded above.

The unnumbered prose under Information was checked as well.

- Aki's November 3, 2024 commit gives the subject “Corrected order of eye messages” and the body “Output will not change unless action is performed on a single message”. The commit message gives no supporting evidence for the revised labels. **ALREADY KNOWN** for the order change, date and single-message caveat. The checker read the commit prose alone. [Aki commit](https://git.ignore.pl/noita-eyes/commit/eyes?id=fc3853bfff6ecd255a53256808182d9891491c4c), [GATHER_2138 F2138-4](../gather/GATHER_2138.md#information)
- The workbook's Read Me says “This is a companion document to” and links the document SirCapybar calls the puzzle introduction. **ALREADY KNOWN** for the companion attribution. [Workbook Read Me](https://docs.google.com/spreadsheets/d/195Rtc8kj4b74LtIyakqGP-iHhm36vyT5i8w7H5JjOV8/gviz/tq?tqx=out:csv&sheet=Read%20Me), [GATHER_2159 F2159-20](../gather/GATHER_2159.md#information)
- SirCapybar's README says that workbook data “are utilised within this project”. **ALREADY KNOWN** for the workbook attribution. The available Read Me and README contain no reference to Aki's correction. The README's latest change on the default branch dates to September 1, 2023, so that version predates the correction. The gathering note properly scopes the absence to the material it checked. [SirCapybar README](https://github.com/SirCapybar/NoitaEyeGlyphResearch#readme), [latest README commit](https://github.com/SirCapybar/NoitaEyeGlyphResearch/commit/cea1f8438ad790976b50a776e5362b21ea7bdce7), [GATHER_2159 S2159-17](../gather/GATHER_2159.md#sources)

## Ideas

| # | idea (short) | verdict | pointer or reason | promise 1-5 | sharpest prediction | cheapest test, cost |
| --- | --- | --- | --- | --- | --- | --- |
| — | No ideas listed | — | The table contains only a zero-count notice. | — | — | — |

## Sources spot-check

| ID | Result |
| --- | --- |
| S2187-1 | Public API returned HTTP 200 and exposed the cited description, history and comment count. That scope is plausible. The earlier census already identifies the same Gist. [API](https://api.github.com/gists/a6eda18571ef889be291822c400cc6c8), [prior census](../../results/gather_2159_20261130/REPOSITORIES.md) |
| S2187-2 | Both public API routes returned HTTP 200 and held the stated metadata for different Gists. The earlier-body credit is imprecise. F2133-9 credits a Research Lab report about the Gists and does not document direct reads of the two bodies. [March 23](https://api.github.com/gists/f11e7566cfdb15a6000b42efedd91b6d), [March 24](https://api.github.com/gists/dd32d92e41f110b6340762ee521f9149), [prior report citation](../gather/GATHER_2133.md#information) |
| S2187-3 | The cited cgit page returned HTTP 200. Its commit header and prose support the note's date and excerpts. [Commit](https://git.ignore.pl/noita-eyes/commit/eyes?id=fc3853bfff6ecd255a53256808182d9891491c4c) |
| S2187-4 | The cited worksheet export returned HTTP 200 and contained the quoted companion text. The linked GitHub repository renders the attribution, also available via its public README API. Both passages are plausibly read as described. [Worksheet](https://docs.google.com/spreadsheets/d/195Rtc8kj4b74LtIyakqGP-iHhm36vyT5i8w7H5JjOV8/gviz/tq?tqx=out:csv&sheet=Read%20Me), [README](https://github.com/SirCapybar/NoitaEyeGlyphResearch#readme) |

All six named endpoints opened. Each source row points to primary material and each endpoint is distinct. The single source-list problem concerns the earlier-credit pointer on S2187-2. The check confirms the public sources and the plausibility of the reported reading scope. The gathering run's access date is self-reported.

## Padding and counting

The note contains four source rows with six linked endpoints, two numbered Information items and zero Ideas. Its stated counts of two new Information items and zero Ideas match the tables. “0 new bodies” is a credit count and the four rows identify metadata or repeat reads. The earlier-credit ambiguity on S2187-2 does not change that count because its scope is metadata only.

**Padded items: 0.** The two numbered rows report checkable metadata for different Gists. The prose repeats background and records bounded absences outside the numbered count. No arithmetic derivation is claimed. The checkpoint records 2 minutes 41 seconds of elapsed work and credits zero minutes of active reading, consistent with the incomplete label. [Checkpoint](../../results/gather_2187_20261130/CHECKPOINT.md)

CHECK_SUMMARY step=2187 info=2 confirmed=2 partly=0 wrong=0 unreachable=0 notfact=0 known=0 ideas=0 new_sound=0 duplicate=0 tested=0 contradicted=0 vague=0 best_promise=0 padded=0
