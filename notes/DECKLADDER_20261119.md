# DECKLADDER · step 1456

**The frozen 64-bit build failed the required 29-card replay.** It returned 1,427 distinct legal certificates for the opened English en0 plant. None reached the −2.46 readability floor, and both R2 and C1 abstained. The best of the 1,000 retained witnesses had 950/1,027 characters correct. The run stopped at Stage 0, so the largest passing deck size for this build is undetermined. [Baseline receipt](../results/deckladder_1456_20261119/BASELINE_DIAGNOSTIC.json)

| L1249, names unknown, readers supplied, 7/16 known | C1 characters correct / 1,027 | Certificates | Null |
|---|---|---:|---|
| 29 cards, frozen 64-bit build, opened en0, 600 s cap | Abstain | 1,427, zero at the floor | Unrun |
| 29 cards, historical fg1412, en0 / en1 / fi0 / fi1 at 1,200 s | 1,027 / 1,027 / 1,027 / 1,027 | 1 / 9,268 / 1 / 8,961 | Zero certificates, clean |
| 31, 33, 35 and 37 cards, planned cases | Unrun | — | Unrun |

The replay ended on its own in 229.625 s after 179,955 nodes at 783.69 nodes/s. The frontier filled at 1,609 states and evicted 111,801 states. The planted key's branch was evicted at depth 34. Its last recorded rank was 1,609, with all 578 suffix characters decoded. Peak resident memory was 405.05 MiB. The grader independently replayed all nine ciphertexts for each of the 1,000 retained witnesses and for the planted key. The failure was the absence of a qualifying certificate when the retained frontier ran out. [Sealed replay files](../results/deckladder_1456_20261119/BASELINE_SEAL.json)

The earlier fg1412 run had an effective frontier of 3,215 states and found the exact en0 certificate at 121.529 s. The archived solver input and the replay input differ in two tokens, the time limit and the path used to observe the planted branch. Both builds use the same 256 MiB ceiling, and the 64-bit masks take more space per state. The observed eviction makes the smaller frontier a plausible cause of the regression. Both builds would need the same effective state count to isolate that effect. [Prior grade](../results/freshgate716c_1412_20261118/JOB_GRADE.json) · [Baseline comparison](../results/deckladder_1456_20261119/BASELINE_DIAGNOSTIC.json)

The pinned executable, source, four scoring tables, −2.46 floor, C1 selector and four opened plant/answer pairs all verified. Each original key independently replayed all nine messages. The 29–37-card no-search audit, timed ladder, nulls and 5/8 fallback were withheld by the failed baseline. The historical 43-card point used 90% known text and first decoded a suffix character at depth 182, after 162 binary ties with product 2^162. A tie-growth fit and an estimate at 83 cards remain unavailable. [Pins](../results/deckladder_1456_20261119/PINS.json) · [43-card reference](../results/tieturn43_1443_20261119/STAGE1.json)

The clock started at 06:40:48 UTC with 96.51 GiB free. The single child was reaped within the 4 GiB watchdog and the 3.5-hour awake limit. The run used revealed synthetic practice, with no fresh gate credit or Eye input. [Generated-file manifest](../results/deckladder_1456_20261119/BULK_MANIFEST.json)

NEXT: Compare the 32-bit and 64-bit builds on the same opened 29-card en0 plant with both effective frontiers fixed at 3,215 states.
