# Global coordinate fractionation factor gate (synthetic only)

## Frozen scope before execution

Model: eight fixed ordered bodies of trigram values in `0..124`; each body has
one independent permutation of its three base-5 digit slots. Concatenate all
transformed body digits. For each menu width `B`, emit complete triples from
each complete global block of `3B` digits, with output symbol `j` formed from
positions `start+j`, `start+B+j`, and `start+2B+j`. Ignore only the final
incomplete global block. Body boundaries do not reset or truncate blocks.

For every output position, its dependency group is the sorted set of body
variables supplying its three digits. For each occurring group, minimize the
number of distinct output symbols over all `6^arity` assignments to those body
axes. The maximum of these group minima is a necessary lower bound on the
number of shared codebook symbols. A bound above the requested cap excludes
that width; otherwise the result is `UNKNOWN / not excluded`.

The checker is forward-only and scans exactly its supplied finite `B` menu.
This experiment makes no claim about larger widths, alternate body order,
phase, or models outside this specification. Inputs are deterministic
synthetic values only. No corpus, actual screen values, scratch/private files,
GUI, installation, or additional agents are in scope.

Controls: compare the group bound against independently enumerated exact
`6^b` global-decode minima for two- and three-body cases, including output
triples crossing body boundaries and streams with incomplete final blocks.
Create full-size synthetic positives by encoding low-alphabet output vectors
through a selected global width and selected body axes, then verify recovery
on the complete-block prefix. Do not resample controls.

Frozen execution inputs: body triple lengths `98,102,117,101,136,123,118,119`,
menu `17,101,200,457,914`, cap `30`; deterministic synthetic body values are
generated from `value=(37*body_index + 19*triple_index + 11*body_index*triple_index + 7) mod 125`.

Status at final freeze before the authoritative controlled rerun: `STARTED`.
Frozen C++ source SHA-256:
`78158a0fa8e133707fb2e54aa43938b96c32d9d38bfe93377cb277ed72f8d3d2`.
Frozen deterministic control/fixture driver SHA-256:
`7936b69dd79cab39adfe80f202351a783029ed446ec4813c7c3517f5462a4287`.
The initial compile and smoke execution exposed an environment-temp issue and
then a harness path bug; both were corrected before this final freeze. The
authoritative controlled rerun begins only after this record and must produce
the matching hashes above.
