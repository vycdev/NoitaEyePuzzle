# First-eight capacity screen: corrected reverse traversal

The v3 screen validated the expected input digest, exact body names/order, lengths `[98,102,117,101,136,123,118,119]`, and integer labels in `0..82`. The synthetic direction control passed before input access: for `[[0,0,1],[0,0,2]]`, forward U is `[1,1,3]` with minimum m=1; reversing each body's values gives U `[2,3,3]` and m=2; reversing only body-list order leaves the forward curve unchanged.

The four actual minima are:

- Forward, h=0: m=43; minimizing depths 35 and 36.
- Forward, h=1: m=42; minimizing depths 35 and 36.
- Reverse each body's values, fixed body-name order, h=0: m=57; minimizing depths 21, 22, and 23.
- Reverse each body's values, fixed body-name order, h=1: m=56; minimizing depths 21, 22, and 23.

For all four cases, earliest-depth deadline matching agrees with the prefix-union minimum. `ACTUAL_RESULT.json` retains every U(t), required-m point, and legal index assignment witness. Its observed input digest matches the parsed expected digest.

## Root comparison

After freezing and hashing the complete v3 result, it was compared with the saved root result. Both have the same input digest. All 136 points of all four curves match; minima and maximizing depths also match exactly. `COMPARISON.json` stores every paired point and the root result hash.

The v2 discrepancy came from direction setup: v2 reversed the body-name traversal, while root's `reverse` direction reverses values within each body. The v3 menu implements per-body reversal with fixed body order, as demonstrated by the synthetic asymmetric control.

This screen addresses index legality alone and makes no language/plaintext inference.
