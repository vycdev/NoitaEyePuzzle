"""Pass every small domain, including rows with only a moved set supplied."""

from contextlib import contextmanager
from subprocess import run as command
from unittest.mock import patch

import aq1949_run as run
from aj1947_run import toy_cases
from aq1949_run import (BUILD, NAMES, OUT, RESTARTS, ROOT, SOURCE, WORK, check_clock, development,
                        pin, read, reads, record, summarize, support, verified)

SOURCE_ALL = WORK / "aq1949-v1-handoff.cpp"
BINARY_ALL = WORK / "aq1949-v1-handoff"
SCOPE = "if (rows[x].policy != -1 || values.size() > 64) continue;"
ALL_UNBOUND = "if (rows[x].policy == 1 || values.size() > 64) continue;"
original_native = run.native
original_domains = run.small_domains


def small_domains(seal, config):
    # A supplied set restricts values but leaves the full move unbound.
    policy = [(mode if mode == 1 else -1, values) for mode, values in config[3]]
    candidates = original_domains(seal, (*config[:3], policy))
    for x, moves in candidates.items():
        mode, values = config[3][x]
        if mode == 0:
            assert all(support(move) == values for move in moves)
    return candidates


def supply(config, assignment):
    policy = list(config[3])
    for x, move in assignment:
        mode, values = policy[x]
        assert mode == -1 or (mode == 0 and support(move) == values)
        policy[x] = (1, move)
    return (*config[:3], policy)


def native(*args, **kwargs):
    if kwargs.get("arm") == "H":
        kwargs["binary"] = BINARY_ALL
    return original_native(*args, **kwargs)


@contextmanager
def full_handoff():
    with patch.multiple(run, native=native, small_domains=small_domains, supply=supply):
        yield


def prepare(deadline):
    frozen = read(OUT / "FREEZE.json")
    source = verified(frozen["source"]).read_text()
    assert source.count(SCOPE) == 1
    SOURCE_ALL.write_text(source.replace(SCOPE, ALL_UNBOUND))
    command([*BUILD, str(SOURCE_ALL), "-o", str(BINARY_ALL)], cwd=ROOT, check=True,
            timeout=check_clock(deadline))
    total_keys = total_calls = 0
    reader = verified(frozen["parent"]["js1932-v1"]["binary"])
    with full_handoff():
        for i, config, expected, _ in toy_cases():
            label = f"all-handoff-toy-{i:02}"
            root, _, _ = run.native(label + "-root", config, 12, deadline, arm="H")
            result = run.handoff_toy(label, config, root, expected, deadline, reader)
            total_keys += result["keys"]
            total_calls += result["calls"]
    record("HANDOFF_SCOPE", status="FROZEN", source=pin(SOURCE_ALL), binary=pin(BINARY_ALL),
           controller=pin(ROOT / "scripts/aq1949_handoff.py"),
           parent=pin(SOURCE), maximum_full_moves=run.HANDOFF_LIMIT,
           scope="Every row with an incompletely supplied move, including rows with supplied moved sets.",
           tests=dict(toys=40, legal_keys=total_keys, reader_calls=total_calls),
           reason="The first pilot handed off rows that started free. The final H scope includes every small full-move domain.")


def main():
    deadline = read(OUT / "STAGE2_START.json")["deadline"]
    prepare(deadline)
    results = {}
    with full_handoff():
        for name in NAMES:
            config, free = development(name, 10)
            wire_pin = read(RESTARTS)["cases"][name]["ladder"]["4"]["wire"]
            decision = run.h_decision(f"pilot-H-all-{name}", config, 300, deadline, expected_wire=wire_pin)
            result = run.grade_decision(decision, config)
            record(f"PILOT_H_ALL_{name}", free_rows=free, **result)
            results[name] = result
    initial = read(OUT / "STAGE2.json")
    passed = [arm for arm in initial["passing_arms"] if arm == "Q"]
    if all(reads(results[name], 300) for name in NAMES):
        passed.append("H")
    pilot = {"Q": {name: read(OUT / f"PILOT_Q_{name}.json") for name in NAMES}, "H": results}
    record("STAGE2_FINAL", status="OPEN" if passed else "CLOSED", passing_arms=passed,
           initial=pin(OUT / "STAGE2.json"), handoff_scope=pin(OUT / "HANDOFF_SCOPE.json"),
           trials={"Q": initial["trials"]["Q"], "H": {n: pin(OUT / f"PILOT_H_ALL_{n}.json") for n in NAMES}},
           search_cpu_seconds=sum(r["cpu"] for panel in pilot.values() for r in panel.values()),
           solver_cpu_seconds=sum(r["solver_cpu"] for panel in pilot.values() for r in panel.values()),
           initial_handoff_search_cpu=sum(read(OUT / f"PILOT_H_{name}.json")["cpu"] for name in NAMES))


if __name__ == "__main__":
    main()
