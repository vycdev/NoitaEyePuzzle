"""LAZY43 practice stages and independent certificate grading."""
from dataclasses import replace
from importlib.metadata import version
from itertools import permutations, product
from pathlib import Path
import sys

import cq1429_run as grades
from lz1435_runtime import (
    CQ, GIB, OUT, PYTHON, RESERVE, WORK, awake, boundary, checkpoint, child, configure, git, need,
    publish, remaining,
)
from nm1399_run import decrypt, encrypt, legal_row, physical
from sc1409_replay_io import Case, native_input, parse, pin, read, verify, write

REF = Path("generated/cq1429")
TOOL = Path("scripts/lz1435_solver.py")
grades.asset = lambda language, stem: REF / "assets" / f"{stem}_{language}.bin"
PLAN = CQ / "PILOT_FREEZE.json"
STOCK = CQ / "STAGE0.json"
FROZEN_1420 = Path("results/clauselean_1420_20261118/FREEZE.json")
POOL_LIMIT = 50
BASELINE_CLAUSES = 58_636_358
MIN_CORRECT = 1007


def checked(item):
    return Path(verify(item)["path"])


def run(tag, spec, cap, limit, *, stock=False, mode="demand"):
    output = WORK / "outputs" / f"{tag}.json"
    source = checked(spec["input"])
    if stock:
        engine = REF / "stock/cn1420_pool.py"
        command = [PYTHON, "-B", engine, "solve", "B", source, checked(spec["root"]),
                   output, str(awake() + cap - .7), limit, str(awake()), "adaptive"]
    else:
        command = [PYTHON, "-B", TOOL, "solve", source, output, cap - .7, limit, mode]
        if spec.get("root"):
            command.append(checked(spec["root"]))
    timing_path = output.with_suffix(".timing.json")
    timing = read(timing_path) if timing_path.exists() else child(tag, command, cap)
    need(timing["returncode"] == 0 or timing["watchdog"],
         f"{tag}: solver error, see {timing['log']['path']}")
    return dict(output=pin(output) if output.exists() else None, timing=timing, cap=cap)


def control(stage, specs, answer, *, stock):
    result = {}
    for name in ("true", "wrong"):
        spec = specs[name] if stock else {k: v for k, v in specs[name].items() if k != "root"}
        sealed = run(f"{stage}_{name}", spec, 300, 1, stock=stock)
        score = grades.grade_pool(spec, sealed, answer if name == "true" else None)
        result[name] = dict(sealed=sealed, grade=score)
        if name == "true":
            need(score["pool"] == 1 and score["best_correct"]["correct"] == 1027,
                 "supplied-key control differs")
        else:
            need(score["pool"] == 0 and score["solver"].get("status") in {"UNSAT", "UNSAT_ROOT"},
                 "wrong-row control differs")
        checkpoint(f"{stage}_{name.upper()}", **result[name])
    return result


def stage0():
    boundary("STAGE0_START")
    historical = read(STOCK)
    plan = read(PLAN)
    freeze = read(FROZEN_1420)
    need(version("python-sat") == freeze["pysat"] and sys.version.split()[0] == freeze["python"],
         "pinned solver runtime differs")
    for item in historical["sources"] + freeze["source_pins"]:
        verify(item)
    spec = historical["input"]
    sealed = run("stock_pin", spec, 710, 1, stock=True)
    grade = grades.grade_pool(spec, sealed, historical["answer"])
    digest = historical["expected_prefix"][0]
    need(grade["pool"] == 1 and grade["best_correct"]["correct"] == 1027 and
         grade["best_correct"]["text_sha256"] == digest and
         grade["solver"]["initial_cnf"] == historical["scored"]["solver"]["initial_cnf"],
         "reproduced stock certificate or formula differs")
    checkpoint("STAGE0_PIN", sealed=sealed, grade=grade, expected_digest=digest)
    result = control("STAGE0_CONTROL", plan["controls"], plan["panel"]["1315001_90"]["answer"], stock=True)
    checkpoint("STAGE0", status="PASS", stock_pin=pin(OUT / "STAGE0_PIN.json"),
               control_receipts={k: pin(OUT / f"STAGE0_CONTROL_{k.upper()}.json") for k in result})
    boundary("STAGE0_END")


def spec_for(tag, case, language="en"):
    path = WORK / "inputs" / f"{tag}.txt"
    native_input(case, path, 90)
    need(parse(path) == case, "practice input changed during serialization")
    return dict(input=pin(path), language=language)


def signature(key):
    return tuple(key["q"]), tuple(tuple(row) for row in key["T"])


def brute(case):
    deck = tuple(range(case.n))
    domains = [[case.moves[x]] if x in case.moves else
               [row for row in permutations(deck) if legal_row(row, case.n, case.readers, x)]
               for x in range(case.a)]
    names = dict(case.names)
    known = case.crib
    for cipher, crib in zip(case.ciphertext, known, strict=True):
        if crib[0] is not None:
            site = case.readers[crib[0]]
            if site in names and names[site] != cipher[0]:
                return set(), set()
            names[site] = cipher[0]
    keys, texts = set(), set()
    for q in permutations(deck):
        if any(q[site] != glyph for site, glyph in names.items()):
            continue
        for rows in product(*domains):
            try:
                text = decrypt(case.packet(), q, rows)
            except KeyError:
                continue
            if any(k is not None and k != x for cr, line in zip(known, text, strict=True)
                   for k, x in zip(cr, line, strict=True)):
                continue
            key = dict(q=list(q), T=list(map(list, rows)))
            physical(case.packet(), key, text, case.names, case.moves)
            keys.add(signature(key))
            texts.add(tuple(map(tuple, text)))
    return keys, texts


def check_toys():
    old = read(STOCK)["toy"]["spec"]
    historical = parse(checked(old["input"]))
    # A second seven-card case has three readers, with both a directed
    # triangle and a pair of swaps in its generating key.
    rows = [list(range(7)), [2, 1, 3, 0, 4, 5, 6], [1, 0, 2, 5, 4, 3, 6]]
    q = [3, 6, 1, 0, 2, 5, 4]
    texts = [[0, 1, 0, 2, 1, 2, 0, 1, 1, 2], [2, 0, 1, 0, 2, 1, 1, 0, 2, 1],
             [1, 2, 0, 1, 1, 0, 0, 2, 1, 1]]
    crib = [line[:6] + [None] * 4 for line in texts]
    toy = Case(7, 3, {p: q[p] for p in (0, 1, 2, 3, 4, 5)}, {},
               [], crib, "-", "-")
    toy.ciphertext = encrypt(toy.packet(), q, rows, texts)
    physical(toy.packet(), dict(q=q, T=rows), texts, toy.names, toy.moves)
    results = []
    for index, case in enumerate((historical, toy)):
        tag = f"toy_{index}"
        oracle_path = WORK / "outputs" / f"{tag}_oracle.json"
        timing = child(f"{tag}_oracle", [PYTHON, "-B", "scripts/lz1435_run.py", "brute",
                                        spec_for(tag, case)["input"]["path"], oracle_path], 120)
        need(timing["returncode"] == 0, "toy brute force did not complete")
        expected = read(oracle_path)
        spec = spec_for(tag, case)
        for mode in ("keys", "full", "demand"):
            sealed = run(f"{tag}_{mode}", spec, 90, 0, mode=mode)
            raw = read(checked(sealed["output"]))
            obtained = []
            for cert in raw["certificates"]:
                grades.validate(case, cert)
                obtained.append(cert["witness"])
            plaintexts = sorted({tuple(map(tuple, key["plaintext"])) for key in obtained})
            need(raw["status"] == "EXHAUSTED" and expected["texts"] and
                 expected["texts"] == read_lists(plaintexts), f"{tag}: {mode} text set differs")
            if mode == "keys":
                need(expected["keys"] == read_lists(sorted(signature(key) for key in obtained)),
                     f"{tag}: exact key set differs")
            results.append(dict(toy=tag, mode=mode, distinct_texts=len(plaintexts),
                                compatible_keys=len(expected["keys"]), oracle=pin(oracle_path),
                                oracle_timing=timing, lazy_rounds=raw["lazy_rounds"], sealed=sealed))
    return results


def read_lists(value):
    return [read_lists(v) for v in value] if isinstance(value, tuple | list) else value


def history90(historical):
    case = parse(checked(historical["input"]["input"]))
    key = read(checked(historical["answer"]))
    lengths = read(PLAN)["panel"]["1315001_90"]["known_lengths"]
    crib = [line[:n] + [None] * (len(line)-n)
            for line, n in zip(key["plaintext"], lengths, strict=True)]
    spec = spec_for("history90", replace(case, crib=crib))
    prefix = replace(case, ciphertext=[line[:n] for line, n in zip(case.ciphertext, lengths, strict=True)],
                     crib=[line[:n] for line, n in zip(crib, lengths, strict=True)])
    source = spec_for("history90_root", prefix)["input"]["path"]
    root = WORK / "inputs/history90.root.json"
    timing = child("history90_root", [REF / "stock/root_export", source, root, "root"], 120)
    need(timing["returncode"] == 0 and read(root)["status"] == "ROOT_COMPLETE", "29-card root failed")
    return dict(spec, root=pin(root), root_timing=timing)


def result(tag, spec, cap, mode, *, limit=POOL_LIMIT):
    sealed = run(tag, spec, cap, limit, mode=mode)
    return record_result(tag, spec, sealed)


def record_result(tag, spec, sealed):
    raw = read(checked(sealed["output"])) if sealed["output"] else {}
    grade = grades.grade_pool(spec, sealed, spec.get("answer"))
    first = next(iter(grade["certificate_grades"]), None)
    return checkpoint(tag.upper(), sealed=sealed, status=sealed["timing"]["watchdog"] or raw.get("status"),
                      known=sum(x is not None for m in parse(checked(spec["input"])).crib for x in m),
                      initial=raw.get("initial_cnf"), current=raw.get("current_cnf"),
                      build_seconds=raw.get("build_and_root_seconds"), families=raw.get("families"),
                      peak_rss_bytes=sealed["timing"]["peak_rss_bytes"], lazy_rounds=raw.get("lazy_rounds"),
                      complete_models=raw.get("complete_sat_models"), first=first, **grade)


def compare29():
    historical = read(STOCK)
    original = dict(historical["input"], answer=historical["answer"])
    digest = historical["expected_prefix"][0]
    attempts = []
    for reveal, spec in (("375", lambda: original), ("90", lambda: history90(historical))):
        packet = dict(spec(), answer=original["answer"])
        matches = []
        for mode in ("demand", "full"):
            tag = f"history{reveal}_{mode}"
            row = result(tag, packet, 210 if reveal == "375" else 480, mode, limit=20)
            attempts.append(pin(OUT / f"{tag.upper()}.json"))
            if row["first"] and any(cert["text_sha256"] == digest and cert["eligible"]
                                    for cert in row["certificate_grades"]):
                matches.append((mode, row))
            boundary(f"{tag.upper()}_END")
        if matches:
            # Keep demand if both replay the pinned plant. This avoids building
            # unseen suffix clauses until search or text blocking uses them.
            mode, row = matches[0]
            return dict(mode=mode, reveal=reveal, first=row["first"], attempts=attempts,
                        historical_digest=digest)
    return dict(mode=None, attempts=attempts, historical_digest=digest)


def freeze(panel, choice):
    for spec in panel.values():
        checked(spec["input"])
        checked(spec["source_packet"])
        checked(spec["root"])
    root_reference = read(STOCK)["root_binary"]
    checked(root_reference)
    data = checkpoint(
        "FREEZE", status="FROZEN_BEFORE_43_CARD_UNKNOWN_NAMES", selected_mode=choice["mode"],
        encoding="Canonical zero, three or four active endpoints; one shared row per letter; "
                 "guarded glyph-bit transport and anchored intervals; pinned sound root masks.",
        code=[pin(f"scripts/lz1435_{name}.py") for name in ("solver", "runtime", "run")],
        selector_code=[pin(f"scripts/{name}.py") for name in
                       ("cq1429_run", "mc1383_run", "bp1400_run", "gd1404_guard", "tq1283_common")],
        selector_freeze=pin(FROZEN_1420), selector="C1 uses R2, then guarded R0, in the packet language.",
        selector_asset_pins=read(FROZEN_1420)["scoring"]["assets"],
        stage0=pin(OUT / "STAGE0.json"), exactness=pin(OUT / "EXACTNESS.json"),
        chosen_29=choice, panel=panel, pilot="1315001_90", baseline_clauses=BASELINE_CLAUSES,
        max_initial_plus_added_clauses=BASELINE_CLAUSES//10, max_admission_peak_bytes=3*GIB,
        max_child_rss_bytes=4*GIB, worker_count=1, max_distinct_texts=POOL_LIMIT,
        size_cap=300, plant_90_cap=1800, plant_75_cap=1200, null_cap=600,
        decision_min_characters=MIN_CORRECT, threshold="At least one 90% C1 return to open 75%.",
        null="Required for any selector return. At 75% if that panel opens, otherwise at 90%. "
             "Clean requires all selectors abstain and no eligible certificate above the readability floor.",
        transfer="At least 3 of 4 75% cases meet 1007/1027 under C1 with full replay and clean null.",
        drops=["fresh_fi_75", "fresh_en_75"],
    )
    paths = [item["path"] for item in data["code"]] + [str(OUT)]
    commit = publish("Freeze LAZY43 catalogue-free practice solver and admission rule", paths)
    checkpoint("FREEZE_PUBLICATION", commit=commit)
    return data


def stage1():
    boundary("STAGE1_START")
    need(read(OUT / "STAGE0.json")["status"] == "PASS", "frozen rebuild has not passed")
    plan = read(PLAN)
    if (OUT / "FREEZE_PUBLICATION.json").exists():
        data = frozen()
    else:
        checkpoint("ROOT_ADAPTER_FIX", status="CORRECTED_BEFORE_UNKNOWN_43_CARD_SOLVES",
                   observed="First compact 29-card trials began UNSAT because raw move masks index the "
                            "pre-advance source. The corrected adapter rotates the masks down one site.",
                   before=[pin(p) for p in sorted((WORK / "outputs/root_index_diagnostic")
                           .glob("history*.json"))])
        controls = control("FACTORED_CONTROL", plan["controls"], plan["panel"]["1315001_90"]["answer"],
                           stock=False)
        with_root = dict(plan["controls"]["true"], answer=plan["panel"]["1315001_90"]["answer"])
        rooted = result("factored_true_with_root", with_root, 300, "demand", limit=1)
        need(rooted["pool"] == 1 and rooted["best_correct"]["correct"] == 1027,
             "supplied 43-card key failed with aligned root masks")
        boundary("FACTORED_CONTROLS_END")
        toys = check_toys()
        checkpoint("TOYS", status="PASS", cases=toys)
        boundary("TOYS_END")
        choice = compare29()
        checkpoint("EXACTNESS", status="PASS" if choice["mode"] else "29_CERTIFICATE_MISSING",
                   toys=pin(OUT / "TOYS.json"), comparison=choice,
                   controls={k: pin(OUT / f"FACTORED_CONTROL_{k.upper()}.json") for k in controls})
        if not choice["mode"]:
            checkpoint("STAGE1", status="STOPPED_29_EXACTNESS", admit=False)
            boundary("STAGE1_END")
            return
        data = freeze(plan["panel"], choice)
    need(frozen() == data, "freeze differs")
    boundary("SIZE_PILOT_START")
    size = result("size_pilot", data["panel"][data["pilot"]], data["size_cap"], data["selected_mode"])
    admit = bool(size["current"] and size["current"]["clauses"] <= data["max_initial_plus_added_clauses"]
                 and size["peak_rss_bytes"] < data["max_admission_peak_bytes"]
                 and size["status"] != "memory")
    checkpoint("STAGE1", status="ADMITTED" if admit else "WITHHELD_BY_SIZE_RULE",
               size=pin(OUT / "SIZE_PILOT.json"), initial=size["initial"], at_stop=size["current"],
               peak_rss_bytes=size["peak_rss_bytes"], admit=admit)
    boundary("STAGE1_END")


def frozen():
    source = read(OUT / "FREEZE_PUBLICATION.json")["commit"]
    git("merge-base", "--is-ancestor", source, "origin/main")
    data = read(OUT / "FREEZE.json")
    for item in data["code"] + data["selector_code"]:
        checked(item)
    return data


def good(row):
    return bool(row["C1"] and row["C1"]["correct"] >= MIN_CORRECT
                and row["C1"]["all_differences_equivalent"])


def returned(row):
    return any(row[key] for key in ("C1", "R2", "R0_guarded"))


def stage2():
    boundary("STAGE2_START")
    if not read(OUT / "STAGE1.json")["admit"]:
        checkpoint("STAGE2", status="WITHHELD_BY_STAGE1", cases=[], continue_75=False, any_return=False)
        boundary("STAGE2_END")
        return
    data = frozen()
    tags = ["1315001_90", "1315004_90"]
    rows = []
    for tag in tags:
        boundary(f"RUN_{tag}_START")
        rows.append(result(f"run_{tag}", data["panel"][tag], data["plant_90_cap"], data["selected_mode"]))
        boundary(f"RUN_{tag}_END")
    checkpoint("STAGE2", status="COMPLETE", cases=[pin(OUT / f"RUN_{tag}.json") for tag in tags],
               continue_75=any(map(good, rows)), any_return=any(map(returned, rows)))
    boundary("STAGE2_END")


def is_clean(row):
    return bool(row and row["solver"] and row["status"] in
                {"time", "CAPPED", "UNSAT", "EXHAUSTED", "TEXT_LIMIT"} and
                not returned(row) and row["readable_scores"] == 0)


def stage3():
    boundary("STAGE3_START")
    stage2_result = read(OUT / "STAGE2.json")
    if not stage2_result["continue_75"] and not stage2_result["any_return"]:
        checkpoint("STAGE3", status="WITHHELD_WITHOUT_90_PERCENT_RETURN", cases=[], null=None, transfer=False)
        boundary("STAGE3_END")
        return
    data = frozen()
    mode = data["selected_mode"]
    tags = ["1315001_75", "1315004_75", "fresh_en_75", "fresh_fi_75"]
    null_tag, dropped, rows = "null_75", [], []
    if stage2_result["continue_75"]:
        while len(tags) > 2 and remaining() < len(tags)*data["plant_75_cap"] + data["null_cap"] + RESERVE + 120:
            tag = tags.pop()
            need(tag == data["drops"][len(dropped)], "drop order differs")
            dropped.append(tag)
        for tag in tags:
            boundary(f"RUN_{tag}_START")
            if remaining() <= data["plant_75_cap"] + data["null_cap"] + RESERVE + 20:
                dropped.extend(tags[len(rows):])
                tags = tags[:len(rows)]
                break
            rows.append(result(f"run_{tag}", data["panel"][tag], data["plant_75_cap"], mode))
            boundary(f"RUN_{tag}_END")
    else:
        tags, null_tag = [], "null_90"
    boundary("NULL_START")
    null = result(f"run_{null_tag}", data["panel"][null_tag], data["null_cap"], mode)
    clean = is_clean(null)
    passes = sum(map(good, rows))
    transfer = passes >= 3 and clean
    checkpoint("STAGE3", status="TRANSFER" if transfer else "COMPLETE", dropped=dropped,
               cases=[pin(OUT / f"RUN_{tag.upper()}.json") for tag in tags],
               null=pin(OUT / f"RUN_{null_tag.upper()}.json"), null_clean=clean,
               passing_plants=passes, denominator=4, transfer=transfer)
    if transfer:
        (OUT / "HANDOFF.md").write_text(
            "# Proposed sealed 43-card gate\n\n"
            "Use the frozen slot encoding on four fresh balanced English and Finnish practice plants "
            "with unknown card names and moves, supplied readers, and 766 known characters. "
            "Use one worker, 1,200 seconds per plant, 600 seconds on a matched shuffled-suffix null, "
            "the 4 GiB cap and C1 with the packet language. Commit the framing and success rule before "
            "generation, seal the outputs before grading, and require at least three plants at 1,007 "
            "of 1,027 or better with exact legal replay and a clean null.\n"
        )
    boundary("STAGE3_END")


if __name__ == "__main__":
    if sys.argv[1] == "brute":
        keys, texts = brute(parse(sys.argv[2]))
        write(sys.argv[3], dict(keys=sorted(keys), texts=sorted(texts)))
        sys.exit()
    configure()
    for stage in sys.argv[1:]:
        try:
            globals()[f"stage{stage}"]()
        except Exception as error:
            checkpoint(f"STAGE{stage}_ERROR", status="STOPPED", error=repr(error))
            boundary(f"STAGE{stage}_STOP")
            raise
