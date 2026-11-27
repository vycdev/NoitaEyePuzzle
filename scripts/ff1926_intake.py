"""Step 1926 timings, pinned input access, and the baseline reader replay."""

import json
import subprocess

from cd1917_intake import audit, support
from cd1917_run import wire
from ft1578_runtime import ROOT, awake, environment, pin, read, utc, verify, write
from pf1924_pilot import archived_inputs, answer_spec, differences, load, rank_rows, truncate

OUT = ROOT / "results/frontierfirst_1926_20261127"
WORK = ROOT / "generated/frontierfirst_1926"
PF = ROOT / "results/prefixfirst_1924_20261127"
JM = ROOT / "results/jointmenu_1896_20261127"
CD = ROOT / "results/clampdfs_1917_20261127"
BASE_ENGINE = ROOT / "generated/clampdfs_1917/cd1917_search"
STAGE_CAPS = {0: 1500, 1: 2700, 2: 2400, 3: 10800}


def receipt(label):
    return OUT / f"ff1926_{label}.json"


def setup():
    WORK.mkdir(exist_ok=True)
    ignore = WORK / ".gitignore"
    if not ignore.exists():
        ignore.write_text("*\n")
    environment(WORK / "ff1926_tmp")


def checkpoint(label, **fields):
    data = dict(utc=utc(), awake_seconds=round(awake() - read(receipt("START"))["awake_origin"], 3),
                **fields)
    write(receipt(label), data)
    print(label, data.get("status"), data["awake_seconds"], flush=True)
    return data


def begin(stage):
    label = f"STAGE{stage}_START"
    origin = read(receipt("START"))["awake_origin"]
    existing = read(receipt(label))
    if existing:
        end = existing["awake_deadline"]
    else:
        end = min(origin + 10800 - 120,
                  (origin if stage == 0 else awake()) + STAGE_CAPS[stage])
        checkpoint(label, status="RUNNING", awake_deadline=end, stage_cap=STAGE_CAPS[stage])
    if awake() >= end:
        raise TimeoutError(f"Stage {stage} awake limit")
    return end


def folder(label):
    path = WORK / f"ff1926_{label}"
    path.mkdir(exist_ok=True)
    return path


def run(args, end, **kwargs):
    if awake() >= end:
        raise TimeoutError("Stage awake limit before launch")
    return subprocess.run(args, check=True, timeout=max(1, end - awake()), **kwargs)


def finish(packet, reset, policy, label, cap, end, engine=BASE_ENGINE, mode="first"):
    work = folder(label)
    data, keys, decision, pilot = (work / f"ff1926_{s}" for s in
                                   ("puzzle.txt", "keys.jsonl", "decision.json", "pilot.json"))
    wire(data, packet, reset, policy)
    run([engine, mode, data, keys, decision, str(cap), "0", str(end), pilot], end + 2)
    result = read(decision)
    witnesses = [json.loads(line) for line in keys.read_text().splitlines()]
    assert len(witnesses) == result["keys"]
    result["wire"] = pin(data)
    if witnesses:
        result["witnesses"] = pin(keys)
    return result, witnesses


def oracle_policy(truth, free):
    return [(-1, []) if x in free else (0, support(row)) for x, row in enumerate(truth["T"])]


def full_rows(n, sparse):
    fixed = {}
    for x, arcs in sparse:
        row = list(range(n))
        for dest, source in arcs:
            row[dest] = source
        fixed[x] = row
    return fixed


def instrument(end):
    source = ROOT / "scripts/cd1917_search.cpp"
    code = source.read_text()

    def replace(old, new):
        nonlocal code
        assert code.count(old) == 1, old
        code = code.replace(old, new)

    replace("int start, target, reset_slot, width_score;", "int start, target, reset_slot, width_score, body;")
    replace("int slot, int base,", "int slot, int base, int body,")
    replace("slot, 0, routes.size()", "slot, 0, body, routes.size()")
    replace("target, p, 0, unique_touches", "target, p, 0, r.body, unique_touches")
    replace("target, -1, end.clock, unique_touches", "target, -1, end.clock, r.body, unique_touches")
    replace("std::vector<uint64_t> active_nodes, identity_nodes, by_read;",
            "std::vector<uint64_t> active_nodes, identity_nodes, by_read, by_body, by_depth;")
    replace("by_read.resize(reads.size() + 1);",
            "by_read.resize(reads.size() + 1);\n        by_body.resize(bodies);\n        by_depth.resize(MaxLevels);")
    replace("++by_read[event];",
            "++by_read[event];\n"
            "            ++by_body[index >= 0 ? routes[index].body : reads[order[event]].body];\n"
            "            ++by_depth[level];")
    anchor = '        receipt << ",\\"cpu_samples_10ms\\":'
    replace(anchor, '        receipt << ",\\"arc_trials_by_message\\":";\n'
            '        array_json(receipt, by_body);\n'
            '        receipt << ",\\"arc_trials_by_depth\\":";\n'
            '        array_json(receipt, std::vector<uint64_t>(by_depth.begin(), by_depth.begin() + max_depth + 1));\n'
            + anchor)
    local = WORK / "ff1926_diagnostic.cpp"
    local.write_text(code)
    engine = WORK / "ff1926_diagnostic"
    run(["clang++", "-std=c++20", "-O3", "-Wall", "-Wextra", "-Werror", local, "-o", engine], end)
    return engine, pin(local)


def stage0():
    from pysat import __version__

    end = begin(0)
    cd = read(CD / "cd1917_FREEZE.json")
    jm = read(JM / "jm1896_FREEZE.json")
    pf = read(PF / "pf1924_STAGE1_RULE.json")
    assert cd["engine_version"] == "cd1917-v1" and jm["solver"]["pysat_version"] == __version__

    paths = {"scripts/jm1896_solver.py", "scripts/ft1578_runtime.py", "scripts/wr1784_rule.py"}
    engines = [spec for spec in jm["code"] if spec["path"] in paths]
    assert len(engines) == len(paths)
    for tag in jm["data"]:
        if tag in {"EN1-600", "FA-480", "FB-480", "FA-360", "shuffle-480"}:
            engines.extend(archived_inputs(tag))
    pins = [verify(spec) for spec in (*engines, *cd["sources"], cd["binary"], pf["source"])]
    historical = "0344e04d7608399fece170bf552bcab5c021414a"
    path = PF / "pf1924_EN1-600_d4_BACKBONE.json"
    assert path.read_bytes() == run(
        ["git", "show", f"{historical}:{path.relative_to(ROOT)}"], end, stdout=subprocess.PIPE).stdout
    pins.append(pin(path))
    core = read(path)
    old = load(core["source"])
    prefix_data = old["prefix_solve"]
    prefix, menu = load(prefix_data["input"]), load(prefix_data["menu"])
    witness = load(core["witness"])["key"]
    packet_spec, menu_spec = archived_inputs("EN1-600")
    packet, domains = load(packet_spec), load(menu_spec)
    dropped = old["dropped"]
    assert dropped == [23, 16, 25, 9] == rank_rows(packet)[0][:4]
    assert (prefix, menu, prefix_data["active_rows"], old["prefix_census"]["lengths"]) == truncate(
        packet, domains, dropped)
    checked_prefix = audit(prefix, witness)
    truth = load(answer_spec("EN1-600"))
    audit(packet, truth)
    active = prefix_data["active_rows"]
    lengths = old["prefix_census"]["lengths"]
    grade = [[m, t] for m, word in enumerate(witness["plaintext"]) for t, x in enumerate(word)
             if active[x] != truth["plaintext"][m][t]]
    assert checked_prefix["letters"] == 516 and grade == core["prefix_replay_equivalent_differences"] == [[7, 116]]
    assert [g for _, g in core["recovered_starting_slots"]] == witness["q"] == truth["q"]
    assert len(core["recovered_moves"]) == 22
    for x, row in full_rows(packet["n"], core["recovered_moves"]).items():
        assert row == witness["T"][active.index(x)] == truth["T"][x]

    result2, keys = finish(packet, truth["q"], oracle_policy(truth, dropped[:2]), "oracle_d2", 120, end)
    assert result2["status"] == "KEY" and result2["nodes"] == read(
        PF / "pf1924_STAGE1_d2.json")["finish_oracle"]["nodes"]
    proof = audit(packet, keys[0])
    residual = differences(keys[0], truth)
    assert len(residual) == 2

    gaps = {}
    for x in dropped:
        gaps[x] = []
        for cut, crib in zip(lengths, packet["crib"], strict=True):
            t = next((i for i in range(cut, len(crib)) if crib[i] == x), None)
            gaps[x].append(dict(prefix_end=cut, next_supplied=t,
                                unknown_before=None if t is None else crib[cut:t].count(None),
                                unknown_to_end=crib[cut:].count(None)))
    engine, source = instrument(end)
    checkpoint("STAGE0_VERIFIED", status="PASS", pins=pins, prefix=checked_prefix,
               prefix_correct=515, prefix_differences=grade, d2=result2 | dict(replay=proof, differences=residual),
               supplied_gaps=gaps, instrumented_source=source, original_binary=pin(BASE_ENGINE))
    result4, keys = finish(packet, truth["q"], oracle_policy(truth, dropped), "oracle_d4", 600, end, engine)
    if keys:
        result4.update(replay=audit(packet, keys[0]), differences=differences(keys[0], truth))
    assert result4["wire"] | {"path": old["finish_oracle"]["wire"]["path"]} == old["finish_oracle"]["wire"]
    for field in ("arc_trials_by_message", "arc_trials_by_depth"):
        assert sum(result4[field]) == result4["nodes"]
    assert sum(result4["active_arc_trials_by_row"]) + sum(result4["identity_arc_trials_by_row"]) == result4["nodes"]
    checkpoint("STAGE0", status="PASS", verified=pin(receipt("STAGE0_VERIFIED")), d4=result4,
               message_attribution="Each merged route/read is charged to the first physical message containing its target.")


if __name__ == "__main__":
    setup()
    try:
        stage0()
    except Exception as exc:
        checkpoint("STAGE0", status="FAIL", failure=f"{type(exc).__name__}: {exc}")
        raise
