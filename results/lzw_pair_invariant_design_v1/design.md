# No repeated adjacent output-code pair in greedy append-only LZW

## Claim

In one body encoded by a canonical greedy LZW encoder with a fixed initial dictionary, append-only phrase entries, no reset, clear, deletion, or code reuse inside the body, no directed adjacent output-code pair `(A,B)` can occur twice. This claim is independent of the initial dictionary size and survives dictionary prefill, provided the initial phrase table is a valid canonical table (one stable code per phrase) and the encoder uses longest-match greedy parsing.

## Proof

Write `P(A)` and `P(B)` for the phrases represented by codes A and B. Suppose `(A,B)` occurs once. When the encoder emits A, it has already read enough lookahead to know the first plaintext character `k` of the following phrase P(B). If `P(A)+k` were already in the dictionary, longest-match parsing would not stop at P(A), so A would not be emitted at that point. Thus this phrase is absent, and the standard LZW update inserts `P(A)+k` at the next unused code after emitting A. (If the occurrence is at the end, it still has B after A, so this lookahead exists.)

If `(A,B)` were emitted again later without a reset or dictionary change, the same phrases P(A), P(B) and first character k recur. The extension `P(A)+k` remains in the append-only dictionary. Greedy parsing therefore extends beyond P(A), contradicting emission of A followed by B. The `code == next` / KwKwK decoder case does not create an exception: the encoder only emits a code for a phrase already present in its own table; the special case is how the decoder reconstructs the newly inserted phrase while one dictionary update behind. A prefilled entry for `P(A)+k` only strengthens the contradiction on the first occurrence.

The claim can fail if code identities or dictionary contents change within the body (reset, clear, eviction/reuse), if output is not greedy, or if the stream is merely accepted by the permissive decoder rather than emitted by its canonical encoder.

## Synthetic control record

`STARTED.json` pins the complete menu and driver hashes before execution. The driver exhaustively enumerated all 2,047 strings over `{A,B}` of lengths 0 through 10; each canonical encoding round-tripped through a decoder and had no repeated adjacent code pair. It also checked decoder-valid noncanonical codes `[0,1,0,1]`: the permissive decoder returns `ABAB`, and pair `(0,1)` repeats. This demonstrates that decodability alone does not imply canonical greedy encoding. Full stdout and hashes are in `EXECUTION.json`; the frozen menu is `MENU.json`.

These finite controls support implementation behavior only; the proof establishes the general claim. No Eye snapshot, raw corpus, private fixture, ninth message, reference book, or other puzzle input was read or hashed.
