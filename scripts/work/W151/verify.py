"""Verify stage seals, input identity, outcome accounting, and artifact limits."""

from collections import Counter
from fractions import Fraction
import json
from pathlib import Path
from subprocess import check_output
import sys
from time import perf_counter

from primary import BULK, OUT, ROOT, digest, policy_digest, rows, utc, write
from transfer import frozen_protocol as transfer_protocol
from expanded import protocol_digest as expanded_protocol
from strength import protocol as strength_protocol
from conditional import policy as conditional_protocol
from sentinels import protocol as sentinel_protocol
from offphase import protocol as offphase_protocol
from edits import protocol as edits_protocol
from edit_power import protocol as edit_power_protocol


PLAN = (
    ("primary", "generation.json", "prediction_seal.json", "primary.json", 160),
    ("transfer", "transfer_generation.json", "transfer_seal.json", "transfer.json", 160),
    ("stress", "stress_generation.json", "stress_seal.json", "stress.json", 400),
    ("strength", "strength_generation.json", "strength_seal.json", "strength.json", 640),
    ("conditional", "conditional_generation.json", "conditional_seal.json", "conditional.json", 400),
    ("sentinel", "sentinel_generation.json", "sentinel_seal.json", "sentinel.json", 400),
    ("offphase", "offphase_generation.json", "offphase_seal.json", "offphase.json", 320),
    ("edits", "edits_generation.json", "edits_seal.json", "edits.json", 240),
    ("edit_power", "edit_power_generation.json", "edit_power_seal.json", "edit_power.json", 320),
)
PROTOCOLS = {
    "primary": policy_digest, "transfer": transfer_protocol, "stress": expanded_protocol,
    "strength": strength_protocol, "conditional": conditional_protocol, "sentinel": sentinel_protocol,
    "offphase": offphase_protocol, "edits": edits_protocol, "edit_power": edit_power_protocol,
}


def load(name):
    return json.loads((OUT / name).read_text())


def file_receipt(path):
    return {"size_bytes": path.stat().st_size, "sha256": digest(path)}


def replay_call(phase_tail, harmonic_tail, denominator=200):
    threshold = Fraction(1, 20)
    if Fraction(phase_tail, denominator) > threshold:
        return None
    return 34 if Fraction(harmonic_tail, denominator) <= threshold else 17


def replay_decisions(stem, row, answer):
    decisions = 0
    if stem == "primary":
        for variant, numerator in row["tail_numerators"].items():
            support = any(component[1] and component[3]
                          for component in row["observed_counts"][variant]["all"].values())
            call = row["fold"][variant]["winner"] if support and Fraction(numerator, 200) <= Fraction(1, 20) else None
            assert row["declarations"][variant] == call
            decisions += 1
        return decisions
    if stem == "transfer":
        for geometry in row["tests"].values():
            for view, variant in geometry.items():
                for mode, calls in variant["calls"].items():
                    bank = variant["tails"] if mode == "robust" else [variant["tails"][answer["rounded"]]]
                    phase = max(val[arm] for val in bank for arm in ("copy_only", "neither"))
                    harmonic = max(val["clock17_copies"] for val in bank)
                    assert (phase, harmonic) == (calls["phase_tail_numerator"], calls["harmonic_tail_numerator"])
                    assert calls["contrast"] == replay_call(phase, harmonic)
                    expected = row["folds"][view]["winner"] if Fraction(phase, 200) <= Fraction(1, 20) else None
                    assert calls["fold"] == expected
                    decisions += 2
        return decisions
    for result in row["tests"].values():
        if stem == "stress":
            assert result["call"] == replay_call(*result["tails"])
            decisions += 1
            continue
        if stem == "strength":
            phase, fixed, envelope = result["tails"]
            assert result["fixed"] == replay_call(phase, fixed)
            assert result["envelope"] == replay_call(phase, envelope)
            decisions += 2
            continue
        if "unknown" in result or result["degenerate"]:
            assert result["call"] is None
        else:
            refs = result["references"]
            assert result["call"] == replay_call(refs["uniform"]["tail"], refs["harmonic"]["tail"])
            assert all(item["literal_replays"] == 8 for item in refs.values())
        decisions += 1
    return decisions


def verify_stage(stem, generation, score, outcome, expected):
    packet_generation = load(generation)
    seal = load(score)
    receipt = load(outcome)
    known = packet_generation.get("sha256") or {
        k.removesuffix("_sha256"): v for k, v in packet_generation.items()
        if k in {"packet_sha256", "oracle_sha256", "truth_sha256"}
    }
    assert packet_generation["protocol_sha256"] == PROTOCOLS[stem]()
    artifacts = {}
    for kind, expected_sha in known.items():
        name = "packets" if kind == "packet" else kind
        path = BULK / f"{stem}_{name}.jsonl"
        artifacts[name] = file_receipt(path)
        assert artifacts[name]["sha256"] == expected_sha
    path = BULK / f"{stem}_predictions.jsonl"
    artifacts["predictions"] = file_receipt(path)
    assert artifacts["predictions"]["sha256"] == (seal.get("prediction_sha256") or seal["predictions_sha256"])
    if stem == "primary":
        path = BULK / "primary_nulls.jsonl"
        artifacts["nulls"] = file_receipt(path)
        assert artifacts["nulls"]["sha256"] == seal["null_replay_sha256"]
    case_ids = [r["case"] for r in rows(BULK / f"{stem}_packets.jsonl")]
    answers = {r["case"]: r for r in rows(BULK / f"{stem}_truth.jsonl")}
    predicted = {r["case"]: r for r in rows(BULK / f"{stem}_predictions.jsonl")}
    predicted_ids = list(predicted)
    replayed = sum(replay_decisions(stem, trial, answers[key]) for key, trial in predicted.items())
    assert len(case_ids) == len(set(case_ids)) == len(answers) == expected
    measured_cells = Counter((r.get("alias"), r.get("offset"), r["arm"]) for r in answers.values())
    assert len(measured_cells) * 40 == expected
    assert set(measured_cells.values()) == {40}
    assert len(predicted_ids) == sum(1 for _ in rows(BULK / f"{stem}_predictions.jsonl"))
    assert set(answers) == set(case_ids) and set(predicted_ids) <= set(answers)
    assert len(predicted_ids) == len(receipt["rows"]) == seal.get("scored", seal.get("count"))
    for row in receipt["rows"]:
        assert row["arm"] == answers[row["case"]]["arm"]
        if stem in ("stress", "strength", "conditional"):
            assert row["tests"] == predicted[row["case"]]["tests"]
        if stem in ("sentinel", "offphase", "edits", "edit_power"):
            assert {k: v["call"] for k, v in row["tests"].items()} == {
                k: v["call"] for k, v in predicted[row["case"]]["tests"].items()}
    flags = Counter()
    for row in receipt["rows"]:
        if stem == "conditional":
            flags.update(f"cap|{name}" for name, result in row["tests"].items() if "unknown" in result)
            flags.update(f"zero_pairs|{name}" for name, result in row["tests"].items() if result.get("degenerate"))
        if stem in ("sentinel", "offphase", "edits", "edit_power"):
            flags.update(f"cap|{name}" for name, result in row["tests"].items() if result["unknown"])
            flags.update(f"zero_pairs|{name}" for name, result in row["tests"].items() if result.get("degenerate", result.get("zero_pairs", result.get("no_pairs", False))))
    return {"expected_packets": expected, "scored_packets": len(predicted_ids), "bulk": artifacts,
            "declarations_replayed": replayed, "cap_and_zero_pair_rows": dict(flags)}


def main():
    before, clock = utc(), perf_counter()
    stages = {stem: verify_stage(stem, gen, score, result, n)
              for stem, gen, score, result, n in PLAN}
    archives = ("primary_predictions.first_launch_empty.jsonl", "primary_nulls.first_launch_empty.jsonl",
                "stress_reference.first_launch.jsonl", "conditional_predictions.python_partial.jsonl",
                "sentinel_predictions.python_partial.jsonl", "manifest_before_edit_power.json", "conditioned_shuffle.dylib", "conditioned_shuffle_O0.dylib")
    archives = tuple(name for name in archives if (BULK / name).is_file())
    assert "conditioned_shuffle.dylib" in archives
    artifacts = {name: file_receipt(BULK / name) for name in archives}
    script_dir = Path(__file__).parent
    script_files = sorted(p for p in script_dir.iterdir() if p.suffix in (".py", ".cpp"))
    results = sorted(p for p in OUT.iterdir() if p.suffix == ".json" and p.name != "manifest.json")
    records = {p.name: file_receipt(p) for p in results}
    assert max(r["size_bytes"] for r in records.values()) < 2 ** 20
    assert sum(r["size_bytes"] for r in records.values()) < 5 * 2 ** 20
    stage_paths = [str(p.relative_to(ROOT)) for p in (BULK / name for name in archives)]
    ignored = check_output(["git", "check-ignore", *stage_paths], cwd=ROOT, text=True).splitlines()
    assert set(ignored) == set(stage_paths)
    scoped_data = [ROOT / "data/reference_texts/kalevala_finnish_pg7000.txt",
                   ROOT / "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md"]
    assert records["phase_exact.json"]["size_bytes"] < 10240
    schema = {
        "start_utc": before, "end_utc": utc(), "elapsed_seconds": perf_counter() - clock,
        "inputs": {str(p.relative_to(ROOT)): file_receipt(p) for p in scoped_data},
        "stages": stages, "scripts": {p.name: file_receipt(p) for p in script_files},
        "saved_compact_receipts": records, "retained_ignored_artifacts": artifacts,
        "dependencies": {"python": sys.version.split()[0], "python_packages": "standard library",
                         "compiler": check_output(["clang++", "--version"], text=True).splitlines()[0]},
        "regeneration": [
            "Use an isolated repository copy with the W151 output directories empty.",
            "mkdir -p results/work/W151 generated/work_W151", "printf '*\\n' > generated/work_W151/.gitignore",
            'TMPDIR="$PWD/generated/work_W151" clang++ -O3 -std=c++17 -dynamiclib scripts/work/W151/conditioned_shuffle.cpp -o generated/work_W151/conditioned_shuffle.dylib',
            'for stage in freeze generate score evaluate; do python3 -B scripts/work/W151/primary.py "$stage" || exit; done',
            "python3 -B scripts/work/W151/geometry.py", "python3 -B scripts/work/W151/exact_audit.py",
            'for script in transfer expanded strength conditional sentinels; do for stage in generate score evaluate; do python3 -B "scripts/work/W151/$script.py" "$stage" || exit; done; done',
            "python3 -B scripts/work/W151/phase_exact.py",
            'TMPDIR="$PWD/generated/work_W151" clang++ -O0 -std=c++17 -dynamiclib scripts/work/W151/conditioned_shuffle.cpp -o generated/work_W151/conditioned_shuffle_O0.dylib',
            "python3 -B scripts/work/W151/native_compare.py",
            'for stage in design generate score evaluate; do python3 -B scripts/work/W151/offphase.py "$stage" || exit; done',
            'for script in edits edit_power; do for stage in generate score evaluate; do python3 -B "scripts/work/W151/$script.py" "$stage" || exit; done; done',
            "The recorded failed-launch artifacts are archival and are unnecessary for regenerating scored outputs.",
        ],
    }
    manifest = OUT / "manifest.json"
    write(manifest, schema)
    sizes = [p.stat().st_size for p in OUT.iterdir() if p.suffix == ".json"]
    assert max(sizes) < 2 ** 20 and sum(sizes) < 5 * 2 ** 20
    print({name: row["scored_packets"] for name, row in stages.items()}, "max bytes", max(sizes),
          "compact total", sum(sizes))


if __name__ == "__main__":
    main()
