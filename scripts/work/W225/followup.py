"""Run W225's two frozen synthetic follow-ups after the physical seal."""

import argparse
from hashlib import sha256
from pathlib import Path
import resource
from time import process_time

from census import census
from horizons import (
    backward_depth, backward_tables, first_by_sites, graph_terminal, horizon_certificate, initial_mask,
    move_tables, site_distances, verify_certificate,
)
from predict import compose, predict
from replay import physical_histograms, physical_terminal, validate_legal_key
from run import LAWS, NOTE, OUT, ROOT, case_menu, digest, load, pack, swap, write_new


def protocol_fields():
    block = NOTE.read_text().split("## Follow-up 1", 1)[1].split("\n## Results\n", 1)[0]
    scripts = [Path(__file__).with_name(name) for name in (
        "census.py", "followup.py", "horizons.py", "predict.py", "replay.py", "run.py",
    )]
    paths = scripts + [OUT / name for name in ("FREEZE.json", "PREDICTIONS.json", "SEAL.json", "REPLAY.json")]
    return {
        "protocol_sha256": sha256(block.encode()).hexdigest(),
        "files_sha256": {str(path.relative_to(ROOT)): digest(path) for path in paths},
        "cpu_seconds": {"horizons": 120, "census": 480},
    }


def delayed_controls():
    shift = (1, 2, 3, 4, 5, 6, 0)
    third = compose(shift, swap(7, 5, 6))
    fork = (0, 1)
    result = {}
    for label, transposition, survivor_count in (("singleton", (2, 3), 1), ("paired", (2, 4), 2)):
        case = pack(label, (shift, compose(shift, swap(7, *transposition)), third))
        actions, readers = case["actions"], case["readers"]
        validate_legal_key(actions, readers)
        physical, words = physical_histograms(actions, readers, fork, LAWS)
        terminal = physical_terminal(actions, readers, fork, physical[0])
        expected = predict(actions, readers, fork, LAWS)
        assert physical == expected["laws"] and terminal == expected["terminal"]
        assert terminal == graph_terminal(actions, readers, fork, 2)
        assert physical[0]["zero_risk_lags"] == list(range(3, 9))
        assert len(terminal["classes"]) == 3
        assert all(row["count"] == survivor_count for row in terminal["classes"])
        if label == "paired":
            assert all(row["distinct_prefix_products"] for row in terminal["classes"])
        initial = initial_mask(actions, fork)
        cert = horizon_certificate(initial, move_tables(actions, readers))
        assert cert["last_depth"] == backward_depth(initial, backward_tables(actions, readers), 7) == 1
        assert first_by_sites(initial, site_distances(actions, readers)) == len(cert["first_word"]) == 1
        verify_certificate(actions, readers, fork, cert)
        result[label] = {"actions": actions, "laws": physical, "terminal": terminal,
                         "full_words": words, "horizon": cert}
    return result


def horizons():
    cohort = load(OUT / "PREDICTIONS.json")["cases"]
    results = {}
    for case in cohort:
        actions, readers = case["actions"], case["readers"]
        forks, _ = case_menu(case)
        tables = move_tables(actions, readers)
        back = backward_tables(actions, readers)
        distances = site_distances(actions, readers)
        rows = []
        for fork, sealed in zip(forks, case["rows"]):
            initial = initial_mask(actions, fork)
            cert = horizon_certificate(initial, tables)
            first = len(cert["first_word"]) if cert["first_word"] else None
            assert first == first_by_sites(initial, distances)
            depth = cert["last_depth"]
            assert depth == backward_depth(initial, back, len(actions[0]))
            verify_certificate(actions, readers, fork, cert)

            first_vector = sealed["laws"][0]["first"]
            first_at_most_eight = next((lag for lag, count in enumerate(first_vector, 1) if count), None)
            assert first_at_most_eight == (first if first is not None and first <= 8 else None)
            assert bool(sealed["support"][8]["prefixes"]) == (depth is None or depth >= 8)
            expected_zeros = [] if depth is None else list(range(depth + 2, 9))
            assert all(row["zero_risk_lags"] == expected_zeros for row in sealed["laws"])
            rows.append({"fork": fork, "initial_agreement_mask": initial, "first_lag": first, **cert})
        results[case["id"]] = rows
    return {"main_forks": results, "delayed_controls": delayed_controls()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("freeze", "horizons", "census"))
    parser.add_argument("utc", help="UTC start from date -u")
    args = parser.parse_args()
    started = process_time()
    protocol = protocol_fields()
    freeze_path = OUT / "FOLLOWUPS_FREEZE.json"
    if args.stage == "freeze":
        print("follow-up freeze", write_new(freeze_path.name, {"utc": args.utc, "protocol": protocol}), flush=True)
        return

    assert load(freeze_path)["protocol"] == protocol
    resource.setrlimit(resource.RLIMIT_CPU, (protocol["cpu_seconds"][args.stage],) * 2)
    result = horizons() if args.stage == "horizons" else census(LAWS)
    result.update({"utc": args.utc, "cpu_seconds": process_time() - started, "freeze_sha256": digest(freeze_path)})
    receipt = {"horizons": "HORIZONS.json", "census": "CENSUS_N5.json"}[args.stage]
    print(args.stage, write_new(receipt, result), result["cpu_seconds"], flush=True)


if __name__ == "__main__":
    main()
