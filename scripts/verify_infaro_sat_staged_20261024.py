"""Read-only compact-receipt/preservation verifier; stdlib, no solver or recovery."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import time
import infaro_joint_test_20261024 as geometry

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/infaro_sat_staged_20261024"
START = time.monotonic()


def read(path):
    if time.monotonic()-START > 45:
        raise TimeoutError("45-second verification cap")
    return json.loads(path.read_text(encoding="utf-8-sig"))


def digest(path):
    b = path.read_bytes()
    return {"bytes": len(b), "sha256": hashlib.sha256(b).hexdigest()}


def main():
    baseline = read(OUT/"BASELINE.json")
    for row in baseline["files"]:
        assert digest(ROOT/row["path"]) == {k: row[k] for k in ("bytes", "sha256")}
    for name in ("TINY_DUAL_V1", "TINY_DUAL_GAUGE_V2", "TINY_DUAL_SORTED_V4"):
        oracle = read(OUT/(name+".json"))
        assert oracle["both_CP_and_CaDiCaL_agree_with_oracle"]
        assert oracle["packets"] == 125 and oracle["physical_possible"] == 80
        assert sum(x["verdict"] == "SAT" for x in oracle["results"]) == 80
    controls = read(OUT/"SORTED_CONTROLS_V4.json")
    assert controls["status"] == "PASS"
    for row in controls["results"]:
        receipt = read(OUT/f'SORTED_CONTROLS_V4_{row["n"]}_{row["seed"]}.json')
        assert receipt["verdict"] == "SAT" and receipt["all_agree"]
        assert receipt["public_literal_outputs_replayed"] == 420
        assert receipt["encoding"]["common_first_action_gauge_removed"]
    general = read(OUT/"GENERAL_CONTROLS_TOY.json")
    assert general["status"] == "PASS" and general["packets"] == 81
    assert general["possible"] == 27
    joint = read(OUT/"JOINT_TINY_ORACLE.json")
    assert joint["status"] == "PASS" and joint["packets"] == 625
    assert (joint["possible"], joint["impossible"], joint["physical_cases"]) == (172,453,12360)
    assert joint["every_positive_literal_replayed"]
    joint_rows_path = ROOT/joint["rows"]["path"]
    assert digest(joint_rows_path) == {k:joint["rows"][k] for k in ("bytes","sha256")}
    joint_rows = [json.loads(line) for line in joint_rows_path.read_text().splitlines()]
    assert len(joint_rows) == 625 and sum(r["verdict"] == "SAT" for r in joint_rows) == 172
    arithmetic = read(OUT/"ARITHMETIC_CONTROLS.json")
    assert arithmetic["status"] == "PASS" and arithmetic["structural_precheck_conflicts"] == 0
    assert arithmetic["positive"] == "SAT"
    assert all(row["verdict"] == "UNSAT" for row in arithmetic["negatives"])
    public, words, _, _ = geometry.public_packet(2026102451, n=83, alphabet=5)
    change = arithmetic["change"]
    assert public[change["message"]][change["c_index"]-1] == change["from"]
    certificate = arithmetic["independent_public_coordinate_certificate"]
    for point in certificate:
        perm = tuple(range(83))
        for t in range(1, point["c_index"]):
            perm = geometry.comp(perm, geometry.action(geometry.faro(83), words[point["message"]][t]))
        assert perm[0] == point["normalized_root_position"]
        expected = change["to"] if (point["message"], point["c_index"]) == (
            change["message"], change["c_index"]) else public[point["message"]][point["c_index"]-1]
        assert point["label"] == expected
    assert certificate[0]["label"] == certificate[1]["label"]
    assert certificate[0]["normalized_root_position"] != certificate[1]["normalized_root_position"]
    summary = read(OUT/"SUMMARY.json")
    manifest = read(OUT/"GENERATED_MANIFEST.json")
    source_hashes = {row["sha256"] for row in manifest["files"]+manifest["final_sources"]
                     if row["path"].endswith(".py")}
    source_hashes.update(row["sha256"] for row in baseline["files"] if row["path"].endswith(".py"))
    launch_sources = 0
    for path in OUT.glob("*_START.json"):
        launch = read(path)
        for field in ("source", "cp_source", "cp_helper_source", "old_encoder_source"):
            row = launch.get(field)
            if row:
                assert row["sha256"] in source_hashes, (path.name, field, row["sha256"])
                launch_sources += 1
    for tag, result in summary["target_stages"].items():
        receipt = read(OUT/(tag+".json"))
        assert receipt["verdict"] == result["verdict"]
        assert receipt["necessary_condition_only"]
        assert receipt["original_key_gate"] == "unchanged"
        assert receipt["verdict"] in {"SAT", "UNSAT", "TIMEOUT"}
        end = read(OUT/(tag+"_END.json"))
        assert datetime.fromisoformat(end["end"]) < datetime(2026,10,24,17,1,50,tzinfo=timezone.utc)
        if receipt["verdict"] == "TIMEOUT":
            assert receipt["cp_status"] == "UNKNOWN"
            assert receipt["assignment_count"] == "UNKNOWN"
        if receipt["verdict"] == "UNSAT":
            independent = read(OUT/(tag+"_INDEPENDENT.json"))
            assert independent["verdict"] == "UNSAT", "unconfirmed primary negative"
    # Verify known no-doubles directly on the exact named public projection.
    messages = read(ROOT/"results/fresh_eyes_20261024/VALUES.json")["messages"]
    comparisons = sum(len(seq)-2 for seq in messages.values())
    doubles = sum(x == y for seq in messages.values() for x,y in zip(seq[1:],seq[2:]))
    assert comparisons == 1018 and doubles == 0
    formulas, missing = 0, []
    # Only this worker's explicitly owned compact receipt directory is listed.
    # No recursive research/source/truth/scratch traversal occurs.
    for path in sorted(OUT.glob("*.json")):
        receipt = read(path)
        for field in ("formula", "log"):
            row = receipt.get(field)
            if row and isinstance(row, dict) and "path" in row:
                p = ROOT/row["path"]
                if p.is_file():
                    assert digest(p) == {k: row[k] for k in ("bytes", "sha256")}, str(p)
                    formulas += 1
                else:
                    missing.append(row["path"])
    print(json.dumps({"status": "PASS", "historical_files_unchanged": len(baseline["files"]),
        "target_stages": len(summary["target_stages"]), "local_formula_log_hashes": formulas,
        "launch_source_hashes_accounted_for": launch_sources,
        "joint_tiny_packets": 625,
        "ignored_files_unavailable": missing, "known_no_double_comparisons": comparisons,
        "observed_doubles": doubles, "utc": datetime.now(timezone.utc).isoformat(),
        "wall_seconds": time.monotonic()-START}))


if __name__ == "__main__":
    main()
