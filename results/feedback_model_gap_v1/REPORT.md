# Lagged affine plaintext-memory support bound

## Prior-work gap

I searched only `notes/*.md` and `scripts/*.py`/`*.cpp` for the assigned family terms and read the selected feedback notes/source. `scripts/cipher_models.py::plaintext_memory` already screens an affine **adjacent** plaintext recurrence (lag 1), optimizing an independent reset parameter per message. The arbitrary lookup and reverse-pair audits concern ciphertext-label feedback. I therefore narrowed the open family to fixed lag `d > 1`, with independent reset state for each residue class modulo `d`; I did not replay prior tests or inspect results/actual input.

## Model and necessary condition

Take one message and the exact family

`q[i] = c[i] + beta*q[i-d] + delta (mod M)`, for `i >= d`,

where `q` is an invertibly scaled plaintext code, `beta` is shared within this model, `delta` is an offset, and the first `d` plaintext values are unrestricted reset state. This is a bounded algebraic family, not a claim about Noita's mechanism.

Splitting indices by `r = i mod d` gives `d` independent recurrences. For any actual reset vector, the plaintext alphabet must contain every value in each residue chain. Thus a necessary support-size bound is the maximum, over residue classes, of the smallest support achievable by its free reset seed. This is a relaxation: it does not demand that the separately minimized classes fit one shared alphabet simultaneously.

For `beta != 1`, a constant `delta` is removable by a common translation (`s = delta/(beta-1)`), so enumerate at most `M` seeds **per residue class** with `delta=0`. For `beta == 1`, changing the seed only translates a class and leaves its support unchanged; scan `M` possible `delta` values and take the minimum over delta of the maximum class support. This avoids enumerating the `M^d` reset vectors. Unknown invertible plaintext scaling preserves cardinality, so the support test does not depend on its value. A contiguous plaintext-code restriction could add an interval condition, but was not needed for this bound.

## Synthetic control

`lagged_memory.py` contains the recurrence and bound calculation, with explicit runtime checks. Fixed seed 850503 produced 48 planted cases over `M=17/83`, lags 2, 3, 4, 7, 8, and several beta/delta settings. Every planted plaintext alphabet of size K had computed necessary bound `<= K`. A fixed invalid `M=17,d=2,beta=1,K=3` ciphertext fixture has a minimized per-class support lower bound of 9, so that exact model/size is rejected. These are synthetic algorithm controls only.

## Actual prediction and limits

If later authorized, fix the lag menu and coefficient sharing policy before reading data; for each body independently compute the per-residue minimum-support bound for all beta values and reject only when every beta needs more symbols than a predeclared plaintext alphabet size. This would be key-vector independent and inexpensive at `M=83`, but would remain a necessary screen, not a decoder. No actual test was authorized or run.

Conclusion: **lag > 1 is a concrete open affine plaintext-memory family relative to the inspected screens; synthetic controls PASS; actual status UNKNOWN / untested.**

Artifacts: `scratch/feedback_model_gap_v1/lagged_memory.py`, `scratch/feedback_model_gap_v1/REPORT.md`.
