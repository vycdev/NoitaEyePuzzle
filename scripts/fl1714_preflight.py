"""Replay the retained step 1711 750-letter Finnish case with zero tolerance."""

from nj1606_common import replay
from fl1714_develop import cpu_seconds, grade_case, solve_case
from fl1714_runtime import ASSETS, OUT, ROOT, RUNS, TMP, at, awake, boundary, checkpoint, child, copy, read, setup, success


def known(case, tag, end):
    packet, root, truth = (at(case[k]) for k in ("packet", "root", "answer"))
    physical = replay(read(packet), read(truth), "L1249")
    target = TMP / f"mp1711_{tag}.known.json"
    timing = child("pf1703_worker.py", ("known", target, packet, root, truth),
                   f"fl1714_known-{tag}", min(150, end - awake()))
    success(timing)
    check = read(target)
    assert all(check[k] for k in ("planted_prefix_sat", "changed_prefix_unsat",
                                  "single_supplied_cell_change_rejected"))
    return check | dict(replay=physical, timing=timing)


PRIOR = ROOT / "results/multipin750_37_1711_20261124"


def stage0():
    start = read(PRIOR / "mp1711_FREEZE.json")
    end = boundary("fl1714_stage0", read(OUT / "fl1714_START.json")["start_awake"] + 900)
    assets = []
    for spec in start["dependencies"]:
        path = at(spec)
        if path.parent.name == "assets":
            assets.append(copy(path, ASSETS / path.name, spec))
    manifest = read(PRIOR / "mp1711_SEALED_INPUTS.json")
    cases = {tag: spec | dict(answer=manifest["answer_commitments"][tag])
             for tag, spec in manifest["inputs"].items() if not tag.endswith("-shuffle")}
    controls = {tag: known(case, tag.replace("mp1711_", ""), end) for tag, case in cases.items()}
    checkpoint("fl1714_stage0_known", status="PASS", cases=controls, assets=assets)
    tag = "mp1711_sealed-fi0-750"
    case = cases[tag]
    opened = read(PRIOR / "mp1711_stage3.json")["cases"][tag]
    decision = read(PRIOR / "mp1711_SEALED_DECISIONS.json")["cases"][tag]
    assert opened["decision"] == decision["decision"]
    directory = RUNS / "fl1714_replay-fi0-750"
    packet, root = (at(case[k]) for k in ("packet", "root"))
    row = solve_case(packet, root, directory, "fi", end)
    result = grade_case(case, row, directory, end)
    fields = ("index", "method", "hits", "loss", "iterations")
    expected_multi = opened["proposal"]["multi"]
    actual_multi = row["proposal"]["multi"]
    signature = lambda item: tuple(item.get(field) for field in fields)
    score_checks = [
        dict(index=old["index"], expected=signature(old), actual=signature(new))
        for old, new in zip(expected_multi["scores"], actual_multi["scores"], strict=True)
        if old["status"] == new["status"] == "COMPLETE"
    ]
    assert score_checks and all(x["expected"] == x["actual"] for x in score_checks), score_checks
    assert signature(actual_multi["selected"]) == signature(expected_multi["selected"])
    for field in ("status", "route", "pins", "order", "physical", "text_sha256"):
        assert row["decision"][field] == opened["decision"][field], field
    for field in ("status", "calls", "legal_keys", "distinct_readings", "key_index",
                  "score_ties", "scored_windows", "stock_sum_log2", "selected_sum_log2"):
        assert row["decision"]["ending"][field] == opened["decision"]["ending"][field], field
    for field in ("grade", "wrong_pins", "replay_count"):
        assert result[field] == opened[field], field
    assert result["selected_replay"]["sha256"] == opened["selected_replay"]["sha256"]
    checkpoint("fl1714_stage0", status="PASS", replay=result["selected_replay"],
               correct=result["grade"]["correct"], route=row["decision"]["route"],
               supplied_replay=result["replay_count"], start_scores=score_checks,
               starts_completed=actual_multi["n_complete"], expected_starts=expected_multi["n_complete"],
               cpu_seconds=cpu_seconds([row, result, controls]))


if __name__ == "__main__":
    setup()
    stage0()
