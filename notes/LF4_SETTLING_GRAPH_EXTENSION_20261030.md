# Literal LF4 settling graph extension — October 30, 2026

No readable unknown text appeared or was sought. This is a synthetic, fixed-key
finite-machine result; no Eye input was read, hashed, fitted or decoded.

Owner/orchestrator step415, lane4. Start2026-10-30T01:40:17Z; four-hour measured
awake cap, including1200 seconds reserved for delivery. One serial worker and
numerical thread pools1. The requested below-normal priority attempt was denied
by the sandbox (`nice: setpriority: Operation not permitted`); the serial Python
worker still ran. No other processes, system/power settings or event logs were touched.

## Literal scope and outcomes

Identity reset; readers0..A-1; spareA. S is the bank of transpositions(j,j+A).
Complete U_a cancels the single pair j=(a+1) mod A; S is not applied again.
Emit using the temporary previous-face exclusion at reader(sum(previous at most3
inputs)-a) mod A; restore the guard before D'=D composed U_a. Retain full decks,
history tuples/lengths, and previous faces, including absence in the machine.
All A^4 ordered length-two prefix pairs are roots, followed by arbitrary common words.
Time0 is after those prefixes. No simultaneous-face, phase or register quotient is used.

| Cell | Status | States | Edges | Roots | C states | C entrance | Each word eventually has a tail map | Uniform tail burn |
|---|---|---:|---:|---:|---:|---|---|---|
| N6_A2 | COMPLETE | 480 | 960 | 16 | 196 | NO | YES | NO |
| N6_A3 | COMPLETE | 5367 | 16101 | 81 | 1737 | NO | YES | NO |
| N7_A2 | COMPLETE | 480 | 960 | 16 | 196 | NO | YES | NO |

C means equal histories and compatible previous faces under sigma=E composed D inverse.
Both absent registers are compatible, exactly one absent is not. All transitions verify
C closure and sigma covariance. C entrance, word-dependent eventual realized maps,
and one common burn for every word are three separate quantified questions.
One map valid for every branch is stronger still; it is not inferred from SCC maps.

## Full-state certificates and exact uniform-tail decision

### N6_A2

```json
{
  "C_bound": null,
  "C_entrance": false,
  "C_entrance_lasso": {
    "cycle": [
      0,
      1,
      0,
      1
    ],
    "entry": 124,
    "entry_state": [
      [
        [
          2,
          1,
          0,
          3,
          4,
          5
        ],
        [
          1,
          0,
          1
        ],
        2
      ],
      [
        [
          0,
          3,
          2,
          1,
          4,
          5
        ],
        [
          1,
          0,
          1
        ],
        2
      ]
    ],
    "root": 2,
    "stem": [
      1,
      0,
      1
    ]
  },
  "C_states": 196,
  "bad_states": 256,
  "components": 212,
  "conflicting_cyclic_components": 0,
  "cyclic_non_C": 34,
  "edges": 960,
  "eventual": true,
  "expanded": 480,
  "monitor_states": 8161,
  "non_C_components": 206,
  "roots": 16,
  "states": 480,
  "status": "COMPLETE",
  "stop": null,
  "uniform": false,
  "uniform_bound": null,
  "uniform_conflict_suffix": [
    0,
    0,
    0
  ],
  "uniform_lasso": {
    "cycle": [
      0,
      1,
      0,
      1
    ],
    "entry": 124,
    "entry_state": [
      [
        [
          2,
          1,
          0,
          3,
          4,
          5
        ],
        [
          1,
          0,
          1
        ],
        2
      ],
      [
        [
          0,
          3,
          2,
          1,
          4,
          5
        ],
        [
          1,
          0,
          1
        ],
        2
      ]
    ],
    "root": 2,
    "stem": [
      1,
      0,
      1
    ]
  }
}
```

### N6_A3

```json
{
  "C_bound": null,
  "C_entrance": false,
  "C_entrance_lasso": {
    "cycle": [
      0,
      0,
      2,
      2,
      1,
      2,
      2,
      2,
      0,
      1,
      0,
      1,
      2,
      0,
      0,
      2,
      2,
      1,
      2,
      2,
      2,
      0,
      1,
      0,
      1,
      2
    ],
    "entry": 356,
    "entry_state": [
      [
        [
          3,
          1,
          5,
          0,
          4,
          2
        ],
        [
          0,
          1,
          2
        ],
        0
      ],
      [
        [
          3,
          4,
          2,
          0,
          1,
          5
        ],
        [
          0,
          1,
          2
        ],
        3
      ]
    ],
    "root": 3,
    "stem": [
      1,
      2
    ]
  },
  "C_states": 1737,
  "bad_states": 2976,
  "components": 2815,
  "conflicting_cyclic_components": 0,
  "cyclic_non_C": 60,
  "edges": 16101,
  "eventual": true,
  "expanded": 5367,
  "monitor_states": 198580,
  "non_C_components": 2802,
  "roots": 81,
  "states": 5367,
  "status": "COMPLETE",
  "stop": null,
  "uniform": false,
  "uniform_bound": null,
  "uniform_conflict_suffix": [
    0,
    1,
    0
  ],
  "uniform_lasso": {
    "cycle": [
      0,
      0,
      2,
      2,
      1,
      2,
      2,
      2,
      0,
      1,
      0,
      1,
      2,
      0,
      0,
      2,
      2,
      1,
      2,
      2,
      2,
      0,
      1,
      0,
      1,
      2
    ],
    "entry": 356,
    "entry_state": [
      [
        [
          3,
          1,
          5,
          0,
          4,
          2
        ],
        [
          0,
          1,
          2
        ],
        0
      ],
      [
        [
          3,
          4,
          2,
          0,
          1,
          5
        ],
        [
          0,
          1,
          2
        ],
        3
      ]
    ],
    "root": 3,
    "stem": [
      1,
      2
    ]
  }
}
```

### N7_A2

```json
{
  "C_bound": null,
  "C_entrance": false,
  "C_entrance_lasso": {
    "cycle": [
      0,
      1,
      0,
      1
    ],
    "entry": 124,
    "entry_state": [
      [
        [
          2,
          1,
          0,
          3,
          4,
          5,
          6
        ],
        [
          1,
          0,
          1
        ],
        2
      ],
      [
        [
          0,
          3,
          2,
          1,
          4,
          5,
          6
        ],
        [
          1,
          0,
          1
        ],
        2
      ]
    ],
    "root": 2,
    "stem": [
      1,
      0,
      1
    ]
  },
  "C_states": 196,
  "bad_states": 256,
  "components": 212,
  "conflicting_cyclic_components": 0,
  "cyclic_non_C": 34,
  "edges": 960,
  "eventual": true,
  "expanded": 480,
  "monitor_states": 8161,
  "non_C_components": 206,
  "roots": 16,
  "states": 480,
  "status": "COMPLETE",
  "stop": null,
  "uniform": false,
  "uniform_bound": null,
  "uniform_conflict_suffix": [
    0,
    0,
    0
  ],
  "uniform_lasso": {
    "cycle": [
      0,
      1,
      0,
      1
    ],
    "entry": 124,
    "entry_state": [
      [
        [
          2,
          1,
          0,
          3,
          4,
          5,
          6
        ],
        [
          1,
          0,
          1
        ],
        2
      ],
      [
        [
          0,
          3,
          2,
          1,
          4,
          5,
          6
        ],
        [
          1,
          0,
          1
        ],
        2
      ]
    ],
    "root": 2,
    "stem": [
      1,
      0,
      1
    ]
  }
}
```

Every completed graph has exactly one physical edge per input at every reachable
literal pair state. Independent locations-engine verification checks all roots,
arrows, inverse decoding, deck inverses, no doubles, reachability parents and BFS.
Independent Tarjan SCCs equal the constructor's Kosaraju SCCs. The certificates
give either an exact longest-path entrance rank or a reachable full-state lasso.

For eventual realized maps, EVERY internal edge of EVERY cyclic SCC is checked.
A compatible SCC admits an injection extended to a full face bijection; finite
condensation proves a word-dependent eventual tail. An incompatible SCC instead
supplies a closed walk containing conflicting actual arrows, replayed for two laps.

For uniform tails, the finite monitor stores one chosen arrow and detects any later
arrow with the same left/different right face or different left/same right face.
Backward distance certificates compute EXACTLY the states having some finite
conflicting continuation. Safe states are forward closed. Acyclic bad states yield
the exact least common burn rank. A bad-state cycle instead permits arbitrarily
late exit to a certified two-arrow conflict. Its full-state stem, two laps and
conflicting exit suffix are replayed physically; it refutes uniform burn even when
every infinite word individually settles. THEORY.md proves both directions.

For each negative uniform certificate, cycle^k followed by the listed conflict suffix
is an arbitrarily delayed failure; all the suffix arrows are after the chosen burn
when k is large enough. This does not claim that the same infinite word fails eventual
settling. A negative C lasso with compatible arrows refutes only C entrance.

## Controls, pilot, forecast, and caps

The complete physical/oracle, semantic-fault and decision-instrument receipts are
CONTROLS.json. All common words through length8 are exhausted for ALL roots in all
three cells; both physical representations, inverse decoders and direct equality
kernels versus partial-bijection checks agree. Histories start empty in prefix
reconstruction; hand cases explicitly exercise guard restoration, absence, both
history tuple order and length, permutation parity and U_a(R) excluding reader a.
K0 and guard-off are controls only. A noncommuting physical control with a directed
three-cycle face map exposes wrong arrow orientation. No extra scientific key is tried.

Absorbing-compatible, non-C compatible-cycle, recurrent-conflict, delayed-exit and
finite-uniform-bound instruments run through the actual serialization/proof/table
route. Their bad sets match an independent exhaustive full partial-bijection product,
as do48 small deterministic random machines. Every fixture is reconstructed in
empty storage before freeze. Altered semantic carriers are rehashed before rejection
by the same verifier, including missing previous face and false report status.

FREEZE.json pins implementation, keys, roots, definitions, proof/reporting routes and
caps before the256-expanded-state N6/A3 pilot. That explored prefix is not complete.
The pilot uses both engines and checks every expanded transition and prefix certificate.
The independent deck-group/history bound is16*(A^5+2*A^4+A^3)*N^2 states:
41472/248832/56448 for N6/A2,N6/A3,N7/A2. The forecast includes a second full
construction, physical/proof checks, serialization, conservative overhead and delivery.

```json
{
  "controls": {
    "exhaustive_paths": 813473,
    "faults": 23
  },
  "pilot": {
    "allowed": true,
    "assumed_bytes_per_vertex": 2048,
    "checking_passes": 6,
    "construction_passes": 2,
    "forecast_research_seconds": 1487.9070876189508,
    "forecast_seconds_per_cell": {
      "N6_A2": 177.95566496439278,
      "N6_A3": 1067.7339897863567,
      "N7_A2": 242.21743286820129
    },
    "forecast_total_with_delivery_seconds": 2687.9070876189508,
    "identical_files": [
      "CERTIFICATES.json",
      "GRAPH.json",
      "SEAL.json",
      "SUMMARY.json",
      "TABLE.md"
    ],
    "measured_remaining_seconds": 13291.081124083023,
    "one_complete_set_graph_storage_bound": 710148096,
    "overhead_factor": 20,
    "pilot": [
      {
        "construction_seconds": 0.0025485410587862134,
        "edges": 768,
        "engine": "A",
        "expanded": 256,
        "serialization_and_check_seconds": 0.008014708990231156,
        "states": 849
      },
      {
        "construction_seconds": 0.0034181670052930713,
        "edges": 768,
        "engine": "B",
        "expanded": 256,
        "serialization_and_check_seconds": 0.007693749968893826,
        "states": 849
      }
    ],
    "upper_bound_states": {
      "N6_A2": 41472,
      "N6_A3": 248832,
      "N7_A2": 56448
    }
  }
}
```

Caps are1000000 literal pair states,1GiB task graph storage and5400 measured seconds
per extension-cell construction. The uniform decision has16000000 monitor states,
5400 seconds and the same storage ceiling. CAPPED prefixes have UNKNOWN global
claims; a capped uniform product leaves completed weaker conclusions intact.
FAILED_CONTROL blocks a cell's scientific claims. No cap is loosened or quotient substituted.

## What A3 changes and what N7 embeds

A3 changes the input alphabet, all81 prefix-pair roots, the history reader and the
three weight-two complete actions on six active sites. It is a distinct specified
toy graph, not a fitted action menu. Interpret its certified conclusions in the
table above; no universal LF4 theorem follows from agreement between these cells.

N7/A2 merely appends fixed site/face6 to N6/A2. Sites4,5,6 are outside every action,
reader and spare; their faces never emit from reset. Removing6 is a bijection of
reachable complete states; appending6 lifts every root, history, previous face and
edge. Both seven-card engines also build directly, and every node/edge is checked
against that lift. This is not a second independent action mechanism.

## Sealing and independent reconstruction

Scientific graph, certificates, summaries, tables and this report are sealed before
the post-seal comparison with step356's completed N6/A2 reference. Historical engine
and traversal implementations, bulk graphs, corpora and other running steps remain closed.
The allowed note already exposed its published480/960 counts and certificate descriptions;
this is specification-first reconstruction, not outcome-blind discovery.

A pre-freeze preparation attempt completed its scientific controls but failed when
recording a relative output path. The path-handling bug was fixed, and the entire
preflight/report/reconstruction route was repeated in new empty storage before freeze.
FAILED_CONTROL.json preserves that development attempt; it is not a failed frozen cell.

A second run in empty owned storage constructs each completed graph from reset with
the locations engine. A separate certificate consumer physically checks every edge
and all proofs. Graphs, witness traces, proof arrays, tables and scientific prose must
be deterministic byte-for-byte; timings and output paths live outside the scientific seal.
RECONSTRUCTION.json records the actual comparison; GENERATED_MANIFEST.json pins ignored
bulk. REPRODUCE.md gives exact commands and dependencies. Compact receipts remain tracked.

These are synthetic fixed-toy structural conclusions only: no cipher SIGNAL, family
weights, Eye bits, source probabilities, solver/recovery credit, gate change or automatic
reader redesign. The owner98%-plus-proven-equivalence recovery rule remains unchanged.
No private fixture, historical answer, game/saves, login, downloads/installs, contacts or
external research posts were used. Shared ledgers/maps/README/AGENTS were not edited.

NEXT: Derive an analytic condition for uniform realized-tail settling in these fixed
finite LF4 machines from the certified bad-state cycles, without adding action banks.
