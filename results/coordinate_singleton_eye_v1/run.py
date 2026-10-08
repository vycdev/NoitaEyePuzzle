"""Frozen replay of the reviewed singleton-triple gate on a saved representation."""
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


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save_new(name: str, value: object) -> None:
    with (OUT / name).open("x", encoding="utf-8", newline="\n") as handle:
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
    assert prior_result["representation_sha256"] == MENU["representation_sha256_from_prior_result_metadata"]

    engine_path = ROOT / MENU["checker_path"]
    rev3_started_path = ROOT / "results/coordinate_singleton_triples_v1/STARTED_REVISION_03.json"
    rev3_started = json.loads(rev3_started_path.read_text(encoding="utf-8-sig"))
    assert sha(engine_path) == MENU["checker_sha256"] == rev3_started["checker_sha256"]
    control_path = ROOT / "results/coordinate_singleton_triples_v1/frozen_controls.py"
    menu_source_path = ROOT / "results/coordinate_singleton_triples_v1/frozen_menu.json"
    spec_source_path = ROOT / "results/coordinate_singleton_triples_v1/SPEC.md"
    assert sha(control_path) == rev3_started["control_source_sha256"]
    assert sha(menu_source_path) == rev3_started["menu_sha256"]
    assert sha(spec_source_path) == rev3_started["spec_sha256"]

    pins = {
        "results/coordinate_singleton_eye_v1/run.py": sha(OUT / "run.py"),
        "results/coordinate_singleton_eye_v1/frozen_menu.json": sha(MENU_PATH),
        MENU["checker_path"]: sha(engine_path),
        "results/coordinate_singleton_triples_v1/frozen_controls.py": sha(control_path),
        "results/coordinate_singleton_triples_v1/frozen_menu.json": sha(menu_source_path),
        "results/coordinate_singleton_triples_v1/SPEC.md": sha(spec_source_path),
        MENU["review_path"]: sha(review_path),
        "results/coordinate_singleton_triples_v1/STARTED_REVISION_03.json": sha(rev3_started_path),
        "results/coordinate_order_eye_v1/RESULT.json": sha(prior_result_path),
    }
    protocol = {
        "status": "FROZEN_BEFORE_SAVED_REPRESENTATION_READ",
        "utc": now(),
        "pins": pins,
        "menu": MENU,
        "body_order_scope": "All orders of the eight complete named bodies, minimized by exact subset bottleneck DP.",
        "factor_output": "For each width/body/reachable prefix, record all six axis support counts, minimum support and minimizing axis; do not serialize support-symbol sets.",
        "decision": "A bound strictly above 30 excludes the declared width/model. A bound at or below 30 is inconclusive.",
        "limitations": "Necessary singleton-triple bound only; no full global support claim, no key/plaintext claim, and no ninth-body untouched-data claim.",
    }
    save_new("STARTED.json", protocol)
    print("FROZEN_BEFORE_SAVED_REPRESENTATION_READ")


def execute() -> None:
    protocol_path = OUT / "STARTED.json"
    protocol = json.loads(protocol_path.read_text(encoding="utf-8"))
    assert protocol["status"] == "FROZEN_BEFORE_SAVED_REPRESENTATION_READ"
    for rel, expected in protocol["pins"].items():
        assert sha(ROOT / rel) == expected, rel

    save_new("EXECUTION.json", {
        "status": "EXECUTION_MARKED_BEFORE_SAVED_REPRESENTATION_OPEN",
        "utc": now(),
        "started_sha256": sha(protocol_path),
        "representation_path": MENU["representation_path"],
        "expected_representation_sha256": MENU["representation_sha256_from_prior_result_metadata"],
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
    low, high = MENU["label_domain"]
    assert all(type(value) is int and low <= value <= high for body in bodies for value in body)
    assert len({value for body in bodies for value in body}) == high - low + 1

    engine_path = ROOT / MENU["checker_path"]
    spec = importlib.util.spec_from_file_location("reviewed_singleton_gate", engine_path)
    if spec is None or spec.loader is None:
        raise RuntimeError("could not load pinned singleton gate")
    engine = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(engine)

    factor_rows = []
    bound_rows = []
    for width in MENU["widths"]:
        result = engine.screen(bodies, width)
        compact_bodies = []
        compact_by_body = []
        for body_index, factor_map in enumerate(result["factor_cache"]):
            body_rows = []
            for prefix_text, factor in sorted(factor_map.items(), key=lambda item: int(item[0])):
                row = {
                    "prefix_tokens": int(prefix_text),
                    "axis_support_counts": factor["axis_supports"],
                    "min_support": factor["min_support"],
                    "min_axis": factor["min_axis"],
                }
                body_rows.append(row)
            compact_bodies.append({"body_index": body_index, "factors": body_rows})
            compact_by_body.append({int(row["prefix_tokens"]): row for row in body_rows})

        compact_witness = []
        for witness_row in result["minimizing_order_witness"]:
            compact_factor = compact_by_body[witness_row["body_index"]][witness_row["prefix_tokens"]]
            compact_witness.append({
                "body_index": witness_row["body_index"],
                "prefix_tokens": witness_row["prefix_tokens"],
                "digit_interval": witness_row["digit_interval"],
                "axis_support_counts": compact_factor["axis_support_counts"],
                "min_support": witness_row["min_support"],
                "min_axis": witness_row["min_axis"],
            })
        factor_rows.append({"B": width, "bodies": compact_bodies})
        bound_rows.append({
            "B": width,
            "order_min_bound": result["order_min_bound"],
            "status_at_cap30": "EXCLUDED" if result["order_min_bound"] > MENU["cap"] else "UNKNOWN",
            "minimizing_order_zero_based": result["minimizing_order_zero_based"],
            "minimizing_order_witness": compact_witness,
        })

    save_new("FACTORS.json", {
        "status": "computed",
        "representation_sha256": representation_sha,
        "widths": MENU["widths"],
        "factor_rows": factor_rows,
    })
    excluded = [row["B"] for row in bound_rows if row["order_min_bound"] > MENU["cap"]]
    unknown = [row["B"] for row in bound_rows if row["order_min_bound"] <= MENU["cap"]]
    save_new("RESULT.json", {
        "status": "COMPLETE_PENDING_INDEPENDENT_REPLAY",
        "representation_sha256": representation_sha,
        "factors_sha256": sha(OUT / "FACTORS.json"),
        "width_count": len(bound_rows),
        "width_range": [MENU["widths"][0], MENU["widths"][-1]],
        "cap": MENU["cap"],
        "excluded_widths_at_cap30": excluded,
        "unknown_widths_at_cap30": unknown,
        "bounds_and_witnesses": bound_rows,
        "key_or_plaintext": False,
        "ninth_body_untouched_claim": False,
        "scope": protocol["limitations"],
    })
    print(json.dumps({
        "status": "COMPLETE_PENDING_INDEPENDENT_REPLAY",
        "width_count": len(bound_rows),
        "excluded_widths": [excluded[0], excluded[-1]] if excluded else [],
        "unknown_widths": [unknown[0], unknown[-1]] if unknown else [],
        "minimum_bound": min(row["order_min_bound"] for row in bound_rows),
        "maximum_bound": max(row["order_min_bound"] for row in bound_rows),
    }, sort_keys=True))


if __name__ == "__main__":
    import sys
    {"freeze": freeze, "execute": execute}[sys.argv[1]]()
