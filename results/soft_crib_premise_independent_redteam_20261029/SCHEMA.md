# Conditional inventory and consumer

`generated/scientific/inventory.json` is conditional and disabled by default; it has null `weight` and no hard constraints. Body offsets translate integer vertex `v` to `[body, v-offset]` in zero-based c1 coordinates. `cores` retain two half-open spans, c0 starts, incomplete local map and equality kernel. An origin has direct `edges` and `premises`. Each passage origin requires its equal-input AND compatible-state premises; an opening origin requires its distinct opening premise. A direct edge is available when ANY of its origins has every premise enabled. A consequence is available only when a path of available edges connects its endpoints. Graph implication does not establish whether any premise is true. The paths in the inventory certify fully enabled closure; they cannot be used unchanged when a path edge is disabled.

Diagnostic example, run from the repository root (no hypotheses enabled unless deliberately supplied):

```python
import importlib.util, json, pathlib
p = pathlib.Path('results/soft_crib_premise_independent_redteam_20261029')
spec = importlib.util.spec_from_file_location('step300', p / 'rebuild.py')
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
x = json.loads((p / 'generated/scientific/inventory.json').read_text())
enabled = set()  # Diagnostic opt-in only; example: {'P01:equal_input','P01:compatible_state'}
assert x['hypotheses_enabled'] is False and x['weight'] is None and not x['hard_constraints']
consequences = m.pairs(m.bfs(m.active(x['origins'], enabled)))
```

`pilot_graph.json` covers 1,024 graphs and 64 masks against 52 partitions. `pilot_carriers.json` covers true and false overlapping carriers. The regression in `fullpilot` has an edge with two origins (OR), one origin with two premises (AND), and an alternative direct path. None of these is an 83-card cipher theorem. The predecessor's conjunctive union is a sufficient certificate, not a minimal activation formula.

The completed continuation stores one JSONL row per schedule in `generated/continuation_final/scientific/schedules.jsonl`. Each component's root and parent edges form a tree. Each edge names a fully enabled origin, so the tree path between any two vertices certifies their conditional equality. `continuation.validate_certificates` reloads all 1,815 rows and validates every origin, premise bundle, pair-set digest and tree coverage. An enabled but false premise can make such a certificate logically valid and factually wrong about plaintext.
