"""Replay the pinned 1459 prefix benchmark from stored certificates."""
import sys
from pathlib import Path

import er1459_inputs as old
from cn1420_stages import load_numpy
from nm1399_run import decrypt, encrypt
from pf1451_pool import decide, physical_truth
from sc1409_replay_io import native_input, parse, pin, read, write

from cs1464_common import Job, OUT, PYTHON, WORK, checkpoint, group, setup

ER = Path("results/endrepair_1459_20261119")
ER_HEAD = "c54ba68fe"
LABELS = (*old.OPENED, *old.DEVELOPMENT, f"control_{old.NULL}", f"control_{old.SHUFFLED}", *old.CONTROL)


def pins():
    for path in (ER / "FREEZE.json", ER / "STAGE3.json", ER / "GRADE.json"):
        old.publish_check(path, ER_HEAD)
    frozen = read(ER / "FREEZE.json")
    static = old.verify_static()
    for spec in [*frozen["prior_freezes"], *frozen["implementation"], frozen["root"],
                 *frozen["language_assets"]]:
        old.verified(spec)
    for files in frozen["inputs"].values():
        old.verified(files["packet"])
        old.verified(files["union"])
    # The existing loader reads the exact previously graded lane 3 archive.
    old.WORK = WORK
    old.verified_opened()
    write(WORK / "outputs/preflight_builds.json", dict(static=static, endpoint=pin(ER / "FREEZE.json"),
          grade=pin(ER / "GRADE.json"), sealed=pin(ER / "STAGE3.json"),
          sat_sources=[pin(Path("scripts") / name) for name in (
              "cg1426_pool.py", "sc1409_sat.py", "sc1409_replay_sat.py", "lr1434_score.py",
              "sc1409_replay_io.py", "cf1453_watch.py", "nm1399_run.py", "cn1420_run.py",
          )]))


def replay(label):
    frozen = read(ER / "FREEZE.json")["inputs"][label]
    packet = parse(old.verified(frozen["packet"]))
    if label in old.DEVELOPMENT or label in old.OPENED:
        old.WORK = WORK
        case, truth, groups = old.dataset(label)
        assert case == packet
        assert dict(groups) == read(old.verified(frozen["union"]))
        reference = physical_truth(case, truth)
        assert reference is not None
        assert decrypt(case.packet(), truth["q"], truth["T"]) == truth["plaintext"]
        assert encrypt(case.packet(), truth["q"], truth["T"], truth["plaintext"]) == case.ciphertext
        write(WORK / "answers" / f"{label}.json", truth)
    else:
        case, truth, reference = packet, None, None
        groups = list(read(old.verified(frozen["union"])).items())
    raw = read(ER / "STAGE3.json")["runs"][label]
    repairs = [row for attempt in raw["attempts"] if attempt["output"]
               for row in read(old.verified(attempt["output"]))["candidates"]]
    selected = decide(case, truth, groups + ([("endpoint repair", repairs)] if repairs else []))
    expected = read(ER / "GRADE.json")["cases"][label]
    for key in ("c1", "best_correct", "checks", "unique_replayed", "top_digests"):
        assert selected[key] == expected[key], (label, key)
    passed = truth is not None and old.passed(selected)
    assert passed == expected["pass_98"]
    target = WORK / "inputs" / f"{label}.original.txt"
    native_input(case, target, 1800, stop_first=False)
    assert parse(target) == case
    write(WORK / "outputs" / f"replay_{label}.json", dict(
        pass_98=passed, c1=selected["c1"], best_correct=selected["best_correct"],
        candidate_replays=selected["unique_replayed"], known_key_messages=len(case.crib) if truth else 0,
        packet=pin(target), archived_input=frozen["packet"], answer=pin(WORK / "answers" / f"{label}.json")
        if truth else None))


def main():
    setup()
    checkpoint("STAGE0_START", status="VERIFYING")
    def child(name, cap, *args):
        return Job(name, cap, lambda _: [PYTHON, "-B", __file__, *args])

    timings = group([child("preflight_pins", 420, "pins")])
    assert timings["preflight_pins"]["returncode"] == 0
    timings.update(group([child(f"baseline_{label}", 360, "replay", label) for label in LABELS]))
    assert all(t["returncode"] == 0 for t in timings.values())
    cases = {label: read(WORK / "outputs" / f"replay_{label}.json") for label in LABELS}
    assert sum(cases[label]["pass_98"] for label in old.OPENED) == 2
    assert sum(cases[label]["pass_98"] for label in old.DEVELOPMENT) == 4
    assert all(cases[label]["c1"] is None for label in LABELS if label.startswith(("control_", "scrambled_")))
    checkpoint("STAGE0", status="PASS", opened=2, dev=4, cases=cases, timings=timings,
               builds=read(WORK / "outputs/preflight_builds.json"))


if __name__ == "__main__":
    if len(sys.argv) == 1:
        main()
    else:
        load_numpy()
        if sys.argv[1] == "pins":
            pins()
        else:
            replay(sys.argv[2])
