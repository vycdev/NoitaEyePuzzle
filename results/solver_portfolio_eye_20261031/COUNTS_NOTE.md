The size verdict uses exact emitted SAT-variable and clause counts. The
`finite_constraints` metadata in the small-cell arithmetic delegate counts
the non-recipe constraints passed to that delegate; the additional recipe
tables are counted separately in SAT variables and clauses. It is not a
claim about the total number of finite-IR constraints. The compact-action
large-cell audit has no recipe table and follows753's comparator exactly.

For each path step, M6 removes the K-value path-index domain (K one-hot
variables, B(K) clauses) and its K-selector linear relation. It adds bI index
bits with K*bI linking clauses. Each selected output bit has an actual
multiplexer tree; padding with the first leaf collapses identical children.
For n=AN leaves, `node_count(n)` counts the remaining nontrivial nodes.
There are bN*node_count(AN) new mux auxiliaries and four clauses per node.
Cached one-hot-to-bit conversions add bN variables and N*bN clauses per
converted finite value. A variable root equality uses2*bN clauses, and a
constant root uses bN. The independent small emitted counts calibrate all
of these terms, including first-step constants, before target extrapolation.

The grouped `unchanged_initial_nonpath` bucket retains every clause outside
the replaced index domains, index relations and indexed action elements. It
therefore includes unchanged one-hot path-position domains as well as key,
reader and source clauses; it is a grouped remainder, not a claim that every
included clause is unrelated to a physical path. At N83 the constructed
finite IR already contains every required emission (2N+1 exceeds all body
lengths), so `added_steps` and `additional_reader_elements` are zero. The
count is arithmetic over that IR: no N83 clause stream was emitted. Its M1
count exactly reproduces753's141,796,619 variables and88,108,488,218 clauses.
