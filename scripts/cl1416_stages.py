"""Run the frozen CLAUSE38 practice ladder and grade its distinct-text pools."""
from collections import Counter
from dataclasses import replace
from functools import lru_cache
from hashlib import sha256
from importlib.metadata import version
from itertools import permutations
import itertools
from pathlib import Path
import shutil
import subprocess
import sys

from bx1415_run import extract
from cl1416_run import (
    GIB, HISTORY, LANE3, NULLS, OUT, PLANTS, POOL, PRIOR, PYTHON, WORK, answer_for,
    asset, begin, case_specs, checked, checkpoint, child, children, need,
    packet_case, sat_job, stock_inputs,
)
from cl1416_pool import BUDGETED_HIDDEN_PER_MESSAGE, ESTIMATE_PRICES, ESTIMATE_RESERVE
from nm1399_run import legal_row
from sc1409_replay_io import grade, native_input, parse, pin, read, write

ROOT_TOOL = WORK / "stock/root_export"
ROOT_SOURCE = ROOT_TOOL.with_suffix(".cpp")
ROOT_CAP = 90
MEMORY_ESTIMATE_CAP = 7 * GIB // 2
DROP_ORDER = ("Q25_FI", "Q25_EN", "EN_a")
PILOT = ("EN_a", "EN_c")
MAIN = ("EN_c", "EN_a", "Q25_EN", "Q25_FI")
RULE_NAMES = ("R2", "R0_guarded")
MIN_CORRECT = 1007
FLOOR = -2.46
MARGIN = .00533242767891994
GUARD_DIR = Path("results/guard38_1404_20261118")
RULE_PLAN = Path("results/longbudget_1394_20261117/PLAN.json")
NEW_SCRIPTS = [Path("scripts") / f"cl1416_{name}.py" for name in ("run", "pool", "stages")]
ALPHABET = 27
CANDIDATES = ("worst_message",)

extract("mc1383_run.py", {"applyrule"}, globals())
extract("bp1400_run.py", {"flat", "matrix", "scores"}, globals())
extract("gd1404_guard.py", {"gram_indices", "features", "allows"}, globals())
extract("tq1283_common.py", {"readers", "inverse", "defect", "legal", "encrypt",
                             "decrypt", "certificate"}, globals())


@lru_cache(maxsize=4)
def table(language, order):
    import numpy as np
    return np.memmap(asset(language, {4: "lm", 5: "S"}[order]), dtype="<f8", mode="r")


def load_numpy():
    # All numerical libraries load after the controller sets thread limits.
    import numpy
    globals()["np"] = numpy


def score_pins():
    scoring = read(PRIOR / "FREEZE.json")["grading"]
    rule = read(checked(scoring["r2"]))
    need(scoring["r2"] == read(RULE_PLAN)["rule_freeze"], "1394 R2 pin differs")
    ref = read("results/freshgate716c_1412_20261118/RUN_FREEZE.json")
    need(ref["score"] == dict(rule="R2", agreement=.98, top=20, readability_floor=FLOOR)
         and (rule["chosen_rule"], rule["k"], rule["R2_agreement"], rule["readability_floor"],
              rule["margin_R0"]) == ("R2", 20, .98, FLOOR, MARGIN), "selector rule differs")
    guard_selection = read(GUARD_DIR / "SELECTION.json")
    need(guard_selection["rule"] == "worst_message"
         and guard_selection["thresholds"] == scoring["guard"], "1404 guard differs")
    guard = read(checked(scoring["guard"]))["cutoffs"]["worst_message"]
    need(guard == scoring["worst_message"], "1404/1415 guard thresholds differ")
    for item in read(PRIOR / "STAGE0.json")["tables"]:
        name = Path(item["path"]).name
        source = Path("generated/bb1406") / name
        need(any((b["bytes"], b["sha256"]) == (item["bytes"], item["sha256"])
                 and Path(b["path"]).name == name for b in ref["assets"]), f"1412 asset differs: {name}")
        shutil.copyfile(checked(item, source), WORK / "assets" / name)
    return dict(r2=scoring["r2"], guard=scoring["guard"], thresholds=guard, floor=FLOOR,
                r0_margin=MARGIN, assets=[pin(p) for p in sorted((WORK / "assets").glob("*.bin"))])


def build_root():
    source = Path("scripts/mb1405_decode.cpp").read_text()
    before = "for(int p=0;p<a+1;++p)for(int r=0;r<n;++r)"
    need(source.count(before) == 1, "pinned root patch is ambiguous")
    ROOT_SOURCE.write_text(source.replace(before, "for(int p=0;p<a+states;++p)for(int r=0;r<n;++r)"))
    historic = read("results/satmove83_1408_20261118/STAGE1.json")
    checked(historic["generated_source"], ROOT_SOURCE)
    timing = child("root_build", ["clang++", "-O3", "-std=c++17", "-Wno-deprecated-declarations",
                                 "-I", "scripts", ROOT_SOURCE, "-o", ROOT_TOOL], 120)
    return dict(source=pin(ROOT_SOURCE), binary=pin(ROOT_TOOL), timing=timing)


def root_export(tag, case):
    known = [row[:next((i for i, x in enumerate(row) if x is None), len(row))] for row in case.crib]
    trimmed = replace(case, crib=known,
                      ciphertext=[row[:len(crib)]
                                  for row, crib in zip(case.ciphertext, known, strict=True)])
    source = WORK / "inputs" / f"{tag}.root-input.txt"
    destination = WORK / "inputs" / f"{tag}.root.json"
    native_input(trimmed, source, ROOT_CAP)
    timing = child(f"{tag}_root", [ROOT_TOOL, source, destination, "root"], ROOT_CAP)
    root = read(destination)
    need(root["status"] in {"UNSAT", "ROOT_COMPLETE"}, f"{tag}: root did not finish")
    return dict(source=pin(source), root=pin(destination), status=root["status"],
                known_lengths=list(map(len, known)), timing=timing)


def validate_witness(case, record, truth=None):
    witness = record["witness"]
    result = grade(case, witness, truth)
    need(result["text_sha256"] == record["text_sha256"], "certificate text hash differs")
    need(result["reencrypted"] == len(case.ciphertext)
         and certificate(case.packet(), witness, witness["plaintext"]), "independent key replay differs")
    return result


def brute_force(case):
    cards = tuple(range(case.n))
    rows = [row for row in permutations(cards) if legal_row(row, case.n, case.readers, 1)]
    first = {case.readers[k[0]]: c[0] for k, c in zip(case.crib, case.ciphertext, strict=True)}
    observed, names = Counter(), 0
    for q in permutations(cards):
        if any(q[slot] != glyph for slot, glyph in first.items()):
            continue
        names += 1
        for row in rows:
            key = dict(q=list(q), T=[list(cards), list(row)])
            text = decrypt(case.ciphertext, key, case.n, case.a)
            if text is None:
                continue
            if all(k is None or k == x for crib, line in zip(case.crib, text, strict=True)
                   for k, x in zip(crib, line, strict=True)):
                need(certificate(case.packet(), key, text), "invalid brute-force witness")
                observed[tuple(map(tuple, text))] += 1
    return observed, dict(all_names=5040, surviving_first_reads=names, legal_move_rows=len(rows),
                          key_tuples_replayed=names * len(rows), compatible_keys=sum(observed.values()))


def toy_checks():
    old = read(HISTORY / "RUN_toy_B.json")
    source = checked(old["input"], LANE3 / "toy.txt")
    root = checked(old["root"], LANE3 / "toy.root")
    full = parse(source)
    # Clipping two characters exposes six legal keys for each of four texts.
    cipher = [row[:max(1, len(row) - 2)] for row in full.ciphertext]
    short = replace(full, ciphertext=cipher,
                    crib=[row[:len(ct)] for row, ct in zip(full.crib, cipher, strict=True)],
                    lm=str(asset("en", "lm")), source_model=str(asset("en", "S")))
    short_source = WORK / "inputs/toy_short.txt"
    native_input(short, short_source, ROOT_CAP)
    short_root = root_export("toy_short", short)
    rows = {}
    for name, packet, masks, case in (("toy_full", source, root, full),
                                      ("toy_short", short_source, short_root["root"]["path"], short)):
        oracle, counts = brute_force(case)
        timing = child(*sat_job(name, POOL, packet, masks, 120, 20))
        output = WORK / "outputs" / f"{name}.json"
        raw = read(output)
        checks = [validate_witness(case, record) for record in raw["certificates"]]
        letters = {tuple(map(tuple, record["witness"]["plaintext"])) for record in raw["certificates"]}
        need(raw["status"] == "EXHAUSTED" and len(letters) == len(checks)
             and letters == set(oracle) and letters, f"{name}: pool differs from exhaustive oracle")
        rows[name] = dict(**counts, distinct_texts=len(letters),
                          equivalent_key_multiplicities=sorted(oracle.values()),
                          message_replays=sum(x["reencrypted"] for x in checks), grades=checks,
                          duplicate_models=raw["duplicate_text_models"], topology=raw["topology"],
                          output=pin(output), timing=timing)
    need(rows["toy_full"]["topology"].get("deferred_match_refinements", 0) > 0,
         "deferred text blocking was not exercised")
    need(max(rows["toy_short"]["equivalent_key_multiplicities"]) > 1,
         "the short toy must distinguish key and plaintext enumeration")
    return rows


def en1_empty_pool():
    _, source, root = stock_inputs()
    name = "en1_empty_pool"
    timing = child(*sat_job(name, POOL, source, root, 600, 1))
    output = WORK / "outputs" / f"{name}.json"
    raw = read(output)
    replay = read(OUT / "STAGE0.json")["en1"]
    stock = read(checked(replay["output"]))
    record, = raw["certificates"]
    result = validate_witness(parse(source), record)
    need(raw["status"] == "TEXT_LIMIT" and record["witness"] == stock["certificates"][0]["witness"]
         and all(raw[k] == stock[k] for k in ("initial_cnf", "current_cnf", "sat",
                                              "complete_sat_models", "rejected_partial_models"))
         and raw["duplicate_text_models"] == 0, "empty pool differs from stock B")
    return dict(output=pin(output), timing=timing, result=result, sat=raw["sat"],
                first_seconds=record["seconds"] + raw["solver_startup_seconds"])


def prepare_specs():
    prepared = {}
    specs = case_specs()
    for tag in (*PLANTS, *NULLS):
        case = packet_case(tag, specs[tag])
        source = WORK / "inputs" / f"{tag}.txt"
        native_input(case, source, ROOT_CAP)
        parsed = parse(source)
        need(case == parsed, f"{tag}: native conversion differs")
        root = root_export(tag, case)
        output = WORK / "outputs" / f"{tag}.estimate.json"
        sizing = child(f"{tag}_estimate", [PYTHON, "-B", POOL, "estimate", "B",
                                           source, root["root"]["path"], output], 300)
        prepared[tag] = dict(historical=specs[tag], solver_input=pin(source), root_export=root,
                             known=sum(sum(x is not None for x in row) for row in case.crib),
                             language="fi" if tag.endswith("_FI") else "en",
                             size={**read(output), "output": pin(output), "timing": sizing})
        print(tag, f"estimated {prepared[tag]['size']['estimated_bytes'] / GIB:.3f} GiB", flush=True)
    return prepared


def stage1():
    begin(1)
    need(read(OUT / "STAGE0.json")["status"] == "PASS", "stage 0 failed")
    scores_frozen = score_pins()
    root = build_root()
    tiny = toy_checks()
    checkpoint("TOY_ORACLES", status="PASS", cases=tiny)
    control = en1_empty_pool()
    checkpoint("EMPTY_POOL", status="PASS", en1=control)
    prepared = prepare_specs()
    drops = [tag for tag in (*DROP_ORDER, "EN_c", *NULLS)
             if prepared[tag]["size"]["estimated_bytes"] > MEMORY_ESTIMATE_CAP]
    checkpoint("STAGE1", status="PASS", root_build=root, toy_checks=tiny, control=control,
               prepared=prepared, dropped_memory=drops)
    source_paths = [*NEW_SCRIPTS, *[Path("scripts") / n for n in (
        "sc1409_sat.py", "sc1409_replay_io.py", "sc1409_replay_sat.py", "nm1399_run.py",
        "mb1405_decode.cpp", "mb1405_moves.h", "mb1405_transport.h", "tt1298_search.cpp",
        "mv1401_matching.h", "mc1383_run.py", "bp1400_run.py", "gd1404_guard.py",
        "tq1283_common.py", "fg1386_run.py", "bx1415_run.py", "lb1394_common.py")]]
    checkpoint("FREEZE", status="FROZEN_BEFORE_TARGET_DECODES", step=1416,
               stage0=pin(OUT / "STAGE0.json"), stage1=pin(OUT / "STAGE1.json"),
               source_pins=list(map(pin, source_paths)), root_binary=root["binary"],
               python=sys.version.split()[0], pysat=version("python-sat"), numpy=version("numpy"),
               engine=dict(variant="B", seed=1409, max_distinct_texts=20, workers=2,
                           solver_threads=1, watchdog_rss_bytes=4 * GIB, conflicts_per_slice=240,
                           decisions_per_slice="max(12000, 2 * variables)",
                           blocker="One hidden-text clause per emitted text. Missing emission literals "
                                   "are exact fixed-path match predicates refined at duplicate replay."),
               sizing=dict(limit_bytes=MEMORY_ESTIMATE_CAP,
                           hidden_per_message=BUDGETED_HIDDEN_PER_MESSAGE,
                           prices=ESTIMATE_PRICES, reserve_bytes=ESTIMATE_RESERVE,
                           drop_order=DROP_ORDER, drops=drops),
               scoring=dict(**scores_frozen, required=MIN_CORRECT, inclusive_cutoff=True,
                            rules=RULE_NAMES,
                            equivalence="Both legal keys independently re-encrypt all nine messages."),
               pilot=dict(cases=PILOT, seconds=600,
                          continue_rule="At least one independently replayed in-budget pilot certificate, "
                                        "including below the accuracy/readability threshold, within memory."),
               main=dict(cases=MAIN, seconds=1800, null_cases=NULLS, null_seconds=1200,
                         handoff="Both plants at a level pass with one common frozen selector and both "
                                 "null pools completed and abstained under both selectors."),
               actual_input_runs=0, recovery_gate_credit=0)


def frozen_inputs():
    freeze = OUT / "FREEZE.json"
    frozen = read(freeze)
    committed = subprocess.check_output(["git", "show", f"origin/main:{freeze}"], timeout=20)
    need(sha256(committed).hexdigest() == pin(freeze)["sha256"],
         "the freeze has not reached origin main")
    for item in [frozen["stage0"], frozen["stage1"], frozen["root_binary"],
                 *frozen["source_pins"], *frozen["scoring"]["assets"],
                 frozen["scoring"]["r2"], frozen["scoring"]["guard"]]:
        checked(item)
    need((version("python-sat"), version("numpy")) == (frozen["pysat"], frozen["numpy"]),
         "scoring or solver package changed")
    cases = read(OUT / "STAGE1.json")["prepared"]
    return frozen, cases


def pool_grade(case, tag, spec, raw, cap, scoring, allow_certificates):
    truth = None
    if tag in PLANTS and raw.get("certificates"):
        truth, _ = answer_for(spec["historical"], case)
    eligible, verified, seen = [], [], set()
    for rank, record in enumerate(raw.get("certificates", ()), 1):
        checked_record = validate_witness(case, record, truth)
        digest = checked_record["text_sha256"]
        need(digest not in seen, f"{tag}: duplicate certificate")
        seen.add(digest)
        seconds = record["seconds"] + raw["solver_startup_seconds"]
        grade_row = dict(rank=rank, seconds=seconds, **checked_record,
                         all_differences_equivalent=truth is not None,
                         eligible=allow_certificates and seconds <= cap)
        verified.append(grade_row)
        if grade_row["eligible"]:
            eligible.append((record["witness"], grade_row))
    width = sum(map(len, case.ciphertext))
    lang = spec["language"]
    score_case = case.packet() | dict(lm_path=asset(lang, "lm"), S_path=asset(lang, "S"))
    texts = matrix([witness for witness, _ in eligible], score_case)
    need(texts.shape == (len(eligible), width), f"{tag}: malformed scoring matrix")
    old4 = scores(texts, score_case, 4)
    score5 = scores(texts, score_case, 5)
    for i, (_, row) in enumerate(eligible):
        row.update(old4=float(old4[i]), S=float(score5[i]))
    known = [[x is not None for x in row] for row in case.crib]

    r2 = applyrule("R2", texts, score5, old4)
    r0 = applyrule("R0", texts, score5, old4)
    guarded = None
    if r0 is not None:
        candidate = eligible[r0][1]
        guard = scoring["thresholds"]
        quality = features(texts[r0], known, lang, CANDIDATES)
        candidate.update(worst_message=quality["worst_message"], worst_message_floor=guard[lang])
        if allows("worst_message", guard, quality, lang, known):
            guarded = candidate
    accuracy = [row["correct"] for _, row in eligible if row["correct"] is not None]
    return dict(certificates=len(eligible), all_verified=len(verified), certificate_grades=verified,
                first=eligible[0][1] if eligible else None,
                best_correct=max(accuracy, default=None),
                R2=eligible[r2][1] if r2 is not None else None,
                R0_unguarded=eligible[r0][1] if r0 is not None else None, R0_guarded=guarded,
                readable_scores=int(np.count_nonzero(old4 >= scoring["floor"])))


def sealed_batch(phase, tags, cap, frozen, cases):
    jobs = []
    for tag in tags:
        spec = cases[tag]
        source = checked(spec["solver_input"])
        masks = checked(spec["root_export"]["root"])
        jobs.append(sat_job(f"{phase}_{tag}", POOL, source, masks, cap,
                            frozen["engine"]["max_distinct_texts"]))
    timings = children(jobs)
    bulk = {}
    for label, _, _ in jobs:
        target = WORK / "outputs" / f"{label}.json"
        bulk[label] = pin(target) if target.exists() else None
    checkpoint(f"{phase.upper()}_SEALED", status="SEALED", outputs=bulk, timing=timings)
    result = {}
    for tag in tags:
        label = f"{phase}_{tag}"
        raw = read(checked(bulk[label])) if bulk[label] else {}
        timing = timings[label]
        if timing["watchdog"]:
            status = f"WATCHDOG_{timing['watchdog'].upper()}"
        elif timing["returncode"]:
            status = "CHILD_ERROR"
        else:
            status = raw.get("status", "NO_SNAPSHOT")
        source = checked(cases[tag]["solver_input"])
        case = parse(source)
        allowed = timing["watchdog"] != "memory" and status not in {"CHILD_ERROR", "NO_SNAPSHOT"}
        graded = pool_grade(case, tag, cases[tag], raw, cap, frozen["scoring"], allowed)
        remaining = {k: v for k, v in raw.items() if k != "certificates"}
        result[tag] = dict(status=status, timings=timing, raw_output=bulk[label], solver=remaining,
                           grading=graded)
        checkpoint(f"{phase.upper()}_{tag}", **result[tag])
    return result


def stage2():
    begin(2)
    frozen, cases = frozen_inputs()
    cfg = frozen["pilot"]
    load_numpy()
    drops = frozen["sizing"]["drops"]
    tags = [tag for tag in cfg["cases"] if tag not in drops]
    rows = sealed_batch("pilot", tags, cfg["seconds"], frozen, cases) if tags else {}
    proceed = any(row["grading"]["certificates"] > 0 for row in rows.values())
    checkpoint("STAGE2", status="CONTINUE" if proceed else "STOP",
               proceed=proceed, cases=rows, estimated_memory_drops=drops,
               reason="Pilot produced a legal in-budget certificate" if proceed else
                      "No pilot produced a legal in-budget certificate within memory")


def stage3():
    begin(3)
    frozen, cases = frozen_inputs()
    cfg = frozen["main"]
    tags = [*cfg["cases"], *cfg["null_cases"]]
    if not read(OUT / "STAGE2.json")["proceed"]:
        checkpoint("STAGE3", status="SKIPPED_PILOT_RULE", unrun=tags)
        return
    load_numpy()
    drops = frozen["sizing"]["drops"]
    plants = [tag for tag in cfg["cases"] if tag not in drops]
    nulls = [tag for tag in cfg["null_cases"] if tag not in drops]
    rows = {}
    for batch, group, cap in (("main", plants, cfg["seconds"]), ("null", nulls, cfg["null_seconds"])):
        for offset in range(0, len(group), 2):
            rows.update(sealed_batch(f"{batch}{offset // 2 + 1}", group[offset:offset + 2],
                                     cap, frozen, cases))
    checkpoint("STAGE3", status="COMPLETE", cases=rows, unrun=drops)


def passes(row):
    return bool(row and row["correct"] is not None and row["correct"] >= MIN_CORRECT
                and row["reencrypted"] == 9 and row["all_differences_equivalent"])


def stage4():
    begin(4)
    stage = read(OUT / "STAGE3.json")
    rows = stage.get("cases", {})
    nulls_clean = all(tag in rows and rows[tag]["status"] not in {
        "WATCHDOG_MEMORY", "CHILD_ERROR", "NO_SNAPSHOT"} and
        all(rows[tag]["grading"][selector] is None for selector in RULE_NAMES) for tag in NULLS)
    levels = {}
    if nulls_clean:
        for level, tags in (("3/8", PILOT), ("25%", ("Q25_EN", "Q25_FI"))):
            for selector in RULE_NAMES:
                if all(tag in rows and passes(rows[tag]["grading"][selector]) for tag in tags):
                    levels.setdefault(level, []).append(selector)
    if levels:
        handoff = OUT / "HANDOFF.md"
        lines = ["# CLAUSE38 fresh sealed gate handoff", "",
                 "Both development plants passed at the levels below. Both practice nulls abstained.",
                 ""]
        lines.extend(f"- {level} with {', '.join(selectors)}" for level, selectors in levels.items())
        lines.extend(["", "Use the engine, limits and common passing selector in [FREEZE.json](FREEZE.json).",
                      "Freeze four fresh plants and matched nulls before generation, seal solver outputs",
                      "before grading, and apply the owner's 3-of-4 98% plus equivalence rule.",
                      "Each recovered and planted legal key must re-encrypt all nine messages."])
        handoff.write_text("\n".join(lines) + "\n")
    checkpoint("STAGE4", status="HANDOFF" if levels else "NO_HANDOFF",
               nulls_run=[tag for tag in NULLS if tag in rows],
               nulls_clean=nulls_clean if all(tag in rows for tag in NULLS) else None,
               qualifying_levels=levels, fresh_packets_generated=0, actual_input_runs=0)
    ignored = [pin(p) for directory in ("stock", "assets", "inputs", "outputs")
               for p in sorted((WORK / directory).iterdir()) if p.is_file()]
    write(OUT / "BULK_MANIFEST.json", ignored)


def run(stage):
    {"1": stage1, "2": stage2, "3": stage3, "4": stage4}[stage]()
