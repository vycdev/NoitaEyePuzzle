"""Run the frozen-budget 43-card practice-menu comparison in stage order."""
import sys

import c43_1735_runtime as rt
from c43_1735_inputs import old, read_answer
import ld1719_runtime as ladder

DEVELOPMENT = ("sealed-en0-720", "opened-en0-600", "opened-fi0-600")
CONTROLS = ("sealed-en0-720-shuffle", "sealed-fi0-720-shuffle")
REGRESSION = "sealed-fi1-720"


def cpu(result):
    return round(sum(result[k]["timing"]["cpu_seconds"]
                     for k in ("primary", "repair") if k in result) +
                 (cpu(result["v2"]) if "v2" in result else 0) +
                 result.get("menu_cpu_s", 0) +
                 (result.get("handoff", {}).get("timing", {}).get("cpu_seconds", 0)), 3)


def revise(tag, pair, selected, end, *, hidden_width=0):
    target = rt.output(f"{tag}.menu")
    if not target.exists():
        selection = target.with_suffix(".selection.json")
        rt.write(selection, selected)
        timing = rt.launch("menu", (*pair, selection, target, hidden_width), f"{tag}-menu", 180, end)
        rt.check(timing)
        result = rt.read(target)
        rt.write(target, result | dict(timing=timing))
    receipt = rt.read(target)
    assert receipt.get("hidden_width", 0) == hidden_width
    return selected | {k: receipt[k] for k in ("proposal", "first")}, receipt


def rank(menu, target):
    return menu.index(target) + 1 if target in menu else None


def ranks(label, pair, selected, answer, original, end, *, hidden_width=0):
    from c57_1732_menu import roots
    from ss1686_moves import prefix_hits, used_rows

    revised, receipt = revise(f"diagnostic-{label}", pair, selected, end, hidden_width=hidden_width)
    proposal = rt.read(rt.at(selected["proposal"]))
    initial = rt.read(rt.at(original["proposal"]))
    v5 = rt.read(rt.at(receipt["broad"]))
    v6 = rt.read(rt.at(revised["proposal"]))["rankings"]
    detail = rt.read(rt.output(f"diagnostic-{label}.menu").with_suffix(".scores.json"))
    data, root = map(rt.read, pair)
    supplied = used_rows(data)
    used = {x for body in answer["plaintext"] for x in body[:-1]} if answer else set(range(data["a"]))
    result = []
    for x in sorted(used):
        old_menu = proposal["rankings"][x]
        if answer is None:
            domains = roots(data, root, x).tolist()
            refs = [old_menu[i] for i in (*range(8), 15, 31, 63, 127) if i < len(old_menu)
                    and all(mask & (1 << site) for mask, site in zip(domains, old_menu[i], strict=True))]
        else:
            planted = answer["T"][x]
            if planted == proposal["T"][x] and planted == initial["T"][x]:
                continue
            refs = [planted]
        ordering = detail[x] or {}
        scores = {tuple(row): tuple(score) for row, score in ordering.get("scores", [])}
        pooled = [tuple(row) for row in ordering.get("candidates", []) if tuple(row) in scores]
        for target in refs:
            stored, broad, ordered = (rank(menu, target) for menu in (old_menu, v5[x], v6[x]))
            key = tuple(target)
            pool_rank = None
            if key in scores:
                score = scores[key]
                pool_rank = 1 + sum(s > score for s in scores.values()) + sum(
                    scores[row] == score for row in pooled[:pooled.index(key)])
            result.append(dict(letter=x, supplied=x in supplied, stored=stored, v5=broad, v6=ordered,
                               initial=rank(initial["rankings"][x], target), score=scores.get(key),
                               pool_rank=pool_rank, best_old=ordering.get("best_old")))
    summary = dict(rows=result, used_rows=len(used), prefix_hits=prefix_hits(data, proposal),
                   stored_menu_rows=sum(map(len, proposal["rankings"])),
                   v5_menu_rows=receipt["broad_rows"], v6_menu_rows=receipt["row_count"],
                   promoted=sum(receipt["promoted"]), build_cpu_s=receipt["timing"]["cpu_seconds"])
    if answer:
        summary.update(
            wrong_reset_names=[i for i, (q, planted) in enumerate(zip(proposal["q"], answer["q"], strict=True))
                               if q != planted],
            wrong_used_rows=[x for x in sorted(used) if proposal["T"][x] != answer["T"][x]],
            with_planted_rows=prefix_hits(data, dict(q=proposal["q"], T=answer["T"])),
            with_planted_names=prefix_hits(data, dict(q=answer["q"], T=proposal["T"])),
        )
    return summary


def graded(tag, case, pair, answer):
    import ld1719_pipeline as pipeline

    grade = pipeline.grade(case, rt.read(pair[0]), answer, tag)
    primary = case["primary"]
    raw = rt.read(rt.at(primary["raw"])) if primary.get("raw") else {}
    return dict(status=primary["status"], cpu_s=cpu(case), primary=primary["timing"],
                menu_cpu_s=case.get("menu_cpu_s", 0),
                exact_cnf=raw.get("base_cnf"), menu_cnf=raw.get("restricted_cnf"),
                cutoffs=raw.get("cutoffs"), active_pins=(raw.get("active_round") or {}).get("pins_before"),
                repair=case.get("repair", {}).get("status"),
                v2=case.get("v2", {}).get("primary", {}).get("status"), grade=grade)


def primary(tag, pair, selected, end):
    import ld1719_pipeline as pipeline

    progress = rt.output(f"{tag}.engine")
    if progress.exists():
        return rt.read(progress)
    admit(tag, 1800, end)
    result = pipeline.primary(tag, pair, selected, end)
    assert result["timing"]["cap_awake_seconds"] == 1800
    rt.write(progress, result)
    return result


def oracle(tag, pair, selected, answer, end):
    from c43_1735_menu import forced

    guess = rt.read(rt.at(selected["proposal"]))
    dest = rt.output(f"{tag}.forced-proposal")
    rt.write(dest, forced(guess, answer))
    arm = selected | dict(proposal=rt.pin(dest))
    return graded(tag, dict(primary=primary(tag, pair, arm, end)), pair, answer)


def stage1():
    end = rt.begin(1)
    prior = rt.read(rt.OUT / "STAGE0.json")
    assert prior["status"] == "PASS"
    rt.bind()
    trials, measurements = {}, {}
    for label in (*DEVELOPMENT, *CONTROLS):
        pair, state, answer_spec = old(label)
        if answer_spec:
            selected = state["selection"]
            original = state.get("original_selection", selected)
            with read_answer(answer_spec) as answer:
                measurements[label] = ranks(label, pair, selected, answer, original, end)
        else:
            # The compact shuffle receipt records only the first file and prefix
            # hits. Find the archived parent selection that actually supplied it.
            parent_tag = label.removesuffix("-shuffle")
            parent = rt.read(rt.HISTORY / f"{parent_tag}.json")["case"]
            matched = state["matched_selection"]
            matches = [selection for selection in (
                parent["selection"], parent.get("original_selection", {}))
                if selection.get("first") == matched["first"]]
            assert len(matches) == 1 and matches[0]["prefix_hits"] == matched["prefix_hits"]
            measurements[label] = ranks(label, pair, matches[0], None, matches[0], end)
        rt.checkpoint("STAGE1_RANKS", status="IN_PROGRESS", measurements=measurements)
    rt.checkpoint("STAGE1_RANKS", status="COMPLETE", measurements=measurements)
    for label in DEVELOPMENT:
        pair, state, spec = old(label)
        with read_answer(spec) as answer:
            tag = f"development-{label}-oracle"
            trials[label] = oracle(tag, pair, state["selection"], answer, end)
        rt.checkpoint("STAGE1", status="IN_PROGRESS", trials=trials)
    success = all(trial["grade"]["qualifying"] for trial in trials.values())
    return rt.checkpoint("STAGE1", status="ALL_ORACLES_READ" if success else "ORACLE_MISS",
                         report_only=True, allocation_awake_s=1800, trials=trials,
                         ranks=rt.pin(rt.OUT / "STAGE1_RANKS.json"))


def admit(tag, cap, end):
    if end - rt.awake() < cap + 3:
        raise TimeoutError(f"{tag} needs {cap} awake seconds, {end-rt.awake():.1f} remain")


def coverage_audit(end):
    """Check whether deeper pools can cover the missing hidden-only rows."""
    measurements = rt.read(rt.OUT / "STAGE1_RANKS.json")["measurements"]
    report = {}
    for label in DEVELOPMENT:
        pair, state, spec = old(label)
        rows = [row for row in measurements[label]["rows"] if row["v5"] is None]
        if not rows:
            continue
        base = rt.output(f"diagnostic-{label}.menu")
        targets = base.with_suffix(".targets.json")
        with read_answer(spec) as truth:
            rt.write(targets, {r["letter"]: truth["T"][r["letter"]] for r in rows})
        dest = base.with_suffix(".depth.json")
        if not dest.exists():
            timing = rt.launch("coverage", (*pair, base.with_suffix(".selection.json"), targets, dest),
                               f"{label}-native-depth", 120, end)
            rt.check(timing)
        values = rt.read(dest)
        report[label] = [row | values[str(row["letter"])] for row in rows]
    return rt.checkpoint("STAGE1_NATIVE_DEPTH", status="COMPLETE", report_only=True, depths=report)


def stage2():
    assert rt.read(rt.OUT / "STAGE1.json")["status"] == "ALL_ORACLES_READ"
    rt.bind()
    depth_path = rt.OUT / "STAGE1_NATIVE_DEPTH.json"
    audit = rt.read(depth_path) or coverage_audit(ladder.hard_end() - rt.END_RESERVE)
    end = rt.begin(2)
    hidden_depths = [r["adopted"] + 8 for rows in audit["depths"].values()
                     for r in rows if not r["supplied"]]
    hidden_width = next((width for width in (1024, 2048, 4096)
                         if hidden_depths and all(depth <= width for depth in hidden_depths)),
                        4096 if any(depth <= 4096 for depth in hidden_depths) else 0)
    rule_path = rt.OUT / "MENU_RULE_M43.json"
    definition = dict(
        status="FROZEN_BEFORE_FRESH_DRAWS", cards=43, alphabet=27, framing="L1249",
        supplied=600, hidden=427, hidden_only_pool_width=hidden_width,
        historical_pipeline=rt.pin(rt.PROTOCOL), historical_revision="ca5ddf1c3",
        v5_revision="42cd10ce5", v6_revision="a05dc5a45",
        stage1=rt.pin(rt.OUT / "STAGE1.json"), stage1_depth=rt.pin(rt.OUT / "STAGE1_NATIVE_DEPTH.json"),
        code=[rt.pin(path) for path in rt.CODE],
        dependencies=[rt.pin(rt.ROOT / f"scripts/{name}") for name in (
            "c57_1732_menu.py", "c57_1732_rows.cpp", "c57_1734_order.py",
            "l57_1729_coverage.py", "lp1722_memory.c")],
        worker_assets=[rt.pin(rt.GUARD), rt.pin(rt.ROWS)],
        pool=("V5 root-legal pool with rank-one incumbent and first eight preserved initially. "
              "Use 1,024 for the eight least-used supplied rows and 256 for other variable rows. "
              "For incomplete prefixes interleave smoother and adopted scores."),
        depth_selection=("For a pool override on rows with no supplied transitions, choose the first of "
                         "1,024, 2,048 and 4,096 that covers all their missing development targets by "
                         "adopted root-legal rank plus eight. Use 4,096 if it covers some and zero "
                         "if it covers none; zero keeps standard v5 widths."),
        ordering=("V6 rescoring on the union of stored rows and the wider pool. Maximize supplied glyph "
                  "hits over one legal reset, then count physically accessible hidden reads up to the "
                  "first failure per message. Interleave up to four strictly better alternatives "
                  "(ties on v5's rare supplied rows) between the first four incumbents. Keep the "
                  "incumbent first and the engine's stored counts, cutoff schedule and exact search."),
        pass_rule=("Both fresh opened plants require >=1007 of 1027 and certified equivalence, "
                   "FI1 must still read, and the matched 480 s shuffle must prove keyless."),
        allocated_awake_s=rt.read(rt.PROTOCOL)["budgets"],
    )
    if rule_path.exists():
        assert rt.read(rule_path) == definition
    else:
        rt.write(rule_path, definition)
    trials, measurements = {}, {}
    for label in DEVELOPMENT:
        pair, history, spec = old(label)
        selected = history["selection"]
        tag = f"development-{label}.m43"
        with read_answer(spec) as answer:
            measurements[label] = ranks(f"m43-{label}", pair, selected, answer,
                                        history.get("original_selection", selected), end,
                                        hidden_width=hidden_width)
            state = case_search(tag, pair, selected, end, use_m43=True,
                                menu_tag=f"diagnostic-m43-{label}")
            trials[label] = graded(tag, state, pair, answer)
        rt.checkpoint("STAGE2", status="IN_PROGRESS", trials=trials, ranks=measurements)
    rt.checkpoint("STAGE2", status="COMPLETE", trials=trials, ranks=measurements,
                  hidden_only_pool_width=hidden_width, report_only=True, engine_only=True)
    receipts = [rt.OUT / f"{name}.json" for name in (
        "START", "STAGE0_START", "STAGE0", "STAGE1_START", "STAGE1_RANKS", "STAGE1",
        "STAGE2_START", "STAGE1_NATIVE_DEPTH", "STAGE2",
    )]
    ladder.publish([rule_path, *rt.CODE, *receipts],
                   "Freeze the 43-card M43 menu rule before fresh 600-letter draws")


def case_search(tag, pair, shared, end, *, use_m43, menu_tag=None):
    progress = rt.output(f"{tag}.case")
    if progress.exists():
        state = rt.read(progress)
        assert state["original_selection"] == shared
        return state
    if use_m43:
        selected, menu = revise(menu_tag or tag, pair, shared, end, hidden_width=rule_width())
    else:
        selected, menu = shared, None
    state = dict(primary=primary(tag, pair, selected, end), selection=selected,
                 original_selection=shared, menu_cpu_s=menu["timing"]["cpu_seconds"] if menu else 0)
    rt.write(progress, state)
    return state


def rule_width():
    return rt.read(rt.OUT / "MENU_RULE_M43.json")["hidden_only_pool_width"]


def fallback(tag, pair, state, end, *, use_m43):
    import ld1719_pipeline as pipeline

    def save():
        rt.write(rt.output(f"{tag}.case"), state)

    if state["primary"]["status"] not in ("TIME_CAP", "ERROR"):
        return
    if "repair" not in state:
        admit(f"{tag} repair", 2400, end)
        result = pipeline.repair(tag, pair, state["selection"], 2400, end)
        assert result["timing"]["cap_awake_seconds"] == 2400
        state["repair"] = result
        save()
    if state["repair"]["status"] != "TIME_CAP":
        return
    if "handoff" not in state:
        admit(f"{tag} reranker", 60, end)
        state["handoff_selection"] = pipeline.handoff.handoff(
            tag, pair, state["original_selection"], end)
        state["handoff"] = state["handoff_selection"]["handoff"]
        assert state["handoff"]["timing"]["cap_awake_seconds"] == 60
        save()
    if state["handoff"]["status"] != "IMPROVED":
        return
    if "v2" not in state:
        state["v2"] = case_search(
            f"{tag}.v2", pair, state["handoff_selection"], end, use_m43=use_m43)
        save()
    latest = state["v2"]
    if latest["primary"]["status"] in ("TIME_CAP", "ERROR") and "repair" not in latest:
        admit(f"{tag} reranked repair", 2400, end)
        latest["repair"] = pipeline.repair(f"{tag}.v2", pair, latest["selection"], 2400, end)
        assert latest["repair"]["timing"]["cap_awake_seconds"] == 2400
        save()


def latest_selection(case):
    return case.get("v2", case)["selection"]


def grade_from_spec(tag, pair, state, spec):
    with read_answer(spec) as answer:
        return graded(tag, state, pair, answer)


def proposal_cpu(selection):
    return round(sum(s["timing"]["cpu_seconds"] for s in selection["scores"]), 3)


def publication(name):
    """Confirm the published blob on current origin/main before a fresh draw."""
    path = rt.OUT / f"{name}.json"
    ladder.git("fetch", "origin", "main")
    remote = ladder.git("rev-parse", "origin/main").stdout.decode().strip()
    ladder.match_commit(remote, path)
    revision = ladder.git("log", "-1", "--format=%H", remote, "--",
                          path.relative_to(rt.ROOT)).stdout.decode().strip()
    assert revision
    return revision


def sealed_commitments(end, rule_revision, summary):
    from c43_1735_inputs import draw

    admit("sealed preparation", 720, end)
    freeze = rt.OUT / "SEALED_FREEZE_M43.json"
    rt.write(freeze, dict(status="FROZEN_BEFORE_SEALED_DRAW", cards=43, framing="L1249",
                         supplied=600, hidden=427, rule=rt.pin(rt.OUT / "MENU_RULE_M43.json"),
                         rule_revision=rule_revision, opened=summary, plant_count=4, shuffles=2,
                         budgets=rt.read(rt.PROTOCOL)["budgets"],
                         accept=dict(plants=3, correct=1007, total=1027,
                                     residuals="Certified by exact legal replay of all nine messages",
                                     shuffle="Full-allocation keyless proof required"),
                         scope="Synthetic supplied-prefix practice. No owner-gate or actual-input run."))
    ladder.publish([freeze], "Freeze sealed 43-card M43 practice at 600 supplied letters")
    revision = publication("SEALED_FREEZE_M43")
    draw("sealed", end)
    path = rt.OUT / "SEALED_INPUTS_M43.json"
    intake = rt.read(path)
    rt.write(path, intake | dict(freeze=rt.pin(freeze), freeze_revision=revision,
                                status="COMMITMENTS_ONLY", sealed_panel_run=False))
    ladder.publish([path], "Commit unopened 43-card M43 inputs at 600 supplied letters")
    return publication("SEALED_INPUTS_M43")


def stage3():
    import ld1719_pipeline as pipeline
    from c43_1735_inputs import draw, pair as pin_pair

    end = rt.begin(3)
    rule_rev = publication("MENU_RULE_M43")
    rule = rt.read(rt.OUT / "MENU_RULE_M43.json")
    for spec in (*rule["code"], *rule["dependencies"], *rule["worker_assets"]):
        rt.verify(spec)
    caps = rt.bind()
    inputs = draw("opened", end)
    tags = tuple(inputs["plant_order"])
    pairs = {k: pin_pair(v) for k, v in inputs["inputs"].items()}
    answers = inputs["answer_commitments"]
    report = dict(rule_revision=rule_rev, input=rt.pin(rt.OUT / "OPENED_INPUTS.json"),
                  proposals={}, m43={}, frozen={}, oracles={}, time_limits=[], sealed_commit=None)
    states, shared = {}, {}

    def save(status="IN_PROGRESS"):
        return rt.checkpoint("STAGE3", status=status, **report)

    def selection(tag):
        path = rt.output(f"{tag}.selection")
        if not path.exists():
            rt.write(path, pipeline.start(tag, pairs[tag], end))
        value = rt.read(path)
        report["proposals"][tag] = dict(pin=rt.pin(path), cpu_s=proposal_cpu(value),
                                        supplied_matches=value["prefix_hits"], starts=len(value["scores"]))
        return value

    def timed(action):
        try:
            return action()
        except TimeoutError as exc:
            report["time_limits"].append(str(exc))
            save()
            return None

    for tag in tags:
        shared[tag] = timed(lambda: selection(tag))
        if not shared[tag]:
            continue
        name = f"{tag}.m43"
        states[tag] = timed(lambda: case_search(name, pairs[tag], shared[tag], end, use_m43=True))
        if states[tag]:
            report["m43"][tag] = grade_from_spec(name, pairs[tag], states[tag], answers[tag])
        save()

    en = tags[0]
    shuffle = f"{en}-shuffle"
    if shared.get(en):
        null_name = f"{en}.m43"
        receipt = rt.output(f"{shuffle}.m43-proof")
        result = rt.read(receipt)
        if result is None:
            revised = timed(lambda: revise(f"{shuffle}.m43", pairs[shuffle], shared[en], end,
                                           hidden_width=rule_width()))
            if revised:
                result = timed(lambda: pipeline.solve_shuffle(
                    null_name, pairs[shuffle], revised[0], caps, pairs[en], end))
                if result:
                    result["menu_cpu_s"] = revised[1]["timing"]["cpu_seconds"]
                    rt.write(receipt, result)
        if result:
            assert result["timing"]["cap_awake_seconds"] == 480
            report["shuffle"] = result
        save()

    rp, rstate, rspec = old(REGRESSION)
    regression = timed(lambda: case_search("regression-fi1.m43", rp, rstate["selection"],
                                           end, use_m43=True))
    if regression:
        report["regression"] = grade_from_spec("regression-fi1.m43", rp, regression, rspec)
    save()

    # Give each required first pass its full allocation before spending on
    # the frozen fallback cascade, then leave room for the miss oracles.
    unresolved = [tag for tag in tags if states.get(tag) and not report["m43"][tag]["grade"]["qualifying"]]
    oracle_reserve = len(unresolved) * 1810
    for tag in unresolved:
        name = f"{tag}.m43"
        timed(lambda: fallback(name, pairs[tag], states[tag], end - oracle_reserve, use_m43=True))
        report["m43"][tag] = grade_from_spec(name, pairs[tag], states[tag], answers[tag])
        save()
    if regression and not report["regression"]["grade"]["ciphertext_equivalent"]:
        timed(lambda: fallback("regression-fi1.m43", rp, regression, end - oracle_reserve, use_m43=True))
        report["regression"] = grade_from_spec("regression-fi1.m43", rp, regression, rspec)
        save()

    passed = (len(report["m43"]) == 2 and
              all(row["grade"]["qualifying"] for row in report["m43"].values()) and
              report.get("regression", {}).get("grade", {}).get("ciphertext_equivalent") and
              report.get("shuffle", {}).get("status") == "PROVED_KEYLESS")
    report["decision"] = "PASSED_OPENED" if passed else "DID_NOT_PASS"
    save()
    if passed:
        report["sealed_commit"] = timed(lambda: sealed_commitments(end, rule_rev, report["decision"]))
        save()
    else:
        for tag in unresolved:
            if report["m43"][tag]["grade"]["qualifying"]:
                continue
            with read_answer(answers[tag]) as answer:
                state = states[tag]
                original = state.get("v2", state)["original_selection"]
                measurement = ranks(f"held-out-{tag}", pairs[tag], original, answer, shared[tag], end,
                                    hidden_width=rule_width())
                report["oracles"][tag] = dict(ranks=measurement, forced=timed(
                    lambda: oracle(f"{tag}.held-out-oracle", pairs[tag], latest_selection(state), answer, end)))
            save()

    baselines = {}
    for tag in tags:
        if not shared.get(tag):
            continue
        name = f"{tag}.frozen"
        baselines[tag] = timed(lambda: case_search(name, pairs[tag], shared[tag], end, use_m43=False))
        if baselines[tag]:
            report["frozen"][tag] = grade_from_spec(name, pairs[tag], baselines[tag], answers[tag])
            save()
    for tag in tags:
        if not baselines.get(tag):
            continue
        name = f"{tag}.frozen"
        timed(lambda: fallback(name, pairs[tag], baselines[tag], end, use_m43=False))
        report["frozen"][tag] = grade_from_spec(name, pairs[tag], baselines[tag], answers[tag])
        save()
    return save("COMPLETE" if not report["time_limits"] else "AWAKE_LIMIT")


if __name__ == "__main__":
    rt.start()
    {"stage1": stage1, "stage2": stage2, "stage3": stage3}[sys.argv[1]]()
