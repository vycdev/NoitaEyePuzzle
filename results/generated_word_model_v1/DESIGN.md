# Generated-word character model

## Frozen choice

Use a fixed mixture of two *word* distributions: one half the existing empirical whole-word distribution from the first 60% training region, and one half a generated-word distribution. The generated branch is an unbounded, first-order Witten–Bell character Markov model trained only on those empirical word counts. Its state begins at a dedicated beginning-of-word symbol (`BOW`), has an explicit end-of-word symbol (`EOW`), and cannot emit an empty word. The first character distribution is the Witten–Bell distribution after `BOW`, conditioned on emitting a letter instead of `EOW`; after the first letter, each transition chooses among all alphabet letters and `EOW`. This gives positive probability to every finite nonempty word while making word lengths unbounded and finite almost surely.

Order one is deliberate: it gives a compact finite state space, so the generated branch's exact word-length distribution and the model's length normalizer are computable in O(n|A|²) for lengths through n. A higher-order model could improve local spelling fit, but would make exact length-law state propagation substantially larger; this proposal does not silently approximate that normalizer.

## Training-only construction

Recover the old empirical word-only branch from the frozen lexical token probabilities: subtract the old half-weighted smoothed-unigram character fallback from each one-character token, require total remainder 0.5, then divide by 0.5. Use the frozen lexical training metadata's number of complete training words to recover integer empirical counts and verify `round(q_word(w)*N_words)` is integral within numerical tolerance and the counts sum to `N_words`. No plaintext, answer, candidate, or target files are an input to this construction.

For each training word occurrence `w=c1...cm`, count the transition sequence `BOW -> c1 -> ... -> cm -> EOW`. The target vocabulary is `A ∪ {EOW}`; `BOW` appears only as a context. Accumulate target unigrams and order-one context/target counts. Use additive-0.5-smoothed unigram base

`P(y) = (u_y+0.5)/(U+0.5(|A|+1))`,

and Witten–Bell interpolation

`P(y|h) = (c(h,y)+T(h)P(y))/(N(h)+T(h))`,

where `N(h)` is the sum of continuation counts and `T(h)` the number of distinct observed next symbols. An unseen context backs off to the base. The finite output alphabet and positive base make every letter and `EOW` transition positive after every letter. First letter probabilities are `P(c|BOW)/(1-P(EOW|BOW))`, which sum to one and exclude empty output.

For nonempty word `w=c1...cm`, define

`G(w) = P(c1|BOW, not-EOW) * [product(j=2..m) P(cj|c(j-1))] * P(EOW|cm)`.

For the empty string, define `G(ε)=0`. Since each post-first transition distribution over `A ∪ {EOW}` sums to one, these probabilities form a terminating process. More explicitly, the finite set of previous-letter states has `ε0=min_c P(EOW|c)>0`; probability of surviving k more character positions is at most `(1-ε0)^k`, so EOW occurs almost surely, expected character length is finite, and `sum_{w in A+} G(w)=1`. Each nonempty word has positive mass because the first-letter and letter transitions, and EOW, are all positive. The model has no empty word and has an exponentially bounded length tail.

The final token law is

`P_token(w) = 0.5*q_emp(w) + 0.5*G(w)` for `w ∈ A+`.

Both components are normalized, so the mixture is normalized. The empirical component retains its finite support; the generated component supplies full support over all nonempty strings. Mixture weight is fixed at one half and is not tuned on candidate answers.

## Length law and exact normalization

Let `s(c)=P(c|BOW, not-EOW)`, `T(a,c)=P(c|a)`, and `e(a)=P(EOW|a)`. Then the generated-word length distribution is exactly `g_1=s·e` and `g_l=s T^(l-1)e` for `l≥1`, using row-vector convention. Its tail after length L is `s T^(L-1)(1-e)` for L≥1. The recurrence computes all needed `g_l` in O(L|A|²), with no string enumeration and no truncation for lengths up to the candidate body length. The token length mass is

`q_l = 0.5 * sum_{|w|=l} q_emp(w) + 0.5*g_l`.

It sums to one over positive integers. The generated branch length law is independent of prior tokens because the word model resets to BOW at every token. Therefore the exact boundary normalizer is the renewal recurrence `Z_0=1`, `Z_n = sum_{l=1..n} q_l Z_(n-l)`. It is the total probability that successive token lengths land on a boundary exactly at n. To compare candidate strings conditional on a boundary at the observed body length, score `log D[n] - log Z_n`. `Z_n` is common to same-length candidates, but retain the recurrence for cross-length comparisons and reports.

## Exact unspaced forward score

For fixed decoded body `x` of n characters, initialize `D[0]=1`, `D[j>0]=0`. For each start `i` and every endpoint `j=i+1..n`, let `w=x[i:j]`; add `D[i] * (0.5*q_emp(w) + 0.5*G(w))` to `D[j]`. `G(w)` is computed by the explicit BOW/letter/EOW product above, independently of the preceding token. This sums all latent segmentations exactly, including the two mixture branches for a word in the empirical support. Return raw `D[n]` or conditional `D[n]/Z_n`; bodies reset independently and their log scores add. Complexity is O(n²) transition evaluations per body, with constant-time empirical lookup and O(|w|) generated-word evaluation; a running Markov product makes the total O(n²).

## Scope and controls

The artifact builder may read only the existing frozen first-60% training model, the corresponding old empirical word probabilities, and their frozen training metadata. It must reject any unexpected file path and must not inspect candidate menus, truth maps, private/raw inputs, Eye or ninth inputs, scratch data, or the fresh contextual recovery trial. The current task is design and synthetic proof only: it does not score any old wrong/true map and makes no recovery, ranking, calibration, or generalization claim.

The synthetic control uses a hand-counted binary training word distribution. It exhaustively checks Witten–Bell normalization, first-character normalization, positive probability/no empty output, generated-length mass plus exact tail equals one, token-length mass and renewal recurrence, equality of the forward DP to explicit token-path enumeration, and that summed string mass for each length equals `Z_n`. Source and design are frozen before running these controls.
