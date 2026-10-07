"""Generated, in-memory integration controls. No repository data access."""
import importlib.util
import itertools
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
BASELINE = HERE.parent / "variable_unit_lazy_domains_v1" / "attempt_02" / "solver.py"
sys.path.insert(0, str(HERE))


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def exhaustive(bodies, sources, width):
    """Enumerate literal shared-key witnesses for tiny generated cases."""
    labels = sorted({label for body in bodies for label in body})
    units = sorted({source[i:i+n] for source in sources
                    for i in range(len(source))
                    for n in range(1, min(width, len(source)-i)+1})
    for values in itertools.product(units, repeat=len(labels)):
        key = dict(zip(labels, values))
        if any(not 1 <= len(value) <= width for value in values):
            continue
        if all((joined := ''.join(key[label] for label in body)) in source
               for body, source in zip(bodies, sources)):
            return True
    return False


def main():
    current = load_module("integrated_solver", HERE / "solver.py")
    baseline = load_module("frozen_baseline", BASELINE)
    width, cap = 1, 20000
    cases = [
        ("four_label_match", [[0, 1, 2, 3]], ["abcd"]),
        ("four_label_exhausted", [[0, 1, 2, 3], [0, 1, 2, 3]], ["abcd", "abdc"]),
        ("four_label_alternate_match", [[0, 1, 2, 3]], ["zzabcdzz"]),
    ]
    outcomes = []
    for name, bodies, sources in cases:
        expected = exhaustive(bodies, sources, width)
        result = current.solve(bodies, sources, width, cap)
        assert result["status"] != "UNKNOWN_NODE_CAP", (name, result)
        assert (result["status"] == "MATCHED_FINITE_SOURCE") == expected, (name, expected, result)
        if name in ("four_label_match", "four_label_exhausted"):
            assert result["placement_gate_metrics"]["calls"] > 0, (name, result)
        if result["status"] == "MATCHED_FINITE_SOURCE":
            current.verify(bodies, sources, result, width)
        outcomes.append({"name": name, "expected_witness": expected,
                         "status": result["status"], "nodes": result["nodes"],
                         "gate": result["placement_gate_metrics"]})

    # The unchanged cap contract is exercised against the frozen baseline.
    tiny = ([[0, 1, 2, 3]], ["abcd"])
    old = baseline.solve(*tiny, width, 1)
    new = current.solve(*tiny, width, 1)
    assert (old["status"], old["nodes"]) == ("UNKNOWN_NODE_CAP", 1), old
    assert (new["status"], new["nodes"]) == ("UNKNOWN_NODE_CAP", 1), new
    outcomes.append({"name": "same_node_cap_contract", "baseline": [old["status"], old["nodes"]],
                     "integrated": [new["status"], new["nodes"]]})
    print(json.dumps({"seed": 20261007, "width": width, "node_cap": cap,
                      "cases": outcomes}, sort_keys=True))


if __name__ == "__main__":
    main()
