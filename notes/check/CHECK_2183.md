# Check of GATHER_2183 (Codex checker, GPT-6, 2026-12-02 14:43:58–14:50:34 UTC)

## Summary

Four of the five information rows are accurate as accounts of what the sources say.

Muddykat's release and commit prose documents desktop reading-order controls, per-pane web modes, a default fallback and ASCII shifts of 33 and 32.

Janoxigen's commit messages support the scanner history, and the archive supports both Tomster's conditional viewer description and the uncertainty about word boundaries.

SaltyOutcome's two fixed-gap additions and custom-gap addition all have the same UTC author date. The history alone cannot identify the settings used for an unlabeled screenshot.

All seven source rows were accessible through the linked materials or their public API and raw equivalents. Two archive rows revisit previously credited files.

The note proposes zero new ideas. Its checkpoint supports at most 90 seconds of reading against a 120-minute target.

## Counts

| | in note | checked | CONFIRMED | PARTLY | WRONG | UNREACHABLE | NOT A FACT | ALREADY KNOWN |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Information | 5 | 5 | 4 | 1 | 0 | 0 | 0 | 3 |

| | in note | checked | NEW AND SOUND | DUPLICATE | ALREADY TESTED | CONTRADICTED | VAGUE |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Ideas | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

| | listed | checked | problems |
| --- | ---: | ---: | --- |
| Sources | 7 | 7 | 3 flags across three rows (one search index and two previously credited archive files). All seven rows had reachable evidence. |

## Information items

| # | item (short) | verdict | evidence |
| --- | --- | --- | --- |
| F2183-1 | Desktop 0.3.1 trigram and ASCII support, proposed isomorph analysis | CONFIRMED · ALREADY KNOWN in part | The June 15, 2023 release says “Allows different reading orders for trigrams,” lists ASCII transformations, and puts isomorphism identification under “To Be Implemented.” Issue 4 proposes offering the analysis after either trigram or ASCII conversion. Configurable desktop trigram views were already recorded under S2159-73. [Release 0.3.1](https://github.com/muddykat-tech/Silmat-Auki/releases/tag/dev-0.3.1), [issue 4](https://github.com/muddykat-tech/Silmat-Auki/issues/4), [S2159-73](../gather/GATHER_2159.md#sources) |
| F2183-2 | Web pane isolation, default fallback and ASCII shifts | CONFIRMED | The January 30, 2024 author message says “without causing 'bleedover'” when updating other panes and “if it fails to find the latest, it'll use the default readmode.” The February 19 message says “access to 33 and the ability to switch to 32.” Both statements describe the author's design. [January commit](https://github.com/muddykat-tech/Silmat-Auki-Online/commit/cb7c82f74952caaac603d22b4e9897ee51b1ff1a), [February commit](https://github.com/muddykat-tech/Silmat-Auki-Online/commit/3355daad10eeb5261c1f5175c30cf1458eafd609) |
| F2183-3 | Janoxigen's breaker-pair, extension and crossBreeding changes | CONFIRMED · ALREADY KNOWN in part | The 2024 messages say “breaker-pairs are now unlimited size” on March 2, “only extending already found Groups” on March 4 and “Algorithm (crossBreeding)” on October 5. S2159-71 already describes the October algorithm's function of combining found groups into subsumed patterns. The pinned function docstring at lines 484–489 matches that description. The dated sequence adds provenance. [March 2](https://github.com/Janoxigen/LymmPatternScanner/commit/cb456199167b0b38985a4bb6c32b6e06aa08de72), [March 4](https://github.com/Janoxigen/LymmPatternScanner/commit/9570e7161da3f6c1d6407f13b8924fa53e8c79ce), [October 5](https://github.com/Janoxigen/LymmPatternScanner/commit/7ec2a3aa53f88faabc4cf32930c83623b7434a37), [pinned code](https://github.com/Janoxigen/LymmPatternScanner/blob/7ec2a3aa53f88faabc4cf32930c83623b7434a37/Pattern_scanner.py#L484-L489), [S2159-71](../gather/GATHER_2159.md#sources) |
| F2183-4 | Fixed and custom gaps, screenshot settings and the zero change | PARTLY · ALREADY KNOWN in part | GitHub author timestamps put gaps 8–10 at 13:41:10, gaps 11–13 at 16:11:44 and “Added Custom gap” at 23:11:55, all on August 23, 2024 UTC. They are separate commits on one date. The categorical screenshot claim goes beyond the history. A particular screenshot might contain enough visible information to infer the setting. The existing controls and Lymm's May 2026 zero-difference change already have credit in S2159-75, S2159-79 and F2159-23. [Gaps 8–10](https://github.com/SaltyOutcome/Eye_Gap_D-D/commit/3236c307c24da9e9cf97b3831ed5d040048e8d31), [gaps 11–13](https://github.com/SaltyOutcome/Eye_Gap_D-D/commit/e67b433b3e885e990ab25f6025f5a21381169ab0), [custom gap](https://github.com/SaltyOutcome/Eye_Gap_D-D/commit/6cf6030f7d9c7d91e66c4398d1f9c290c912f899), [Lymm's fork commit](https://github.com/Lymm37/Eye_Gap_D-D/commit/7524ce60244c1693791e25421846fee01e8fdeb0), [F2159-23](../gather/GATHER_2159.md#information) |
| F2183-5 | Conditional viewer rule and estimated word boundaries | CONFIRMED | On December 29, 2025, tomster12 says the “first and last values are both repeated inside the range,” conditional on the question referring to his viewer. On March 13, Lymm says “estimate some word boundaries” and sdlwdr questions whether the example is “definitively a word/phrase boundary.” F2167-4 covers a separate viewer scoring change. [December lines 68657–68681](https://github.com/lamia-zamia/Noita_eyes/blob/6dfd9022505e73b46e5481450cea65f2b9b0ef7f/corpus/threads/silm%C3%A4-cryptography-817530812454010910.md#L68657-L68681), [March lines 11234–11275](https://github.com/lamia-zamia/Noita_eyes/blob/6dfd9022505e73b46e5481450cea65f2b9b0ef7f/corpus/threads/silm%C3%A4-cryptography-817530812454010910.md#L11234-L11275), [F2167-4](../gather/GATHER_2167.md#information) |

## Ideas

| # | idea (short) | verdict | pointer or reason | promise 1-5 | sharpest prediction | cheapest test, cost |
| --- | --- | --- | --- | --- | --- | --- |
| — | No idea submitted | — | The row is a placeholder. I2159-1 proposes a narrower comparison of dated Eye Inspector catalogues with Macuyiko's fixed-top policy. GATHER_2183 does not formulate a broader crosswalk that can be assessed as an idea. [I2159-1](../gather/GATHER_2159.md#ideas) | — | — | — |

## Sources spot-check

I checked every row. The GitHub API supplied release bodies, issue prose and dated commit messages. I read the two pinned archive files through GitHub's raw route at the cited line ranges and opened the local community scan. The source bodies and passages match the recorded reading scope, subject to the locator and credit flags below.

| ID | check |
| --- | --- |
| S2183-1 | Both 0.3 and 0.3.1 release bodies and issues 3 and 4 exist. Both issue comment endpoints returned empty lists. **Search-index flag:** the filtered Issues page lists titles and serves as a locator. The issue detail supplies the proposal summarized in the note. [Releases](https://github.com/Muddykat-tech/Silmat-Auki/releases), [filtered issues](https://github.com/Muddykat-tech/Silmat-Auki/issues?q=is%3Aissue), [issue 3](https://github.com/Muddykat-tech/Silmat-Auki/issues/3), [issue 4](https://github.com/Muddykat-tech/Silmat-Auki/issues/4) |
| S2183-2 | Both short hashes resolve to Muddykat commits in the API history. Their January 30 and February 19, 2024 author dates and message bodies match the row. [Pinned API history](https://api.github.com/repos/Muddykat-tech/Silmat-Auki-Online/commits?sha=3355daad10&per_page=100) |
| S2183-3 | The pinned history contains 12 commits dated February 29 through October 5, 2024 UTC. The public all-state issues and releases lists are empty. [Pinned API history](https://api.github.com/repos/Janoxigen/LymmPatternScanner/commits?sha=7ec2a3aa53f88faabc4cf32930c83623b7434a37&per_page=100), [issues](https://api.github.com/repos/Janoxigen/LymmPatternScanner/issues?state=all), [releases](https://api.github.com/repos/Janoxigen/LymmPatternScanner/releases) |
| S2183-4 | The gap history contains the substantive additions. The six frequency entries have generic edit or upload messages. Gap issue 1 is a request to support a zero difference, with zero comments. Both repositories' public release lists were empty. [Gap API history](https://api.github.com/repos/SaltyOutcome/Eye_Gap_D-D/commits?sha=b3556c56c71b6037583cfd1d3aca9fe6e7484e3d&per_page=100), [frequency API history](https://api.github.com/repos/SaltyOutcome/EyeFrequencyGroups-/commits?sha=235b9dadcd6833197dbe9046adb3be312b3ac4d5&per_page=100), [issue 1](https://github.com/SaltyOutcome/Eye_Gap_D-D/issues/1) |
| S2183-5 | Lines 5677–5682 contain the March 28, 2025 hosting comments under “Deleted User.” The export supplies no author name for those comments. **Prior-credit flag:** the same archive file was already S2133-95. [Archive lines](https://github.com/lamia-zamia/Noita_eyes/blob/6dfd9022505e73b46e5481450cea65f2b9b0ef7f/corpus/threads/silm%C3%A4-novel-1063583558154854521.md#L5677-L5682), [S2133-95](../gather/GATHER_2133.md#sources) |
| S2183-6 | Both anchors lead to distinct conversations in one pinned file. The Markdown text supports F2183-5. **Prior-credit flag:** this file was already S2133-96. Its two anchors are two excerpts of that one source. [March window](https://github.com/lamia-zamia/Noita_eyes/blob/6dfd9022505e73b46e5481450cea65f2b9b0ef7f/corpus/threads/silm%C3%A4-cryptography-817530812454010910.md#L11195-L11285), [December window](https://github.com/lamia-zamia/Noita_eyes/blob/6dfd9022505e73b46e5481450cea65f2b9b0ef7f/corpus/threads/silm%C3%A4-cryptography-817530812454010910.md#L68615-L68720), [S2133-96](../gather/GATHER_2133.md#sources) |
| S2183-7 | The local report opens with its October 1–23 scope and a table of retrieved sources. The gathering note explicitly treats it as prior local work. [Community scan](../COMMUNITY_SCAN_20261023.md#coverage-and-dates) |

## Padding and counting

The note has no explicit numerical tally. Its tables contain seven source rows, five numbered information rows and zero ideas. Six rows group 11 public links to 10 underlying pages, and one row links a local source. The two archive files retain their original S2133-95 and S2133-96 credit, as step 2159 also records. Step 2179 credits the chart follow-up and points back to F2165-17 for the original posts. [Step 2159 credit](../gather/GATHER_2159.md#already-covered), [step 2179 sources](../gather/GATHER_2179.md#sources)

Zero whole items look padded. F2183-4 repeats the earlier zero setting in an otherwise substantive history row. The absence of readable Eye text and of certain discussion material appears in scope or status prose outside the numbered information items. The three ALREADY KNOWN flags count information rows with a documented prior subclaim. I searched the requested repository indexes, README and earlier gathering notes, and checked overlap against the record before the GATHER_2183 commit.

The checkpoint arithmetic gives 18 + 48 + 9 = 75 seconds through the first three batches. The last 15 seconds bring the upper bound to 90 seconds, compared with 7,200 seconds required. That is an upper bound on reading from the recorded intervals. [Step 2183 checkpoint](../../results/gather_2183_20261130/CHECKPOINTS.md)

CHECK_SUMMARY step=2183 info=5 confirmed=4 partly=1 wrong=0 unreachable=0 notfact=0 known=3 ideas=0 new_sound=0 duplicate=0 tested=0 contradicted=0 vague=0 best_promise=0 padded=0
