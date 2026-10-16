#83 completed: exact pure-host symmetries

Status: completed Tier1 model-capability result; no Eye test or SIGNAL.

For82's fixed graph G(x,y) iff y-x^3 is one of the28 fixed-point-free shifts,
ALL graph automorphisms are identity and negation x->-x. The2324-edge host
enumeration completed in3 search nodes, without assuming the automorphism
affine. Reciprocal-degree coloring gave9 initial classes; outgoing/incoming/
reciprocal refinement split them into42 stable classes (one singleton,
41 pairs). Every automorphism must preserve those counts. Exact color-compatible
permutation search with induced-edge/nonedge propagation then verified both
complete mappings on all6889 entries. HOST_ENUMERATION retains colors,
refinement counts and both full permutations.

The enumeration implementation matches literal brute-permutation sets for
all64 loopless directed3-vertex graphs and16 fixed random4-vertex graphs
(seed83991), plus directedC5/undirectedC5/empty4, with5/10/24 symmetries.
A10-node cap toy reports CAPPED_UNDETERMINED, not a complete answer.
This is mathematical code verification, not a second independent review.

This only establishes the appropriate whole-host ambiguity for a possible
graph fitter. A partial observed graph can have many embeddings that do not
extend to host automorphisms. HOST edge/nonedge propagation is valid for this
exact enumeration; missing Eye edges must NOT become nonedges in recovery.
No actual transition graph, canonical payload, source crib, planted secret
or previous answer artifact was read. No decoder, plaintext, fresh recovery
gate credit, Tier2 promotion or research-map node. A later fitted method must
recover>=3/4 fresh complete keys AND plaintexts within its frozen budget.

Reproduce with Python3.12 stdlib:
`python scripts/cubic_host_symmetry.py` (original single execution).
For fresh output, copy the script to a new named source, change only OUT to
an empty directory and DEADLINE to a future authorized time; preserve all
math/search/seeds/caps and record the two edits. Source, snapshot and receipts
are immutable and pinned in MANIFEST.json. No external dependency or network.
No private fixture, raw/results/scratch/truth scan, run_all, posting, login,
download, new app thread, actual recovery or stopped-fitter restart.
