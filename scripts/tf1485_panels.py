"""Seal and grade the opened practice work, with an offline planted-path trace."""
from itertools import batched

from cl1466_engine import load_case
from pf1474_common import remaining, supervise
from pf1474_select import choose_c1, ranked, select_proved, summarize_pick
from tf1485_checks import replay_all
from tf1485_run import (DEV, NULLS, OPENED, OUT, PILOT, TRACE, WORK, baseline, checkpoint, clean,
                        frontier, inputs, load, path, pin, planted_answer, run_one, stream)

CLOSEOUT = 300


def native_summary(native):
    raw = load(native)
    fields = ("status", "elapsed_seconds", "expanded", "enqueued", "distinct_texts",
              "certified_completions", "first_certificate_seconds", "scored_enqueues",
              "failures", "beam_pruned", "invalid_suffixes")
    return {key: raw[key] for key in fields} | load(stream(native, "textfirst.json"))


def search_and_select(tag, row, base, cap, *, trace=False, texts=None, proof=False):
    task, native = frontier(tag, row, base, cap, trace=trace, texts=texts)
    child = yield from run_one(task)
    clean(child)
    with baseline.framing():
        case = baseline.native_case(path(row["input"]), row["reader_coordinates"])
    pool = baseline.frontier_pool(path(row["clause"]), case, native, child["watchdog"], cap=cap)
    result = native_summary(native)
    replays = replay_all(row, native)
    assert len(pool.entries) <= len(replays) == result["distinct_texts"]
    if texts is not None:
        assert len(replays) <= texts
    dest = native.parent.parent / "decision"
    if proof:
        decision = yield from select_proved(pool, dest)
    else:
        dest.mkdir(exist_ok=True)
        primary, rule = choose_c1(pool, ranked(pool))
        decision = dict(C1=rule, C1_pick=summarize_pick(primary, "C1", dest), count=len(pool.entries),
                        C1_P_pick=None, status="C1_ONLY", attempts=[])
        baseline.write(dest / "decision.json", decision)
    seal = dict(decision=decision, child=child, decision_file=pin(dest / "decision.json"),
                native=result, replays=len(replays), native_file=pin(native),
                streams=[pin(file) for file in sorted(native.parent.glob("native.json.*"))],
                readable_pool=sum(item["old4"] >= baseline.FLOOR for item in pool.entries))
    return seal, pool, native


def grade(tag, row, run):
    seal, pool, _ = run
    planted = None if tag in NULLS else planted_answer(tag, row)[0]
    result = baseline.grade_case(seal, pool, planted)
    return dict(result, verified_certificates=seal["replays"], child=pin(run[2].parent / "child.json"),
                first_seconds=seal["native"]["first_certificate_seconds"])


def true_domains(row, planted):
    # Replay the key physically and independently number the old and new decks.
    records = path(row["native"]).read_text().splitlines()
    n, a, *_ = map(int, records[0].split())
    state_count, edges, _ = map(int, records[a+2].split())
    moves = [[(x+1) % n for x in move] for move in planted["T"]]
    decks = [None] * state_count
    decks[0] = planted["q"]
    successors = {}
    for record in records[a+3:a+3+edges]:
        parent, child, move = map(int, record.split())
        assert decks[child] is None
        decks[child] = [decks[parent][site] for site in moves[move]]
        successors[parent, move] = child
    case = load_case(path(row["clause"]))
    for known, plain in zip(case.crib, planted["plaintext"], strict=True):
        deck = 0
        size = next((i for i, x in enumerate(known) if x is None), len(known))
        if size == len(known):
            continue
        for t, move in enumerate(plain[:size]):
            step = deck, move
            if step not in successors:
                assert t+1 == size
                successors[step] = len(decks)
                decks.append([decks[deck][site] for site in moves[move]])
            deck = successors[step]
    return [x for perm in moves + decks for row in (perm, sorted(range(n), key=perm.__getitem__))
            for x in row]


def planted_trace(row, planted, native):
    values = true_domains(row, planted)
    current = None
    active = None
    expanded, hidden = 0, 0
    route = []
    with stream(native, "path.tsv").open() as trace:
        for line in trace:
            kind, stamp, *fields = line.split()
            seconds = float(stamp)
            if kind == "expand":
                serial, depth = map(int, fields)
                current = None
                expanded += 1
                if active is not None and active["serial"] == serial:
                    active.update(expanded_seconds=seconds, node=expanded, depth=depth)
                    current, active = serial, None
                continue
            parent, cell, options, serial, reads, evicted = map(int, fields)
            assert kind == "offer"
            hidden += serial >= 0 and reads > 0
            compatible = parent == -1 or (parent == current and
                                           (cell < 0 or (options >> values[cell]) & 1))
            if compatible:
                assert serial >= 0 and active is None, (parent, cell, serial)
                active = dict(serial=serial, enqueued_seconds=seconds, hidden_letters=reads)
                route.append(active)
            if active is not None and active["serial"] == evicted:
                active["evicted_seconds"] = seconds
                active = None
    first = next((state for state in route if state["hidden_letters"]), None)
    first_expanded = next((state for state in route
                           if state["hidden_letters"] and "expanded_seconds" in state), None)
    raw = native_summary(native)
    assert expanded == raw["expanded"] and hidden == raw["scored_enqueues"]
    return dict(first_planted_hidden=first, first_planted_hidden_expansion=first_expanded,
                compatible_states=len(route), compatible_hidden_states=sum(s["hidden_letters"] > 0 for s in route),
                max_hidden_letters=max((s["hidden_letters"] for s in route), default=0),
                last_compatible=route[-1] if route else None, planted_still_queued=active is not None,
                trace=pin(stream(native, "path.tsv")))


def pilot(spec):
    checkpoint("STAGE1_START", status="RUNNING", cases=PILOT, seconds=spec["pilot_seconds"])
    intake = inputs()
    runs = dict(zip(PILOT, supervise(*(search_and_select(tag, intake[tag], WORK / "pilot",
                   spec["pilot_seconds"], trace=True) for tag in PILOT)), strict=True))
    checkpoint("PILOT_SEAL", cases={tag: run[0] for tag, run in runs.items()})
    cases = {}
    for tag, run in runs.items():
        planted, _ = planted_answer(tag, intake[tag])
        old = load(TRACE / f"TRACE_{tag}.json")
        cases[tag] = dict(grade=grade(tag, intake[tag], run), trace=planted_trace(intake[tag], planted, run[2]),
                          prior=dict(expanded=old["expanded"], hidden_expanded=old["any_hidden_expansions"],
                                     certificates=old["certificates"], prior_cap=1200))
    go = any(x["trace"]["first_planted_hidden"] or (x["grade"]["best_correct"] or 0) >= 1007
             for x in cases.values())
    checkpoint("STAGE1", status="GO" if go else "STOP", cases=cases)


def paired(graded):
    previous = load(TRACE / "STAGE2.json")["cases"]
    selected = ("certificates", "best_correct", "C1", "C1_P")
    fields = ("status", "expanded", "scored_enqueues", "beam_pruned", "first_certificate_seconds")
    return {tag: ({key: previous[tag][key] for key in selected} |
                  {"native": {key: previous[tag]["native"][key] for key in fields}}) for tag in graded}


def panel(spec):
    assert load(OUT / "STAGE1.json")["status"] == "GO"
    checkpoint("STAGE2_START", status="RUNNING", seconds=spec["panel_seconds"], texts=spec["panel_texts"])
    intake = inputs()
    cases, dropped = {}, []
    schedule = list(batched(OPENED + DEV, 2)) + [NULLS]
    for index, group in enumerate(schedule, 1):
        receipt = OUT / f"PANEL_{index}_GRADE.json"
        if receipt.is_file():
            cases.update(load(receipt)["cases"])
            continue
        if remaining() < spec["panel_seconds"] + 3 + CLOSEOUT:
            dropped.extend(group)
            continue
        checkpoint(f"PANEL_{index}_START", cases=group)
        runs = dict(zip(group, supervise(*(search_and_select(tag, intake[tag], WORK / "panel",
                         spec["panel_seconds"], texts=spec["panel_texts"], proof=True)
                         for tag in group)), strict=True))
        checkpoint(f"PANEL_{index}_SEAL", cases={tag: run[0] for tag, run in runs.items()})
        grades = {tag: grade(tag, intake[tag], run) for tag, run in runs.items()}
        checkpoint(f"PANEL_{index}_GRADE", cases=grades)
        cases.update(grades)
    counts = {label: {rule: sum(baseline.passes(cases[tag], rule) for tag in tags if tag in cases)
                      for rule in ("C1", "C1_P")} for label, tags in (("opened", OPENED), ("dev", DEV))}
    nulls = {tag: baseline.silent(cases[tag]) and cases[tag]["C1"] is None for tag in NULLS if tag in cases}
    success = (all(result["C1"] >= spec["minimum_C1_per_set"] for result in counts.values()) and
               sum(nulls.values()) == spec["minimum_silent_nulls"] and not dropped)
    checkpoint("STAGE2", status="PASS" if success else "FAIL" if not dropped else "TIME_LIMIT",
               cases=cases, baseline_1480=paired(cases), counts=counts, nulls=nulls, dropped=dropped)
    if not success:
        checkpoint("STAGE3", status="HELD_BY_STAGE2", packets_generated=0, solver_calls=0)
