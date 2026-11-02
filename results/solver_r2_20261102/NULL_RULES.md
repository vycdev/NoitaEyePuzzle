Frozen before controls or the main curve: both nulls are physically generated
under the parent's same legal I_ARC key and machine. They retain supplied labels,
bank and origin and are not zero-index framing corruptions.

A (minimal equality break): keep a parent's detected equality list supplied to
PE/PEL, choose the lexicographically last detected pair whose plaintext letters
truly agree and whose endpoint is outside the first four positions, and replace
that endpoint by (letter+1) modulo27. If there is no such pair, choose the last
nontrivial source-plan class endpoint instead. This deliberately difficult null
differs in one character and can remain readable. A readable complete result is
reported as such and blocks R2_CLEARS; soft equalities need not reject a legal
near-natural message. This is a constraint-negative null, not a random-noise null.

B (histogram/iid null): independently uniformly shuffle each body's exact
multiset of letters with a namespace-fixed seed. This is iid ordering conditional
on the exact per-body histogram. Keep parent's supplied equalities for the
information arms, to test inconsistent side information. Source book exclusions
and language thresholds are the same as for the parent. Report graph mismatch
against a new detector separately; nulls explicitly carry inherited side
information, which is not described as their own detected equalities.

Null survival records maximum consistent traced characters and the independent
full-key witness, along with selected unknown-action search status. A capped
null is unknown, not rejected. Full-key witnesses diagnose framing reachability;
they earn no unknown-action recovery credit.
