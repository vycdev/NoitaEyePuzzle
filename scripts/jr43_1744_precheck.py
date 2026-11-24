"""Replay the M43 witness and verify the exact ROWSYNTH archive before JOINTROW."""
import jr43_1744_runtime as rt
import rs43_1742_precheck as prior


def verify_archive():
    directory = rt.ROOT / "results/rowsynth43_1742_20261124"
    local_pins = []
    for name in ("RECOVERY", "PILOT_RULE", "PILOT_SCORES", "PILOT_INCUMBENTS", "STAGE1"):
        path = directory / f"{name}.json"
        rt.ladder.match_commit("0bc6d09d2", path)
        local_pins.append(rt.pin(path))
    for part in ("runtime.py", "exec.py", "synth.py", "rows.cpp", "pilot.py", "precheck.py"):
        path = rt.ROOT / f"scripts/rs43_1742_{part}"
        rt.ladder.match_commit("0bc6d09d2", path)
        local_pins.append(rt.pin(path))
    recovery = rt.read(directory / "RECOVERY.json")
    rt.verify(recovery["archive_compare"]["grading_code"])
    rt.verify(recovery["archive_compare"]["score_seal"])
    rule = rt.read(directory / "PILOT_RULE.json")
    rt.verify(rule["native"])
    for entry in rule["cases"].values():
        for name in ("packet", "root", "proposal"):
            path = rt.ROOT / entry[name]["path"]
            assert "NoitaEyePuzzle-lane3" not in path.parts
            rt.verify(entry[name])
    banks = 0
    for spec in rt.read(directory / "PILOT_SCORES.json")["scored"].values():
        score = rt.read(rt.at(spec))
        for row in score["rows"].values():
            rt.verify(row["scores"])
            banks += 1
    return dict(revision="0bc6d09d2", pins=local_pins, verified_score_banks=banks)


if __name__ == "__main__":
    rt.setup()
    try:
        archive = verify_archive()
        prior.rt = rt
        prior.precheck()
        receipt = rt.read(rt.OUT / "STAGE0.json")
        assert rt.awake() < rt.read(rt.START)["start_awake"] + prior.STAGE0_CAP
        rt.write(rt.OUT / "STAGE0.json", receipt | dict(rowsynth=archive))
    except Exception as exc:
        rt.checkpoint("STAGE0", status="STOPPED", reason=f"{type(exc).__name__}: {exc}")
        raise
