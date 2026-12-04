"""Freeze, predict and independently replay the W225 panel."""

import argparse
from collections import Counter
from hashlib import sha256
from itertools import permutations
import json
from pathlib import Path
import random
import resource
import sys
from time import process_time

from predict import compose, predict, reader_probe
from replay import check_fork_swap, physical_histograms, physical_terminal, validate_legal_key, word_trace


ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "results/work/W225"
NOTE = ROOT / "notes/work/WORK_W225.md"
SAVED = ROOT / "results/stationary_a3_first_return_replication_20261030"
ARCHIVE = ROOT / "results/marathon26_return_timing_20261030/THEORY.json"
BINARY = ROOT / "results/rising_hazard_theory_20261030/T2_MINIMAL_WITNESS.json"
LAWS = ((1, 1, 1), (3, 2, 1), (6, 1, 1))
READERS = (0, 2, 4)
FORKS = tuple(permutations(range(3), 2))
NEW_SEED_BASE = 22559020261204
FILES = [SAVED / name for name in ("run590.py", "SPEC.json", "CONTROLS.json")] + [ARCHIVE, BINARY]
SCRIPTS = [Path(__file__).with_name(name) for name in ("run.py", "predict.py", "replay.py")]


def canonical(data):
    return (json.dumps(data, sort_keys=True, separators=(",", ":")) + "\n").encode()


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def write_new(name, data):
    encoded = canonical(data)
    assert len(encoded) < 1024**2
    with (OUT / name).open("xb") as output:
        output.write(encoded)
    return sha256(encoded).hexdigest()


def load(path):
    return json.loads(path.read_bytes())


def freeze_fields():
    text = NOTE.read_text()
    protocol = text.split("## Test as fixed before running\n", 1)[1].split("\n## What was run\n", 1)[0]
    return {
        "protocol_sha256": sha256(protocol.encode()).hexdigest(),
        "files_sha256": {str(path.relative_to(ROOT)): digest(path) for path in FILES + SCRIPTS},
        "seed_base": NEW_SEED_BASE, "saved_seed_base": 590000000,
        "sizes": [7, 8, 9], "keys_per_size": 16, "lags": 8,
        "readers": list(READERS), "forks": [list(fork) for fork in FORKS],
        "laws": [list(law) for law in LAWS], "cpu_seconds": {"predict": 600, "replay": 1200},
        "python": sys.version.split()[0],
    }


def generate(n, seed_base):
    rng = random.Random(seed_base + n)
    keys, proposals = [], 0
    while len(keys) < 16:
        proposals += 1
        actions = []
        for _ in READERS:
            values = list(range(n))
            rng.shuffle(values)
            actions.append(tuple(values))
        if all(actions[a][site] != reader for a, reader in enumerate(READERS) for site in READERS):
            keys.append(tuple(actions))
    return keys, proposals


def swap(n, a, b):
    values = list(range(n))
    values[a], values[b] = b, a
    return tuple(values)


def pack(name, actions, readers=READERS):
    return {"id": name, "actions": tuple(map(tuple, actions)), "readers": tuple(readers)}


def cases():
    archived = [pack(f"archive_A3_N{row['N']}", row["key"]["actions"], row["key"]["read"])
                for row in load(ARCHIVE)["counterexamples"]]
    binary = load(BINARY)
    a2 = pack("archive_A2", binary["U"], binary["read"])
    n = 7
    rotations = tuple(tuple((i + offset) % n for i in range(n)) for offset in (1, 3, 5))
    shift = rotations[0]
    base = (1, 0, 4, 2, 3, 5, 6)
    fixtures = [
        pack("control_no_returns", rotations),
        pack("control_immediate", (shift, compose(shift, swap(n, 1, 3)), compose(shift, swap(n, 3, 5)))),
        pack("control_mixed_reader", (base, compose(base, swap(n, 0, 4)), compose(base, swap(n, 1, 2)))),
    ]
    panel, proposals = [], {}
    past = {case["actions"] for case in archived}
    for n in (7, 8, 9):
        old, old_proposals = generate(n, 590000000)
        assert old_proposals == {7: 113, 8: 70, 9: 67}[n]
        past.update(old)
        keys, attempts = generate(n, NEW_SEED_BASE)
        proposals[n] = attempts
        panel.extend(pack(f"fresh_N{n}_{index:02d}", actions) for index, actions in enumerate(keys))
    fresh = {case["actions"] for case in panel}
    assert len(fresh) == len(panel) == 48 and not fresh.intersection(past)
    return [*archived, a2, *fixtures, *panel], proposals


def case_menu(case):
    return (((0, 1),), ((1, 1),)) if len(case["readers"]) == 2 else (FORKS, LAWS)


def check_control(case, rows):
    name = case["id"]
    reference = rows[0]["laws"][0]
    if name.startswith("archive_A3"):
        assert reference["H"] == {"7": "2343/2074", "8": "83323/68944", "9": "8455/5467"}[name[-1]]
    elif name == "archive_A2":
        expected = load(SAVED / "CONTROLS.json")["a2"]
        for field, historical in (("occupancy", "occupancy_mass"), ("risk", "risk_mass"), ("first", "first_mass"), ("H", "H")):
            assert reference[field] == expected[historical]
    elif name in ("control_no_returns", "control_immediate"):
        for row in rows:
            for law, values in zip(LAWS, row["laws"]):
                total = sum(law) ** 8
                if name == "control_no_returns":
                    assert values["occupancy"] == values["first"] == [0] * 8
                    assert values["risk"] == [total] * 8 and values["H_undefined"] == ["early_events"]
                    assert row["terminal"] is None
                else:
                    assert values["first"] == values["risk"] == [total] + [0] * 7
                    assert values["H_undefined"] == ["late_risk"]
                    terminal = row["terminal"]
                    assert terminal["lag"] == 1 and len(terminal["classes"]) == 3
                    assert all(record["count"] == 1 for record in terminal["classes"])
    elif name == "control_mixed_reader":
        assert reference["risk"][2] > 0


def mixed_reader_probes(case):
    computations = [reader_probe(case["actions"], case["readers"], (0, 1), word)
                    for word in ((0, 0), (2, 1))]
    first, second = computations
    assert first["delta"] == second["delta"]
    assert (first["reader"], second["reader"]) == (0, 2)
    assert first["equalities"] == [False, True] and second["equalities"] == [False, False]
    return dict(zip(("00", "21"), computations))


def sealed_prediction(freeze_sha):
    cohort, proposals = cases()
    for case in cohort:
        forks, laws = case_menu(case)
        readers = case["readers"]
        actions = case["actions"]
        case["rows"] = [predict(actions, readers, fork, laws) for fork in forks]
        check_control(case, case["rows"])
        if case["id"] == "control_mixed_reader":
            case["reader_probes"] = mixed_reader_probes(case)
    return {"freeze_sha256": freeze_sha, "proposals": proposals, "cases": cohort}


def replay_panel(sealed):
    counts = Counter()
    summary = {}
    for case in sealed["cases"]:
        name, actions, readers, predictions = (case[field] for field in ("id", "actions", "readers", "rows"))
        forks, laws = case_menu(case)
        validate_legal_key(actions, readers)
        assert [row["fork"] for row in predictions] == list(map(list, forks))
        physical_rows = []
        for fork, expected in zip(forks, predictions):
            actual, paths = physical_histograms(actions, readers, fork, laws)
            terminal = physical_terminal(actions, readers, fork, actual[0])
            assert actual == expected["laws"], (name, fork, actual, expected["laws"])
            assert terminal == expected["terminal"], (name, fork, terminal, expected["terminal"])
            physical_rows.append({"fork": list(fork), "laws": actual, "terminal": terminal})
            depths = [paths - sum(actual[0]["first"][:d]) for d in range(9)]
            assert [expected["support"][d]["prefixes"] * len(readers) ** (8 - d) for d in range(9)] == depths
            counts["full_words"] += paths
            counts["weighted_words"] += paths * len(laws)
            counts["forks"] += 1
            counts["law_vectors"] += len(laws)
            counts["terminal_classes"] += len(terminal["classes"]) if terminal else 0
        check_control(case, physical_rows)
        if len(readers) == 3:
            check_fork_swap(physical_rows)
        if "reader_probes" in case:
            for letters, prediction in case["reader_probes"].items():
                trace = word_trace(actions, readers, (0, 1), tuple(map(int, letters)))
                assert [a == b for a, b in trace["emissions"]] == prediction["equalities"]
                assert all(trace[key] == prediction[key] for key in ("delta", "reader", "left", "right"))
        summary[name] = {"forks": len(forks), "laws": len(laws), "agreement": True}
    return {"counts": counts, "cases": summary}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("freeze", "predict", "replay"))
    parser.add_argument("utc", help="UTC start from date -u")
    args = parser.parse_args()
    started = process_time()
    frozen_path = OUT / "FREEZE.json"
    fields = freeze_fields()
    if args.stage == "freeze":
        print("freeze", write_new(frozen_path.name, {"utc": args.utc, "protocol": fields}), flush=True)
        return

    assert load(frozen_path)["protocol"] == fields
    resource.setrlimit(resource.RLIMIT_CPU, (fields["cpu_seconds"][args.stage],) * 2)
    if args.stage == "predict":
        predictions = sealed_prediction(digest(frozen_path))
        pin = write_new("PREDICTIONS.json", predictions)
        seal = {"utc": args.utc, "prediction_sha256": pin, "cpu_seconds": process_time() - started}
        print("prediction seal", write_new("SEAL.json", seal), seal, flush=True)
    elif args.stage == "replay":
        prediction_path = OUT / "PREDICTIONS.json"
        pin = digest(prediction_path)
        assert load(OUT / "SEAL.json")["prediction_sha256"] == pin
        sealed = load(prediction_path)
        assert sealed["freeze_sha256"] == digest(frozen_path)
        actual = replay_panel(sealed)
        actual.update({"utc": args.utc, "prediction_sha256": pin, "cpu_seconds": process_time() - started})
        print("physical replay", write_new("REPLAY.json", actual), actual["counts"], actual["cpu_seconds"], flush=True)


if __name__ == "__main__":
    main()
