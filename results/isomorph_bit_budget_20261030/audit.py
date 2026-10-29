"""Audit saved Stage1 results only. No counter restart or fresh experiment."""
import datetime as dt
import hashlib
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def load(name):
    return json.loads((ROOT / name).read_text())


def encode(key, words, lf):
    # Position scatter, as an independent audit of the fixture gather encoder.
    n = len(key["D"])
    readers = key["R"]
    spare = next(s for s in range(n) if s not in readers)
    inv = []
    for u in key["U"]:
        v = [0] * n
        for new, old in enumerate(u):
            v[old] = new
        inv.append(v)
    outputs = []
    for word in words:
        pos = [key["D"].index(c) for c in range(n)]
        history, prev, out = [], None, []
        for a in word:
            q = (sum(history[-3:]) - a) % len(readers) if lf else a
            site = readers[q]
            if lf and prev is not None and pos[prev] == site:
                site = spare
            c = pos.index(site)
            out.append(c)
            pos = [inv[a][s] for s in pos]
            history.append(a)
            prev = c
        outputs.append(out)
    return outputs


def kernel(word):
    names = {}
    return [names.setdefault(c, len(names)) for c in word]


def audit():
    data = load("STAGE1.json")
    seal = load("PRE_ENUMERATION_SEAL.json")
    for f in seal["files"]:
        raw = (ROOT / f["path"]).read_bytes()
        assert len(raw) == f["bytes"]
        assert hashlib.sha256(raw).hexdigest() == f["sha256"]
    raw = load("generated/oracle.json")
    assert data["oracle_count_comparisons"] == 8
    assert data["counter_mismatches"] == 0
    assert data["exhaustive_K"] == math.factorial(5) * 20 * 12 * 8**2
    checks = []
    for f, original in zip(data["families"], raw["families"], strict=True):
        lf = f["reader"] == "LF4"
        key = f["key"]
        assert sorted(key["D"]) == list(range(5))
        assert sorted(key["S"]) == list(range(5))
        assert len(set(key["R"])) == 2
        assert not set(key["R"]) & {key["S"][s] for s in key["R"]}
        sinv = [key["S"].index(s) for s in range(5)]
        for a, u in enumerate(key["U"]):
            assert sorted(u) == list(range(5))
            t = [sinv[x] for x in u]
            moved = [s for s in range(5) if t[s] != s]
            assert len(moved) == 2 and t[moved[0]] == moved[1] and t[moved[1]] == moved[0]
            assert all(u[r] != key["R"][a] for r in key["R"])
        assert encode(key, f["plant_text"], lf) == f["plant_cipher"]
        assert encode(key, f["null_text"], lf) == f["null_cipher"]
        left, right = [w[2:7] for w in f["plant_cipher"]]
        assert kernel(left) == kernel(right)
        assert kernel(f["null_cipher"][0][2:7]) != kernel(f["null_cipher"][1][2:7])
        assert sorted(f["wrong_sigma"]) == list(range(5))
        assert all(f["sigma"][x] == y for x, y in zip(left, right))
        assert any(f["wrong_sigma"][x] != y for x, y in zip(left, right))
        for field in ("plant_brute", "plant_prediction", "null_brute_E_only", "null_prediction_E_only"):
            assert f[field] == original[field]
        assert f["plant_brute"] == f["plant_prediction"]
        assert f["null_brute_E_only"] == f["null_prediction_E_only"]
        assert f["null_brute_E_only"]["CE"] == 0
        assert f["null_brute_E_only"]["C0"] > 0
        coordinate_class = math.factorial(5) // (3 if lf else 1)
        assert f["plant_brute"]["C0"] % coordinate_class == 0
        assert f["plant_brute"]["CE"] % coordinate_class == 0
        checks.append({"reader": f["reader"], "physical_fixture_roundtrips": 2,
                       "corrected_coordinate_class": coordinate_class,
                       "counter_fields_identical_to_preserved_raw": True})
    correction = {
        "TC_N83_coordinate_bound_bits": math.lgamma(84) / math.log(2),
        "LF4_EN27_N83_coordinate_bound_bits": math.lgamma(84) / math.log(2) - math.log2(56),
        "LF4_FI30_N83_coordinate_bound_bits": math.lgamma(84) / math.log(2) - math.log2(53),
        "status": "ANALYTIC_ONLY; no N83 counts, pilot, source or ciphertext; original LF4 field withdrawn"
    }
    result = {"status": "PASS_SAVED_OUTPUT_AUDIT_WITH_THEORY_ERRATUM", "utc": dt.datetime.now(dt.timezone.utc).isoformat(),
              "initial_seal_unchanged": True, "exact_count_comparisons": 8,
              "counter_mismatches": 0, "theory_error": "Initial arbitrary-site LF4 gauge fails because first nonreader is distinguished; see ERRATUM.md",
              "checks": checks, "correction": correction,
              "research_verdict": "THEORY_MISMATCH", "research_restarted": False}
    (ROOT / "AUDIT.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    audit()
