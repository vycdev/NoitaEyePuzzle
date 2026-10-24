"""Read-only certificate verification; stdlib only, no solver or recovery.

Exact inputs: this task's named receipts, public VALUES.json and retained
baseline files. No directory scan, private input or historical truth access.
"""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import time

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/infaro_joint_test_20261024"
START = time.monotonic()
SPANS = [("A", "east4", 68, "west4", 71, 34),
         ("B", "west4", 34, "east5", 33, 33),
         ("C", "west4", 68, "east5", 66, 33),
         ("D", "west1", 29, "east2", 34, 28),
         ("E", "east4", 68, "east5", 69, 30)]


def get(path):
    if time.monotonic()-START > 30:
        raise TimeoutError("30-second verification limit")
    return json.loads(path.read_text(encoding="utf-8-sig"))


def digest(path):
    b = path.read_bytes()
    return {"bytes": len(b), "sha256": hashlib.sha256(b).hexdigest()}


def parity(p):
    assert sorted(p) == list(range(83))
    seen, count = set(), 0
    for x in range(83):
        if x not in seen:
            count += 1
            y = x
            while y not in seen:
                seen.add(y)
                y = p[y]
    return (83-count) % 2


def main():
    packet = get(ROOT / "results/fresh_eyes_20261024/VALUES.json")["messages"]
    maps = {name: dict(zip(packet[a][i:i+length], packet[b][j:j+length]))
            for name, a, i, b, j, length in SPANS}
    cert = get(OUT / "OUTFARO_LINEAR.json")
    coefficients = [0]*88
    used_maps = set()
    for term in cert["certificate"]:
        e = term["equation"]
        k = next(k for k, spec in enumerate(SPANS) if spec[0] == e["map"])
        _, a, i, b, j, length = SPANS[k]
        assert maps[e["map"]][e["source"]] == e["target"]
        assert e["slope"] == pow(42, j-i, 83)
        weight = term["coefficient_mod83"]
        coefficients[e["target"]] += weight
        coefficients[e["source"]] -= weight*e["slope"]
        coefficients[83+k] -= weight
        used_maps.add(e["map"])
    expected = [0]*88
    a, b = cert["forced_collision"]
    assert a != b
    expected[a], expected[b] = 1, 82
    assert [x % 83 for x in coefficients] == expected
    assert cert["surviving_shared_assignments"] == 0
    predictions = get(OUT / "PREDICTIONS.json")
    for certificate in predictions["joint_parity_completion_certificates"]:
        completed = certificate["full_map_extensions"]
        sign = certificate["fixed_shuffle_parity"]
        for name, _, i, _, j, _ in SPANS:
            p = completed[name]
            assert parity(p) == (sign*(j-i)) % 2
            assert all(p[x] == y for x, y in maps[name].items())
        assert completed["E"] == [completed["C"][completed["A"][x]] for x in range(83)]
    comparisons = sum(len(v)-2 for v in packet.values())
    doubles = sum(x == y for v in packet.values() for x, y in zip(v[1:], v[2:]))
    assert comparisons == predictions["no_double_comparisons"] == 1018
    assert doubles == predictions["observed_adjacent_doubles"] == 0
    target = get(OUT / "TARGET_IN_STRONG.json")
    assert target["verdict"] == "unknown" and target["reason"] == "timeout"
    assert target["no_target_model_extracted"]
    formulas = [target["formula"]]
    general_path = OUT / "TARGET_GENERAL_STRONG.json"
    if general_path.exists():
        general = get(general_path)
        assert general["verdict"] == "unknown" and general["reason"] == "timeout"
        assert general["no_target_model_extracted"]
        formulas.append(general["formula"])
    formula_hashes_checked, formulas_not_local = 0, []
    for formula in formulas:
        p = ROOT / formula["path"]
        if p.exists():
            assert digest(p) == {k: formula[k] for k in ("bytes", "sha256")}
            formula_hashes_checked += 1
        else:
            formulas_not_local.append(formula["path"])
    mutable = {"AGENTS.md", "README.md", "notes/IDEAS.md", "data/research-map.json"}
    preserved = 0
    for row in get(OUT / "BASELINE_MANIFEST.json")["files"]:
        if row["path"] not in mutable:
            assert digest(ROOT / row["path"]) == {k: row[k] for k in ("bytes", "sha256")}
            preserved += 1
    print(json.dumps({"status": "PASS", "out_faro_certificate_terms": len(cert["certificate"]),
                      "out_faro_used_maps": sorted(used_maps), "forced_collision": [a, b],
                      "joint_parity_patterns": 2, "known_no_double_comparisons": comparisons,
                      "historical_files_unchanged": preserved, "formula_hashes_checked_when_local": formula_hashes_checked,
                      "ignored_formulas_not_local": formulas_not_local,
                      "wall_seconds": round(time.monotonic()-START, 6),
                      "verification_utc": datetime.now(timezone.utc).isoformat()}))


if __name__ == "__main__":
    main()
