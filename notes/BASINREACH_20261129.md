# Basin reach of whole-message deck descent · Step 2061

**P6 passed with 4/4 exact nine-body reads at both 24 scrambled and 48 paired wrong cards.** All eight fresh decks reached score zero before kicks. The kicks made a difference on two new 48-card pilot starts and an archived 16-card scramble. The solver received the space move, space site and unmarked starting deck, with zero known letters. [Sealed P6 grade](../results/basinreach_2061_20261129/STAGE2.json)

| Date | Step | Solver and version | Known letters | Result | Budget |
| --- | ---: | --- | ---: | --- | --- |
| 2026-11-29 | 2061 | Whole-message deck descent with conflict-guided kicks, br2061-v1 | 0 | P6 passed. Exact reads 4/4 at 24 scrambled and 4/4 at 48 paired. Zero of four negative controls yielded a legal key. | Two workers. 600 CPU s per pilot and P6 run. Pilot 1,305.698 CPU s, P6 2,489.624 CPU s, extension 5,207.900 CPU s. |

## Correctness and pilot

The step 2046 scorer and nd2059-v1 rebuilt to their recorded hashes. The retained 16-card replay matched byte for byte after masking the native reader's elapsed CPU fields. All 48 planted toys scored zero. Lookahead matched independent enumeration on 96 menus, covering 21,172 distinct endpoints counted across menus and 32,368 native trial scores. The four full-size archived plants also scored zero. Every new synthetic plant was checked with both the native scorer and independent physical replay. [Stage 0](../results/basinreach_2061_20261129/STAGE0.json)

Both arms kept nd2059-v1 descent, including its equal-score steps. They ran an escape only after a complete sweep found no lower single swap and descent stopped. Lookahead scored 41,998 trials per menu across pairs of swaps and both 3-cycle orientations. Pricing supported a top-24 conflict-position menu at 0.078–0.129 CPU s per scan including ranking. Kicks drew two, three or four swaps among the same number of positions and kept a completed descent if its score was lower or equal.

| Arm | 24 scrambled | 48 paired | Archived stalls | New sheets CPU s | All pilot CPU s |
| --- | ---: | ---: | ---: | ---: | ---: |
| L · lookahead | 4/4 | 2/4 | 0/3 | 35.778 | 36.209 |
| K · kick-and-descend | 4/4 | 4/4 | 1/3 | 62.104 | 1,269.490 |

K recovered the archived 16-card scramble and both new 48-card paired cases where L stalled. Its two archived 48-card runs used the full 600 CPU s each. Of K's eight new reads, seven had all 1,027 names correct. The other met the 98% requirement and re-encrypted every body exactly. Arm K won on reads. Freeze commit `00432cfdf` was pushed before any fresh draw. [Pilot](../results/basinreach_2061_20261129/PILOT.json) · [Freeze](../results/basinreach_2061_20261129/FREEZE.json)

## Fresh P6

| Start | Exact reads | Identical named text | Legal replay keys | CPU s |
| --- | ---: | ---: | ---: | ---: |
| 24 scrambled | 4/4 | 4/4 | 4/4 | 22.812 |
| 48 paired | 4/4 | 2/4 | 4/4 | 22.851 |
| True deck, zero moves on every run | 8/8 | 6/8 | 8/8 | 43.947 |
| Uniform random deck | 0/2 | 0/2 | 0/2 | 1,200.005 |
| W4 | 0/1 | — | 0/1 | 600.004 |
| Matched glyph shuffle | 0/1 | — | 0/1 | 600.005 |

All recovered decks had zero wrong cards. The two nonidentical reads named 1,026 and 1,021 of 1,027 characters correctly and used legal keys that reproduced all nine ciphertext bodies in independent physical and coordinate implementations. Their matching true-deck controls showed the same naming counts. The four negatives finished at scores 396, 398, 391 and 390 for the two random starts, W4 and shuffle, respectively. The P6 seal preceded all grading. [Output seal](../results/basinreach_2061_20261129/STAGE2_SEAL.json)

## Report-only extension

| Starting corruption | Exact reads | Identical named text | CPU s |
| --- | ---: | ---: | ---: |
| 32 scrambled | 2/2 | 2/2 | 11.670 |
| 48 scrambled | 1/2 | 1/2 | 1,211.943 |
| 64 paired | 1/2 | 1/2 | 1,490.775 |
| Uniform random | 0/2 | 0/2 | 2,400.008 |

Both 32-card reads finished in ordinary descent. The successful 48-scrambled and 64-paired runs used 156 and 8,479 kicks, respectively. Their companions used the full 1,200 CPU s and finished at score 323 with 57 wrong cards and score 375 with 73 wrong cards, versus zero for each planted deck. The two random starts finished at scores 328 and 373 with 72 and 81 wrong cards.

The site-withheld arm ran the original nd2059-v1 descent at all 83 candidate sites on each of two fresh 16-card scrambles. The planted sites 65 and 8 were the unique score-zero winners. Both recovered decks were exact and replayed all nine bodies. The reads named 1,027 and 1,025 characters correctly. These 166 trials took 93.504 CPU s. [Extension and site receipts](../results/basinreach_2061_20261129/STAGE3.json)

The run started at 03:06:47 UTC and finished research after 6,900.782 measured awake seconds. The pilot, P6 and extension used 9,003.222 solver CPU s. All readable output came from synthetic practice sheets. The ignored task directory retains 10.46 MB of builds, sheets, sealed packets, final decks and equivalence certificates for replay. Temporary storage stayed below 1 GiB. [Retention manifest](../results/basinreach_2061_20261129/RETAINED.json)
