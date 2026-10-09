# How much does the first-return prediction distinguish?

October9,2026. This is a synthetic comparison for the
[counter-deck baseline](COUNTER_DECK_FRAMING.md), not a new Eye cipher test.
The actual first-eight prediction has already passed. This protocol is frozen
after that known result and before generating this Monte Carlo sample.

## Question and matching

Generate exactly nine records using the baseline's existing fixture law:
one uniformly shuffled83-card key per batch, the fixed27-selector deck rule,
reset to that key for each record, the same eight-unit header, uniform27-unit
tails, and record lengths uniform on80..140. These are the previously declared
synthetic assumptions, not inferred Eye language or framing laws.

The no-counter model **always generates all nine records**. A passive trie
collector measures R_k, the sum of distinct-edge labels modulo101 after record
k, but never stops generation. Define

```text
E: R_9=0
A: R_1,...,R_8 are all nonzero
p = Pr_no-counter(A | E).
```

Only samples satisfying E enter the denominator. Conditioning is necessary:
the final all-nine closure was already known and used to propose the counter.
Counting it again as a successful new prediction would double-count evidence.

The first-return encoder with the SAME source/key law has A with probability1
conditional on ending at record9. For this conditional event alone, the
likelihood ratio is therefore1/p. It does not measure the prior probability of
the model, the chance of the original discovery, or evidence about actual Eye
texts. The fixture length and header distributions do not match every observed
Eye feature. No language/key distribution for the actual plaintext is known.

## Fixed execution and interpretation

Run20,000 trials with the fixed seeds in the protocol. Require at least100
endpoint-zero samples and completion of all trials within90seconds; otherwise
report UNKNOWN_PRECISION and do not extend the run. Report the full denominator,
success count, a95percent Wilson interval for p, and its reciprocal interval.
These intervals describe Monte Carlo uncertainty under the specified model,
not uncertainty over plausible cipher or language models.

The predeclared practical decision is conservative: if the upper reciprocal
interval is below2, call the prediction weak within this synthetic law. That
means even this conditional event supplies less than a factor2 advantage at
that interval endpoint. Otherwise say this weak-power criterion was not
established; do not promote the cipher to a solution.

The field arithmetic, body order and first-return rule are unchanged. No new
Eye input, ninth message, search over stopping rules, minimum length, key
recovery, or corpus scoring is permitted by this comparison. The four earlier
demonstration seeds are not used as Monte Carlo trial seeds.

## Implementation checks

The fast encoder keeps positions0..80 in a circular array, position81 as a
spare card and position82 as the hold. Each plaintext selection swaps its card
with the hold and advances the circular offset once. This is exactly the
earlier swap/pull permutation, with no change to the cipher.

Before the simulation, sixteen separately fixed control batches must match
the frozen original full-array encoder byte for byte. Their nested-trie rows
must also match the earlier prefix-set implementation. An explicit earlier-zero
fixture checks that the no-counter collector continues through record9.
These are implementation controls, not unknown-key recovery or blind plants.

The compact output contains counts, endpoint-conditioned residue rows, and a
digest of all20,000 nine-row edge-count/residue sequences. No full plaintext
or ciphertext corpus is committed. The command is

`python scripts/counter_deck_null.py --output <fresh-result-path>`.

The result decides the next action. If the prediction is weak, keep the
counter-deck as a reference construction, not a selected mechanism. Do not
repair it with new boundaries after seeing this comparison. A future candidate
needs a separate prediction connecting its content or source process to the
observed numerical structure; trie accounting identities alone cannot do that.
