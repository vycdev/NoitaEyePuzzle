# Space-site screen audit · Step 2066

**Archived practice reads already answered the question with the space site withheld.** The frozen co2012-v1 reader screens and ranks sites internally. Steps 2012 and 2056 both supplied the starting deck and advance, with the site, move, move size and all letters hidden. The exact-repeat rule ended step 2066 at Stage 0. [Step 2012](DECKREADY_20261128.md) · [Step 2056](READERREACH_20261129.md) · [Audit](../results/sitescreen_2066_20261129/STAGE0.json)

| Date | Step | Solver and version | Known letters | Result | Budget |
| --- | ---: | --- | ---: | --- | --- |
| 2026-11-29 | 2066 | co2012-v1 audit, deck and advance supplied | 0 | Exact-repeat stop. Full-deck development site ranks 3, 1, 3, 2 at sizes 8, 10, 12, 14. | 12,600 awake s limit. Stage 0 checkpoint at 186.711 awake s. Four native screen calls used 0.012686 CPU s. |

The archived input format supplies the deck, advance and nine glyph bodies to the search. The two language tables are also supplied. For each of 83 ring positions, the reader calculates the sites read on straight advances up to and including the first visit to that candidate. The first space has already emitted its glyph when the move starts. If a body never visits the candidate, the whole body contributes required sites. The reader combines the requirements across all nine bodies and retains the candidate only if the required sites can fit in a legal 27-site bank. It ranks survivors by descending number of required sites, then ascending site number. This is the proposed first-space test in a form that also allows the bank to be unknown. The frozen input format accepts either a full known key for replay or an unknown space site for search. [Native screen](../scripts/dr2012_v1.cpp#L95) · [Ranking](../scripts/dr2012_v1.cpp#L539) · [Archived input writer](../scripts/rr2056_run.py#L79)

## Stage 0 checks

The ledger led to steps 1965, 1994, 2012, 2056 and 2063. The research map showed related supplied-crib and partial-move trials. The step-2056 source and seals establish the exact repeat. All ten archived plant inputs reconstructed byte for byte, and their site lists agreed with an independent implementation. All ten had the planted site in the top three. Step 2056 previously read all ten in 44.7–383.8 CPU seconds each, with 1,022–1,027 matching characters and nine-body exact replay. Its four controls were keyless at 1,200 CPU seconds each. Step 2012 previously read 4/4 fresh plants and its eight controls were keyless. Those are historical results. [Input seal](../results/readerreach_2056_20261129/STAGE2_SEAL.json) · [Step 2056 results](../results/readerreach_2056_20261129/STAGE2.json) · [Step 2012 results](../results/deckready_2012_20261128/STAGE3.json)

The reader and both language models rebuilt to their archived hashes. All four step-2063 planted keys re-encrypted all nine bodies. Native known-key decoding also matched all 1,027 characters on the size-8 sheet. On 15 toy decks of 13–17 cards, the screen retained every site admitting a legal replay under exhaustive two-card and three-card move checks, including all 15 planted sites. [Stage 0 receipt](../results/sitescreen_2066_20261129/STAGE0.json)

| Step-2063 development move size | Surviving sites | True site rank | Native CPU s |
| ---: | ---: | ---: | ---: |
| 8 | 6 | 3 | 0.003179 |
| 10 | 3 | 1 | 0.003081 |
| 12 | 5 | 3 | 0.003312 |
| 14 | 5 | 2 | 0.003114 |

The development ranks came from zero-search-budget intake calls. The duplicate stop left Gate B, the pilot, Stage 1b, P10, and the wrong-card and hole ranks unmeasured. The UTC start was 04:14:52 with 85 GiB free. The hash-matched build, language tables and intake transcripts are retained in this step's ignored directory. The original development sheets remain in step 2063's archive. [Tracked row](../results/sitescreen_2066_20261129/TRACKED_ROW.json) · [Retention and replay](../results/sitescreen_2066_20261129/REPRODUCE.md)

NEXT: Test a first-space screen that allows for unknown cards on fresh practice sheets with 16 marked deck holes.
