"""Checks, freeze and paired synthetic practice stages for MENUL."""

from collections import Counter
from pathlib import Path
from subprocess import run
import sys

from ft1578_runtime import ROOT, awake, free_disk, pin, read, verify, write
from ml1870_arm import build_rank_source, check_exact, install, shape
from ml1870_data import OUT, PANEL, WORK
from ml1870_run import READER_CPU, begin, checkpoint, remaining
from s83_1739_work import proposal_inputs
from se1731_panel import checked, confirm_pushed


def prepare(tag, packet, runtime):
    root, timing = runtime.export_root(tag, packet)
    prefix, _ = proposal_inputs((packet, root), WORK / "inputs" / f"{tag}.prefix.json")
    return dict(packet=pin(packet), prefix=pin(prefix), domains=pin(root), root_timing=timing)


def read_case(tag, item, rows, runner, runtime):
    packet = checked(item["packet"])
    selection = runner.choose(rows.values())
    menus = [checked(rows[str(index)]["proposal"]) for index in runner.STARTS]
    job, output = runner.reader_job(tag, packet, checked(item["domains"]), selection, menus, READER_CPU)
    result = runner.result(job, output, runtime.wait(job), packet)
    return result | dict(selection=selection, proposal_cpu_seconds=round(
        sum(row["timing"]["cpu_seconds"] for row in rows.values()), 6))


def regression(runner, runtime):
    from na1790_panel import stable

    archived = PANEL / "DECISION_floor-en1.json"
    reference = read(archived)
    assert confirm_pushed(archived) == "59e39c1185fda103b8af7bbaa6ee8ffcde1f7dcb"
    assert reference["budget"] == READER_CPU
    packet = checked(reference["packet"])
    item = prepare("w4-1791-replay", packet, runtime)
    domain_spec = read(PANEL / "PANEL720_INPUTS.json")["inputs"]["floor-en1"]["domains"]
    verify(domain_spec, checked(item["domains"]))
    ledger = ROOT / "generated/sealw4na2_1791/solve/proposals-720.json"
    rows = read(ledger)["floor-en1"]
    result = read_case("w4-1791-replay", item, rows, runner, runtime)
    assert result["selection"] == reference["selection"]
    assert stable(read(checked(result["solver"]))) == stable(read(checked(reference["solver"])))
    verify(reference["witness"], checked(result["witness"]))
    return dict(archived=pin(archived), recorded_proposals=len(rows), selection_matches=True,
                root_matches=True, decision_without_timing_matches=True, key_matches=True,
                reader_cpu_seconds=result["reader_cpu_seconds"], root_cpu_seconds=item["root_timing"]["cpu_seconds"],
                result=result)


def build():
    source = WORK / "assets/ml1870-rank.cpp"
    binary = source.with_suffix(".dylib")
    source.write_text(build_rank_source((WORK / "assets/sound-rank.cpp").read_text()))
    run(["clang++", "-O3", "-std=c++17", "-dynamiclib", str(source), "-o", str(binary)],
        check=True, timeout=100, cwd=ROOT)
    return [pin(source), pin(binary)]


def soundness():
    from ctypes import byref, c_int
    import numpy as np
    from ml1870_data import control_source, draw, practice
    import wr1784_rule as rule
    import wt1694_solver

    source = control_source()
    model = practice({"control": source})
    tested, kinds = [], Counter()
    for index in range(20):
        assert remaining() > 0
        master = 1870000100 + index
        packet, key, detail = draw(model, source, master, 600)
        site_array = np.asarray(packet["sites"], dtype=np.intc)
        wt1694_solver.BINARY = WORK / "assets/rank.dylib"
        with install():
            bans = rule.ranking(packet)
            rank = wt1694_solver.NativeRanking().rank
            for x, row in enumerate(key["T"]):
                assert rule.row_legal(row, x, packet["sites"], 83, bans[x])
                weights = np.full((83, 83), 0.01)
                weights[np.arange(83), row] = 0.99
                output = np.zeros((1, 83), dtype=np.intc)
                reachable = c_int()
                size = rank(83, x, site_array, 27, weights, 1, 0, 0,
                            np.zeros(0, dtype=np.intc), output, byref(reachable))
                assert size == 1 and output[0].tolist() == row and reachable.value > 0
                kinds[sum(i != old for i, old in enumerate(row))] += 1
        tested.append(dict(seed=master, rows=27, layout=packet["sites"], attempts=detail["attempts"]))
    return dict(plants=len(tested), rows=sum(kinds.values()), moved_sites=dict(kinds), cases=tested,
                method="Check the intrinsic law and observed pair bans. Rank each planted row first with a planted-weight membership probe.",
                exact_formula=check_exact())


def stage1(runner, runtime):
    begin(1, 2400)
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    if not (OUT / "BUILD.json").exists():
        checkpoint("BUILD", status="PASS", narrowed_assets=build())
    if not (OUT / "W4_REGRESSION.json").exists():
        checkpoint("W4_REGRESSION", status="PASS", **regression(runner, runtime))
    if not (OUT / "SOUNDNESS.json").exists():
        checkpoint("SOUNDNESS", status="PASS", **soundness())
    tag = "l1249-full"
    packet = checked(read(OUT / "STAGE0.json")["control"]["packet"])
    item = prepare(tag, packet, runtime)
    rows = runner.proposals({tag: item}, tags=(tag,), state_name="ml1870-control-starts")[tag]
    decision = read_case(tag, item, rows, runner, runtime)
    assert decision["witness"] and decision["replay"]["messages"] == 9
    witness = read(checked(decision["witness"]))
    assert all(shape(row) for row in witness["T"])
    grades = dict(correct_letters=1027, legal_key=True, exact_nine_message_replay=True,
                  wrong_rows=sum(a != b for a, b in zip(witness["T"],
                      read(checked(read(OUT / "STAGE0.json")["control"]["answer"]))["T"], strict=True)))
    assert remaining() > 0
    checkpoint("STAGE1", status="PASS", full_control=decision, grade=grades,
               root_cpu_seconds=item["root_timing"]["cpu_seconds"], completed_starts=len(rows),
               soundness=pin(OUT / "SOUNDNESS.json"), regression=pin(OUT / "W4_REGRESSION.json"))


def stage1_cpu():
    stage = read(OUT / "STAGE1.json")
    replay = read(OUT / "W4_REGRESSION.json")
    proposal = read(OUT / "W4_PROPOSAL_REGRESSION.json") or {}
    return (stage["full_control"]["proposal_cpu_seconds"] + stage["full_control"]["reader_cpu_seconds"]
            + stage["root_cpu_seconds"] + replay["root_cpu_seconds"] + replay["reader_cpu_seconds"]
            + proposal.get("cpu_seconds", 0) + proposal.get("root_cpu_seconds", 0))


def regression_start(runner, runtime):
    from na1790_panel import stable
    from s83_1739_calibrate import check_work
    from wr1784_run import proposal_row

    prior = ROOT / "generated/sealw4na2_1791/solve/proposals-720.json"
    rows = read(prior)["floor-en1"]
    tag = "w4-1791-start18"
    packet = checked(read(PANEL / "DECISION_floor-en1.json")["packet"])
    item = prepare(tag, packet, runtime)
    prefix, domains = (checked(item[k]) for k in ("prefix", "domains"))
    output = WORK / "solve" / f"{tag}.json"
    base = tuple(checked(rows["17"][k]) for k in ("proposal", "soft"))
    timing = runtime.wait(runner.worker(tag, "proposal", None, (prefix, domains, output, 18, *base)))
    result = proposal_row(prefix, output, 18, timing)
    check_work(result | {"trace": pin(output.with_suffix(".trace.json"))},
               read(runtime.stock.frozen.SCHEDULE)["starts"])
    expected = read(checked(rows["18"]["proposal"]))
    actual = read(output)
    for field in ("T", "q", "rankings", "menu_counts", "prefix_hits"):
        assert actual[field] == expected[field], field
    assert result["hits"] == rows["18"]["hits"] and result["loss"] == rows["18"]["loss"]
    return dict(status="PASS", repeated_start=18, continuation_from_pinned_start=17,
                same_key_menu_hits_and_loss=True, cpu_seconds=timing["cpu_seconds"],
                root_cpu_seconds=item["root_timing"]["cpu_seconds"], result=result)


def freeze(runner, runtime):
    from ml1870_data import FRESH, PILOT, cuts, git_bytes, source_audit
    from sw1791_panel import publish

    begin(1, 2400)
    assert read(OUT / "STAGE1.json")["status"] == "PASS"
    protocol = OUT / "FREEZE.json"
    if protocol.exists():
        return confirm_pushed(protocol)
    if not (OUT / "W4_PROPOSAL_REGRESSION.json").exists():
        checkpoint("W4_PROPOSAL_REGRESSION", **regression_start(runner, runtime))
    sources = read(OUT / "SOURCES.json")
    assert set(sources["sources"]) == {*PILOT, *FRESH, "lower-en"}
    assert all(not paths for paths in sources["audit"]["matches"].values()), sources["audit"]
    git_bytes("fetch", "origin", "main")
    current = git_bytes("rev-parse", "origin/main").decode().strip()
    delta = source_audit(sources["sources"], current, since=sources["audit"]["revision"])
    assert all(not paths for paths in delta["matches"].values()), delta
    assert remaining() > 0
    frozen = read(OUT / "STAGE0.json")
    shift = frozen["ledger"]["shift"]
    code = [verify(spec) for spec in frozen["code"] + frozen["pipeline"]]
    code.extend(pin(p) for p in sorted((ROOT / "scripts").glob("ml1870_*.py")))
    inherited = read(PANEL / "FLOOR_PROTOCOL.json")
    checkpoint("FREEZE", status="FROZEN_BEFORE_PILOT_DRAWS", reader=frozen["frozen_reader"],
               code=code, generators=[pin(ROOT / p) for p in
                                     ("scripts/el1774_model.py", "scripts/nj1775_model.py",
                                      "scripts/lw1780_data.py", "scripts/ml1870_data.py")],
               assets=frozen["assets"] + read(OUT / "BUILD.json")["narrowed_assets"],
               framing=frozen["framing"], sources=pin(OUT / "SOURCES.json"), source_audit_delta=delta,
               baseline=pin(PANEL / "FLOOR_PROTOCOL.json"),
               arms=["l1249", "w4"], cards=83, supplied_sites=27,
               levels={n: cuts(n) for n in (1027, 600-shift, 480-shift, 360-shift, 240-shift)},
               pilot_tags=PILOT, fresh_tags=FRESH,
               proposal_inputs="The 1791 constant hidden suffix proposal packet and W4 root superset; no inferred hidden letters.",
               sole_arm_change="L1249 shape constraint in the top-128 rank order, finite repair rows and exact reader clauses.",
               starting_schedule=inherited["fixed_starts"], proposal_work=inherited["proposal_work"],
               selection=inherited["selection"], per_case_reader_cpu_seconds=READER_CPU,
               cpu_accounting=inherited["cpu_accounting"], workers=2, child_memory_gib=5,
               global_cpu_seconds=12000, pilot_awake_seconds=4800,
               exact_key="Legal for the arm, matches all supplied letters, independently re-encrypts every one of the nine messages. "
                         "Report original key equality and planted letter accuracy separately.",
               plant_draw="First natural-zero deck within 64 draws, using Eye-like opening scaffolding and a uniformly sampled non-adjacent bank.",
               shuffle="Shuffle ciphertext after supplied prefixes in each body, keep the opening, planted-window positions, glyph counts and no doubles. "
                       "Reuse the matched plant's proposer in each arm.",
               power_rule="L1249 at least 2/3 legal replay keys, strictly fewer wrong proposal rows on at least 2/3, and a keyless matched shuffle. "
                          "If both arms have at least 2/3 legal replay keys and keyless shuffles at the initial rung, repeat the paired pilot "
                          "on the same decks at the next 120-letter rung. A lower-rung paired miss stops the experiment.",
               keyless_rule="No key on a full reader allowance or an earlier proof of keylessness.",
               fresh_rule="Only after an applicable pilot pass. Four new bilingual cases at 120 fewer letters and one matched shuffle. "
                          "The panel bar is at least 3/4 legal replay keys and a keyless shuffle. "
                          "Then run one fresh deck 120 letters lower if budget remains.",
               seed_rule="Independent 128-bit draws after the freeze arrives at origin. Reuse seed/ciphertext on a lower pilot rung.",
               practice_only=True)
    paths = [protocol, *sorted((ROOT / "scripts").glob("ml1870_*.py")),
             *sorted(p for p in OUT.glob("*.json") if p != protocol)]
    publish("Freeze the paired L1249 move-menu practice test", paths)
    revision = confirm_pushed(protocol)
    checkpoint("FREEZE_PUSH", status="PUSHED_BEFORE_DRAW", commit=revision, prior_child_cpu_seconds=stage1_cpu())
    return revision


class WorkBudget:
    """Account for all owned search children across rungs and stop at the shared cap."""

    def __init__(self, runner, runtime):
        from ft1578_runtime import task_info

        self.path = OUT / "CHILD_CPU.jsonl"
        self.task_info = task_info
        self.spent = stage1_cpu()
        if self.path.exists():
            import json
            self.spent += sum(json.loads(line)["cpu_seconds"] for line in self.path.read_text().splitlines())
        self.running = {}
        self.cap = 12000
        self.stop_reason = None
        budget = self

        class Worker(runtime.BudgetWorker):
            def __init__(self, tag, *args):
                budget.check()
                self.tag = tag
                self.last = None
                super().__init__(tag, *args)
                budget.running[self.child.pid] = self

            def poll(self, stop=False):
                if self.last is not None:
                    return self.last
                reason = budget.reason()
                result = super().poll(stop or bool(reason))
                if result is None:
                    return None
                if reason and result["status"] == "SESSION_LIMIT":
                    result["stop_reason"] = reason
                self.last = result
                del budget.running[self.child.pid]
                budget.spent += result["cpu_seconds"]
                import json
                with budget.path.open("a") as stream:
                    stream.write(json.dumps(dict(tag=self.tag, **result), sort_keys=True) + "\n")
                return result

        def launch(tag, phase, cap, args, *, cpu_ceiling=None):
            return Worker(tag, phase, cap, args, cpu_ceiling)

        runner.worker = runtime.worker = launch

    def reason(self):
        if self.stop_reason:
            return self.stop_reason
        if remaining() <= 0:
            self.stop_reason = "stage awake limit"
        else:
            live = sum(self.task_info(pid)[1] or 0 for pid in self.running)
            if self.spent + live >= self.cap - 3:
                self.stop_reason = "shared 12000 CPU-second limit"
        return self.stop_reason

    def check(self):
        if reason := self.reason():
            raise TimeoutError(reason)


def saved_inputs(supplied, tags, shuffle_tag, stage):
    from secrets import randbits
    from ml1870_data import draw, practice, save_draw, shuffled

    label = f"{stage}_INPUTS_{supplied}"
    existing = read(OUT / f"{label}.json")
    if existing:
        return existing
    assert remaining() > 0
    sources = read(OUT / "SOURCES.json")["sources"]
    sources = {tag: sources[tag] for tag in tags}
    model = practice(sources)
    first = 600 - read(OUT / "STAGE0.json")["ledger"]["shift"]
    older = read(OUT / f"PILOT_INPUTS_{first}.json") if stage == "PILOT" and supplied < first else None
    seeds = older["seeds"] if older else {tag: randbits(128) for tag in
                                          (*tags, *((shuffle_tag,) if shuffle_tag else ()))}
    cases = {}
    for i, tag in enumerate(tags):
        packet, key, detail = draw(model, sources[tag], seeds[tag], supplied)
        cases[tag] = save_draw(f"{stage.lower()}-{supplied}-{tag}", packet, key) | {"draw": detail}
        if i == 0 and shuffle_tag:
            shuffled_packet, detail = shuffled(packet, supplied, seeds[shuffle_tag])
            cases[shuffle_tag] = save_draw(f"{stage.lower()}-{supplied}-{shuffle_tag}", shuffled_packet, None)
            cases[shuffle_tag].update(parent=tag, draw=detail)
        if older:
            assert read(checked(older["cases"][tag]["packet"]))["ciphertext"] == packet["ciphertext"]
            assert read(checked(older["cases"][tag]["answer"])) == key
    return checkpoint(label, status="OPENED_PRACTICE", supplied=supplied, seeds=seeds, cases=cases,
                      freeze_commit=confirm_pushed(OUT / "FREEZE.json"))


def prefix_compatible(packet, rows):
    """Independently check whether a reset permutation can explain every supplied letter."""
    n, sites = packet["n"], packet["sites"]
    names, positions = {}, {}
    for crib, cipher in zip(packet["crib"], packet["ciphertext"], strict=True):
        deck = list(range(n))
        for letter, glyph in zip(crib, cipher, strict=True):
            if letter is None:
                break
            position = deck[sites[letter]]
            if names.setdefault(position, glyph) != glyph or positions.setdefault(glyph, position) != position:
                return False
            deck = [deck[(old + 1) % n] for old in rows[letter]]
    return True


def proposal_grade(arm, packet, key, item, rows, runner):
    from wr1784_repair import fits, masks_for
    from wr1784_rule import bans, row_legal

    selection = runner.choose(rows.values())
    proposal = read(checked(selection["proposal"]))
    p = read(packet)
    root = read(checked(item["domains"]))
    n, a, sites = (p[field] for field in ("n", "a", "sites"))
    observed = bans(p["crib"], p["ciphertext"], a)
    supplied_uses = Counter(x for line in p["crib"]
                            for x, following in zip(line, line[1:]) if following is not None)
    assert all(row_legal(row, x, sites, n, observed[x]) for x, row in enumerate(proposal["T"]))
    available = set()
    for candidate in rows.values():
        rankings = read(checked(candidate["proposal"]))["rankings"]
        for x, menu in enumerate(rankings):
            if arm == "l1249":
                assert all(shape(row) for row in menu)
            if key["T"][x] in menu:
                available.add(x)
    wrong = []
    for x, row in enumerate(proposal["T"]):
        if row == key["T"][x]:
            continue
        replacement = key["T"].copy()
        replacement[x] = row
        wrong.append(dict(letter=x, narrowed_law=shape(row),
                          supplied_transition_uses=supplied_uses[x],
                          root_compatible=fits(row, masks_for(root, x, n), n),
                          prefix_compatible_with_other_planted_moves=prefix_compatible(p, replacement),
                          planted_row_in_any_ranked_menu=x in available))
    return dict(wrong_rows=len(wrong), wrong_row_details=wrong,
                prefix_feasible_with_selected_rows=prefix_compatible(p, proposal["T"]),
                correct_supplied_letters=selection["hits"], selected_start=selection["index"],
                selected_menu=pin(checked(selection["proposal"])), complete_starts=len(rows),
                proposal_cpu_seconds=round(sum(v["timing"]["cpu_seconds"] for v in rows.values()), 6))


def key_grade(arm, packet, result, truth):
    from lw1780_layout import physical

    key = read(checked(result["witness"])) if result["witness"] else None
    if key:
        assert arm == "w4" or all(shape(row) for row in key["T"])
        replay = physical(read(packet), key, frozen_law=False)
        assert replay["messages"] == 9 and replay["letters"] == 1027
    else:
        replay = None
    correct = (sum(x == y for left, right in zip(key["plaintext"], truth["plaintext"], strict=True)
                   for x, y in zip(left, right, strict=True)) if key and truth else None)
    return dict(exact_key=bool(replay), replay=replay, correct_letters=correct,
                exact_planted_plaintext=correct == 1027 if truth else None,
                original_key_identical=(key["q"] == truth["q"] and key["T"] == truth["T"]) if key and truth else None,
                reader_status=result["status"], reader_cpu_seconds=result["reader_cpu_seconds"],
                keyless_at_allowance=not key and (result["full_allowance"] or
                                                   result["status"] == "PROVED_KEYLESS"),
                method=result["method"], reader_receipt=result)


def run_rung(supplied, tags, shuffle_tag, arms, stage, runner, runtime, budget):
    from s83_1739_work import proposal_signature

    data = saved_inputs(supplied, tags, shuffle_tag, stage)
    label = f"{stage}_{supplied}"
    name = lambda tag: f"{stage.lower()}-{supplied}-{tag}"
    candidates = {f"{arm}-{name(tag)}": (arm, tag) for tag in tags for arm in arms}
    readers = {f"{arm}-{name(tag)}": (arm, tag)
               for tag in (*tags, *((shuffle_tag,) if shuffle_tag else ())) for arm in arms}
    inputs, problem, proposals, decisions = {}, None, {}, {}
    progress = f"ml1870-{label.lower()}-starts"
    try:
        for tag, item in data["cases"].items():
            budget.check()
            inputs[tag] = prepare(name(tag), checked(item["packet"]), runtime)
        if shuffle_tag:
            def signature(tag):
                item = inputs[tag]
                return proposal_signature(tuple(checked(item[k]) for k in ("prefix", "domains")))

            assert signature(shuffle_tag) == signature(tags[0])
        checkpoint(f"{label}_PREPARED", status="READY", inputs=inputs)
        proposals = runner.proposals({lab: inputs[tag] for lab, (_, tag) in candidates.items()},
                                     tags=tuple(candidates), state_name=progress)
    except (TimeoutError, RuntimeError, AssertionError) as error:
        problem = budget.stop_reason or repr(error)
        proposals = read(WORK / "solve" / f"{progress}.json") or {}
    for lab, (arm, tag) in candidates.items():
        rows = proposals.get(lab, {})
        entry = decisions[lab] = dict(arm=arm, case=tag, complete_starts=len(rows),
                                      proposal_cpu_seconds=round(sum(row["timing"]["cpu_seconds"]
                                                                   for row in rows.values()), 6))
        if len(rows) == len(runner.STARTS):
            packet = checked(inputs[tag]["packet"])
            truth = read(checked(data["cases"][tag]["answer"]))
            entry.update(proposal_grade(arm, packet, truth, inputs[tag], rows, runner))
    checkpoint(f"{label}_PROPOSALS", status="COMPLETE" if not problem else "INCOMPLETE",
               cases=decisions, problem=problem, total_child_cpu_seconds=budget.spent)

    def launch(lab):
        arm, tag = readers[lab]
        item = inputs[tag]
        origin = tags[0] if tag == shuffle_tag else tag
        rows = proposals[f"{arm}-{name(origin)}"]
        selection = runner.choose(rows.values())
        menus = [checked(rows[str(i)]["proposal"]) for i in runner.STARTS]
        packet = checked(item["packet"])
        return (*runner.reader_job(lab, packet, checked(item["domains"]), selection, menus, READER_CPU), packet)

    def collect(lab, job, args, timing):
        arm, tag = readers[lab]
        output, packet = args
        entry = decisions.setdefault(lab, dict(arm=arm, case=tag, proposal_cpu_seconds=0,
                                               complete_starts=len(runner.STARTS)))
        raw = read(output) or {}
        fallback = read(output.with_suffix(".fallback.json")) or {}
        terminal = any(row.get("status") in {"LEGAL_KEY", "PROVED_KEYLESS"} for row in (raw, fallback))
        if timing["status"] == "ERROR" or (timing["status"] == "SESSION_LIMIT" and not terminal):
            entry.update(reader_status=timing["status"], reader_cpu_seconds=timing["cpu_seconds"],
                         reader_stop=timing.get("stop_reason"), reader_timing=timing)
        else:
            result = runner.result(job, output, timing, packet)
            truth = None if tag == shuffle_tag else read(checked(data["cases"][tag]["answer"]))
            entry.update(key_grade(arm, packet, result, truth))
        checkpoint(f"DECISION_{lab}", status=entry["reader_status"], **entry)

    ready = [lab for lab, (arm, tag) in readers.items()
             if tag in inputs and len(proposals.get(f"{arm}-{name(tags[0] if tag == shuffle_tag else tag)}", {}))
             == len(runner.STARTS)]
    try:
        budget.check()
        runner.collect_parallel(ready, launch, collect)
    except (TimeoutError, RuntimeError, AssertionError) as error:
        problem = budget.stop_reason or repr(error)
    problem = problem or budget.stop_reason
    for lab, (arm, tag) in readers.items():
        decisions.setdefault(lab, dict(arm=arm, case=tag, proposal_cpu_seconds=0, complete_starts=0))
    by_arm = {}
    for arm in arms:
        plants = [decisions[f"{arm}-{name(tag)}"] for tag in tags]
        null = decisions.get(f"{arm}-{name(shuffle_tag)}", {}) if shuffle_tag else {}
        by_arm[arm] = dict(exact_keys=sum(row.get("exact_key", False) for row in plants),
                           exact_texts=sum(row.get("exact_planted_plaintext", False) for row in plants),
                           original_keys=sum(bool(row.get("original_key_identical")) for row in plants),
                           null_keyless=null.get("keyless_at_allowance"),
                           wrong_rows=[row.get("wrong_rows") for row in plants],
                           correct=[row.get("correct_letters") for row in plants],
                           reader_decisions=sum("exact_key" in row for row in plants))
    improvements = sum(isinstance(narrow, int) and isinstance(wide, int) and narrow < wide
                       for narrow, wide in zip(by_arm["l1249"]["wrong_rows"],
                                               by_arm.get("w4", {}).get("wrong_rows", [])))
    rung_cpu = sum(row["proposal_cpu_seconds"] + row.get("reader_cpu_seconds", 0)
                   for row in decisions.values())
    complete = all("exact_key" in row for row in decisions.values())
    return checkpoint(label, status="EVALUATED" if complete and not problem else "INCOMPLETE",
                      supplied=supplied, cases=decisions, arms=by_arm, improvements=improvements,
                      problem=problem, counted_propose_and_read_cpu_seconds=round(rung_cpu, 4),
                      total_child_cpu_seconds=round(budget.spent, 4))


def verify_freeze():
    protocol = OUT / "FREEZE.json"
    revision = confirm_pushed(protocol)
    if not (OUT / "FREEZE_PUSH.json").exists():
        checkpoint("FREEZE_PUSH", status="PUSHED_BEFORE_DRAW", commit=revision,
                   prior_child_cpu_seconds=stage1_cpu())
    frozen = read(protocol)
    for spec in frozen["code"] + frozen["assets"] + [frozen["sources"], frozen["framing"]]:
        verify(spec)
    return frozen


def passed(result, arm, count):
    data = result["arms"][arm]
    return data["exact_keys"] >= count and data["null_keyless"] is True


def stage2(runner, runtime):
    from ml1870_data import PILOT

    begin(2, 4800)
    verify_freeze()
    budget = WorkBudget(runner, runtime)
    shift = read(OUT / "STAGE0.json")["ledger"]["shift"]
    first = 600 - shift
    rungs = {}
    for supplied in (first, first - 120):
        result = read(OUT / f"PILOT_{supplied}.json")
        if not result:
            result = run_rung(supplied, PILOT, "shuffle", ("l1249", "w4"), "PILOT", runner, runtime, budget)
        rungs[supplied] = pin(OUT / f"PILOT_{supplied}.json")
        passed_both = passed(result, "l1249", 2) and passed(result, "w4", 2)
        if supplied == first and passed_both and not result["problem"] and not budget.reason():
            continue
        passed_bar = (result["status"] == "EVALUATED" and passed(result, "l1249", 2)
                      and result["improvements"] >= 2)
        if supplied == first and passed_both:
            passed_bar = False  # The required separation rung was unavailable.
        assessment = "PASS" if passed_bar else "LIMIT" if result["problem"] or budget.stop_reason else "MISS"
        checkpoint("STAGE2", status=assessment, lowest_pass=supplied if passed_bar else None,
                   rungs=rungs, separation_bar=passed_bar, blocker=result["problem"] or budget.stop_reason,
                   total_child_cpu_seconds=round(budget.spent, 4))
        return


def stage3(runner, runtime):
    from ml1870_data import FRESH

    pilot = read(OUT / "STAGE2.json")
    if pilot["status"] != "PASS":
        checkpoint("STAGE3", status="WITHHELD_BY_PILOT", pilot=pilot["status"], lowest_pass=None)
        return
    begin(3, 12600)
    verify_freeze()
    budget = WorkBudget(runner, runtime)
    supplied = pilot["lowest_pass"] - 120
    result = run_rung(supplied, FRESH, "shuffle", ("l1249",), "FRESH", runner, runtime, budget)
    qualifies = passed(result, "l1249", 3)
    lower = None
    if result["status"] == "EVALUATED" and not budget.reason():
        lower = run_rung(supplied - 120, ("lower-en",), None, ("l1249",),
                         "FRESH", runner, runtime, budget)
    checkpoint("STAGE3", status="PASS" if qualifies else "LIMIT" if result["problem"] else "MISS",
               lowest_pass=supplied if qualifies else pilot["lowest_pass"],
               panel=pin(OUT / f"FRESH_{supplied}.json"), blocker=result["problem"] or budget.stop_reason,
               lower=pin(OUT / f"FRESH_{supplied-120}.json") if lower else None,
               lower_exact_keys=lower["arms"]["l1249"]["exact_keys"] if lower else None,
               total_child_cpu_seconds=round(budget.spent, 4))


def replay(runner, runtime):
    """Regenerate the opened packets in memory and re-check saved witnesses."""
    import json
    from hashlib import sha256
    from ml1870_data import draw, practice, shuffled
    from lw1780_layout import physical

    protocol = verify_freeze()
    sources = read(checked(protocol["sources"]))["sources"]
    model = practice(sources)
    regenerated = certified = 0

    def compare(value, spec):
        encoded = (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()
        assert len(encoded) == spec["bytes"] and sha256(encoded).hexdigest() == spec["sha256"], spec["path"]

    for receipt in sorted([*OUT.glob("PILOT_INPUTS_*.json"), *OUT.glob("FRESH_INPUTS_*.json")]):
        info, packets = read(receipt), {}
        supplied = info["supplied"]
        cases, seeds = info["cases"], info["seeds"]
        for tag, case in cases.items():
            if "parent" not in case:
                packet, answer, _ = draw(model, sources[tag], seeds[tag], supplied)
                compare(answer, case["answer"])
                compare(packet, case["packet"])
                packets[tag] = packet
        for tag, case in cases.items():
            if "parent" in case:
                packet, _ = shuffled(packets[case["parent"]], supplied, seeds[tag])
                compare(packet, case["packet"])
                packets[tag] = packet
        regenerated += len(packets)
        prefix = receipt.stem.split("_")[0].lower()
        for tag, packet in packets.items():
            for arm in protocol["arms"]:
                decision = read(OUT / f"DECISION_{arm}-{prefix}-{supplied}-{tag}.json") or {}
                witness = decision.get("reader_receipt", {}).get("witness")
                if witness:
                    result = physical(packet, read(checked(witness)), frozen_law=False)
                    assert result["messages"] == 9 and result["letters"] == 1027
                    certified += 1
    print(json.dumps(dict(regenerated_packets=regenerated, independently_replayed_keys=certified)))
