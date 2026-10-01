# Exact affine coordinate propagation

Three registered equal-plaintext window assumptions exclude a shared injective ciphertext-label coordinate map into F83 and F101. This is an exact finite certificate, independent of SMT. It excludes the common-deck affine action model under those assumptions; it does not identify the Eye cipher or decrypt any message. Unrelated arbitrary per-message initial decks and incorrectly matched plaintext windows remain outside the certificate.

The [predecessor-anchor audit](PREDECESSOR_ANCHORS.md) gives a weaker sufficient
alignment hypothesis: only the final L-1 actions of each L-symbol window need
match. The first ciphertext symbol anchors the entry state of that suffix,
so the same affine map still applies to all original L ciphertext pairs.
The arithmetic certificates therefore remain unchanged under this weaker
hypothesis. Equal first plaintext actions in the two late windows would
contradict the generic fixed-slot emission invariant and are unnecessary here.

`python scripts/affine_coordinate_search.py` regenerates the deterministic LF result in `results/affine_coordinate_search.json`. Runtime is about 0.25 seconds. The result contains every branch and a separate trace replay checker validates every recorded operation. No elapsed times or solver telemetry enter that file. The earlier bounded word search in `notes/AFFINE_ACTION.md` remains a passing incomplete search; this later coordinate propagation supplies the stronger field-specific certificate.

## Hypothesis and three correspondence pairs

The hypothesis is one unknown injective lookup `x[label]` into the coordinate field. Each corresponding window pair has its own arbitrary affine map `x[target] = a*x[source]+b`, with `a != 0`. No action codebook, alphabet size, numeric identity lookup, repeated literal prefix, or action alias is assumed. A common arbitrary initial deck label permutation is permitted, but only a global affine coordinate change is used as gauge. Affine-related per-message resets are also covered. All 83 labels occur in message bodies, and these windows exclude the leading markers; either marker-entry policy leaves this necessary window relation valid.

The certificate uses only these original map indices from the 14 registered comparisons in `results/nonlinear_feedback.json`:

| Index | Reference window | Other window | Length |
| --- | --- | --- | ---: |
| 12 | east4 at 68 | west4 at 71 | 30 |
| 13 | east4 at 68 | east5 at 69 | 30 |
| 6 | east4 at 51 | east5 at 52 | 12 |

Indices are zero-based in the original `values`, including the marker. The other eleven maps play no role in the exclusion. All three compared message pairs are in the last header family, so giving another header family a different initial deck does not avoid this particular certificate.

Each window is first reduced to its consistent injective partial label map. Map 12 includes the moved edge 79->63. Set `x[79]=0`, `x[63]=1` by a legitimate global affine normalization. Its affine map is then

```
g(z) = A*z+1,    A in Fq*,
```

and every nonzero A must be considered. Propagation follows known affine edges forward or backward. Once two edges of another map have both endpoint coordinates known, those two pairs determine its affine coefficients. Every newly forced coordinate must preserve injectivity, and every subsequent assignment must agree with an existing coordinate.

Map 12's chain

```
33 -> 77 -> 79 -> 63 -> 31 -> 69 -> 17
```

forces coordinates for labels 31, 33 and 69. Map 13 contains both 31->33 and 69->31, so its coefficients can then be derived. More edges give enough coordinates to derive map 6 where needed. A clash ends the branch. No arbitrary fitted table or permutation is introduced.

## Complete certificates

The saved certificate enumerates all 82 nonzero multipliers over F83 and all 100 over F101, including branches that reference-only short-path tests could reject earlier. Every branch ends in two distinct labels forced to the same coordinate. F83 traces use at most 34 recorded steps, F101 at most 38. A branch may terminate before map 6 is needed; the full three-map set rejects all branches.

Every branch stores the gauge labels, multiplier, and ordered operations:

- An action derivation names two actual input/output pairs and their affine coefficients.
- A coordinate derivation names an actual pair, its forward or inverse direction, the assigned label, and the coordinate value.
- The last step names the actual edge and two distinct colliding labels.

`verify_propagated_case` replays the stored assertions without calling the producing propagator. It checks each pair against the original partial maps, each coefficient against its two known point pairs, each modular inverse, each coordinate assignment, and the final injection collision. An independent agent rebuilt the algorithm and separately replayed all 182 saved branches, using only maps 12/13/6 and no aliases.

For a short F83 example, take A=1. The chain gives `x[77]=-1`, `x[33]=-2`, `x[31]=2`, and `x[69]=3`. Map 13 must be `h(z)=4*z-10` because it sends 2 to -2 and 3 to 2. Its edges 33->62 and 62->8 then force `x[62]=-18` and `x[8]=-82=1 mod83`. This collides with `x[63]=1`. Other multipliers have their own exact saved traces.

The rejection is field-specific finite arithmetic, while the lookup remains arbitrary and injective. F101 allows 18 unobserved coordinates and is still rejected. No timeout contributes to this conclusion.

## Calibration and recovery limits

The existing matched true affine-action plants use the same nine Eye event lengths and registered plaintext equality graph. The complete unknown-multiplier propagation leaves 81 candidates for the F83 plant and 97 for F101. Their actual multipliers, 9 and 23, survive; they force only 3 and 5 coordinates respectively. These sparse plants do not supply enough propagation connectivity for full recovery. Comparing to their true coordinates is calibration after enumeration, not a search oracle.

Fifty additional true-action plants per field verify that the true branch survives and every coordinate and action inferred in that branch agrees with the normalized true key. All 100 generated controls have a nonidentity reference and pass. F101 matched plants retain the square-subgroup restriction described in `AFFINE_ACTION.md`, so they are weaker than generic F101 action controls.

A separate dense F83 fixture uses complete affine permutations `2*z+7`, `5*z+9`, and `3*z+11`, with an unknown shuffled label-coordinate map. Without supplying its coordinates or true multiplier, propagation leaves only multiplier 2 and recovers all 83 coordinates exactly up to the two-point affine gauge. This richer affine-permutation supervision calibrates actual coordinate recovery when the graph connects enough. It is not an Eye crib, a matched sparse control, or plaintext recovery.

## Reference elimination and optional SMT

The script also solves each reference edge symbolically after fixing A. Each coordinate takes the form `s[label]*r[component]+t[label]`. The gauge forces one seed; reference cycles can force another seed or create a contradiction. Identical expressions on different labels reject A. This exact reference-only reduction leaves 81 multipliers for Eye F83 and 93 for F101, before the complete three-map propagation is applied.

The optional SMT path removes those reference equations, constrains every remaining used label to a distinct coordinate, and fills completely unconstrained labels with unused coordinates after SAT. An arbitrary unconstrained label permutation is not used as gauge. It retains bounded nonzero affine multipliers and offsets for the remaining training maps. Bit-vector products are widened to 14 bits before field reduction; maximum product plus offset is 10,100. The bounded-integer variant is also available.

Two original matched hidden-coordinate BV attempts used 1 second per multiplier and a 90-second total budget. Both ended unknown without a candidate. The true multipliers were included in the tested order and timed out, so this SMT calibration supplies no exclusion or recovery claim. Timed evidence is saved in the system temporary `noita_affine_coordinates` directory, outside the deterministic result. The two named records and their original hashes are also preserved in `results/affine_coordinate_solver.json`. For reproduction:

```
python scripts/affine_coordinate_search.py --solver-case plant83 --per-multiplier-ms 1000 --total-ms 90000
python scripts/affine_coordinate_search.py --solver-case plant101 --per-multiplier-ms 1000 --total-ms 90000
```

The search order is numerical and does not use the planted true multiplier. `--only-multiplier` explicitly supplies an oracle diagnostic parameter and can never yield a complete multiplier-refutation claim. Any future SAT map must replay all training windows; a held-out window is then checked separately. A coordinate candidate alone supplies no Eye action assignment or plaintext.

## Held-out correspondence overlap

With map 13, the late east4/east5 30-column comparison, withheld, the other thirteen comparisons already imply event plaintext equality for its relative columns 16 through 29: 14 preimplied columns. Columns 0 through 15 are 16 newly withheld event correspondences. The 14 old columns contain 12 distinct ciphertext label pairs. The new event columns contain 15 distinct pairs, two duplicated from the old set, leaving 13 newly distinct label pairs. Event equality columns and distinct affine equations are different counts.

The three-map exclusion uses map 13 in full and makes no held-out independence claim. Restricting that map to its preimplied columns leaves 73 F83 and 86 F101 multipliers unrejected by this particular propagation test; those passes are incomplete necessary-condition passes, not embeddings. This explains why the full certificate should not be presented as an independent prediction of all 30 late columns.
