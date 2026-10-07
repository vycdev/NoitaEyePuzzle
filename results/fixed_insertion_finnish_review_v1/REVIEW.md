# Mod-3 necessary-gate review

Scope: source-level review of `fixed_insertion_finnish_screen_v1/gate.py` and its generated-matrix calibration artifacts only. No Eye data, sourcebooks, or private fixtures were accessed; calibration code was read, not run.

The exclusion logic is mathematically sound for positive dimension and well-formed packed rows. Over F3 the integer signs ±1 are exactly the nonzero residues {1,2}. The incremental elimination stores normalized leading-pivot rows in echelon form. Back-substitution visits pivots in descending order, so each row’s higher pivots are already assigned and its lower columns are zero. The free columns form the nullspace parameters. Any full-support null vector has each free coordinate in {1,2}; global negation lets the first free coordinate be normalized to 1. The loop enumerates every such parameter tuple, reconstructs the pivot coordinates, and checks that every coordinate is nonzero. Therefore:

- full rank, or an exhausted search with no full-support vector, safely returns `EXCLUDED`;
- a surviving vector is only an F3 witness and correctly returns `UNKNOWN`;
- nullity above the configured cap correctly returns `UNKNOWN`.

The calibration artifact reports 66,429 packed-addition cases and 3,617 matrix cases, with no integer-solution claim. Its matrix checks compare rank to scalar elimination and exhaustively compare full-support-kernel existence for those generated cases.

Minor API hardening: `inspect` does not validate `n`, `max_nullity`, or packed-row width/mask. For example, `n=0` returns `EXCLUDED` although the empty vector is vacuously full-support under the literal coordinatewise predicate. The intended application has positive fixed dimension (82), so this does not undermine the stated screen; documenting/enforcing `n >= 1` and row width would make accidental misuse fail clearly.
