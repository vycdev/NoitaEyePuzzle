# Outward error bounds for the two native language prunes

Assume IEEE754 binary64 round-to-nearest, unit roundoff u=2^-53, no fast-math,
finite frozen terms, and gamma(n)=n*u/(1-n*u). Compilation uses clang++ -O3
-std=c++17 -dynamiclib, without reassociation flags. The argument concerns the
represented table entries, not ideal real-valued log probabilities. Native and
oracle use exactly the same represented lp entries. Model checks are mandatory.

There are sum(length-3)=1000 four-gram terms. The observed largest absolute
term is29.508702264554337; use the deliberately looser M=1024. Every native
prefix uses at most1000 additions. The oracle's nine NumPy body reductions and
outer accumulation use fewer than2048 additions along any dependency chain.
For any ordering, |fl(sum)-sum|<=gamma(2048)*1000*M. Twice this bounds native
prefix versus the corresponding exact prefix plus oracle complete-sum error:
B_score=2*gamma(2048)*1000*1024=4.6566128730784514e-7.
All terms are nonpositive, so an exact prefix is at least the exact complete
sum. Therefore native_prefix >= oracle_complete-B_score. The margin1e-5 is
21.47 times B_score. nextafter(floor-margin,-infinity) additionally makes the
rounded threshold outward; for frozen/stress floors |floor|<1e6 its rounding
error is also much smaller than the unused margin. Thus rejecting below that
threshold cannot discard a text whose oracle complete score>=floor.

Both paths ignore body-leading/trailing fragments and empty closed tokens.
There are at most1027 nonempty closed tokens (a deliberately loose bound).
Known token costs are the same Python math.log values installed in native;
unknown base cost is shared. Native adds unknown+2*length per token, whereas
oracle adds base costs body-sequentially then2*total_OOV_chars. Integers and
twice these small integers are exact. The actual largest possible increment
is285.8504026855243; envelope4096 also covers all known costs. Bound per-token
addition, either accumulation order, and the final penalty addition by
B_word=4*gamma(4096)*1027*4096=7.651746273044251e-6. This overcounts both the
number of additions and their dependency depth. Nonnegative increments imply
exact prefix<=exact full cost, hence native_prefix<=oracle_full+B_word.
The margin0.001 is130.69 times B_word; nextafter(ceiling+margin,+infinity)
makes the upper threshold outward. A final accepted cost<=ceiling cannot be
pruned. There is no other language rejection in native evaluate/search: first
four bank tests, stable-order comparisons and reader legality are integers;
native best-score selection never suppresses callback invocation.

R_OFF removes both comparisons and consequently requires no numerical bound.
Both repairs leave the complete-text original v3 decision strictly unchanged.
These are soundness arguments under the stated model/implementation assumptions;
the finite stress suite is a regression check, not their universal proof.
