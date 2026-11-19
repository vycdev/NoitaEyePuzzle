"""Pin the historical builds and run the same-state-count 29-card replay."""
from itertools import chain
from pathlib import Path
import signal
import sys

from lb1394_common import LENGTHS, PREFIXES, parse_packet, prefix_graph
from dl1457_grade import FLOOR, grade, rules_pin
from dl1457_packets import ASSETS, graph, render, replay
from dl1457_runtime import (BINARY, OUT, WORK, begin, checkpoint, children, committed,
                            interrupt, invoke, iter_lines, load, native_path, pin, verify)

FG = Path("results/freshgate716c_1412_20261118")
WM = Path("results/widemask43_1439_20261118")
TT = Path("results/tieturn43_1443_20261119")
PREVIOUS = Path("results/deckladder_1456_20261119")
ORIGINAL = ASSETS / "refill"
WIDE = Path("generated/wm1439/wm1439")
CASES = ("en0", "en1", "fi0", "fi1")
ARMS = {"F1": 3215, "F2": 6430}
WM_FREEZE = "d94ae5e00"
FG_SEAL = "141d96d7f"
FG_GRADE = "58db3541a"
TT_AUDIT = "c9e0256bc"
REPLAY_CAP = 600
TRACE_LIMIT = 150


def opened(item):
    raw = parse_packet(Path(verify(item["input"])["path"]))
    truth = load(verify(item["answer"])["path"])
    packet = dict(n=29, a=27, readers=[29*x//27 for x in range(27)],
                  language=raw["language"], ciphertext=list(map(list, raw["ciphertext"])),
                  crib=[[None if x == -1 else x for x in row] for row in raw["crib"]])
    assert truth["source_id"] == item["source_id"] and item["language"] == packet["language"]
    assert len(replay(packet, truth)) == 1027
    assert graph(packet) == prefix_graph(raw["ciphertext"], raw["crib"])
    return packet, truth, raw["seed"]


def tracker(tag, key):
    path = WORK / "inputs" / f"{tag}.truth"
    path.write_text(" ".join(map(str, chain(key["q"], *key["T"]))) + "\n")
    return path


def footprint(packet):
    # LP64 BeamState is 56 bytes for both vector element widths. The formula
    # budgets 128 bytes of extra overhead per frontier entry.
    cells = (packet["a"] + graph(packet)[0]) * 2 * packet["n"]
    narrow, wide = (cells*width + 56 + 128 for width in (4, 8))
    return dict(cells=cells, narrow_state_bytes=narrow, wide_state_bytes=wide,
                narrow_legacy_cap=min(20000, (256 << 20)//narrow),
                wide_legacy_cap=min(20000, (256 << 20)//wide),
                estimated_frontier_bytes={arm: count*wide for arm, count in ARMS.items()})


def pin_stage():
    wide = committed(WM_FREEZE, WM / "RUN_FREEZE.json")
    build = committed(WM_FREEZE, WM / "CHECK_PINS_BUILD.json")["result"]
    assert wide["solver"] == build["binary"] and WIDE == Path(build["binary"]["path"])
    originals = [verify(build[field]) for field in ("binary", "wide_source", "frozen_source")]
    assert (wide["beam_width"], wide["beam_limit_bytes"], wide["order"], wide["search_flags"]) == (
        20000, 256 << 20, "frequent", [])
    frozen = committed(FG_SEAL, FG / "RUN_FREEZE.json")
    assert frozen["score"] == dict(rule="R2", top=20, agreement=.98, readability_floor=-2.46)
    assert (frozen["beam_width"], frozen["beam_bytes"], frozen["runtime_flags"]) == (20000, 256 << 20, [])
    assets = [verify(item) for item in [*frozen["assets"], *frozen["code"]]]
    assert str(ORIGINAL) in {item["path"] for item in assets}
    selection = rules_pin()
    assert selection == wide["selection"]
    seal = committed(FG_SEAL, FG / "SEALED_INPUTS.json")
    graded = committed(FG_GRADE, FG / "JOB_GRADE.json")
    assert graded["status"] == "PASS" and graded["cutoffs"][0]["seconds"] == 1200
    assert graded["cutoffs"][0]["plants_passing"] == 4 and graded["cutoffs"][0]["null_clean"]
    items = [item for item in seal["rows"] if item["case"] in CASES]
    assert tuple(item["case"] for item in items) == CASES
    footprints = {}
    for item in items:
        case = item["case"]
        packet, _, _ = opened(item)
        assert graded["cases"][case][0]["correct"] == 1027
        footprints[case] = footprint(packet)
    assert (footprints["en0"]["narrow_legacy_cap"], footprints["en0"]["wide_legacy_cap"]) == (3215, 1609)
    builds = load(OUT / "BUILDS.json")
    return checkpoint("STAGE0", status="PASS", originals=originals, fg1412_assets=assets,
                      builds=[verify(item) for item in builds["files"]], opened=items,
                      selection=selection, memory=footprints, arm_counts=ARMS,
                      source_commits=dict(wm1439=WM_FREEZE, fg1412_seal=FG_SEAL, fg1412_grade=FG_GRADE))


def tail_branch(tag):
    branch = load(native_path(tag, ".observation.json"))
    last = None
    for row in iter_lines(native_path(tag, ".expansions.jsonl")):
        if row["truth_rank"] > 0:
            last = {key: row[key] for key in
                    ("node", "frontier", "truth_depth", "truth_rank", "truth_decided", "truth_priority")}
    for key in ("returned", "pruned", "queued", "active"):
        depth = branch[f"truth_{key}_depth"]
        if depth >= 0:
            return dict(status=key, depth=depth, last_pre_pop_sample=last)
    return dict(status="unobserved", depth=None, last_pre_pop_sample=last)


def case_receipt(tag, packet, truth, timing, budget, arm, minimum):
    native = load(native_path(tag)) if native_path(tag).is_file() else {}
    evaluable = not timing["watchdog"] and timing["returncode"] == 0 and native.get("status") in (
        "ALL", "UNSAT", "CAPPED", "BEAM_EXHAUSTED")
    outputs = [pin(path) for suffix in ("", ".certificates.jsonl", ".texts.jsonl",
                                       ".expansions.jsonl", ".observation.json", ".letters.json")
               if (path := native_path(tag, suffix)).is_file()]
    checkpoint("SEAL_" + tag, status="SEALED", outputs=outputs, timing=timing)
    branch = tail_branch(tag) if truth is not None and native_path(tag, ".observation.json").is_file() else None
    if branch and branch["status"] == "pruned":
        branch["rank_on_eviction"] = native["frontier_cap"] + 1
    if evaluable and native["root_consistent"]:
        assert native["frontier_cap"] == ARMS[arm], native["frontier_cap"]
    scores = grade(tag, packet, truth, budget, native, load(OUT / "STAGE0.json")["selection"]) if evaluable else {}
    selected = scores.get("C1")
    passed = bool(truth is not None and selected and selected["correct"] >= minimum
                  and selected["reencrypted_messages"] == 9)
    clean = bool(truth is None and evaluable and selected is None and not scores["readable"])
    if passed or clean:
        link = None
    elif not evaluable:
        link = timing["watchdog"] or "child error"
    elif truth is None or scores["retained_at_98"]:
        link = "selection"
    elif branch["status"] == "pruned":
        link = "frontier eviction"
    elif native["status"] == "CAPPED":
        link = "time before qualifying certificate"
    else:
        link = "exhausted retained states before qualifying certificate"
    fields = ("nodes", "frontier_cap", "frontier_peak", "certified_completions", "distinct_texts",
              "beam_pruned", "first_prune_depth", "first_certificate_seconds", "maximum_depth",
              "elapsed_seconds", "root_seconds")
    return checkpoint("CASE_" + tag, status=native.get("status", "NO_OUTPUT"),
                      tag=tag, arm=arm, n=packet["n"], budget=budget, passed=passed, null_clean=clean,
                      planted_branch=branch, failure_link=link, timing=timing, evaluable=evaluable,
                      memory=footprint(packet), nodes_per_second=native["nodes"]/native["elapsed_seconds"]
                      if native.get("elapsed_seconds") else None,
                      **{key: native.get(key) for key in fields}, **scores)


def run_batch(settings, budget, arm, minimum):
    jobs, plans = [], {}
    for tag, packet, truth, seed in settings:
        truth_path = tracker(tag, truth) if truth is not None else "-"
        inp = render(tag, packet, budget, seed, tracker=truth_path)
        jobs.append((tag, [BINARY, inp, native_path(tag), f"--frontier-{ARMS[arm]}"], budget))
        plans[tag] = packet, truth
    timings = children(jobs)
    return [case_receipt(tag, *plans[tag], timings[tag], budget, arm, minimum) for tag in plans]


def trace_compare(wide_tag, items):
    packet, truth, seed = opened(items["en0"])
    tag = "trace_29_en0_narrow"
    inp = render(tag, packet, REPLAY_CAP, seed, tracker=tracker(tag, truth), expansion_limit=TRACE_LIMIT)
    native, timing = invoke(tag, ORIGINAL, inp, REPLAY_CAP)
    assert native["expanded"] == TRACE_LIMIT and native["status"] == "NODE_LIMIT"
    def prefix(name):
        result = []
        for row in iter_lines(native_path(name, ".expansions.jsonl")):
            if row["node"] > TRACE_LIMIT:
                break
            result.append(row)
        return result

    narrow_rows, wide_rows = prefix(tag), prefix(wide_tag)
    first = None
    originals = {row["node"]: row for row in narrow_rows}
    candidates = {row["node"]: row for row in wide_rows}
    for idx in range(1, TRACE_LIMIT + 1):
        lhs, rhs = originals.get(idx), candidates.get(idx)
        if lhs != rhs:
            keys = [] if lhs is None or rhs is None else [key for key in lhs if lhs[key] != rhs[key]]
            first = dict(expansion=idx, fields=keys, narrow=lhs, wide=rhs)
            break
    return checkpoint("TRACE", status="MATCH" if first is None else "DIFF",
                      prefix=TRACE_LIMIT, logged_records=[len(narrow_rows), len(wide_rows)],
                      first_difference=first, wide_case=wide_tag, timing=timing,
                      narrow_log=pin(native_path(tag, ".expansions.jsonl")),
                      wide_log=pin(native_path(wide_tag, ".expansions.jsonl")),
                      note="Whole-run raw domain digests encode mask storage width and cover differing lengths.")


def replay_gate():
    begin("STAGE1")
    stage = load(OUT / "STAGE0.json")
    items = {row["case"]: row for row in stage["opened"]}

    def settings(arm, names):
        return [(f"replay_{arm}_29_{name}", *opened(items[name])) for name in names]

    primary = run_batch(settings("F1", ("en0", "fi0")), REPLAY_CAP, "F1", 1027)
    trace = trace_compare(primary[0]["tag"], items)
    fallback = []
    if not primary[0]["passed"]:
        fallback = run_batch(settings("F2", ("en0",)), REPLAY_CAP, "F2", 1027)
        if fallback[0]["passed"]:
            fallback += run_batch(settings("F2", ("fi0",)), REPLAY_CAP, "F2", 1027)
    arm = "F1" if all(row["passed"] for row in primary) else (
        "F2" if len(fallback) == 2 and all(row["passed"] for row in fallback) else None)
    return checkpoint("STAGE1", status="PASS" if arm else "FAILED", passing_arm=arm,
                      reports=[row["tag"] for row in primary + fallback],
                      trace=pin(OUT / "TRACE.json"), first_trace_difference=trace["first_difference"])


if __name__ == "__main__":
    for sig in (signal.SIGINT, signal.SIGTERM):
        signal.signal(sig, interrupt)
    action, = sys.argv[1:]
    if action == "replay":
        pin_stage()
        replay_gate()
    else:
        raise SystemExit(f"Unknown action {action}")
