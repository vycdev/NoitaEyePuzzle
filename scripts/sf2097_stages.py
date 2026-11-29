"""Synthetic step 2097 stages and their decision checkpoints."""
from itertools import pairwise
from unittest.mock import patch

import cs2093_run as archive
from cs2093_census import groups
from cs2093_pilot import evaluate
from ft1578_runtime import ROOT, awake, free_disk, pin, read, verify, write
from sf2097_oracle import audit
from sf2097_run import BASE_CAP, BUILD, OUT, RESERVE, START, WORK, baseline_specs, begin, checkpoint, time_left

previous = archive.previous


def correctness():
    cutoff = read(START)["start_awake"] + 1800
    free_disk()

    def check():
        if awake() >= cutoff:
            raise TimeoutError("The 30-minute intake and correctness limit elapsed")

    check()
    repeat = ROOT / "notes/SIZEREFUTE_20261128.md"
    ledger = (ROOT / "notes/IDEAS.md").read_text()
    research_map = (ROOT / "data/research-map.json").read_text()
    assert "2010 size-blind refutation" in ledger and "cribshortlist-2093-two-tier" in research_map
    checkpoint("REPEAT_CHECK", status="RELATED_NOT_EXACT", precedent=pin(repeat),
               difference="Step 2010 used the predecessor at 36 cells, 2–35 moved cards and a 20-CPU-second cap.",
               searched=["notes/IDEAS.md", "data/research-map.json"])
    checkpoint("ORACLE", **audit(check))
    from cd2089_banks import GEOMETRY, tree_ok
    from wl2011_cases import source_parts

    plan = read(previous.OUT / "PILOT_PLAN.json")
    geometry = read(GEOMETRY)
    root = "2097-known-key-v1"
    with patch.object(previous, "check", check):
        plain, source = previous.draw_plain(plan["books"]["intake"], root, "known", geometry,
                                            source_parts(geometry))
        key, glyphs, draws = previous.draw_cipher(plain, root, "known", 11)
    assert sum(i != p for i, p in enumerate(key["row"])) == 11
    assert tree_ok(plain, geometry) and tree_ok(glyphs, geometry)
    assert all(a != b for body in glyphs for a, b in pairwise(body))
    path = WORK / "known_key_roundtrip.json"
    write(path, dict(root=root, source=source, move_draws=draws, key=key, plaintext=plain, ciphertext=glyphs))
    check()
    assert read(OUT / "STAGE0_REPLAY.json")["status"] == "PASS"
    checkpoint("STAGE0", status="PASS", known_key=pin(path), oracle=pin(OUT / "ORACLE.json"),
               replay=pin(OUT / "STAGE0_REPLAY.json"), move_size=11, round_trip_bodies=9,
               equal_adjacent_glyphs=0, glyphs=1027,
               fixed_reader="Unmodified js2005-v1. Its packet already carries an integer width.")


def baseline():
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    begin("BASELINE")
    configs = baseline_specs()
    tree_groups = groups(read(archive.GEOMETRY))
    inputs = {}
    input_dir = WORK / "baseline_packets"
    input_dir.mkdir(exist_ok=True)
    from dr2012_model import replay

    for sheet, spec in configs.items():
        case = read(ROOT / verify(spec["input"])["path"])
        truth = read(previous.WORK / "pilot_answers" / f"{sheet}.json")
        size = spec["planted_width"]
        assert sum(i != p for i, p in enumerate(truth["key"]["row"])) == size
        assert replay(truth["key"], truth["plaintext"], case["ciphertext"]) == previous.LENGTHS
        assert previous.pattern(truth["plaintext"]) == case["pattern"]
        path = input_dir / f"{sheet}.json"
        write(path, dict(case, width=size))
        inputs[sheet] = pin(path)

    def grade(sheet, path, row):
        return evaluate(dict(configs[sheet], size=configs[sheet]["planted_width"], detail={}), path, row, tree_groups)

    with patch.multiple(archive, WORK=WORK, BUILD=BUILD, worker_limit=lambda: 1):
        with patch("cs2093_pilot.OLD_WORK", previous.WORK):
            for sheet, spec in inputs.items():
                directory = WORK / "baseline" / sheet
                path, receipt = directory / "input.json", directory / "receipt.json"
                if not receipt.exists() and (read(directory / "status.json") or {}).get("status") == "KEY":
                    first = read(directory / "first_key_cpu.json")
                    assert first is not None and first <= BASE_CAP
                    verify(spec, path)
                    row = previous.grade(path, BASE_CAP, first, 0, None)
                    assert row["key"]
                    row = grade(sheet, path, row)
                    row.update(tag=sheet, cpu_s=first, cap_cpu_s=BASE_CAP, code=None, input=pin(path),
                               cpu_basis="Worker process CPU at first key. Reaped total unavailable "
                                         "after the controller stopped during grading.",
                               recovery="Recovered completed solver output after adding missing empty edit metadata.")
                    write(receipt, row)
            rows = archive.screen("baseline", inputs, BASE_CAP, awake() + time_left() - RESERVE, grade=grade)
    reads = sum(row["read"] for row in rows.values())
    complete = len(rows) == len(inputs) and all(row["status"] in {"KEY", "KEYLESS", "CAPPED"}
                                                for row in rows.values())
    checkpoint("BASELINE", status=("PASS" if reads else "STOP") if complete else "INCOMPLETE",
               reads=reads, attempted=len(rows), planned=len(inputs), cpu_s=sum(r["cpu_s"] for r in rows.values()),
               cap_cpu_s=BASE_CAP, cases=list(rows.values()))


def profile():
    from collections import Counter
    from secrets import token_hex
    from statistics import median

    from cd2089_banks import digest
    from sf2097_cases import (DEV_BOOKS, DEV_FALLBACKS, DRAW_RULE, HOLDOUT_PINS, SOURCE_TRIES,
                              books, check, draw, draw_sizes, packet_at)
    from sf2097_run import PORTFOLIO_CAP, SCREEN_CAP, SIZES
    from sf2097_search import TERMINAL, screen, solve

    assert read(OUT / "BASELINE.json")["status"] == "PASS"
    begin("STAGE1")
    stage = WORK / "profile"
    stage.mkdir(exist_ok=True)
    plan_path = OUT / "PROFILE_PLAN.json"
    plan = read(plan_path)
    if plan is None:
        book_pins = books(DEV_BOOKS)
        plan = dict(status="FROZEN_BEFORE_DRAWS", root=token_hex(16), draw_rule=DRAW_RULE,
                    books=book_pins, holdout_sources=[pin(ROOT / path) for path in HOLDOUT_PINS],
                    previous_sheets={label: row["input"] for label, row in baseline_specs().items()},
                    range=list(SIZES), screen_cap=SCREEN_CAP,
                    wrong_bank="First 20 archived recorded-bank cribs in saved step 2089 order "
                               "for each of EN1 and EN2, excluding any true crib.",
                    soundness="Zero true sizes proved keyless.", survivor_median_max=4,
                    wrong_bank_min_refuted=36, wrong_bank_count=40,
                    portfolio_order="Ascending numerical sizes per round, skipping proved keyless arms.",
                    portfolio_slice="Resume durable rounds using mr1995-v1. Restart a capped arm "
                                    "with 60, 120, 240, 480, ... CPU seconds before clipping to "
                                    "the remaining case budget. Keep all nine arms if price fails.",
                    portfolio_cap=PORTFOLIO_CAP, dev_order=list(DEV_BOOKS),
                    control_order=["full-shuffle", "tree-shuffle", "near"], stop_after_true_misses=2)
        write(plan_path, plan)
    if "source_fallbacks" not in plan:
        original = OUT / "PROFILE_PLAN_INITIAL.json"
        if not original.exists():
            write(original, plan)
        plan.update(initial=pin(original), source_fallbacks=books(DEV_FALLBACKS),
                    source_retries=SOURCE_TRIES,
                    correction="D2's initial 96 attempts on book 79524 exhausted lexical generation "
                               "before any solver call. Keep the original size draw and packet seeds. "
                               "Try eight source roots per book, then the two ordered same-language "
                               "fallback books for that label. This uses generation feasibility alone.")
        write(plan_path, plan)
    sizes = {label: row["planted_width"] for label, row in baseline_specs().items()}
    sizes.update(draw_sizes(plan["root"], plan["dev_order"]))
    packets = dict(plan["previous_sheets"])
    for label in plan["dev_order"]:
        check()
        answer_path = stage / f"{label}-answer.json"
        answer = read(answer_path)
        if answer is None:
            backups = [book for name, book in plan["source_fallbacks"].items() if name.startswith(label)]
            answer = draw(plan["root"], label, plan["books"][label], sizes[label], backups)
            write(answer_path, answer)
        assert answer["size"] == sizes[label]
        packets[label] = packet_at(stage / f"{label}-input.json", answer["glyphs"],
                                   previous.pattern(answer["plaintext"]))

    _, manifest, journal = archive.archived()
    selected = {}
    for label in plan["previous_sheets"]:
        case = read(ROOT / verify(packets[label])["path"])
        truth_hash = digest(case["pattern"])
        labels = manifest["labels"]
        allowed = [row["tag"] for row in journal if (item := labels[row["tag"]])["sheet"] == label
                   and item["kind"] == "bank" and item["target"] == "plant"
                   and item["pattern_sha256"] != truth_hash]
        assert len(allowed) == len(set(allowed)) == 20
        selected[label] = {tag: manifest["packets"][tag] for tag in allowed}
    selection = stage / "inputs.json"
    if selection.exists():
        assert read(selection) == dict(sizes=sizes, true=packets, wrong=selected)
    else:
        write(selection, dict(sizes=sizes, true=packets, wrong=selected))

    exact = {}
    for label, packet in packets.items():
        if time_left() <= RESERVE:
            break
        rows = screen(stage / "exact" / label, packet)
        survivors = [k for k, row in rows.items() if row["status"] != "KEYLESS"]
        exact[label] = dict(planted_size=sizes[label], surviving=survivors, sizes=rows,
                            true_status=rows.get(sizes[label], {}).get("status"))
        checkpoint("PROFILE_PROGRESS", status="RUNNING", exact=exact)

    range_runs = {}
    for label, bank in selected.items():
        for tag, case in bank.items():
            if time_left() <= RESERVE:
                break
            range_runs[tag] = dict(sheet=label, **solve(stage / "range" / label / tag,
                                                        case, [8, 16], SCREEN_CAP))
    fixed_rows = [row for entry in exact.values() for row in entry["sizes"].values()]
    complete = len(fixed_rows) == 54 and len(range_runs) == 40 and all(
        row["status"] in TERMINAL for row in [*fixed_rows, *range_runs.values()])
    true_refuted = sum(row["true_status"] == "KEYLESS" for row in exact.values())
    price = median(len(row["surviving"]) for row in exact.values()) if len(fixed_rows) == 54 else None
    refuted = sum(row["status"] == "KEYLESS" for row in range_runs.values())
    checkpoint("STAGE1", status=("STOP" if true_refuted else "PASS") if complete else "INCOMPLETE",
               plan=pin(plan_path), inputs=pin(selection), exact=exact, exact_counts=Counter(
                   r["status"] for r in fixed_rows), median_surviving=price,
               true_refuted=true_refuted, true_examined=sum(row["true_status"] in TERMINAL for row in exact.values()),
               price_pass=price is not None and price <= 4, range_runs=range_runs,
               range_counts=Counter(r["status"] for r in range_runs.values()),
               wrong_bank_refuted=refuted, filter_pass=refuted >= 36,
               cpu_s=sum(row["cpu_s"] for row in [*fixed_rows, *range_runs.values()]))


def portfolio():
    from sf2097_cases import packet_at, practice_controls
    from sf2097_search import TERMINAL, portfolio as race, score, screen

    profile = read(OUT / "STAGE1.json")
    assert profile["status"] == "PASS"
    plan = read(ROOT / verify(profile["plan"])["path"])
    selection = read(ROOT / verify(profile["inputs"])["path"])
    begin("STAGE2")
    portfolio_plan = OUT / "PORTFOLIO_PLAN.json"
    frozen = dict(
        profile=pin(OUT / "STAGE1.json"), dev_order=plan["dev_order"],
        ascending_sizes=True, use_refutation=profile["price_pass"],
        orders="Ascending fixed sizes in each round. Start with surviving sizes if the price rule "
               "passes, otherwise start with all nine. Drop proved-keyless arms from further rounds.",
        budget="2,400 CPU seconds including the recorded screening CPU. Reserve one second for "
               "CPU-limit delivery and debit actual CPU for each call.",
        slices="mr1995-v1 durable round order. Cold-start each capped arm at 60, 120, 240, "
               "480 and successively doubled CPU ceilings until clipped by the total cap.",
        stop="Choose the first key that re-encrypts all bodies. Stop after two failed true cribs.",
        conditional_controls=plan["control_order"],
        scoring="At least three of four true reads, each >=1007/1027 with a legal nine-body replay. "
                "Any shuffle key or a near-miss key below the read threshold fails the pilot.",
        sources=[pin(ROOT / "scripts" / name) for name in
                 ("sf2097_stages.py", "sf2097_cases.py", "sf2097_search.py", "wf1995_portfolio.py")],
    )
    if portfolio_plan.exists():
        assert frozen == read(portfolio_plan)
    else:
        write(portfolio_plan, frozen)
    stage = WORK / "portfolio"
    packets = selection["true"]
    answers = {label: read(WORK / "profile" / f"{label}-answer.json") for label in plan["dev_order"]}
    true = {}
    for label, truth in answers.items():
        if sum(row["status"] in TERMINAL and not row["read"] for row in true.values()) >= 2:
            break
        if time_left() <= RESERVE:
            break
        size_rows = {int(k): row for k, row in profile["exact"][label]["sizes"].items()}
        row = score(race(stage / label, packets[label], size_rows, profile["price_pass"]), truth)
        row.update(planted_size=truth["size"], wrong_size_cpu_s=round(sum(
            cpu for m, cpu in row["spent_by_size"].items() if int(m) != truth["size"]), 6),
            carried_screen_cpu_s=row["screen_cpu_s"])
        true[label] = row
        checkpoint("PORTFOLIO_PROGRESS", status="RUNNING", true=true)
    reads = sum(row["read"] for row in true.values())
    misses = sum(row["status"] in TERMINAL and not row["read"] for row in true.values())
    controls = {}
    if len(true) == 4 and reads >= 3:
        for label, (glyphs, opening, truth, details) in practice_controls(plan["root"], answers).items():
            if time_left() <= RESERVE:
                break
            packet = packet_at(stage / label / "packet.json", glyphs, opening)
            initial = screen(stage / label / "screen", packet, stop_on_key=True)
            bounded = len(initial) == 9 or any(row["status"] == "KEY" for row in initial.values())
            if not bounded or any(row["status"] not in TERMINAL for row in initial.values()):
                controls[label] = dict(status="AWAKE_LIMIT", cpu_s=sum(row["cpu_s"] for row in initial.values()),
                                       inadmissible_key=False)
                break
            row = race(stage / label, packet, initial, profile["price_pass"])
            tree_groups = groups(read(archive.GEOMETRY))
            edited = [tree_groups[g] for g, *_ in details.get("tree_cell_edits", [])]
            score(row, truth, edited)
            row["inadmissible_key"] = bool(row["key"]) and (truth is None or not row["read"])
            controls[label] = row
            checkpoint("PORTFOLIO_PROGRESS", status="RUNNING", true=true, controls=controls)
    measured = sum(row["cpu_s"] for row in [*true.values(), *controls.values()])
    carried = sum(row["carried_screen_cpu_s"] for row in true.values())
    if misses >= 2 or any(row["inadmissible_key"] for row in controls.values()):
        status = "FAIL"
    elif reads >= 3 and len(controls) == 3 and all(row["status"] in TERMINAL for row in controls.values()):
        status = "PASS"
    else:
        status = "INCOMPLETE"
    checkpoint("STAGE2", status=status, plan=pin(portfolio_plan), planned=4, reads=reads, misses=misses,
               true=true, controls=controls, got_help_from_refutation=profile["price_pass"],
               cpu_s=measured, new_cpu_s=round(measured-carried, 6), carried_cpu_s=round(carried, 6))


def freeze():
    from sf2097_gate import freeze_gate

    freeze_gate()


def p31():
    from sf2097_gate import run_gate

    run_gate()
