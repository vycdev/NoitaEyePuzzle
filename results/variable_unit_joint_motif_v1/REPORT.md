# Joint local motif propagation

## Mechanism and soundness

`joint_motif_gate.py` freezes one local repeated-label window per body using the existing policy: globally shortest window meeting repeat thresholds 3, then 2, then 1, with maximum width 12 and earliest start tie-break. For each window, the predicate asks whether its labels have any parse somewhere in that body's source consistent with the current partial shared key. Assigned labels compile to escaped literal strings; repeated unassigned labels use shared regex backreferences. The checker asks only for existential match, so it does not depend on which capture tuple a regex engine returns.

This is necessary for every genuine full-body witness: its chosen source span contains the selected local window; assigned labels have their true emitted strings, and every free repeated label can use its true shared string. Therefore a rejection cannot remove a valid global key/placement. The predicate is weaker than full alignment because it allows each local window to match at any source position independently. Its memo key is the ordered `(label, assigned_string)` tuple restricted to labels appearing in that motif, so assignments outside the motif cannot change the result.

## Frozen synthetic result

The final execution is pinned by `STARTED_RETRY_3.json`; completion is `COMPLETION.json`. It made 69,704 comparisons against literal exhaustive parsing across fixed edge cases and generated short strings, with zero disagreements. The suite includes overlapping/repeated labels, final-offset matches, incompatible bound strings and regex metacharacters. Six generated plants each used eight bodies (lengths 98, 110, 105, 121, 98, 110, 105, 121; 868 labels total), a 28-label shared key and 3,200-character generated syllable-like sources. All progressively assigned planted-key prefixes survived. Runtime was 1.751 seconds.

The same-key negative control is body `[0,1,0]`, source `aXabYa`, key `{0:'a',1:'b'}`. Each assigned label/unit independently passes the existing repeated-label chain-capacity test, but the local `aba` motif has no source match. Thus the joint predicate adds strict pruning beyond unary per-label domains and the pre-existing unbound-template start sieve.

The full wrong-key sample gives a caution about practical selectivity: five of six random wrong maps already failed assigned unary capacity; in the one that passed unary capacity, the joint motif also passed. The demonstrated gain is exact but currently narrow. It is a substantive predicate distinct from the earlier root-start sieve, yet this benchmark alone does not justify integration into whole-source search. A next capability gate should compare candidate-node reduction and wall time on the unchanged synthetic full-size controls before any actual-source test.

## Preserved failures and scope

`FAILURE_1.json` records a pre-test UTF-8 BOM decoding failure. `FAILURE_2.json` records an invalid early generator whose units exceeded width three. The final retry fixes marker decoding and constrains generated units to lengths 1–3; the wrong-key comparison also checks the exact assigned units. No book, actual, private, corpus or ninth-message input was read. No whole-solver integration or actual-source run was performed.
