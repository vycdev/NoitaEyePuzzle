# Synthetic dictionary-capacity peer audit

## Result

The proposed criterion is necessary and sufficient for **index legality alone** under the stated model: independently reset bodies, one fixed injective label-to-dictionary-index map, initial dictionary size `m >= 1`, one append per code after the first, and at most `h` (`0` or `1`) prefix codes before each marker-omitted body.

For a label `x`, let `d(x)` be its earliest 1-based position in any body. The index bound is `cap(x) = m + h + d(x) - 2`. At depth `t`, every label with `d(x) <= t` must occupy a distinct index in `0..m+h+t-2`, a set of `m+h+t-1` indices. Therefore `U(t) <= m+h+t-1`, equivalently `m >= U(t)-h-t+1`, for every `t`.

For sufficiency, order labels by nondecreasing `d(x)` (break ties arbitrarily) and assign indices `0,1,...`. A label at depth `d` has rank at most `U(d)-1`; the criterion gives `U(d)-1 <= m+h+d-2 = cap(x)`. Thus this one fixed injective assignment is legal everywhere. The script used lexical tie-breaking for repeatability.

## Exhaustive synthetic check

The fixed menu and parameter grid are recorded in `STARTED.txt`. For each of the 40 combinations (five menus, `h` in `{0,1}`, and `m` in `{1,2,3,4}`), the driver enumerated every injective assignment of labels to indices from zero through the largest label cap, compared existence of a legal assignment with the inequality, and separately checked the earliest-depth assignment. All assertions passed.

Scope control: on M2 with `m=1,h=0`, the shared-map condition fails. Independent per-body maps pass for the two bodies; that demonstrates the control is outside the shared-map theorem. Carrying dictionary state across bodies is also outside the independently reset model and was not treated as evidence for this result.

## Limits

This establishes only index legality in this abstract model. It does not establish any language, intended compression scheme, or interpretation of any puzzle stream. No puzzle or private inputs were accessed.

## Execution

Driver: `audit_dictionary_capacity.py`

Output:

```text
PASS: 40 exhaustive shared-map cases; 5 fixed menus x h=0/1 x m=1..4
Each case compared the necessary U(t) inequality with all injective index assignments
in 0..max(cap), and checked the earliest-depth mapping explicitly.
Control: M2, m=1, h=0 fails shared-map condition but succeeds with independent per-body maps.
```
