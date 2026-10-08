"""Frozen resource-bounded singleton-union screen on a saved representation."""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import importlib.util
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
MENU_PATH = OUT / "frozen_menu.json"
MENU = json.loads(MENU_PATH.read_text(encoding="utf-8-sig"))
DESIGN_DIR = ROOT / "results/coordinate_singleton_union_design_v1"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save_new(name: str, value: object, compact: bool = False) -> None:
    with (OUT / name).open("x", encoding="utf-8", newline="\n") as handle:
        if compact:
            json.dump(value, handle, separators=(",", ":"))
        else:
            json.dump(value, handle, indent=2)
        handle.write("\n")


def now() -> str:
    return datetime.now(timezone.utc).isoformat()


def freeze() -> None:
    review_path = ROOT / MENU["review_path"]
    review = json.loads(review_path.read_text(encoding="utf-8-sig"))
    assert review["status"] == MENU["review_status_required"]

    prior_result_path = ROOT / MENU["prior_result_metadata_path"]
    prior_result = json.loads(prior_result_path.read_text(encoding="utf-8-sig"))
    expected_representation_sha = MENU["representation_sha256_from_prior_result_metadata"]
    assert prior_result["representation_sha256"] == expected_representation_sha

    design_started_path = ROOT / MENU["design_started_path"]
    design_started = json.loads(design_started_path.read_text(encoding="utf-8-sig"))
    checker_path = ROOT / MENU["checker_path"]
    controls_path = DESIGN_DIR / "frozen_controls.py"
    design_menu_path = DESIGN_DIR / "frozen_menu.json"
    design_path = DESIGN_DIR / "DESIGN.md"
    controls_result_path = DESIGN_DIR / "CONTROL_RESULTS.json"
    assert design_started["checker_sha256"] == MENU["checker_sha256"] == sha(checker_path)
    assert sha(controls_path) == design_started["control_source_sha256"]
    assert sha(design_menu_path) == design_started["menu_sha256"]
    assert sha(design_path) == design_started["design_sha256"]
    assert json.loads(controls_result_path.read_text(encoding="utf-8-sig"))["status"] == "PASS"

    pins = {
        "results/coordinate_singleton_union_eye_v1/run.py": sha(OUT / "run.py"),
        "results/coordinate_singleton_union_eye_v1/frozen_menu.json": sha(MENU_PATH),
        MENU["checker_path"]: sha(checker_path),
        "results/coordinate_singleton_union_design_v1/STARTED.json": sha(design_started_path),
        "results/coordinate_singleton_union_design_v1/frozen_controls.py": sha(controls_path),
        "results/coordinate_singleton_union_design_v1/frozen_menu.json": sha(design_menu_path),
        "results/coordinate_singleton_union_design_v1/DESIGN.md": sha(design_path),
        "results/coordinate_singleton_union_design_v1/CONTROL_RESULTS.json": sha(controls_result_path),
        MENU["review_path"]: sha(review_path),
        MENU["prior_result_metadata_path"]: sha(prior_result_path),
    }
    protocol = {
        "status": "FROZEN_BEFORE_SAVED_REPRESENTATION_READ",
        "utc": now(),
        "pins": pins,
        "menu": MENU,
        "algorithm": "Exact cap feasibility for singleton-output union with subset antichain dominance, as in pinned checker.",
        "resource_policy": MENU["resource_caps"],
        "decision": MENU["decision_rule"],
        "limitations": MENU["scope"],
        "width_scope_rationale": "Prior certified singleton max-min bound is zero at B=152..203, so some order has an empty singleton group in every body and singleton union is also zero there. For B>203 no body can contain all three sources, by the 136-token body length ceiling.",
    }
    save_new("STARTED.json", protocol)
    print("FROZEN_BEFORE_SAVED_REPRESENTATION_READ")


def execute() -> None:
    protocol_path = OUT / "STARTED.json"
    protocol = json.loads(protocol_path.read_text(encoding="utf-8-sig"))
    assert protocol["status"] == "FROZEN_BEFORE_SAVED_REPRESENTATION_READ"
    for rel, expected in protocol["pins"].items():
        assert sha(ROOT / rel) == expected, rel

    save_new("EXECUTION.json", {
        "status": "EXECUTION_MARKED_BEFORE_SAVED_REPRESENTATION_OPEN",
        "utc": now(),
        "started_sha256": sha(protocol_path),
        "representation_path": MENU["representation_path"],
        "expected_representation_sha256": MENU["representation_sha256_from_prior_result_metadata"],
        "resource_caps": MENU["resource_caps"],
    })

    representation_path = ROOT / MENU["representation_path"]
    representation_bytes = representation_path.read_bytes()
    representation_sha = hashlib.sha256(representation_bytes).hexdigest()
    assert representation_sha == MENU["representation_sha256_from_prior_result_metadata"]
    representation = json.loads(representation_bytes)
    rows = representation["body_rows"]
    assert [row[0] for row in rows] == MENU["body_names"]
    bodies = [row[1] for row in rows]
    assert [len(body) for body in bodies] == MENU["body_lengths"]
    lo, hi = MENU["label_domain"]
    assert all(type(value) is int and lo <= value <= hi for body in bodies for value in body)
    assert len({value for body in bodies for value in body}) == hi - lo + 1

    engine_path = ROOT / MENU["checker_path"]
    spec = importlib.util.spec_from_file_location("pinned_singleton_union_gate", engine_path)
    if spec is None or spec.loader is None:
        raise RuntimeError("could not load pinned singleton-union gate")
    engine = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(engine)

    factor_rows = []
    result_rows = []
    cap = MENU["cap"]
    limits = MENU["resource_caps"]
    for width in MENU["widths"]:
        result = engine.search(
            bodies, width, cap,
            limits["live_node_cap"],
            limits["frontier_node_cap"],
            limits["transition_cap"],
            limits["memory_cap_bytes"],
        )
        compact_factors = []
        for body_entry in result["factor_cache"]:
            compact_prefixes = []
            for entry in body_entry["prefix_factors"]:
                compact_prefixes.append({
                    "prefix_tokens": entry["prefix_tokens"],
                    "axis_support_sizes": entry["axis_support_sizes"],
                    "axis_support_masks_hex": entry["axis_support_masks_hex"],
                    "min_axis": entry["min_axis"],
                    "min_support": entry["min_support"],
                })
            compact_factors.append({"body_index": body_entry["body_index"], "prefix_factors": compact_prefixes})
        factor_rows.append({"B": width, "factors_by_body": compact_factors})

        if result["status"] == "EXCLUDED_SINGLETON_UNION_OVER_CAP":
            assert result["resource_status"]["complete"] is True
            status_at_cap = "EXCLUDED"
        elif result["status"] == "PARTIAL_SINGLETON_WITNESS":
            status_at_cap = "UNKNOWN_PARTIAL_WITNESS"
        else:
            assert result["status"] == "CAPPED_UNKNOWN"
            status_at_cap = "UNKNOWN_CAPPED"
        result_rows.append({
            "B": width,
            "status": result["status"],
            "status_at_cap30": status_at_cap,
            "singleton_group_union_size": result["singleton_group_union_size"],
            "minimizing_or_feasible_order_zero_based": result["minimizing_or_feasible_order_zero_based"],
            "partial_axis_and_prefix_witness": result["axis_and_prefix_witness"],
            "resource_status": result["resource_status"],
            "runtime_seconds": result["runtime_seconds"],
        })

    save_new("FACTORS.json", {
        "status": "computed",
        "representation_sha256": representation_sha,
        "widths": MENU["widths"],
        "factors": factor_rows,
    }, compact=True)

    excluded = [r["B"] for r in result_rows if r["status_at_cap30"] == "EXCLUDED"]
    partial = [r["B"] for r in result_rows if r["status_at_cap30"] == "UNKNOWN_PARTIAL_WITNESS"]
    capped = [r["B"] for r in result_rows if r["status_at_cap30"] == "UNKNOWN_CAPPED"]
    save_new("RESULT.json", {
        "status": "COMPLETE_PENDING_INDEPENDENT_REPLAY",
        "representation_sha256": representation_sha,
        "factors_sha256": sha(OUT / "FACTORS.json"),
        "width_count": len(result_rows),
        "width_range": [MENU["widths"][0], MENU["widths"][-1]],
        "cap": cap,
        "excluded_widths_at_cap30": excluded,
        "partial_witness_widths_at_cap30": partial,
        "capped_unknown_widths_at_cap30": capped,
        "per_width": result_rows,
        "key_or_plaintext": False,
        "full_cipher_witness": False,
        "ninth_untouched_claim": False,
        "scope": MENU["scope"],
        "resource_caps": limits,
    })
    print(json.dumps({
        "status": "COMPLETE_PENDING_INDEPENDENT_REPLAY",
        "width_count": len(result_rows),
        "excluded": excluded,
        "partial_witness": partial,
        "capped_unknown": capped,
        "resource_max_transitions": max(r["resource_status"]["transition_expansions"] for r in result_rows),
        "resource_max_live_nodes": max(r["resource_status"]["peak_live_antichain_nodes"] for r in result_rows),
    }, sort_keys=True))


if __name__ == "__main__":
    import sys
    {"freeze": freeze, "execute": execute}[sys.argv[1]]()
