"""Replay the historical rules' exact pilot refutations in the archived tracker."""
import json

from st1867_run import (ORACLE, OUT, WORK, archived_solver, clock, cpu, digest, packet,
                        record, rt, start)
from st1867_eye import cut_bodies


def main():
    clock()
    began = cpu()
    historical = set(rt.read(ORACLE / "ORACLE_FREEZE.json")["rules"])
    caps = dict(zip(rt.read(OUT / "COST_PROBE.json")["main_depths"],
                    rt.read(OUT / "COST_PROBE.json")["main_caps"], strict=True))
    progress = (WORK / "st1867_pilot_progress.jsonl").read_text()
    rows = [json.loads(line) for line in progress.splitlines() if line.endswith("}")]
    assert sum(row["rule"] in historical for row in rows) == 96
    archived_solver.started = start
    replays = []
    for case in rows:
        if case["rule"] not in historical:
            continue
        first = next((r for r in case["depths"] if r["verdict"] == "UNSAT"), None)
        if first is None:
            continue
        clock()
        d = first["depth"]
        rule, lang, group, index = (case[key] for key in ("rule", "language", "group", "index"))
        cipher = packet("main", rule, lang, group, index)
        assert digest(cipher) == case["cipher_sha256"]
        prefix = [body for body in cut_bodies(cipher, d) if body]
        sat_cost = sum(r["cpu_seconds"] for r in case["depths"] if r["depth"] <= d)
        cap = max(sat_cost, sum(sec for depth, sec in caps.items() if depth <= d))
        compared = archived_solver.check(prefix, rule, "B", cap, limit=12500)
        replays.append(dict(rule=rule, language=lang, group=group, index=index, merged_depth=d,
                            cipher_sha256=digest(cipher), sat_cpu_seconds_cumulative=sat_cost,
                            native_cpu_cap=cap, native=compared))
    record("DFS_COMPARE", status="COMPLETE", eye_reads=0, selected="All exact refutations by "
           "the four historical rules, same pilot prefix, hidden bank and sites, archived filters "
           "enabled. Native cap is at least the cumulative SAT CPU through the refuting depth.",
           cpu_seconds=cpu()-began, rows=replays)


if __name__ == "__main__":
    main()
