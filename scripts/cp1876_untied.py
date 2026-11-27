"""Complete optional untied reads under the measured task deadline."""

from pathlib import Path
import sys
from unittest.mock import patch

import cp1876_pilot as pilot
from ft1578_runtime import pin, read
from se1731_panel import checked, confirm_pushed, git

MIN_CPU = 4000


def freeze():
    assert not pilot.receipt("STAGE1_PRIMARY").exists()
    base = confirm_pushed(pilot.receipt("PROTOCOL"))
    pilot.checkpoint("UNTIED_WIRING", status="FROZEN_BEFORE_OPTIONAL_READS",
                     base_protocol_commit=base, code=pin(Path(__file__).resolve()),
                     trigger_cpu_seconds=MIN_CPU,
                     rule="Use the same optional cap as the pilot. If the pilot controller declines "
                          "the batch because the remaining awake time is below its conservative all-wave "
                          "forecast, launch it under the actual hard awake clock and record any deadline stop. "
                          "The same inputs, menus, exact reader, caps and two-worker policy apply.",
                     evaluator_grades_before_change=0)
    return pilot.push("Preserve the step 1876 optional untied reader allowance",
                      [pilot.receipt("UNTIED_WIRING"), Path(__file__).resolve()])


def run():
    stage = read(pilot.receipt("STAGE1"))
    trigger = read(pilot.receipt("STAGE1_PRIMARY"))
    if stage["optional_untied"] or trigger["remaining_cpu_seconds"] < MIN_CPU:
        return
    freeze_commit = confirm_pushed(pilot.receipt("UNTIED_WIRING"))
    assert pin(Path(__file__).resolve()) == read(pilot.receipt("UNTIED_WIRING"))["code"]
    sealed_commit = confirm_pushed(pilot.receipt("STAGE1_SEALED"))
    pilot.configure()
    pilot.CHILD_CPU = stage["cpu_seconds"]
    cap = min(pilot.READER_CAP, int((trigger["remaining_cpu_seconds"] - pilot.CPU_RESERVE) // 3),
              int((pilot.CPU_LIMIT - pilot.cpu_spent() - pilot.CPU_RESERVE) // 3))
    pilot.begin("STAGE1_OPTIONAL", cap_cpu_seconds=cap,
                remaining_cpu_seconds=pilot.CPU_LIMIT-pilot.cpu_spent(),
                protocol_commit=freeze_commit, prior_seal=sealed_commit)
    names = tuple(f"{tag}-untied" for tag in pilot.TAGS)
    entries = read(pilot.receipt("STAGE1_INPUTS"))["inputs"]
    rows = read(checked(read(pilot.receipt("STAGE1_PROPOSALS"))["proposal_state"]))
    rows = {name.removeprefix("cp1876_"): data for name, data in rows.items()}
    decisions = {name: pilot.seal_proposals(entries, rows, name) for name in names}
    original_result = pilot.RUNNER.result

    def result(job, output, timing, packet):
        if timing["status"] == "SESSION_LIMIT":
            return dict(status="SESSION_LIMIT", witness=None, full_allowance=False, timing=timing)
        return original_result(job, output, timing, packet)

    with patch.object(pilot.RUNNER, "result", result):
        pilot.read_arms(entries, decisions, names, cap, "STAGE1_OPTIONAL")
    paths = [pilot.receipt(f"STAGE1_OPTIONAL_DECISION_{name}") for name in names]
    commit = pilot.push("Seal the step 1876 optional untied decisions",
                        [*paths, pilot.receipt("STAGE1_OPTIONAL_START")])
    assert all(confirm_pushed(path) == commit for path in paths)
    grades = {}
    for name in names:
        tag = name.removesuffix("-untied")
        original, answer = pilot.replay_1873(tag)
        windows = read(checked(pilot.input_pin(tag, "windows")))
        added = {(m, i) for m, i, _ in windows["added"]}
        grades[tag] = pilot.grade(decisions[name], answer, original["crib"], added)
        assert grades[tag]["wrong_rows"] == stage["grades"][tag]["untied"]["wrong_rows"]
    full = all(g["reader"]["status"] != "SESSION_LIMIT" for g in grades.values())
    return pilot.checkpoint("STAGE1_OPTIONAL", status="COMPLETE" if full else "PARTIAL",
                            grades=grades, cap_cpu_seconds=cap, decision_commit=commit,
                            cpu_seconds=pilot.cpu_spent())


if __name__ == "__main__":
    pilot.environment(pilot.local("cp1876_tmp", "runtime"))
    {"freeze": freeze, "run": run}[sys.argv[1]]()
