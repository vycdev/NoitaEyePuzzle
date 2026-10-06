"""Independent source-only replay of Aki trigram permutation quotients."""
from __future__ import annotations
import hashlib
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
SCREEN_PATH = ROOT / "results/aki_25cell_independent_screen_v1/screen.py"
SCREEN_SHA256 = "5b5b72812f86cfa17c518939f060c6c375d4e249d699b10a177aa8d115b11fee"
STARTED_PATH = HERE / "STARTED.json"
RESULT_PATH = HERE / "result.json"
COMPLETION_PATH = HERE / "COMPLETION.json"
EXPECTED_SETTINGS = {
    "domains": {"full": [0, 124], "prefix83": [0, 82]},
    "digit_order": ["n//25", "(n//5)%5", "n%5"],
    "composition": "apply the three operations sequentially to identity-cell labels",
    "tap_cells_zero_based": [2, 18],
    "outputs": ["distinct full permutations per domain", "distinct identity-cell outputs at each tap per domain"],
}


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_screen():
    spec = importlib.util.spec_from_file_location("independent_aki_screen", SCREEN_PATH)
    if spec is None or spec.loader is None:
        raise RuntimeError("cannot load pinned independent operation transcription")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def check_receipt():
    receipt = json.loads(STARTED_PATH.read_text(encoding="utf-8-sig"))
    if receipt.get("schema") != "aki-trigram-quotient-started-v1" or receipt.get("status") != "STARTED":
        raise RuntimeError("missing STARTED receipt")
    if receipt.get("run_sha256") != sha(Path(__file__)):
        raise RuntimeError("run source changed after freeze")
    if receipt.get("operation_source_sha256") != SCREEN_SHA256 or sha(SCREEN_PATH) != SCREEN_SHA256:
        raise RuntimeError("independent operation source hash mismatch")
    if receipt.get("settings") != EXPECTED_SETTINGS:
        raise RuntimeError("settings differ from frozen quotient menu")
    if RESULT_PATH.exists() or COMPLETION_PATH.exists():
        raise RuntimeError("result/completion must be fresh")
    return receipt


def state_for_value(n: int, op):
    if type(n) is not int or not 0 <= n < 125:
        raise ValueError("trigram outside 0..124")
    state = tuple(range(25))
    for orient in (n // 25, (n // 5) % 5, n % 5):
        state = op(state, orient)
    return state


def summarize(domain: range, op) -> dict:
    states = [state_for_value(n, op) for n in domain]
    assert all(sorted(state) == list(range(25)) for state in states)
    return {
        "value_count": len(states),
        "distinct_full_permutations": len(set(states)),
        "tap_cell_3_reachable_origin_count": len({state[2] for state in states}),
        "tap_cell_19_reachable_origin_count": len({state[18] for state in states}),
        "tap_cell_3_reachable_origins": sorted({state[2] for state in states}),
        "tap_cell_19_reachable_origins": sorted({state[18] for state in states}),
    }


def main():
    receipt = check_receipt()
    mod = load_screen()
    controls = []
    for orient in range(5):
        state = mod.operation(tuple(range(25)), orient)
        if sorted(state) != list(range(25)):
            raise AssertionError(f"operation {orient} is not a permutation")
        controls.append({"orientation": orient, "permutation": list(state)})
    full = summarize(range(125), mod.operation)
    prefix = summarize(range(83), mod.operation)
    result = {
        "schema": "aki-trigram-quotient-independent-v1",
        "status": "COMPLETE",
        "started_sha256": sha(STARTED_PATH),
        "operation_source": str(SCREEN_PATH.relative_to(ROOT)).replace("\\", "/"),
        "operation_source_sha256": sha(SCREEN_PATH),
        "scope": {"source_only": True, "corpus_opened": False, "Eye_input_opened": False},
        "individual_operation_controls": controls,
        "full_125_domain": full,
        "prefix_0_82_domain": prefix,
        "conclusion": "These are finite source-derived action and tap-reachability counts only; they do not establish the origin of an 83-symbol domain or a plaintext/key.",
    }
    with RESULT_PATH.open("x", encoding="utf-8", newline="\n") as stream:
        stream.write(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    completion = {
        "schema": "aki-trigram-quotient-completion-v1",
        "status": "COMPLETED",
        "started_sha256": sha(STARTED_PATH),
        "run_sha256": sha(Path(__file__)),
        "result_sha256": sha(RESULT_PATH),
    }
    with COMPLETION_PATH.open("x", encoding="utf-8", newline="\n") as stream:
        stream.write(json.dumps(completion, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({"status": "COMPLETED", "full": full, "prefix83": prefix}, sort_keys=True))


if __name__ == "__main__":
    main()
