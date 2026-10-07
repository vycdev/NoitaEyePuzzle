# First-eight capacity screen: independent v2 result

The fresh schema-only reader passed. It read only `scratch/luna_first_eight_input_v1.json`, whose observed SHA256 matched the exact expected digest parsed from the brief. It validated the eight required body names and order, lengths `[98,102,117,101,136,123,118,119]`, and integer labels in `0..82`. The earlier v1 attempt is preserved separately; it failed because its generic reader did not recognize the documented `body_rows` schema.

The frozen v2 result contains all 136 prefix-depth points for each of four cases, each case's minimizing depths, and an earliest-depth deadline-matching witness. The independently derived minima are:

- Forward, `h=0`: `m=43`, minimizing depths 35 and 36.
- Forward, `h=1`: `m=42`, minimizing depths 35 and 36.
- Reversed body-order traversal, `h=0`: `m=43`, minimizing depths 35 and 36.
- Reversed body-order traversal, `h=1`: `m=42`, minimizing depths 35 and 36.

## Comparison with root result

The peer and root records carry the same input digest. The forward curves, minima, and minimizers match exactly at all 136 depths for both `h` values. The root result's `reverse` cases differ at curve points, minima, and minimizers: it reports `m=57` for `h=0` and `m=56` for `h=1`, with maximizing depths 21, 22, and 23. The complete point-by-point comparison is in `COMPARISON.json`.

This reverse-direction disagreement is preserved as a discrepancy; the peer source and menu were not altered after input access. The peer result reports index legality only and makes no language or plaintext claim.

## Frozen artifacts

`ACTUAL_RESULT.json` was hashed and recorded in `IMMUTABLE_RESULT.txt` before the root result was read. `STARTED.txt` records the parsed expected digest, complete hypothesis/menu, and frozen driver hash. `EXECUTION.txt` was written before the driver read or hashed the input. `ATTEMPTS.json` retains the failed v1 attempt and its causal schema error.
