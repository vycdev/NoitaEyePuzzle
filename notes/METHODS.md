# Methods, selection effects and exact scope

All indices are zero-based. No message boundary is counted as a successor.
Unless stated otherwise, calculations use the physical triangular base-5
reading, not row-major eye strings or game storage base-7 numbers.

## Statistics and nulls

IoC is `sum(n_v*(n_v-1))/(N*(N-1))`; normalized IoC multiplies by83. Entropy
is empirical Shannon entropy in bits. Lag k counts equal symbols k positions
apart, including overlaps. A gap of three intervening symbols means lag4.

5,000 independent within-message permutations preserve symbol counts and
lengths, but permit adjacent repeats. The second tail null is a uniform
83-state Markov chain with each next symbol uniformly chosen among the82
others; it forbids repeats but does not preserve empirical frequencies.
These nulls answer different questions. Tails begin at51, removing observed
long copied prefixes without stitching any gaps together. Monte Carlo p is
`(extreme_samples+1)/(trials+1)`, with two-sided Bonferroni over20 lags.
The comparison with lag1 is prespecified from published observations.

Period IoC is computed within each message and residue class, then combined
by pair counts. Messages are never pooled into one equal-position column.
For1,000 tail permutations, all periods1..30 are searched and the null maximum
is used. This conservative maximum has unequal variances across periods.
It is not a proof against all periodic systems.

Isomorph windows have lengths12..24, at least four equality constraints
(`r=width-distinct_symbols`), at least three distinct literal windows, and at
least two messages. Score=`r*(distinct_literal_windows-1)`. Identical copied
windows do not inflate the distinct count. Every one of500 no-repeat nulls
copies actual first51 symbols and re-runs the same entire window search.
No assumption of equal plaintext enters this statistical test.

Row-shuffle nulls preserve each physical row's orientation histogram and all
ragged dimensions. Every sample optimizes all36 up/down digit orders. The
4,320-label/order scan itself is descriptive; the empirical row null does not
search all label permutations. The analytic uniform5 calculation has still
stronger assumptions and is clearly separated from empirical evidence.

## Numerical models

Support-size exclusions allow arbitrary assignments of plaintext symbols to
numeric codes, but require the stated straight numeric ciphertext model.
An invertible plaintext affine change cannot alter the number of symbols.
Initial marker-dependent positions are omitted conservatively. No support
claim excludes plaintext with enough syllables/words or homophonic mappings.

The arbitrary shared keystream test instead assumes consecutive plaintext
codes. A column of adjusted residues must fit some cyclic interval of sizeK;
its minimum size is `83-largest_cyclic_gap+1`. Optimizing scale, feedback and
position shifts gives a necessary lower bound, not a sufficient decoding.

For affine adjacent-plaintext memory, rescale plaintext so the recurrence is
`q_i=c_i+beta*q_prev+delta (mod83)`. If beta!=1, a constant plaintext shift
absorbs delta. If beta==1, initial q merely shifts outputs. Thus83 parameter
choices for each of83 beta values suffice per message. Allowing messages to
optimize separately only weakens the rejection, avoiding an initialization
assumption. A positive control confirms recovery of a26-letter example.

## Cyclic-wheel contradiction

Let x_v be unknown wheel ordinals, all distinct in F83. For corresponding
windows A,B assumed to have equal plaintext and constant relative offsets,
each relative position j imposes:

`x[B_j]-x[A_j]-x[B_0]+x[A_0]=0 (mod83)`.

Reduced-row-echelon form detects forced equalities. The certificate is a
linear combination of original equations giving `x26-x58=0`; its multipliers
are recorded in JSON and reconstructed in a test. No forced equality is only
a necessary-condition pass; it does not prove a permutation-valued solution.
Removing a motif column explicitly relaxes the plaintext correspondence.

## Construction/checksum null

Histograms make sums linear in the label assignment. One common permutation
of0..82 preserves every equality pattern and header. A second policy fixes
the nine leading symbols. Position shuffles would leave sums unchanged and
would be an invalid checksum test. F101 ranks establish linear independence
of constraints, not independent uniform probabilities under permutations.

The broader declared family searches primes3..257, all message subsets with
at least three zero sums, and any of14 forward/reverse tries at offsets0..6.
Score=`(number_of_zero_message_sums+any_trie_sum_zero)*log(prime)`; choosing
all zero messages maximizes over those subsets. This does not correct all
historic searches, alternative groupings, score definitions, letter orders,
larger moduli, or possible hidden labels. There is no author-intent posterior.

## What remains untested

No authenticated executable, fresh in-game observations, complete mechanic
audit or verified developer interview. No comprehensive English/Finnish
homophonic hillclimb, natural-language source-text search, arbitrary key
recovery, compression/file-format audit or exhaustive permutation action
search. Published failures are identified as community work rather than
silently claimed as our experiments. No computational budget exhaustion is
used as evidence of impossibility. The synthetic deck is an existence witness,
not a fitted candidate for the actual messages.
