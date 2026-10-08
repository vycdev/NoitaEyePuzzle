# Erratum: the renewal length normalizer remains valid

The earlier `DESIGN.md` statement that the old length-only renewal normalizer cannot be reused was incorrect. The contextual character transition changes the probability of a particular character string, but it does not change the probability distribution of the next token's *length*.

At any token boundary with any preceding decoded context, the model chooses the word branch with probability 1/2 and then draws a word from the fixed empirical word distribution; otherwise it chooses the character branch with probability 1/2 and emits exactly one character from a normalized Witten–Bell distribution. Therefore, for every context `h`,

`q_l = P(next token length=l | h) = 0.5 * sum_{w:|w|=l} q_word(w) + 0.5 * 1[l=1]`.

This is exactly the old lexical token length mass, including the one-character word tokens combined with the character fallback. It is independent of `h` because `sum_c P_WB(c|h)=1` for every context.

Let `Z_0=1`, and let `Z_n(h)` be the total mass of all future token paths which land on a boundary after exactly `n` additional emitted characters, starting in context `h`. We prove by induction on `n` that `Z_n(h)` is constant in `h`. For `n=0`, it is one. For `n>0`, condition on the next token length `l`:

`Z_n(h) = sum_{l=1..n} q_l * E[Z_{n-l}(h') | h, token length=l]`.

Every resulting context `h'` (after a word's characters or one fallback character) has the same `Z_{n-l}` by induction. Hence `Z_n = sum_{l=1..n} q_l Z_{n-l}`, independent of context. A token longer than the remaining length overshoots and contributes zero. This is the same length-only renewal recurrence as before.

Consequences: the raw forward DP remains the exact string probability mass with a boundary at the body end. The fixed-length normalizer is exactly the old renewal normalizer, so dividing by `Z_n` gives the conditional probability given a boundary at length `n`; no prefix-context state is needed to obtain it. Within a fixed-length case, `Z_n` is common to all candidates, so omitting it leaves rankings unchanged. The previous warning against cross-length conditional comparison was also too strong: under this frozen token process, candidates of different lengths can be compared with `raw/Z_n` per body (subject to same model, body-reset and framing assumptions). Per-body normalization remains appropriate for multiple bodies that are independently reset.

The forward algorithm, fixed mixture weights, and all previous controls are preserved. This erratum corrects only the normalization interpretation. `normalizer_correction.py` and its output provide an exact synthetic enumeration check; they use the existing toy model and no project, candidate, or truth input.
