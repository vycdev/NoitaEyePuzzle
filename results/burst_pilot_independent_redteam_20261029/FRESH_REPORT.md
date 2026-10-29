# Burst-score synthetic measurement

Status: COMPLETED.
Groups per truth: 32; AUC denominator: 1024; ties: [0, 0].

S1: AUC 0.638671875; central 95% group interval [0.5116943359375, 0.763671875]; conditional projection: NO FINITE COUNT under the plug-in effect.
S2: AUC 0.485351562; central 95% group interval [0.301708984375, 0.6699462890624999]; conditional projection: NO FINITE COUNT under the plug-in effect.

S2 fixed-score interval: [0.380859375, 0.6083984375]. Bootstrap resamples the same matched groups within language, 2,000 draws, and refits S2 with multiplicities while retaining original folds. Projection is conditional and optimistic with 32 groups and changing training sizes; the .75 point gate differs from a lower-bound target.

Per-reader scores and burst histograms, folds, and ties are in the accompanying machine-readable table. Nulls have no uniformity or mixing certificate. No Eye data or readable-text search.
