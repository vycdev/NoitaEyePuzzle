# Reproduce step868

Python3.12 at `/Users/vycdev/eyeloop/venv/bin/python`, NumPy/SciPy and Apple
clang++ suffice. No install, login, raw Eye access or private fixture is needed.
The supplied-key roundtrips use generated synthetic sources, never unknown text.

Preserve this run. For a new execution, copy these task scripts, C++ files and
PROTOCOL.json to a new sibling directory under `results/`; use that new directory
as D below and change only common868.START to the new execution UTC. Start is an
execution guard and is absent from all scientific seeds. Make generated/tmp and
generated/cache first. Inputs are pinned in INPUTS.json. The public books and
first synthetic759 source may be read from the named other clones, never written.
If those public books are unavailable, recover the same public Gutenberg editions
and normalization under a new source pin; do not claim byte-identical replay
without the existing book hash. The first saved source supplies only the public
prefix TREE, also explicitly retained in INPUTS.json, so a regeneration adapter
can use that literal tree without reading any raw Eye data.

Build task-local libraries with TMPDIR pointing to D/generated/tmp:

```
clang++ -std=c++17 -O2 -dynamiclib D/detector868.cpp D/independent868.cpp -o D/generated/observe868.dylib
clang++ -std=c++17 -O2 -dynamiclib D/source_native868.cpp -o D/generated/source868.dylib
```

Run each command with the absolute owner Python path and `-B`:

```
D/study868.py controls
D/report_control868.py
D/study868.py A pilot
D/study868.py B pilot
D/study868.py A main
D/study868.py B main
D/study868.py replay
D/supplement868.py
```

A and B can run concurrently, with at most two processes; all numerical-library
thread counts are set to1 before their import. Report-control B was additionally
rehearsed after the original pilots and before original mains; doing it earlier
in a new run changes no scientific quantity. Pilots use64 fresh nine-message
cases each, mains256 each, with disjoint seed namespaces. Every parent and its
own residual null go through both observers. Source no24 failures redraw before
key use at the same accepted book/language index; this run had zero failures.

The unchanged759 sampler is copied as source_native868.cpp. The first observer
copies784's brute-force detector; the independently written observer uses previous
occurrence distances and a sliding left boundary. Separate BFS versus union-find
and recursive oriented cycles versus canonical cycle sets recount every row.
There is one author and shared definitions, not a claim of human independence.

`replay` reads every generated packet, rebuilds every count with the second
observer, reconstructs both pilot and main summaries/labels/Markdown, and checks
all against the saved outputs. It does not re-run source/key draws. Re-executing
the full pipeline in an empty sibling directory regenerates the draws. Bulk
paths, SHA256 and sizes are in GENERATED_MANIFEST.json. REPAIRS.json preserves
startup/bookkeeping errors, including the main guard fix before any main draw.
SUPPLEMENT is post-main descriptive material and cannot alter frozen decisions.

Historical787's raw closure count was saturated at69; its summary must not be
compared as an uncensored mean. SUPPLEMENT provides min(raw,69) for each fresh
arm, while the main tables give exact raw counts. Every fresh count was below
the declared100000 safety limit. The four allowed receipts do not supply a
masked Eye flatness target; no historical110.904 value is treated as one.
