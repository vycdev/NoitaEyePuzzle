"""Check the two retained 720-letter decisions using their original first replay."""

from fl1714_endings import scan
from nj1606_common import grade, replay
from rf1717_runtime import (
    OUT, ROOT, TMP, assets_bindings, at, awake, boundary, checkpoint, child, pin, read, setup, success,
)

HISTORIC = ROOT / "results/floorladder37_1714_20261124/fl1714_stage1.json"
FIELDS = ("status", "calls", "legal_keys", "distinct_readings", "key_index", "score_ties",
          "scored_windows", "stock_sum_log2", "selected_sum_log2")


def preflight():
    setup()
    assets_bindings()
    end = boundary("stage0", read(OUT / "rf1717_START.json")["start_awake"] + 900)
    prior = read(HISTORIC)
    controls, cases = {}, {}
    for tag in ("en-720", "fi-720", "en-660", "en-600"):
        case = prior["cases"][tag]["input"]
        packet, root, answer = (at(case[k]) for k in ("packet", "root", "answer"))
        physical = replay(read(packet), read(answer), "L1249")
        target = TMP / f"rf1717_{tag}.known.json"
        historical_timings = sorted(TMP.glob(f"rf1717_known-{tag}-*.timing.json"))
        if target.is_file() and historical_timings:
            timing = read(historical_timings[-1])
        else:
            timing = child("pf1703_worker.py", ("known", target, packet, root, answer),
                           f"known-{tag}", min(150, end - awake()))
        success(timing)
        checked = read(target)
        assert all(checked[k] for k in ("planted_prefix_sat", "changed_prefix_unsat",
                                        "single_supplied_cell_change_rejected"))
        controls[tag] = dict(physical=physical, certificate=pin(target), timing=timing)
    for tag, expected in (("en-720", 1027), ("fi-720", 989)):
        row = prior["cases"][tag]
        data, answer = (read(at(row["input"][k])) for k in ("packet", "answer"))
        decision = row["result"]["decision"]
        raw = read(at(decision["snapshot"]))
        first = raw["certificate"]["witness"]
        replay(data, first, "L1249")
        selected, receipt, _ = scan(data, first, raw["pins"], TMP, f"rf1717_replay-{tag}", end, tag[:2])
        old = read(at(row["grade"]["selected_replay"]))
        assert selected == old and selected["q"] == first["q"]
        assert {k: receipt[k] for k in FIELDS} == {k: decision["joint"][k] for k in FIELDS}
        checked = grade(data, answer, selected, "L1249")
        assert {k: checked[k] for k in row["grade"]["grade"]} == row["grade"]["grade"]
        assert checked["correct"] == expected
        cases[tag] = dict(correct=expected, same_key=True, same_reset=True, ending=receipt)
    checkpoint("stage0", status="PASS", controls=controls, cases=cases)


if __name__ == "__main__":
    preflight()
