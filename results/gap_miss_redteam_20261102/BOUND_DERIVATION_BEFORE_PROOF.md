Independent derivation, recorded before consulting 869 proof/code or 872 THEORY.
Qualification: the first discovery command requested the whole 869 note along with
other notes; the returned output was truncated. This derivation is not claimed
blind to that note. The task already exposed the numerical inequality.

Let B be an independent A-site bank in an N-cycle. A lawful pull action is
U=C P with P preserving B and its complement, so U(B) is disjoint from B.
For three consecutive pull actions U,V,T, consider B, U(B), UV(B), UVT(B).
Consecutive sets are disjoint; every triple contains consecutive sets and is empty.
Their union size is therefore 4A minus their three nonadjacent overlaps.
Those overlaps are h(UV), h(VT), h(UVT), where h(H)=|B intersect H(B)|.
Hence h(UV)+h(VT)+h(UVT)>=4A-N path by path, including identity-P startup.

For uniform iid letters and FIFO depth>=3, all the actions between emission t
and emission t+g, g<=3, depend only on letters before t. The current and future
reader indices are jointly uniform conditional on those actions: a_t is a fresh
uniform addend, and a_(t+g) supplies a second independent fresh uniform addend,
regardless of intervening reader-rotation sums. Thus each gap expectation equals
E[h(product)]/A^2, including empty or partially filled reset queues.

For each body of length L there are L-3 four-emission windows. Summing the
inequality uses gap2 pairs twice except the first and last gap2 pairs, which
are used once. Adding their nonnegative expectations gives
E[2 G2 + G3] >= sum(L-3) max(0,4A-N)/A^2.
Lengths 98/102/117/101/136/123/118/119/113 sum to1027, hence1000 windows.
A27:25000/729=34.29355281207133. A30:37000/900=41.11111111111111.
This bounds a mean over iid streams, not a single observed packet, nor correlated
SB3L source text. It needs injective uniform readers, the correct FIFO timing,
all actions preserving the same bank, and the same reset/body convention.
An action mapping the bank into itself is an explicit non-lawful negative control:
choose arbitrary mixing actions or search a non-independent bank/action pair to
find W below the bound; the checker must reject that bank rather than certify it.
