# Direct-decryption assumption record — October 11, 2026

Status: active recording format; no decryption result in this document.

Each attempted combination gets one ledger row linking a compact machine-readable
record. Retain aliases, unsupported cribs, unidentified key components and halted
decoding separately from actually tested combinations. Use the same fixed alphabet
registry across cipher families. Do not tailor an alphabet to a candidate output.

| Required field | What to record |
| --- | --- |
| Cipher | Exact family, equation/update rule and source revision; distinguish a published algorithm from our adaptation. |
| 83-symbol adaptation | Numeric label order, arithmetic modulus, reserved/null/forbidden symbols, no-repeat handling and any variable-length encoding. State which observed structures are guaranteed and which merely remain possible. |
| Plaintext alphabet | Registry ID, exact83 distinct characters, full ordered codepoint list/hash and the independent membership/order rule. No padding, truncation or silently removed punctuation. |
| Key rule | Literal supplied key or exact known-plaintext derivation; all independently supplied parameters and any key equivalence. Report which entries remain undetermined. |
| Actual key | Supplied spelling or complete recovered parameter/permutation/primer. Larger tables may live in ignored generated output with a committed size/hash manifest and exact regeneration. A hash alone does not identify a reproducible key without the derivation/output. |
| Crib | Exact phrase, source or GENERATED GUESS, normalization, length, ciphertext start index and constraints consumed. No repair after seeing output. |
| Framing | Reading direction; metadata indices; first plaintext slot; virtual initial state/IV; reset/carry per message; header/body boundary; spaces, case, padding and trailing-symbol handling. |
| Checks | Known-key controls, shared-group consistency, ordinary from-text reencryption and actual reading coverage of uncribbed text. Preserve invalid/UNKNOWN positions. Numeric replay is a separate check. |
| Result/scope | CRIB HIT compatibility, SIGNAL for credible uncribbed text, NOTHING or UNCLEAR; count attempts, keys, free entries, decoded/read slots and failures. State the exact tuple closed, never a wider family by implication. |

A key computed from an imposed crib is a hypothesis. Repeating that derivation on
an identical ciphertext opening repeats the same constraints. Record it as a crib
hit if consistent, then test the uncribbed suffix and any different opening under
the same key. A reproducible all-nine solution remains the objective.

Tier1 deterministic crib derivations need no p-value, freeze, reviewer or map
node. They need meaningful known-key controls and readable output inspection.
This authorizes no stopped fitted-key solver, private fixture access or external
posting. Historical82-symbol/key-only trials retain their original assumptions;
they are not retroactively rewritten as fixed83-alphabet tests.
