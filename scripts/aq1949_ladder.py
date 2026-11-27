"""Run the gated free-row ladder and its matched glyph shuffles."""

from hashlib import file_digest
from subprocess import TimeoutExpired
from unittest.mock import patch

import aq1949_run as run
from aq1949_handoff import full_handoff
from aq1949_run import (ARMS, NAMES, OUT, RESTARTS, ROOT, begin, development,
                        grade_decision, matched, pin, read, reads, record, verified)

RUNGS = (12, 16, 20, 27)
BUDGETS = (10, 60, 300)


def stream_pin(path):
    with path.open("rb") as stream:
        sha256 = file_digest(stream, "sha256").hexdigest()
    return dict(path=str(path.relative_to(ROOT)), bytes=path.stat().st_size, sha256=sha256)


def ladder():
    pilot = read(OUT / "STAGE2_FINAL.json")
    arms = list(pilot["passing_arms"])
    # The additional FB requirement applies when H is the sole way to read FA.
    if "Q" in arms and "H" not in arms and reads(read(OUT / "PILOT_H_ALL_FA-360.json"), 300):
        arms.append("H")
    if not arms:
        record("STAGE3", status="GATED", reason="No arm cleared the ten-free-row pilot.")
        record("STAGE4", status="GATED", reason="The ladder established no common reading rung.",
               holds_drawn=0, holds_run=0, shuffles_run=0)
        return

    deadline = begin(3)
    freeze = read(OUT / "FREEZE.json")
    handoff = read(OUT / "HANDOFF_SCOPE.json")
    for spec in (freeze["source"], freeze["binary"], *freeze["implementation"],
                 handoff["source"], handoff["binary"], handoff["controller"]):
        verified(spec)
    record("LADDER_RULE", status="FROZEN", rungs=RUNGS, budgets=BUDGETS,
           control_budget=300, arms=arms,
           admission="A Q read on FA opens the ladder for either arm that read FA. With H alone, FB must also read.",
           command=pin(ROOT / "scripts/aq1949_ladder.py"))
    shuffles = {}
    for name in NAMES:
        source = read(RESTARTS)["cases"][name]["shuffle_packet"]
        packet = read(verified(source))
        config, _ = development(name, 12)
        shuffles[name] = packet, matched(config[0], packet), source
    common, executed = [], {}
    for arm in arms:
        solve = ARMS[arm]
        executed[arm] = {}
        for rung in RUNGS:
            runs, controls = {}, {}
            for name in NAMES:
                config, free = development(name, rung)
                attempts = []
                for cap in BUDGETS:
                    label = f"ladder-{arm}-{name}-{rung}-{cap}"
                    decision = solve(label, config, cap, deadline)
                    result = grade_decision(decision, config)
                    attempts.append(result)
                    record(label, cap=cap, free_rows=free, **result)
                    within_budget = result["cpu"] <= cap
                    if result["status"] != "CAPPED" and (result["status"] != "READ" or within_budget):
                        break
                runs[name] = attempts
                if reads(attempts[-1], cap):
                    packet, changes, source = shuffles[name]
                    ctrl = (packet, *config[1:])
                    label = f"ladder-{arm}-{name}-{rung}-shuffle"
                    controls[name] = grade_decision(solve(label, ctrl, 300, deadline), ctrl, control=True)
                    record(label, cap=300, free_rows=free, changed_glyphs=changes, packet=source, **controls[name])
            trial = {name: values[-1]["status"] for name, values in runs.items()}
            executed[arm][rung] = dict(plants=trial, shuffles={name: r["status"] for name, r in controls.items()})
            if len(controls) == 2:
                common.append(dict(arm=arm, rung=rung, reading_cpu=sum(runs[name][-1]["cpu"] for name in NAMES)))
            if all(status == "CAPPED" for status in trial.values()):
                break

    chosen = min(common, key=lambda x: (-x["rung"], x["reading_cpu"], x["arm"]), default=None)
    record("STAGE3", status="OPEN" if chosen else "CLOSED", results=executed, common_rungs=common,
           choice=chosen, pilot=pin(OUT / "STAGE2_FINAL.json"))
    if not chosen:
        record("STAGE4", status="GATED", reason="The ladder did not read both decks at a common rung.",
               holds_drawn=0, holds_run=0, shuffles_run=0)


if __name__ == "__main__":
    # The raw per-binding traces can be several GiB. Hash the same bytes as
    # the pilot sealer without loading an entire trace into controller memory.
    try:
        with full_handoff(), patch.object(run, "pin", stream_pin):
            ladder()
    except (TimeoutError, TimeoutExpired) as error:
        record("STAGE3", status="TIME_LIMIT", completed_trials=[
            pin(path) for path in sorted(OUT.glob("ladder-*.json"))], reason=str(error))
        record("STAGE4", status="GATED", reason="The ladder reached its awake limit.",
               holds_drawn=0, holds_run=0, shuffles_run=0)
