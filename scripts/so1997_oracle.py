"""Compare the full toy key sets and their plaintext classes under each schedule."""

from collections import Counter
import json

from cc1976_run import pattern
from so1997_run import (
    ARCHIVE, BASELINE, BINARY, OPTIONS, OUT, ROOT, TOYS, WORK, awake, begin, build,
    check_witness, checkpoint, environment, execute, interruptible, local_copy, paths_for,
    pin, read, save_case, verify, with_site, write,
)

METHODS = {"seed0": ("random", "0", "0"), "LDS": OPTIONS["LDS"],
           "random": (*OPTIONS["Luby"][:2], "0"), "Luby": OPTIONS["Luby"]}


def classes(case, stream):
    keys, texts = set(), set()
    labelled = 0
    trajectories = set()
    for line in stream.open():
        row = json.loads(line)
        check_witness(case, row, trajectories)
        # A representative's ordinary names may differ. The fixed read clues
        # determine their constraints, and the remaining names are interchangeable.
        identity = (bytes(row["q"]), bytes(row["separator_row"]), row["sites"][-1],
                    bytes(sorted(row["sites"])))
        assert identity not in keys
        keys.add(identity)
        texts.add(pattern(case, row))
        labelled += int(row["labelled_key_mass"])
    return keys, texts, labelled


def verify_luby(progress, status, unit):
    attempts = [r for line in progress.open() if (r := json.loads(line)).get("iteration")]
    assert len(attempts) == status["restarts_completed"]
    total = 0
    seq = [1]
    while len(seq) < len(attempts) + 1:
        seq = [*seq, *seq, (len(seq) + 1)]
    for i, attempt in enumerate(attempts):
        total += unit * seq[i]
        assert attempt["iteration"] == "luby_restart" and attempt["index"] == i
        assert attempt["nodes"] == unit * seq[i] and attempt["total_nodes"] == total
    assert status["active_restart_node_budget"] in (0, unit * seq[len(attempts)])
    assert status["nodes"] == total + status["nodes_in_active_iteration"]


def check_case(case, base_paths, test_paths, counters, end, archived=None, forced_keys=None):
    baseline = execute(BASELINE, base_paths, 120, end)
    assert baseline["exhausted"]
    if archived is not None:
        verify(archived["witnesses"], base_paths["keys"])
    if forced_keys is not None:
        assert sorted(base_paths["keys"].read_bytes().splitlines()) == sorted(forced_keys)
    expected = classes(case, base_paths["keys"])
    if archived is not None:
        assert tuple(map(len, expected[:2])) == (archived["keys"], archived["replay_classes"])
        assert expected[2] == archived["labelled_keys"]
    for name, options in METHODS.items():
        status = execute(BINARY, test_paths, 120, end, options)
        assert status["exhausted"], (name, status["cap_reason"])
        if name == "Luby":
            verify_luby(test_paths["progress"], status, int(options[2]))
        if name == "seed0":
            assert status["nodes"] == baseline["nodes"]
            assert test_paths["keys"].read_bytes() == base_paths["keys"].read_bytes()
        actual = classes(case, test_paths["keys"])
        assert actual == expected, (name, case["n"], tuple(map(len, actual[:2])))
        assert status["mechanical_keys"] == len(actual[0])
        assert int(status["labelled_keys"]) == min(actual[2], (1 << 128) - 1)
        counters[name].update(cases=1, nodes=status["nodes"], keys=len(actual[0]),
                              replay_classes=len(actual[1]), restarts=status["restarts_completed"],
                              duplicate_witnesses=status["restart_duplicate_witnesses"],
                              positive_lds_bound=(status["lds_bound"] > 0))
    counters["baseline"].update(cases=1, nodes=baseline["nodes"], keys=len(expected[0]),
                                replay_classes=len(expected[1]))
    if awake() >= end:
        raise TimeoutError("Stage 1 awake deadline")


def main():
    interruptible()
    environment(WORK / "tmp")
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    end = begin("STAGE1_ORACLE")
    build_pins = build(end)
    oracle = read(ARCHIVE / "TRACE_ORACLE.json")["archive"]
    assert ROOT / oracle["path"] == TOYS / "TOY_ORACLE.json"
    verify(oracle)
    archived = read(TOYS / "TOY_ORACLE.json")["cases"]
    base_paths, test_paths = (paths_for("oracle", tag) for tag in ("baseline", "option"))
    counters = {name: Counter() for name in ("baseline", *METHODS)}
    forced_counters = {name: Counter() for name in ("baseline", *METHODS)}
    forced = []
    for i, record in enumerate(archived, 1):
        local_copy(record["wire"], base_paths["wire"])
        local_copy(record["wire"], test_paths["wire"])
        case = read((ROOT / record["wire"]["path"]).with_name("input.json"))
        check_case(case, base_paths, test_paths, counters, end, archived=record)
        if record["role"] == "plant" and record["mode"] == "space" and record["k"] == 5 and record["trial"] < 8:
            by_site = {site: [] for site in range(case["n"])}
            for line in base_paths["keys"].read_bytes().splitlines():
                by_site[json.loads(line)["sites"][-1]].append(line)
            for site, expected in by_site.items():
                candidate = with_site(case, site)
                save_case(base_paths, candidate)
                local_copy(pin(base_paths["wire"]), test_paths["wire"])
                check_case(candidate, base_paths, test_paths, forced_counters, end, forced_keys=expected)
            forced.append(dict(trial=record["trial"], sites=case["n"], keys=record["keys"]))
        if i % 25 == 0:
            write(WORK / "ORACLE_PARTIAL.json", {"archived": i, "forced": forced, "counts": counters})
            print(f"Validated {i}/{len(archived)} archived toys", flush=True)
    assert forced == read(ARCHIVE / "TRACE_ORACLE.json")["supplied_site_checks"]
    assert counters["LDS"]["positive_lds_bound"] and counters["Luby"]["restarts"]
    assert counters["Luby"]["duplicate_witnesses"]
    assert counters["seed0"]["nodes"] == counters["baseline"]["nodes"]
    assert forced_counters["seed0"]["nodes"] == forced_counters["baseline"]["nodes"]
    local_copy(archived[0]["wire"], test_paths["wire"])
    node_limits = {}
    for label in OPTIONS:
        status = execute(BINARY, test_paths, 120, end, OPTIONS[label], node_cap=1)
        assert status["nodes"] == 1 and status["cap_reason"] == "NODE"
        node_limits[label] = dict(nodes=1, cap_reason="NODE")
    checkpoint("ORACLE", "PASS", archive=oracle, build=build_pins, options=METHODS, checks=counters,
               forced_site_checks=forced, forced_totals=forced_counters,
               seed_zero_byte_identical=True, deterministic_node_ceiling=node_limits)


if __name__ == "__main__":
    main()
