# Exact joint-side gain on tiny controls

**Rule.** For each fixed insertion depth, enumerate every shared side vector with exactly `k` left-side labels. Compute all eligible repeated-event ranks from the common affine signs and count the distinct ranks. The minimum of that count across side vectors is a necessary lower bound on the plaintext inventory. It can exceed the incompatibility graph's exact chromatic number because the latter admits abstract colorings that no one shared sign vector realizes.

The menu was frozen before enumeration: 32 seeded cases each at N=5 and N=7, three common-first reset bodies of length six per case, with `k=(N-1)//2`. Exact graph coloring and full side enumeration covered every case (6 side vectors per N=5 case; 20 per N=7 case). An independent audit checked all graph edges and exact chromatic numbers, every minimizer, rank histograms, and literal permutation ranks: 4,750 event checks passed.

Ten of 64 controls show strict gain. Every listed case has graph chromatic number 2 and joint minimum 3; no side assignment attains two or fewer distinct ranks. Each graph has at most six vertices.

| Control | Exact graph chi | Joint minimum | Side assignments <= chi | Minimizers |
|---|---:|---:|---:|---:|
| N=5, case 3 | 2 | 3 | 0 | 6 |
| N=5, case 5 | 2 | 3 | 0 | 6 |
| N=5, case 11 | 2 | 3 | 0 | 4 |
| N=5, case 12 | 2 | 3 | 0 | 6 |
| N=5, case 17 | 2 | 3 | 0 | 4 |
| N=5, case 18 | 2 | 3 | 0 | 4 |
| N=5, case 28 | 2 | 3 | 0 | 6 |
| N=5, case 29 | 2 | 3 | 0 | 6 |
| N=7, case 1 | 2 | 3 | 0 | 10 |
| N=7, case 29 | 2 | 3 | 0 | 20 |

For a concrete certificate, N=5 case 3 has bodies `031423`, `041412`, `021410` (labels are digits), graph vertices as coefficient vectors and exact coloring `[0,1,0,1]` in `RESULT.json`. Its exact graph chromatic number is 2. All six legal side vectors attain joint minimum 3:

| x in label order 1,2,3,4 | Left labels | Distinct ranks |
|---|---|---|
| `(+1,+1,-1,-1)` | 1,2 | {0,1,3} |
| `(+1,-1,+1,-1)` | 1,3 | {1,3,4} |
| `(+1,-1,-1,+1)` | 1,4 | {0,1,3} |
| `(-1,+1,+1,-1)` | 2,3 | {1,3,4} |
| `(-1,+1,-1,+1)` | 2,4 | {0,1,3} |
| `(-1,-1,+1,+1)` | 3,4 | {1,3,4} |

This establishes a real stronger joint bound on the frozen tiny-control corpus. It is a finite capability demonstration, not a result on N=83 or on any actual ciphertext. Full per-case minimizers, exact coloring witnesses, edges, and histograms are retained in `RESULT.json`; source and menu hashes are in `STARTED.json` and `EXECUTION.json`.
