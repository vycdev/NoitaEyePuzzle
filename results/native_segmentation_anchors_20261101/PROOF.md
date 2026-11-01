# Sparse anchors at native thresholds

Positions are zero based and intervals are half open. This is a two-body supplied-string construction, not a nine-message construction.

## Construction and exact windows

Build `a` of length88 by assigning the next unused integer at each position, except for copies `24←0,25←1,26←2,54←30,84←60,85←61,86←62`. Thus the seven repeated labels occur at distance24 and every other label is a unique separator/guard. Set `b[p]=(a[p]+41) mod83`. Pair A is `(a,b)`; pair B is `(a,b')`, where only `b'[54]=39` changes. Label39 is absent from b. In particular `a[30]=a[54]=27`, `b[30]=b[54]=68`, while `b'[54]=39`.

The first symbols are0 and41, so both prefix cuts are0. There are no adjacent doubles. The distinct-label counts are81/81 for A and81/82 for B; all labels lie in0..82. Both body lengths are88≤136.

The exact raw windows, in source coordinates, are:

|pair|offset|interval|length|richness|literal count|
|---|---:|---|---:|---:|---:|
|A|−60|[60,88)|28|3|0|
|A|0|[0,88)|88|7|0|
|A|+60|[0,28)|28|3|0|
|B|−60|[60,88)|28|3|0|
|B|0|[0,54)|54|3|0|
|B|0|[31,88)|57|3|0|
|B|+60|[0,28)|28|3|0|

At offset0 in B, the left window cannot extend through54 because source27 would map to68 and39. The right window cannot extend left through30 for the same reason. Their positive overlap is[31,54), length23. Each has its own three repeated anchor pairs, so the overlap itself need not meet the length24 threshold. This is the explicit overlap-conflict switch.

## Isolation proof, including the separators

Here is a label-independent necessary-condition theorem: **for every choice of actual symbol names with either of these within-body equality patterns, every bijective interval of source richness at least3 has offset in{−60,0,+60}.** Arbitrary cuts, literal constraints, and length constraints can remove intervals; they cannot create another offset under this theorem. This quantification concerns these two equality patterns only, not all sparse-anchor strings or all native strings.

Every repeated source label occurs exactly twice, distance24 apart. Richness≥3 therefore requires at least three complete source duplicate pairs inside the interval. Bijectivity requires their target positions to be duplicate pairs as well. The possible first positions of source duplicate pairs are

`P={0,1,2,30,60,61,62}`.

For A the target set Q equals P; for B it is `Q={0,1,2,60,61,62}`. At offset d, each fully repeated source label must have its first position in `P ∩ (Q−d)`. Direct subtraction of these seven/six-element sets gives at least three matches only as follows:

|d|−60|−1|0|+1|+60|
|---|---|---|---|---|---|
|matched starts, A|60,61,62|1,2,61,62|all P|0,1,60,61|0,1,2|
|matched starts, B|60,61,62|1,2,61,62|all Q|0,1,60,61|0,1,2|

For d=+1, any three matched starts span both end clusters and include source positions2 and26. Their source symbols are equal, but target positions3 and27 have distinct unique symbols: a forward conflict. For d=−1, any three matched starts include source positions3 and27, whose symbols differ, while target positions2 and26 are equal: an inverse conflict. Both offsets are impossible. Every other excluded offset has fewer than three matched duplicate pairs, regardless of how the unique separators are labelled. This proves the isolation assertion. The compact certificate lists every blocked minimal triple span and its first conflict; it is a check of at most seven-element sets, not a large catalogue.

At the remaining offsets±60, each full scan domain is length28 and contains exactly the corresponding triple of repeated anchors. In the actual supplied labels it is bijective, has zero literals, and is maximal at both domain ends. At offset0, A is wholly bijective and B has exactly the two maximal windows above. This proves completeness of the window list without depending on either observer.

## Entire named G and exact closure convention

Both sides merge to exactly `(0,1,−60,60,88)`, `(0,1,0,0,88)`, `(0,1,+60,0,28)`. Ordered lengths are[88,88] and cuts[0,0]. Thus every named positional edge agrees, not merely its isomorphism class. There are144 distinct edges,28 components of size4 and32 components of size2: R176,J60,M3. The full canonical JSON equality additionally includes the entire edge and component lists. Its hash is `fb70c97866c321965e5658b717530748f7fcfe3bc73c32012b75bc10aca1638d` on both sides.

With two bodies, a permitted body-simple closure must use two distinct raw edges of the same offset with positive overlap. Reverse orientations are identified, and immediate inversion of the very same edge is excluded. A has none; B has exactly the two offset0 windows, so raw walks change0→1. The three merged offsets differ, so merged walks remain0. All counts are uncapped EXACT. This additional walk is segmentation multiplicity, not a new independent positional relation. The underlying positional graph's cycle-space rank is28 in both cases.

## What G forgot, and H reconstruction

H stores the same G, cuts, ordered actual label pairs on every union, and one position on either side when that position belongs to the original scan domain. Enumerate subintervals inside each union, test both map directions and thresholds, and test each available one-position extension. Every original raw window is included in a union and passes these tests. Conversely any accepted reconstructed interval cannot extend either way; bijectivity is hereditary under taking subintervals, so a longer valid extension cannot skip a conflicting first added position. It is therefore an original maximal detector window. The guards cover exactly those extension tests that leave a union. This proves exact reconstruction for any finite supplied bodies under these local detector definitions, when all such H data are retained.

In this witness G retains all88 offset0 positional equalities but discards the actual ordered pair at54. H records that its target changes68→39 while the source at30 and54 remains27. Accordingly a globally consistent offset0 map becomes two conflicting local maps, yet their union and every edge remain identical. Both independent observers, the H reconstruction, the exact two-body closure formula and an empty rebuild agree. This establishes failure of native raw-count/closure measurability with respect to G on the stated two-body domain.

It does not establish a changed old Boolean card, predictive family information conditional on G, positive support under a native cipher/source null, a sampling law, or a histogram-preserving channel. The supplied target histogram changes; the first symbols and source body are preserved, and target positions0..53 are preserved. Historical792 remains a qualified scaled result;790's incremental-information question remains unidentified;882 remains NOT_READY. No family point, recovered key bit or actual-message permission follows.
