# Weighted small-pool packing bound

Let `A` be the `n` observed labels, partitioned into `K` legal plaintext pools. A pool of size `s >= 4` contributes one class while using `s` labels, hence `1 <= s/4`. A legal pool of size `s <= 3` contributes

`1 = s/4 + (4-s)/4`.

Summing over the partition gives

`K <= n/4 + (1/4) * sum_(small pools S) (4-|S|)`.

The small pools form a disjoint packing of known legal subsets of sizes 1..3. Let `W` be the maximum of `sum_(S in packing) (4-|S|)` over all such pairwise-disjoint legal subsets. Then every valid partition satisfies `K <= floor((n+W)/4)`. This can strengthen the per-label recency bound because it uses compatibility between candidate small pools. It remains only a necessary upper bound; a packing does not construct a full legal partition or plaintext.

`packing.py` computes `W` exactly by memoized bitmask dynamic programming. At each step it chooses the lowest remaining label and either leaves it unpacked or selects a candidate legal subset containing it and removes that subset. The synthetic oracle independently enumerates every partition and scores its small legal blocks. Exhaustive tiny controls compare the two methods and verify the inequality. The design does not compute candidates or `W` for the Eye corpus, and makes no full-83 runtime claim.
