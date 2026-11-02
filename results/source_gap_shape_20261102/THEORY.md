# Source-conditioned short-return identity

Fix a text and a legal key. Let `B[a]` be the reader bank, `R_t` the reader
index (current letter plus the FIFO residue), and `P_tg` the permutation that
pulls a slot at time `t+g` back to its slot at time `t`. Both the forward deck
map and its inverse remain bijections for every fixed text. In particular, the
location of an independently chosen uniform card remains uniform. No iid
assumption is needed for that fact.

The exact source-conditioned return probability is

`q_tg = E[ 1{P_tg(B[R_(t+g)]) = B[R_t]} ]`

where expectation is over the source distribution (or a mixture of reset bodies
and clocks) at the fixed key. Equivalently, sum the joint distribution of
`(P_tg,R_t,R_(t+g))` against the indicated equality predicate. Define

`h_tg(P) = # {(a,b): P(B[b]) = B[a]}`.

The iid proof replaces that joint reader distribution, conditional on transport,
by the uniform product distribution. That step gives `q_tg=E[h_tg]/A^2` at
`g<=d`; it fails for real text. Independence from transport alone would not be
enough without the uniform product marginals. Real text also changes the
distribution of transport: the iid average is a power of the uniform action
matrix, whereas a correlated source need not have that factorization.

Neither issue invalidates the *pathwise* bank-visit inequality. Along every
deterministic sequence of lawful inverse actions, adjacent bank visits are
impossible. For a uniformly chosen card location, the four-clock window obeys
`h_t2 + h_(t+1)2 + h_t3 >= 4A-83`. Summing the actual nine reset body windows
and retaining nonnegative endpoints yields

`H = 2 sum_t h_t2/A^2 + sum_t h_t3/A^2 >= 1000(4A-83)/A^2`.

For observed source counts `W=2G2+G3`, this study measures the signed correction
`C = W-H`. It includes reader marginal and reader/transport alignment effects;
it is **not a Pearson correlation coefficient**. At the probability level its
weighted rate is `C/1000`. Because the pathwise bound holds even for correlated
action histories, this correction is the exact quantity needed to bridge the
bound to the observed source returns. The independent count composes the pulls
directly and compares its return indicators with the actual encoder output.

To reach the region's maximum `W=31`, a source needs at least:

|Alphabet|Universal benchmark lower bound|Required signed correction|Rate correction|Relative reduction of lower bound|
|---|---:|---:|---:|---:|
|27|34.2935528121|at most −3.2935528121|−.0032935528|9.604%|
|30|41.1111111111|at most −10.1111111111|−.0101111111|24.5946%|

For a particular key/source mixture the actual `H` is larger, and the necessary
correction is the stronger `31-H`. The exact finite-reset iid calculation in
`STAGE1_IID_SUPPLEMENT.json` additionally separates the change in transport
distribution, `H-H_iid`, from the alignment correction `W-H`.

The numerical study is FIFO3. The inherited uniform-iid theorem holds at every
FIFO depth at least3; it does not make the measured real-text correction a
universal theorem about all sources, all keys or all larger FIFO depths.
FIFO depths0..2 remain open. The map/sites-as-plaintext-equalities premise is
conditional throughout.
