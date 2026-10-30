# WF/SF fresh frozen comparison — step 467

**Qualified numerical pass: 24/24 fresh synthetic records agree; no readable unknown text appeared or was sought.** The original execution used Apple Python 3.9 because `python3` resolved outside the requested venv; the absolute Python 3.12 venv independently rebuilt all 24 products byte-for-byte afterwards. This is an execution-environment deviation from the requested protocol, not a silently corrected run. This is a known-mechanism comparison, not a recovery test, independent source-law evidence, WF confirmation, family exclusion or weight change, Eye fit, or owner-gate credit. It does not remove the qualification on step 453: that historical comparison wrapper was written after its pilot was sealed.

## Frozen route and controls

Start 2026-10-30 03:46:54 UTC, conservatively treated as awake time; the three-hour cap leaves a 900-second delivery reserve. Development used disjoint 467000000-series carriers. At 03:51:16 UTC the final 24-record development rehearsal had passed, including an empty rebuild and rehashed mutations to geometry, deck, ciphertext, lag, support, UNKNOWN closure, a valid-plus-conflicting triangle, absent E8, missing/duplicate/wrong-arm rows, numerical report, and an artificially changed key/output pair. These faults went through the serialized products and actual comparison/audit/report consumers. The separately represented step-453 engine and its geometry checks exercise wrapped holes, both rails, SF split halves, anchors and inverse, same-action letters and noncommutation. These are the written 453 conventions, not a third independently invented encoder.

At 03:51:20 UTC, before fresh generation, `FREEZE.json` pinned the complete route, copied 437 producer and shared scaffolding, books, code, selector schema, seeds, fields, tolerances and failure rule. The 437 producer constructs geometry and actions using its pinned `geom`/`make` and physical codec. The independent 453 action construction uses only exported source and scalar selectors; its direct deck and inverse-location physics do not use the producer's actions, geometry or make. The export includes only source/book/edit metadata and alpha, beta and choices, not actions, ciphertext, H or scores. Both check physical decode, fixed global face relabeling and universal no-double legality. Full T/U, initial deck and readers, source metadata, ciphertext, 64-lag counts, S2/E8, H, score/maps, triangle/floor fields and numerical table are compared. Integers and categories are exact, floating values allow 1e-9, and AT_LEAST closures are lower-bound floor certificates; UNKNOWN cannot pass a floor.

The TB3 nine-book source factory, detector, graph/scalar scorer are shared; the triangle support and floor/joint arithmetic receive separate audits. Rejected source plans and ancestry are retained in the serialized source output. Same-source matching tests the engines and is not independent validation of the source law. No null was regenerated, and neither null mixing nor population corners were calibrated. Key and truth selectors are supplied: there is no recovery blinding claim.

## Fresh results

The included first English/Finnish groups were sealed independently at 03:51:23 UTC before producer-field comparison. All six passed and the entire source/export/two-route/score/comparison/report/empty-rebuild run took 7.959 seconds; doubled to 24 records plus 900 seconds, its conservative forecast was 963.7 seconds, within the cap. The complete eight-group independent seal was at 03:51:39 UTC; comparison and empty reconstruction completed by 03:51:55 UTC. The full rerun includes the pilot, whose six rows match its earlier seal. No seed was replaced. There were four English and four Finnish groups, each with three arms.

| Arm | Median E8 | Median S2 | Median triangle support | Joint floors |
|---|---:|---:|---:|---:|
| WF00 | 0.341966967 | 69 | 28 | 6/8 |
| WF11 | 0.333333333 | 39.5 | 29.5 | 5/8 |
| SF11 | 0.352406417 | 81.5 | 30 | 8/8 |

All 24 source/metadata, full actions, ciphertext bodies, initial decks/readers and independently counted 64 lags match. Both physical routes decode their carriers and the independent route re-encrypts them. H and graph/floor scores also match, subject to the shared dependencies above. The exact discrepancy list is empty. Per-case figures, source attempt counts and book IDs appear in `CASES.csv`; full source plans, including rejected attempts, are in the hashed ignored bulk outputs. Their fresh values are observations, not pass thresholds or evidence that 453's historical medians replicate.

An empty owned directory independently regenerated source draws, selector exports, both products, comparison and numerical table byte-for-byte; seals and clocks were excluded. Full elapsed time was 23.612 seconds, including its rebuild. The source root and its nine books matched the frozen SHA-256 pins. No actual Eye input, fitted key, readable-text search, null calibration, or external research post was used.

## Receipts and reproduction

Compact freeze, seals, per-case rows, comparison and stage results are under `results/wf_sf_fresh_frozen_comparison_20261030/`. `GENERATED_MANIFEST.json` records size and SHA-256 for the ignored bulk products, including source ancestry and pinned scaffolding. `setup467.py` restores the owned scaffolding from the pinned read-only 437 closure; it checks every byte. This helper was written after the run for reproduction and is not part of the frozen comparison. From the repository root, the original frozen stages used the following commands, after copying the producer closure as recorded in `VENDOR_PINS.json`:

```sh
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 UV_THREADPOOL_SIZE=1
python3 results/wf_sf_fresh_frozen_comparison_20261030/geometry453.py
python3 results/wf_sf_fresh_frozen_comparison_20261030/experiment467.py test
python3 results/wf_sf_fresh_frozen_comparison_20261030/experiment467.py freeze
python3 results/wf_sf_fresh_frozen_comparison_20261030/experiment467.py pilot
python3 results/wf_sf_fresh_frozen_comparison_20261030/experiment467.py full
```

The actual frozen run used `python3` from the Apple Command Line Tools (Python 3.9), with the same thread environment. For reproduction, first run `setup467.py` with `/Users/vycdev/eyeloop/venv/bin/python`, then substitute that absolute interpreter for `python3` above in a separate copy. A separate post-run Python 3.12 venv rebuild is recorded in `VENV_REBUILD.json`; it does not retroactively change the original run. The freeze command writes a new timestamp and should be performed only in a separate reproduction copy if preserving the original seal. The independent route's source adapter calls Node single-threaded with `NOITA_DATA_ROOT=/Users/vycdev/code/NoitaEyePuzzle`; the development and fresh edit namespaces are 467000000 and 467200000, respectively. All writes were owned and repository-local; no other clone was modified.

The exact post-run venv reconstruction command, with the same environment above, was:

```sh
/Users/vycdev/eyeloop/venv/bin/python - <<'PY_REBUILD'
import sys,time,json
from pathlib import Path
p=Path('results/wf_sf_fresh_frozen_comparison_20261030').resolve();sys.path.insert(0,str(p))
import experiment467 as e
start=time.monotonic();e.verify();d=e.GEN/'venv_rebuild';e.gen(e.FRESH,d);e.compare(d,e.FRESH)
names=['source.jsonl','selectors.json','producer/producer.json','independent/physical.json','independent/scored.json','independent/table.md','comparison.json']
for n in names:assert (d/n).read_bytes()==(e.GEN/'full'/n).read_bytes(),n
e.dump(p/'VENV_REBUILD.json',{'utc':e.clock(),'python':sys.version,'executable':sys.executable,'records':24,'byte_equal':names,'elapsed_seconds':time.monotonic()-start,'qualification':'post-freeze independent reconstruction; original pilot and full used Apple Python 3.9'})
PY_REBUILD
```
