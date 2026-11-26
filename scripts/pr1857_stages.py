"""Stage policy, grading, and decision receipts for the W6 window reader."""

import json
from time import process_time

from pr1857_run import PROTOCOL, export, git_pin
from pr1857_runtime import LIMIT, OUT, ROOT, TAGS, WORK, begin, checkpoint, panel, pin, pinned, read, timing, verify, write

GROUP_LIMIT = 1_000_000
LOG_LIMIT = 64 << 20
BUDGET = dict(toys=240, four=600, controls=60, pilot=1200, eight=600, all_used=1800, fresh=1800)
CODE = ("pr1857_runtime.py", "pr1857_run.py", "pr1857_stages.py", "pr1857_checks.py",
        "pr1857_solver.py", "pr1857_fresh.py", "ft1578_runtime.py", "ld1828_solver.py", "p61851_solver.py",
        "p61851_checks.py", "pf1855_solver.py", "pf1855_checks.py", "pf1855_refute.py",
        "wd1806_oracle.py", "wd1806_data.py", "sh1723_footprint.c")


def work(mode, req, stop, evidence):
    from pr1857_checks import finite_checks
    from pr1857_solver import menu, peel

    if mode == "toys":
        return finite_checks(stop)
    if mode == "project_toys":
        return finite_checks(stop, projected_first=True)
    packet, q, unknown = (req[k] for k in ("packet", "q", "unknown"))
    with evidence.open("wb") as stream:
        def log(line):
            if stream.tell() < (2 * LOG_LIMIT if mode == "project_first" else LOG_LIMIT):
                stream.write(line)

        if mode in {"menu", "project_first"}:
            def emit(row):
                log((json.dumps(row, separators=(",", ":"), sort_keys=True) + "\n").encode())

            if mode == "project_first":
                from pr1857_project_first import project_first

                return project_first(packet, q, unknown, req["window"], stop, emit)
            return menu(packet, q, unknown, req["window"], stop, emit, upper=req.get("upper"))
        if mode == "regression":
            from pf1855_solver import search
            return search(packet, q, unknown, stop, lambda _: None, reject_log=log,
                          whole_message_refutations=True)
        assert mode == "peel"
        return peel(packet, q, unknown, req["window"], stop, log, limit=GROUP_LIMIT)


def request(ref, size):
    return export(ref) | {"window": size}


def graded_replay(state, inp, key=None):
    from pf1855_checks import verify_reason
    from pf1855_refute import Refuter
    from wd1806_data import replay

    packet, reset = inp["packet"], inp["q"]
    if "shared_history" in state:
        conflict = state["shared_history"]
        verify_reason(packet, reset, dict(kind="global_history", opened=[], **{k: v for k, v in conflict.items()
                                                                              if k != "kind"}))
        return {"proof_replayed": True}
    if state["status"] != "SOLVED":
        return {}
    reasons = state["lazy_refutations"]
    checked = 0
    if reasons["count"]:
        from hashlib import sha256
        digest = sha256()
        trace = next(x for x in state["files"] if x["path"].endswith(".jsonl"))
        verify(trace)
        refuter = Refuter(packet, reset, state["order"], process_time() + 90)
        try:
            with (ROOT / trace["path"]).open("rb") as stream:
                for line in stream:
                    reason = json.loads(line)
                    verify_reason(packet, reset, reason, state["order"][reason["level"]], refuter=refuter)
                    digest.update(line)
                    checked += 1
        finally:
            refuter.close()
        assert checked == reasons["count"] and digest.hexdigest() == reasons["sha256"]
    assert sorted(dict(state["solution"])) == sorted(inp["unknown"])
    rows = {**dict(packet["moves"]), **dict(state["solution"])}
    full = [rows.get(i, list(range(packet["n"]))) for i in range(packet["a"])]
    receipt = replay(packet, dict(q=reset, plaintext=packet["crib"], T=full))
    return dict(replay=receipt, verified_refutations=checked,
                changed_withheld_rows=None if key is None else [
                    row for row, pull in state["solution"] if pull != key["T"][row]])


def stage1():
    begin("stage1")
    prior = read(OUT / "pr1857_stage0.json")
    assert prior["status"] == "PASS"
    inputs = {tag: request(prior["cases"][tag]["archive_requests"]["4"], 3) for tag in TAGS}
    controls = {tag: request(ref, 3) for tag, ref in prior["shuffles"].items()}
    results = panel([("toys", "toys", {}, BUDGET["toys"])] +
                    [(tag + "-four", "regression", inp, BUDGET["four"]) for tag, inp in inputs.items()] +
                    [(tag, "peel", inp, BUDGET["controls"]) for tag, inp in controls.items()])
    four, shuffles = {}, {}
    for tag, inp in inputs.items():
        if tag + "-four" in results:
            state = results[tag + "-four"]
            key = pinned(prior["cases"][tag]["key"])
            from pr1857_checks import four_window_witnesses
            four[tag] = state | graded_replay(state, inp, key)
            if "replay" in four[tag]:
                four[tag]["window_prefixes"] = four_window_witnesses(inp, state["solution"])
    for tag, inp in controls.items():
        if tag in results:
            state = results[tag]
            shuffles[tag] = state | graded_replay(state, inp)
    toys = results.get("toys", {})
    passed = (toys.get("status") == "PASS" and len(toys["cases"]) >= 30
              and all(four.get(tag, {}).get("replay", {}).get("messages") == 9 for tag in TAGS)
              and all(shuffles.get(tag, {}).get("proof_replayed") for tag in controls))
    checkpoint("stage1", status="PASS" if passed else "FAIL", toys=toys, four=four, shuffles=shuffles,
               four_method="Step 1855 reader regression; independently check every two/three-row prefix against each recovered key.",
               development=[
                   "Stopped initial route split while expanding toy solo oracles.",
                   dict(note="A strict triple-window four-row development run had an oversized exact first menu.",
                        practice="w6-fi", count=89_126_542, cpu_seconds=10.767244,
                        receipt=pin(WORK / "pr1857_development_floor_fi.json")),
               ])
    if not passed:
        return
    write(PROTOCOL, dict(
        step=1857, code=[pin(ROOT / "scripts" / script) for script in CODE],
        preflight=pin(OUT / "pr1857_stage0.json"), controls=pin(OUT / "pr1857_stage1.json"),
        start=pin(OUT / "pr1857_start.json"),
        input_scope="Four archived 83-card W6 practice decks, 1,027 supplied letters each, supplied reset and readers.",
        prefix="Include the read at the first outside-window update, then stop that message.",
        projection="Search the prefix-only route formula for an uncounted witness. Retain its observed arcs as partial maps and block its first-row group. Subtract overlaps and count free support choices and derangements. Exhaust the formula or reach the exact single-row upper bound.",
        order="First observable update, tie by message index. For pairs/triples use prefix witnesses in deterministic CaDiCaL order, then insertion-ordered disjoint groups. For singleton windows split on the smallest route endpoint domain, trying ascending arcs. Lexicographic first moves within each group.",
        window="Try both sizes in the pilot. Choose the smaller passing size for both full rungs, truncating at exhaustion. Commit only at a count strictly below one million.",
        lazy="After a prefix group is selected, use replayable whole-message refutations over the chosen first-row arcs or subgroups. Independently replay full nine-message keys.",
        gates=dict(pilot="For a size, 4/4 planted tuples and at least 3/4 exactly counted at <1M and >=100-fold reduction.",
                   eight="3/4 exact nine-message replays and matched English shuffle proved keyless.",
                   all_used="3/4 exact nine-message replays and both matched shuffles proved keyless.",
                   fresh="Only after all-used pass, one opened fresh English and one Finnish draw."),
        budgets_cpu=BUDGET, measured_awake_limit=10800, workers=2,
        footprint_bytes=LIMIT, log_limit_bytes=LOG_LIMIT, fresh_seeds=[18574001, 18574002]))


def grade_menu(state, inp, planted, baseline):
    from pr1857_checks import planted_prefix, unpack
    from wd1806_oracle import inverse

    if state["status"] != "EXACT_MENU":
        return state
    packet = inp["packet"]
    expected = inverse(planted["T"][state["window"][0]])
    hits, saved, saved_count, largest = 0, 0, 0, 0
    trace = next(x for x in state["files"] if x["path"].endswith(".jsonl"))
    verify(trace)
    with (ROOT / trace["path"]).open("rb") as stream:
        for line in stream:
            group = json.loads(line)
            saved += 1
            saved_count += group["count"]
            largest = max(largest, group["count"])
            hits += all(expected[src] == dst for src, dst in group["arcs"])
            assert unpack(group["arcs"], packet["n"]).count() == group["count"]
    direct = planted_prefix(packet, inp["q"], state, planted)
    assert hits <= 1
    if saved == state["groups"]:
        assert saved_count == state["count"] and (not direct or hits == 1)
    assert state["count"] <= baseline
    return state | dict(planted_joint_present=direct, planted_projected_group_found=bool(hits),
                        groups_saved=saved, largest_saved_group=largest, baseline_count=baseline,
                        reduction_fold=baseline / state["count"] if state["count"] else None,
                        qualifies=state["count"] < GROUP_LIMIT and state["count"] * 100 <= baseline)


def run_pilot():
    begin("stage2_pilot")
    spec = git_pin("origin/main", str(PROTOCOL.relative_to(ROOT)))
    settings = read(PROTOCOL)
    for item in (*settings["code"], settings["start"], settings["preflight"], settings["controls"]):
        verify(item)
    prior = read(OUT / "pr1857_stage0.json")
    inputs = {(tag, size): request(prior["cases"][tag]["archive_requests"]["8"], size) | {"upper": prior["cases"][tag]["1855_count"]}
              for tag in TAGS for size in (2, 3)}
    raw = panel([(f"{tag}-window{size}", "menu", inp, BUDGET["pilot"])
                 for (tag, size), inp in inputs.items()])
    trials = {str(size): {} for size in (2, 3)}
    for (tag, size), inp in inputs.items():
        case = prior["cases"][tag]
        if f"{tag}-window{size}" in raw:
            trials[str(size)][tag] = grade_menu(raw[f"{tag}-window{size}"], inp, pinned(case["key"]),
                                                case["1855_count"])
    by_size = {size: dict(planted=sum(row.get("planted_joint_present", False) for row in trials[size].values()),
                          qualifies=sum(row.get("qualifies", False) for row in trials[size].values()))
               for size in trials}
    chosen = next((int(size) for size, row in by_size.items() if row["planted"] == 4 and row["qualifies"] >= 3), None)
    checkpoint("stage2_pilot", status="PASS" if chosen else "POWER_STOP", chosen=chosen,
               trials=trials, by_size=by_size, protocol=spec)
    return chosen


def rung(label, which, size, budget):
    begin(label)
    prior = read(OUT / "pr1857_stage0.json")
    controls = {tag: request(ref, size) for tag, ref in prior["shuffles"].items() if tag.endswith("-" + which)}
    inputs = {tag: request(prior["cases"][tag]["archive_requests"][which], size) for tag in TAGS} | controls
    results = panel([(f"{label}-{tag}", "peel", inp, budget if tag in TAGS else BUDGET["controls"])
                     for tag, inp in inputs.items()])
    states = {}
    for tag, inp in inputs.items():
        if f"{label}-{tag}" in results:
            state = results[f"{label}-{tag}"]
            states[tag] = state | graded_replay(state, inp)
    exact = sum(state.get("replay", {}).get("messages") == 9 for state in states.values())
    keyless = sum(states.get(tag, {}).get("proof_replayed", False) for tag in controls)
    passed = exact >= 3 and keyless == len(controls)
    checkpoint(label, status="PASS" if passed else "FAIL", trials=states,
               exact=exact, shuffle_keyless=keyless)
    return passed


def dispatch(command):
    if command == "stage1":
        stage1()
        return
    assert command == "stage2"
    size = run_pilot()
    passed = size and rung("stage2", "8", size, BUDGET["eight"])
    if not size:
        checkpoint("stage2", status="GATED", reason="Neither prefix window passed the first-move size and reduction gate.")
    passed_all = passed and rung("stage3", "all", size, BUDGET["all_used"])
    if not passed:
        checkpoint("stage3", status="GATED", reason="The full eight-row replay gate did not pass.")
    if not passed_all:
        checkpoint("stage4", status="GATED", reason="The all-used replay gate did not pass.")
    elif timing()["remaining_awake_seconds"] <= 120:
        checkpoint("stage4", status="TIME_LIMIT", reason="Reached the closeout reserve.")
    else:
        from pr1857_fresh import stage4
        stage4(size)
