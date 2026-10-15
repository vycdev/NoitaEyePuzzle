# Gate21 reproduction and scope

Status: FAILED_STOP_METHOD. Four exact-recovery failures at250000 nodes each;
zero Eye-input runs. No retuning or repeat recovery campaign is authorized.
Python used: 3.12.10. Standard library only. Executed solver and source
snapshot hashes are in MANIFEST.json. Generator/evaluator pins and the seed,
released only after all outputs were sealed, are in EVALUATION.json.

Original commands, executed once before the phase deadline:

```powershell
python scripts/tier1_inverse_frontier_csp.py --mode prepare --root . --out results/tier1_inverse_frontier_gate_20261015
python scripts/tier1_inverse_frontier_csp.py --mode run --root . --out results/tier1_inverse_frontier_gate_20261015 --packet results/tier1_inverse_frontier_gate_20261015/generated/INPUT_PACKET.json
```

The historical CLI deliberately refuses a new run after07:05:32UTC on
October15. It also refuses to overwrite GATE_STARTED.json. Inspect the saved
receipts without rerunning. A future explicit reproduction, with zero fresh
gate credit, can regenerate the exact packet into a NEW ignored directory:

```powershell
$gateEvaluation = Get-Content results/tier1_inverse_frontier_gate_20261015/EVALUATION.json -Raw | ConvertFrom-Json
python scripts/make_inverse_frontier_gate.py --out generated/inverse-frontier-replay --seed $gateEvaluation.reproduction_seed_hex_released_after_evaluation
```

For a deliberate historical search replay after that clock guard expires,
use the unchanged solver's pure Engine/search API, retaining the original
node/time caps and turning off ONLY the historical phase clock:

```python
import importlib.util, json
from pathlib import Path
spec = importlib.util.spec_from_file_location("gate21", "scripts/tier1_inverse_frontier_csp.py")
gate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gate)
packet = json.loads(Path("generated/inverse-frontier-replay/INPUT_PACKET.json").read_bytes())
for case in gate.validate_packet(packet):
    alphabet = gate.ALPHABETS[case["inventory_id"]]
    engine = gate.Engine(83, len(alphabet),
        [case["messages"][name][1:] for name in gate.NAMES],
        [alphabet.index(ch) for ch in case["crib"]["text"]],
        tuple(gate.NAMES.index(name) for name in gate.GROUPS["G24"]))
    result = gate.search(engine, 250000, 120, phase_guard=False)
    print(case["id"], result["status"], result["expanded_nodes"])
```

No replay was performed at integration. A reproduction uses disclosed answers
and supplies no fresh validation. Inputs preserve the two declared shared
opening groups and lengths, not every Eye prefix-trie relationship. Uniform
filler is not natural language. All83 labels occurred in every planted case;
all four initial books were nonaffine. These limits are preserved in evaluation.
