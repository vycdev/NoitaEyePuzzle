# Cumulative cube encoder feasibility

This source/synthetic check independently enumerates the 24 proper cube rotations and the five commands `(I,Rx+,Rx-,Ry+,Ry-)`, then quotients the 120 digit assignments by the order-8 command-set normalizer. It recovers 15 representatives, each with orbit size 8. No Eye input or result was read, and no language optimizer was run.

For each representative, all canonical labels `n=0..82` were expanded as `[n//25,(n//5)%5,n%5]` and right-multiplied. The unrestricted comparison uses all 125 triples. `result.json` records each reachable rotation exactly as an index into its `state_index_basis`, together with unrestricted-only rotations and label multiplicities. Every representative has 23 unrestricted reachable rotations; the canonical 83 labels reach 21–23. Full-digit reversal was calculated separately by reversing the command order within each *canonical wire label*, not by treating all 125 reversed triples as physical labels; its 83-label supports are also recorded and have 21–23 states.

| Rep | Digit assignment | 83-label support | 125-triple support | Reversed-wire support |
|---:|---|---:|---:|---:|
| 0 | Ry−, Ry+, Rx+, Rx−, I | 22 | 23 | 22 |
| 1 | Ry−, Ry+, Rx+, I, Rx− | 21 | 23 | 21 |
| 2 | Ry−, Ry+, I, Rx+, Rx− | 23 | 23 | 23 |
| 3 | Ry−, Rx+, Ry+, Rx−, I | 22 | 23 | 22 |
| 4 | Ry−, Rx+, Ry+, I, Rx− | 21 | 23 | 21 |
| 5 | Ry−, Rx+, Rx−, Ry+, I | 21 | 23 | 21 |
| 6 | Ry−, Rx+, Rx−, I, Ry+ | 21 | 23 | 21 |
| 7 | Ry−, Rx+, I, Ry+, Rx− | 23 | 23 | 23 |
| 8 | Ry−, Rx+, I, Rx−, Ry+ | 23 | 23 | 23 |
| 9 | Ry−, I, Ry+, Rx+, Rx− | 23 | 23 | 23 |
| 10 | Ry−, I, Rx+, Ry+, Rx− | 23 | 23 | 23 |
| 11 | Ry−, I, Rx+, Rx−, Ry+ | 23 | 23 | 23 |
| 12 | I, Ry−, Ry+, Rx+, Rx− | 23 | 23 | 23 |
| 13 | I, Ry−, Rx+, Ry+, Rx− | 23 | 23 | 23 |
| 14 | I, Ry−, Rx+, Rx−, Ry+ | 23 | 23 | 23 |

For an assignment with reachable relative-rotation set `R`, let a decoded state path be `s0=I`, `si=si−1 ri`, where every `ri` must be realized by one of labels 0–82. With a fixed shared state-to-letter map, a plaintext `c1…cL` is encodable exactly when there is a path with `φ(si)=ci`; in particular the first state must lie in `R` because of the identity reset. The source emits a physical synthetic positive under one fixed map `sorted_state_index mod 3 -> A/B/C`, for every representative, in both forward and whole-digit-reversal modes. Three fixed strings are encoded online without lookahead, each label is replayed as its actual canonical digit triple, every body resets to identity, and no adjacent wire labels repeat.

The construction follows a stronger pigeonhole bound. If `|R|≥21`, each current state can reach at least 21 of 24 next states, so at most 3 are absent. Six fixed letter classes of four states each would therefore each contain a reachable next state, including from the initial identity; thus any finite string over up to six symbols can be encoded when label repetition is allowed. Three classes of eight states each provide at least five reachable target states per symbol from every state. Those correspond to at least five distinct relative rotations and hence distinct canonical labels, so the previous wire label can be excluded while retaining at least four choices. The same proof applies to reversed-wire support, with the encoded processing-order wire labels reversed to form the physical body.

This is a physical end-to-end *synthetic cube-model* control, not a latent-state-only substitution test. It demonstrates a small-alphabet encoder capability. It does not show that an arbitrary fixed natural-language message over the 19–24-symbol alphabets from the separate calibration is encodable under a state map chosen independently of that message; for a fixed map, the path constraint above must be checked. Nor does it establish that the Eye uses these commands or this generator.

Validation: `python verify_encoder_feasibility.py` completed with PASS. Exact support state sets and fixed positive fixtures are in [result.json](result.json); the source hash is embedded there.
