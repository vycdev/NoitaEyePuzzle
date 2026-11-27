# Step 1905 · Six-slot arc reader

## Overlap and scope

Step 1901 fits an arbitrary-position move palette with shared rows over a full-deck SAT state. This reader uses 27 distinct rows supported in one common arc, eliminates every timed corridor cell using exact reset or exit references, and searches local row choices on the six changing slots.

Steps 1897 and 1899 tested letter-free rejoin and clock statistics for a small global palette. Step 870's K0 short-arc bridge used fixed-hold/reader-delay maps and counted shapes. The research map separates hold-swap transport from bounded-width row recovery. Step 1878 supplies the replay-equivalence grading convention. Use step 1904's model and step 1903's opening/window admissions as supplied geometry.

## Packet and solver

Each letter emits at its assigned reader, advances the deck, and applies its distinct pull permutation. The union of supports is contained in a cyclic six-slot arc. Every row moves at most four cards, readers are cyclically non-adjacent, and all rows obey universal no-double. Every message shares the named reset. For known readers test every arc anchor. For hidden readers rotate the anchor to zero and infer all reader locations. The only supplied letter facts are the nominated crib and implications of sharing a reset and a glyph prefix. The 18 relabelled windows are admissions on glyph shape.

In coordinates that increase along the advance, a read at corridor slot (r\ge w) and time (t) observes reset slot (r-t) if (t\le r-w). Otherwise it observes the arc's final cell at (t-(r-w)-1). Each arc transition permutes the old final corridor cell and the old first (w-1) arc cells. One-glyph reachability through a relaxed arc, matching at reset, and local domain consistency precede the exact CaDiCaL circuit. The SAT circuit labels reset and live arc wires, makes each chosen local row a shared permutation, and constrains unexplained reads to a legal reader. The same physical deck laws are checked independently on every returned witness. Exact keyless requires exhaustion of all anchors. A CPU cap is unresolved for existence.

Use the inherited deterministic 1904 round trips, eight independent exhaustive toys and a fixed full-size zero-crib witness before freezing. At intake reserve every accepted and rejected source interval, beginning with the 1903 and 1904 ledgers. Draw English from PG4917 and Finnish from PG51673. The matched distinct W4 test uses the same source passage as its arc partner. The matched glyph shuffle is 1904's independent per-body permutation of glyph names, fixing the opening through the last fork. It retains coverage, no doubles, within-body equality and all 18 raw and trimmed window admissions.

## Release, time and decisions

Supply 600 then 150 prefix letters via the step 1876 spread allocation, then the per-message opening through its last fork, then zero, with both development reader assignments given. Both development plants are attempted at each rung. Stop on the first failure of either. Repeat the lowest passing rung once across the same two development decks with readers hidden as a diagnostic. If a rung passed, release the two held-out arc cases at that rung, followed by the two W4 and two shuffled controls. Test packets remain unopened after generation until this stage. This is opened synthetic feasibility.

Each case receives one single-worker solve with a 900 CPU-second process cap. Surviving anchors are ordered by residual domain volume and allocated equal shares of the remaining case CPU when visited. Select the first exact key and preserve its output before grading. Count a read when at least 98% of named letters match and the candidate and generating keys independently replay all nine messages under legal arc rows. This includes a replay-equivalent key leaving the text unchanged. Any exact control key fails its screen. A cap without a key satisfies the requested control outcome. The 4,000 total CPU-second and 12,600 awake-second ceilings take precedence. Start a new case only when the aggregate CPU ledger can provide its full budget. Budget-blocked cases are recorded as unrun.

A held-out pass at opening supply or zero plus four clear controls earns a new sealed four-plant gate. Only that gate can authorize one frozen Eye run. A 600-letter development failure rests this line. All reads in this step use local synthetic packets. Git commits contain only compact receipts and code.

## Replay

Start an independent run clock in a separate checkout with the same stage 1904 source files and pinned guard, then use the Python command below for each script. Keep temporary paths in this step's generated directory and set OpenBLAS, OpenMP and Accelerate to one thread. Require the explicit remote freeze before running either solving stage.

```sh
python -B scripts/as1905_intake.py
python -B scripts/as1905_checks.py
python -B scripts/as1905_run.py freeze
# Commit and push the frozen code, protocol, source reservations and checks.
python -B scripts/as1905_run.py stage2
python -B scripts/as1905_run.py stage3
```

The source and generator seeds are in the intake manifest and reservation receipt. Earlier public-source retrieval and hashes are pinned in the 1903 and 1904 protocols. The freeze pins Python, PySAT and the solver.
