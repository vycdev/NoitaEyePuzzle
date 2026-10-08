# Initial source recovery note

The original run's `RUN_SUMMARY.json`, full-size summary/witness tables,
synthetic inputs, fixtures, and compiled executable are preserved in this
directory. The original C++ source hash recorded by that run is
`78158a0fa8e133707fb2e54aa43938b96c32d9d38bfe93377cb277ed72f8d3d2`.
After the initial execution, a request to add per-width maximizing-group
columns led to an in-place source edit before the original byte stream had
been separately copied. The source bytes matching the recorded original hash
could not be reconstructed exactly. The current parent-level C++ source is a
content reconstruction with a different hash; it must not be represented as
the original frozen source. The revised, separately frozen source and
verified execution are under `cli_audit_revision_v2/`.
