"""Matched reader-orbit controls for full-pair versus relative convergence."""

from hashlib import sha256
from pathlib import Path
import resource
import sys
from time import process_time

from predict import compose, predict, reader_orbits
from replay import orbit_from_physical_edges, physical_histograms, physical_terminal, validate_legal_key
from run import LAWS, NOTE, OUT, READERS, ROOT, digest, load, swap, write_new


def frozen_fields():
    protocol = NOTE.read_text().split("### Follow-up 5", 1)[1].split("\n## Follow-up 3", 1)[0]
    sources = [Path(__file__).with_name(name) for name in ("convergence.py", "predict.py", "replay.py", "run.py")]
    return {
        "protocol_sha256": sha256(protocol.encode()).hexdigest(),
        "files_sha256": {str(path.relative_to(ROOT)): digest(path) for path in sources},
        "cpu_seconds": 30,
    }


def paired_controls():
    site_pairs = ((0, 1), (3, 5), (2, 4), (6, 7))
    first, all_flips = [None] * 8, [None] * 8
    for (a, b), (c, d) in zip(site_pairs, site_pairs[1:] + site_pairs[:1]):
        first[a], first[b] = c, d
        all_flips[a], all_flips[b] = b, a
    first = tuple(first)
    second = compose(first, swap(8, 2, 4))
    controls = {}
    for label, flip in (("strict_merge", all_flips), ("relative_only", swap(8, 6, 7))):
        actions = first, second, compose(flip, second)
        assert actions[1] != actions[2]
        validate_legal_key(actions, READERS)
        for site in READERS:
            assert list(reader_orbits(actions)[site]) == orbit_from_physical_edges(actions, site) == list(range(8))
        prediction = predict(actions, READERS, (0, 1), LAWS)
        actual, words = physical_histograms(actions, READERS, (0, 1), LAWS)
        terminal = physical_terminal(actions, READERS, (0, 1), actual[0])
        assert actual == prediction["laws"] and terminal == prediction["terminal"]
        assert [row["zero_risk_lags"] for row in actual] == [list(range(3, 9))] * 3
        assert terminal["lag"] == 2 and len(terminal["classes"]) == 3
        for index, row in enumerate(terminal["classes"]):
            assert row["reader"] == READERS[index] and row["count"] == 2
            assert row["words"] == [f"1{index}", f"2{index}"] and row["distinct_prefix_products"]
            strict = row["action_pairs"]
            assert [record["count"] for record in strict] == ([2] if label == "strict_merge" else [1, 1])
        controls[label] = {"actions": actions, "laws": actual, "terminal": terminal, "full_words": words}
    for merged, split in zip(controls["strict_merge"]["laws"], controls["relative_only"]["laws"]):
        assert merged["first"] == split["first"] and merged["risk"] == split["risk"]
    return controls


if __name__ == "__main__":
    mode, utc = sys.argv[1:]
    started = process_time()
    fields = frozen_fields()
    prior_freeze = OUT / "CONVERGENCE_FREEZE.json"
    freeze_path = OUT / "CONVERGENCE_FREEZE_REPLAY.json"
    if mode == "freeze":
        assert load(prior_freeze)["protocol"]["protocol_sha256"] == fields["protocol_sha256"]
        print(write_new(freeze_path.name, {
            "utc": utc, "protocol": fields, "first_harness_freeze_sha256": digest(prior_freeze),
            "correction": "Restrict action-distinctness check to the two requested prefix products.",
        }))
    else:
        assert mode == "run" and load(freeze_path)["protocol"] == fields
        resource.setrlimit(resource.RLIMIT_CPU, (fields["cpu_seconds"],) * 2)
        result = paired_controls()
        elapsed = process_time() - started
        print(write_new("CONVERGENCE.json", {"controls": result, "utc": utc, "cpu_seconds": elapsed,
                                             "freeze_sha256": digest(freeze_path)}), elapsed)
