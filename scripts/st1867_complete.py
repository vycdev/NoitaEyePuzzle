"""Complete only unattempted practice cells if SAT slices use the pilot reserve."""
from itertools import product
import sys

from st1867_run import (GROUPS, LANGUAGES, OUT, ROOT, clock, cpu, measure, packet,
                        pushed, record, rt, stage, summarize)

LIMIT = 7600


def key(case):
    return case["rule"], case["language"], case["group"], case["index"]


def freeze():
    clock()
    pilot = rt.read(OUT / "STAGE2.json")
    assert pilot["status"] == "RESOURCE_LIMIT"
    original = rt.read(OUT / "FREEZE.json")
    attempted = {key(case) for case in pilot["packets"]}
    pending = [(rule, lang, group, i)
               for rule, lang, group in product(original["rules"], LANGUAGES, GROUPS)
               for i in range(2 if group == "true" else 5)
               if (rule, lang, group, i) not in attempted]
    depths = rt.read(OUT / "COST_PROBE.json")["main_depths"]
    assert pending and pilot["total_cpu_seconds"] + (sum(pilot["depth_caps"]) + 13) * len(pending) < LIMIT
    # Even making every missing decision favorable cannot power two rules at
    # one depth. These are the remaining frozen measurements, not an Eye gate.
    possible = {}
    for d in depths:
        possible[d] = []
        for rule, row in pilot["power_table"][str(d)].items():
            cells = row["cells"]
            if all(cells[f"{g}/{l}"].get("UNSAT", 0) + 5 - sum(cells[f"{g}/{l}"].values()) >= 4
                   for g, l in product(GROUPS[:2], LANGUAGES)):
                possible[d].append(rule)
    assert all(len(rules) < 2 for rules in possible.values())
    record("COMPLETION_FREEZE", status="FROZEN_UNATTEMPTED_ONLY", eye_reads=0,
           before=[rt.pin(OUT / name) for name in ("FREEZE.json", "COST_PROBE.json", "STAGE2.json")],
           implementation=rt.pin(ROOT / "scripts/st1867_complete.py"),
           reason="Long CaDiCaL conflict slices raised charged CPU above scheduled per-case totals.",
           pending=pending, total_pilot_limit=LIMIT, main_depths=depths, depth_caps=pilot["depth_caps"],
           maximum_possible_powered=possible)


def finish():
    stage("COMPLETION")
    revision = pushed("COMPLETION_FREEZE.json")
    frozen = rt.read(OUT / "COMPLETION_FREEZE.json")
    for pin in [*frozen["before"], frozen["implementation"]]:
        rt.verify(pin)
    started = cpu()
    pilot = rt.read(OUT / "STAGE2.json")
    before = pilot["total_cpu_seconds"]
    depths, caps = frozen["main_depths"], frozen["depth_caps"]
    appended = []
    for rule, language, group, index in frozen["pending"]:
        if before + cpu() - started + sum(caps) >= frozen["total_pilot_limit"]:
            break
        cipher = packet("main", rule, language, group, index)
        verdicts = measure(cipher, rule, depths, caps)
        if group == "true":
            assert all(v["verdict"] != "UNSAT" for v in verdicts["depths"])
        appended.append(dict(rule=rule, language=language, group=group, index=index, **verdicts))
    cases = pilot["packets"] + appended
    rules = rt.read(OUT / "FREEZE.json")["rules"]
    table = summarize(cases, rules, depths)
    powered = {d: [r for r in rules if row[r]["powered"]] for d, row in table.items()}
    assert all(len(row) < 2 for row in powered.values())
    record("COMPLETION", status="COMPLETE" if len(cases) == 240 else "RESOURCE_LIMIT",
           eye_reads=0, freeze_revision=revision, added=appended, total_packets=len(cases),
           cpu_seconds=cpu()-started, power_table=table, powered_by_depth=powered)


if __name__ == "__main__":
    {"freeze": freeze, "finish": finish}[sys.argv[1]]()
