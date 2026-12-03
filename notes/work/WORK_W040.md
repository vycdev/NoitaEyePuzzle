# W040 — Certify the three-coordinate PAM5 capacity ceiling (Codex worker, GPT-6.2 Sol, 2026-12-03 09:06:36–09:12:53 UTC)

## Result

The literal three-coordinate PAM5 grid holds at most 81 glyph types when every pair in the same complementary parity pool must have squared distance at least four.
Disjoint conflict matchings give the upper bounds, and independent point sets attain them in all four pools.
The verified capacity falls two short of the published 83 Eye glyph types for every common direction-to-level bijection.
The result excludes this fixed distance rule and partition. Sequence-dependent distance rules and the Eye encoding remain unknown.

## Test as fixed before running

Fixed at 2026-12-03 09:08:54 UTC. The grid is `{-2,-1,0,1,2}³`. Each glyph type occupies a distinct point under a common direction-to-level bijection in all three coordinates. Use the eight coordinate parity classes and merge each with its bitwise complement, giving four disjoint pools. Distinct points in the same pool must have squared Euclidean distance at least four. There is no cross-pool distance requirement. The sole Eye datum is the published distinct-type count, 83, from fact 1. No corpus file or glyph identities enter the calculation. [Eye facts](../EYE_FACTS.md#existing-record-collected-before-the-new-eye-measurements)

Construct the four conflict graphs by testing for squared distance strictly below four. Prove that every edge crosses the parity classes within its pool. For each graph, find a matching by augmenting paths. A matching of size `m` bounds the independent-set size by `|V| − m`. Record the larger parity class as the candidate independent witness. In a separate verifier, reconstruct the edges from the body diagonals of unit cubes and compare them with the direct distance rule. Check membership and disjointness of matching endpoints, check all pairwise witness distances, and require equality of the upper and lower bounds for every pool. Sum the four verified optima.

Run all `10³ = 1,000` two-level subcubes, choosing any two of the five levels independently per axis. Compare matching bounds in their 4,000 pool graphs with direct enumeration of all `2⁸` subsets per subcube. When all three gaps are one, each of the four diagonal conflicts is disjoint and the total optimum is four. Every other subcube has total optimum eight. Check the full-grid partition and conflict edge set under all `5! = 120` common direction renamings by pulling their labels back to physical levels. The proof covers all these bijections as graph isomorphisms. These are exact controls for one distance rule and one partition. There is no statistical null or significance threshold.

An independently certified maximum below 83 gives SIGNAL as an exact contradiction of the specified embedding. An independently verified legal selection of 83 points rejects the proposed ceiling and also gives SIGNAL as a counterexample. An incomplete certificate or a cap gives UNCLEAR, and a failed control or inconsistent verifier blocks grading. Use standard-library Python, one process at a time, with a 60-second timeout per program. No plaintext trial or recovery gate is part of this test.

Targeted searches of the idea ledger and research map found the gathered prediction and a historical PAM5 withdrawal. The gathered note gives an explicit candidate matching and records that its paper checks had yet to run. The checker confirms the conditional argument and leaves the historical rejection procedure unresolved. This screen independently constructs and verifies the four matchings, verifies attainment, and checks the full renaming and subcube menus. [Idea ledger](../IDEAS.md) · [Research map](../../data/research-map.json) · [Gathered proposal](../gather/GATHER_2157.md#ideas) · [Checker](../check/CHECK_2157.md#ideas)

## What was run

Ran from the repository root with Python 3.9.6, sequentially with a 60-second timeout per program. The run spanned 2026-12-03 09:11:06–09:11:10 UTC. Construction took 0.324 seconds and verification took 3.126 seconds. [Matching script](../../scripts/work/W040/certify.py) · [Independent verifier](../../scripts/work/W040/verify.py)

```sh
python3 -B scripts/work/W040/certify.py
python3 -B scripts/work/W040/verify.py
```

## Results

Two distinct points of the same parity class differ by a nonzero even amount in at least one coordinate. Their squared distance is at least four. Points of complementary parity differ by odd amounts in all three coordinates. A squared distance below four therefore requires three absolute differences of one, exactly the opposite corners of a unit cube. Every conflict joins the two parity classes, so each pool graph is bipartite.

| Parity classes (`0` even, `1` odd) | Class sizes | Conflicts | Disjoint matching edges | Upper bound | Independent witness |
| --- | ---: | ---: | ---: | ---: | ---: |
| `000` and `111` | 27 and 8 | 64 | 8 | 27 | 27 |
| `001` and `110` | 18 and 12 | 64 | 12 | 18 | 18 |
| `010` and `101` | 18 and 12 | 64 | 12 | 18 | 18 |
| `011` and `100` | 12 and 18 | 64 | 12 | 18 | 18 |
| Total | 125 | 256 | 44 | **81** | **81** |

Each disjoint conflict edge forces at least one point out. The verifier checked the 44 edges for pool membership, validity, and distinct endpoints. The larger parity class is independent in every pool, so it attains its upper bound. These four witnesses can coexist because the distance rule applies within pools. The verifier regenerated all 256 edges from unit-cube diagonals and independently reproduced them with the direct distance rule. [Matching and witness coordinates](../../results/work/W040/certificate.json)

There is also a direct matching proof. In the homogeneous pool, match each all-odd point to its doubled coordinates. For a mixed pool, order the axes so the smaller class has odd coordinates `a,b` and even coordinate `c`. Match `(a,b,c)` to `(2a,2b,c/2)` for `c = ±2`, and to `(0,2b,a)` for `c = 0`. Both branches move each coordinate by one in absolute value. Each branch is injective, and the first coordinate separates their images. Thus every smaller-class point has a distinct conflict partner. [Gathered matching](../gather/GATHER_2157.md#ideas)

All 4,000 subcube pool bounds agreed with brute force across 256,000 subsets. The 64 subcubes with three unit gaps each held exactly four points. The other 936 each held all eight. [Subcube bounds](../../results/work/W040/subcubes.csv)

Every common direction-to-level bijection induces a bijection of labeled triples to the same grid. Pool membership and conflict adjacency are pulled back along that bijection, so matching and independent-set sizes are preserved. For all 120 maps the verifier reproduced the transported partition and edge set by direct evaluation of all labeled point pairs. The published count of 83 exceeds the verified exact maximum of 81. [Verification receipt](../../results/work/W040/verification.json)

## Limits

The exclusion assumes a fixed injective embedding, the four complementary coordinate-parity pools, and a distance rule on every pair of occupied points in the same pool. Different partitions or dimensions, and rules requiring separation only on selected transitions, remain UNKNOWN. The comparison uses the published support count alone. There is no plaintext candidate or recovery-gate result. The historical reason for withdrawing the community PAM5 proposal remains unresolved.

## Next

If a concrete sequence-only PAM5 rule is proposed, screen the distance of consecutive uses within each pool under the 120 common mappings and replay any surviving mapping by position. Allow 20 minutes in a separate work item.

WORK_SUMMARY id=W040 verdict=SIGNAL readable=no gate=none eye_data=no minutes=6
