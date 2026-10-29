# Bounded exact passage counter

`../../scripts/redteam_counter_20261029.cpp` is a single-thread C++17 counter with no historical implementation imports. `../../scripts/redteam_run_counter_20261029.py` adapts JSON bodies/maps to its whitespace protocol. All arithmetic counters are unsigned 64-bit.

Compile from the repository root:

```sh
mkdir -p results/red_team_replication_20261029/generated
TMPDIR="$PWD/results/red_team_replication_20261029/generated" clang++ -O3 -std=c++17 scripts/redteam_counter_20261029.cpp -o results/red_team_replication_20261029/generated/counter
```

The executable takes optional arguments `time_seconds node_cap max_cycle_length`, default `600 2000000000 8`. **8 reproduces the published executable statistic. 9 implements the written length-2-through-9 scope.** The historical recursion stops one level earlier than its prose; do not mix these definitions in a catalogue. Both give the published Eye counts. A nine-message ring with nine unit identity edges gives 0 versus 1 closure and isolates the discrepancy.

Input: `n m`, then for each body `length labels...`, then for each map `source_message target_message source_start source_end offset is_exact_AE arrow_count (source_label target_label)...`. Messages and positions are zero-based; c0 is already removed; intervals are half-open. Labels are 0..82. The adapter excludes pairs of two exact historical A-E windows when counting noncommutation, including in synthetic packets. Maps must be partial injections; duplicate arrows are invalid. The CLI validates bounds and injection, while callers must provide the detected, position-consistent maps.

Each map has a forward code `2*k` and inverse code `2*k+1`. Enumerate elementary message cycles: no repeated message except the return endpoint, at least two distinct edges, no immediate inverse backtrack, nonempty intersection of source intervals after accumulating the offsets. Count only zero-net-offset cycles. A cycle and its rotations/reversed inverse count once.

The historical representative is the lexicographically least **comma-separated decimal string** of directed edge codes over rotations and reversed inverses, rather than the least numeric list. Among the two directions of any edge its even code is lexically smaller. Every elementary cycle therefore has exactly one forward edge whose even code is lexically least among all its edges. The new DFS starts at that edge and admits only edges with larger lexical rank. This emits exactly one representative per eligible cycle, already in the historical orientation. It never stores a relation, a string key or a hash. The first independent implementation used the least-message/numeric orientation; its Eye result matched, but source comparison established the historical lexical convention, which matters for off-overlap checks on other packets. Compatibility uses that convention explicitly.

For a cycle, compose all but the closing edge and compare with the inverse closing edge on their common domain. Labels occurring in the aligned root-position overlap are timed checks; the other common-domain labels contribute the off-overlap agree/fail counts. Closure is a positional identity for valid detected maps. A full-map extension outside that overlap need not agree. Noncommutation counts, for each unordered pair of forward maps except two exact A-E maps, every label x for which both compositions are defined and differ; it is an arrow count, not a count of map pairs.

Memory is O(83*m + 83*n + total body length), independent of the number of cycles. Input caps are 9 bodies, 10,000 labels/body and 10,000 maps; these keep managed storage below 32 MiB with a declared 64 MiB envelope. The measured resident peaks for the dense packets are about 2.1 MB, well below the requested 4 GB. There is no table-size cap to exhaust. At 2 billion DFS nodes or the time limit (checked every 65,536 nodes and at completion), status is explicitly `cap exceeded: ...`; cycle-dependent counts in that record are **partial, unavailable as an exact answer**. Pairwise noncommutation is completed before DFS, but the full fingerprint is unavailable. The Python adapter also has a process timeout. Invalid labels/indices/injections return a nonzero exit. Do not interpret a failed/capped record as zero. A complete record has status `ok`.

The node bound also keeps all counters far below 2^64, even at the maximum input degree. The body-size cap and maximum path length bound integer offsets. The counter makes no key, plaintext, language or family inference.

Validation: all 485 completed step-63 pilot packets agree on closures, noncommuting failures and both off-overlap counts; 96 additional dense-packet subgraphs agree; 3/4-map hand fragments and an explicit cap witness pass. Saved maps reproduce 69 / 119 / 17-59. Dense trial-0 packets finish with constant memory. See the stage JSON receipts and the main note for both length scopes and timings.
