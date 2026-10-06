# Attempt 03 correction and superseding run

Attempt 03's CNF clauses were implemented correctly, but its prose saying
`x_A iff OR(x_B)` was inaccurate. The clauses require that at least one
interior label has the endpoint's binary class: if `x_A=1`, some interior
`x_B=1`; if `x_A=0`, some interior `x_B=0`. This is precisely the condition
that neither class projection has an adjacent repeated label. An empty
interior yields contradictory unit clauses.

Attempt 03 also returned only the last anchor attempt's node count on SAT and
continued trying anchors after exhausting the nominal cap. The corrected
solver shares one global node budget across all opposite-anchor attempts,
reports cumulative nodes, and returns UNKNOWN as soon as it cannot finish the
remaining anchor search. The corrected, pinned execution is recorded under
`attempt_05`. Attempt 03 remains intact. Attempt 04 is an unsuccessful
intermediate: its one-node-cap assertion exposed that the selected fixture
completed all anchor pairs within one node, after which its source was adjusted
to use a fixture requiring a second anchor attempt. Its controls hash therefore
does not pin its final intermediate source; use attempt 05 for the verified run.
