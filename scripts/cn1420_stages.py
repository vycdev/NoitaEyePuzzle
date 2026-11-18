"""Run the frozen CLAUSELEAN practice ladder and grade its distinct-text pools."""
from collections import Counter
from dataclasses import replace
from functools import lru_cache
from hashlib import sha256
from importlib.metadata import version
from itertools import permutations
import itertools
from pathlib import Path
import py_compile
import shutil
import subprocess
import sys

from bx1415_run import extract
from cn1420_run import (
    GIB, HISTORY, LANE3, NULLS, OUT, PLANTS, POOL, PRIOR, PYTHON, WORK,
    asset, begin, checked, checkpoint, child, children, need,
    awake, deadline, RESERVE, sat_job, stock_inputs, STOCK,
)
from nm1399_run import legal_row
from sc1409_replay_io import grade, native_input, parse, pin, read

ROOT_TOOL = WORK / "stock/root_export"
ROOT_SOURCE = ROOT_TOOL.with_suffix(".cpp")
ROOT_CAP = 90
THREE_EIGHTHS = ("EN_c", "EN_a", "cr_en1", "cr_fi0")
QUARTER = ("Q25_FI", "Q25_EN")
POOL_LIMIT = 50
RULE_NAMES = ("R2", "R0_guarded")
MIN_CORRECT = 1007
FLOOR = -2.46
MARGIN = .00533242767891994
GUARD_DIR = Path("results/guard38_1404_20261118")
RULE_PLAN = Path("results/longbudget_1394_20261117/PLAN.json")
NEW_SCRIPTS = [Path("scripts") / f"cn1420_{name}.py" for name in ("run", "pool", "stages")]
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


def toy_checks(mode):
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
        timing = child(*sat_job(name, POOL, packet, masks, 120, 20, mode))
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
    need(rows["toy_full"]["topology"].get("thin_mux_routes", 0) > 0,
         "compacted suffix was not exercised on the full toy")
    if mode == "adaptive":
        need(all(row["topology"].get("sparse_prefix_links", 0) > 0 for row in rows.values()),
             "sparse prefix was not exercised on both toys")
    need(max(rows["toy_short"]["equivalent_key_multiplicities"]) > 1,
         "the short toy must distinguish key and plaintext enumeration")
    return rows


def pool_grade(case, tag, spec, raw, cap, scoring, allow_certificates):
    truth = None
    if tag in PLANTS and raw.get("certificates"):
        truth, _ = answer_for(spec, case)
    eligible, verified, seen = [], [], set()
    for rank, record in enumerate(raw.get("certificates", ()), 1):
        checked_record = validate_witness(case, record, truth)
        digest = checked_record["text_sha256"]
        need(digest not in seen, f"{tag}: duplicate certificate")
        seen.add(digest)
        seconds = record["seconds"] + raw["solver_startup_seconds"]
        grade_row = dict(rank=rank, seconds=seconds, **checked_record,
                         all_differences_equivalent=truth is not None,
                         eligible=allow_certificates and seconds <= cap
                         and record["peak_rss_bytes"] < 4 * GIB)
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



OLD = Path("results/clause38_1416_20261118")
CR = LANE3.parent.parent / "cr1413"
OLD_POOL = WORK / "stock/cl1416_pool.pyc"


def source_cases():
    pinned = read(OLD / "STAGE1.json")["prepared"]
    cases = {}
    for tag in (*PLANTS, *NULLS):
        if tag in pinned:
            row = pinned[tag]
            native_path = checked(row["solver_input"])
            masks = row["root_export"]["root"]
            answer = row["historical"]["answer"]
            extra_input = None
        else:
            name = tag.removeprefix("cr_")
            native_path = CR / "inputs" / f"{name}_3_8_base.txt"
            extra_input = pin(native_path.with_suffix(".json"))
            masks = None
            answer = pin(CR / "answers" / f"{name}.json")
        case = parse(native_path)
        lang = "fi" if tag.endswith(("_FI", "_fi0")) else "en"
        if extra_input:
            raw = read(checked(extra_input))
            need((case.ciphertext, case.crib, lang) == (raw["ciphertext"], [[None if x in (None, -1) else x for x in row]
                                                        for row in raw["crib"]], raw["language"]),
                 f"{tag}: untied JSON and native input differ")
        known = sum(sum(x is not None for x in row) for row in case.crib)
        need((case.n, case.a, len(case.ciphertext), sum(map(len, case.ciphertext)), known)
             == (29, 27, 9, 1027, 253 if tag.startswith("Q25") else 385),
             f"{tag}: framing differs")
        need(not case.names and all(x == 0 and row == list(range(case.n))
                                    for x, row in case.moves.items()), f"{tag}: unexpected key components")
        cases[tag] = dict(input=pin(native_path), root=masks, answer=answer,
                          language=lang, known=known, untied_json=extra_input)
    return cases


def answer_for(spec, case):
    raw = read(checked(spec["answer"]))
    key = raw.get("key", raw)
    result = grade(case, key, raw["plaintext"])
    need(result["correct"] == 1027 and result["reencrypted"] == 9, "plant replay differs")
    need(certificate(case.packet(), key, raw["plaintext"]), "independent planted replay differs")
    return raw["plaintext"], result


def stage0():
    begin(0)
    old = read(OLD / "FREEZE.json")
    pins = {Path(item["path"]).name: item for item in old["source_pins"]}
    for item in pins.values():
        checked(item)
    rebuilt = {}
    for name, output in (("cl1416_pool.py", OLD_POOL), ("sc1409_sat.py", STOCK)):
        local = output.with_suffix(".py")
        shutil.copyfile(checked(pins[name]), local)
        py_compile.compile(str(local), cfile=str(output), doraise=True)
        rebuilt[name] = pin(output)
    root_build = build_root()
    scoring = score_pins()
    cases = source_cases()
    plant_replay = {tag: answer_for(cases[tag], parse(checked(cases[tag]["input"])))[1]
                    for tag in PLANTS}
    history, control_source, control_root = stock_inputs()
    en_c = cases["EN_c"]
    inputs = (
        ("replay_1416_en_c", OLD_POOL, checked(en_c["input"]), checked(en_c["root"]),
         read(OLD / "PILOT_EN_c.json")["grading"]["first"]["text_sha256"], "TEXT_LIMIT"),
        ("replay_1409_en1", STOCK, control_source, control_root,
         history["exact_checks"][0]["text_sha256"], "KEY_LIMIT"),
    )
    timings = children([sat_job(tag, solver, source, masks, 600, 1)
                        for tag, solver, source, masks, _, _ in inputs])
    controls = {}
    for tag, _, source, masks, expected, status in inputs:
        output = WORK / "outputs" / f"{tag}.json"
        timing = timings[tag]
        need(timing["returncode"] == 0 and timing["watchdog"] is None, f"{tag}: replay stopped")
        raw = read(output)
        record, = raw["certificates"]
        result = validate_witness(parse(source), record)
        need(raw["status"] == status and result["text_sha256"] == expected,
             f"{tag}: historical first text differs")
        controls[tag] = dict(expected=expected, result=result, output=pin(output), timing=timing,
                             input=pin(source), root=pin(masks))
    checkpoint("STAGE0", status="PASS", rebuilt=rebuilt, root_build=root_build, scoring=scoring,
               plant_reencryptions=plant_replay, cases=cases, controls=controls)


def output_path(tag):
    return WORK / "outputs" / f"{tag}.json"


def profile_result(timing):
    raw_path = output_path(timing["tag"])
    saved = timing.get("saved_before_kill")
    used = checked(saved) if saved else raw_path
    raw = read(used) if used.exists() else {}
    status = (f"WATCHDOG_{timing['watchdog'].upper()}" if timing["watchdog"] else
              "CHILD_ERROR" if timing["returncode"] else raw.get("status", "NO_SNAPSHOT"))
    return dict(status=status,
                timing=timing, output=pin(used) if used.exists() else None,
                solver={k: v for k, v in raw.items() if k != "certificates"},
                text_hashes=[record["text_sha256"] for record in raw.get("certificates", ())])


def stageprofile():
    begin("1_PROFILE")
    s0 = read(OUT / "STAGE0.json")
    need(s0["status"] == "PASS", "stage 0 failed")
    # Keep the stock clause stream unchanged so the profile compares only storage.
    cases = s0["cases"]
    jobs = [sat_job(f"stock_profile_{tag}", POOL, checked(cases[tag]["input"]),
                    checked(cases[tag]["root"]), 300, 20, "stock") for tag in ("EN_c", "EN_a")]
    rows = {timing["tag"]: profile_result(timing) for timing in children(jobs).values()}
    need(all("families" in row["solver"] for row in rows.values()), "stock profile missing")
    checkpoint("STAGE1_PROFILE", status="PASS", cases=rows)


def historical_targets():
    pilot = read(OLD / "PILOT_EN_c.json")["grading"]
    return sorted({pilot["first"]["text_sha256"],
                   *(row["text_sha256"] for row in pilot["certificate_grades"]
                     if row["correct"] == pilot["best_correct"])})


def stageprobe(*modes):
    need(read(OUT / "STAGE1_PROFILE.json")["status"] == "PASS", "stock profile failed")
    cases = read(OUT / "STAGE0.json")["cases"]
    case = cases["EN_c"]
    expected = historical_targets()
    jobs = [sat_job(f"match_{mode}", POOL, checked(case["input"]), checked(case["root"]),
                    600, POOL_LIMIT, mode) for mode in modes]
    stamps = "_".join(modes)
    begin(f"1_PROBE_{stamps}")
    checkpoint(f"STAGE1_PROBE_{stamps}_PLAN", modes=modes)
    timings = children(jobs)
    for mode, (tag, _, _) in zip(modes, jobs, strict=True):
        result = profile_result(timings[tag])
        observed = read(checked(result["output"])) if result["output"] else {}
        hashes = sorted({row["text_sha256"] for row in observed.get("certificates", ())
                         if row["peak_rss_bytes"] < 4 * GIB
                         and row["seconds"] + observed["solver_startup_seconds"] <= 600}
                        .intersection(expected))
        replays = [validate_witness(parse(checked(case["input"])), row)
                   for row in observed.get("certificates", ()) if row["text_sha256"] in hashes]
        checkpoint(f"STAGE1_MATCH_{mode}", status="PASS" if hashes else "NO_MATCH",
                   mode=mode, expected=expected, matched=hashes, matched_replays=replays, run=result)


def control_pool(mode):
    s0 = read(OUT / "STAGE0.json")["controls"]["replay_1409_en1"]
    stock = read(checked(s0["output"]))
    source, masks = checked(s0["input"]), checked(s0["root"])
    name = f"en1_empty_{mode}"
    timing = child(*sat_job(name, POOL, source, masks, 600, 1, mode))
    output = output_path(name)
    raw = read(output)
    record, = raw["certificates"]
    result = validate_witness(parse(source), record)
    counters = ("initial_cnf", "current_cnf", "sat", "complete_sat_models",
                "rejected_partial_models", "root_fixed", "fixed")
    need(raw["status"] == "TEXT_LIMIT" and record["witness"] == stock["certificates"][0]["witness"]
         and all(raw[k] == stock[k] for k in counters)
         and raw["duplicate_text_models"] == 0 and "text_blocking_clauses" not in raw["topology"],
         "empty pool differs from stock key or counters")
    return dict(output=pin(output), timing=timing, result=result, sat=raw["sat"],
                checked_fields=counters, first_seconds=record["seconds"] + raw["solver_startup_seconds"])


def source_puzzle_inputs(cases):
    parser = {"P": Path}
    extract("fg1386_run.py", {"parse"}, parser)
    pins = {}
    for tag, spec in cases.items():
        if tag.startswith("cr_"):
            pins[tag] = spec["untied_json"]
            continue
        if tag in {"EN_a", "EN_c", "gate_null"}:
            path = Path("generated/bp1400/inputs") / f"{tag}_original.txt"
            source = parser["parse"](path)
        else:
            prior = "op1410" if tag == "Q25_null" else "bb1406"
            path = Path(f"generated/{prior}/inputs/{tag}.json")
            source = read(path)
        case = parse(checked(spec["input"]))
        crib = [[None if x in (None, -1) else x for x in row] for row in source["crib"]]
        need(case.ciphertext == source["ciphertext"] and case.crib == crib,
             f"{tag}: inherited input differs from named source")
        pins[tag] = pin(path)
    return pins


def prepare_all():
    cases = read(OUT / "STAGE0.json")["cases"]
    for tag, spec in cases.items():
        case = parse(checked(spec["input"]))
        case = replace(case, lm=str(asset(spec["language"], "lm")),
                       source_model=str(asset(spec["language"], "S")))
        source = WORK / "inputs" / f"{tag}.txt"
        native_input(case, source, ROOT_CAP)
        need(case == parse(source), f"{tag}: unintentional native format change")
        spec["solver_input"] = pin(source)
        masks = spec["root"]
        if masks:
            spec["root_export"] = dict(root=masks, inherited_step=1416)
        else:
            spec["root_export"] = root_export(tag, case)
    return cases


def measure_pair(mode, cases):
    jobs = [sat_job(f"compact_300_{tag}", POOL, checked(cases[tag]["solver_input"]),
                    checked(cases[tag]["root_export"]["root"]), 300, POOL_LIMIT, mode)
            for tag in ("EN_c", "EN_a")]
    return {tag: profile_result(row) for tag, row in children(jobs).items()}


FAMILY_GROUPS = {
    "key_root_and_emissions": ("key_and_root", "emissions"),
    "prefix_decks": ("prefix_deck",),
    "prefix_transport": ("prefix_transport",),
    "lazy_suffix_routes": ("suffix_route",),
    "lazy_suffix_transport": ("suffix_transport",),
    "replay_clauses": ("replay",),
    "text_blocking": ("blocking",),
}
PRICES = dict(variables=160, clauses=135, literals=30)


def memory_profile(row):
    snap = row["solver"]
    families = snap["families"]
    accounted = {item for group in FAMILY_GROUPS.values() for item in group}
    need(set(families) <= accounted, "unreported clause family")
    groups = {}
    for name, members in FAMILY_GROUPS.items():
        counts = {k: sum(families.get(member, {}).get(k, 0) for member in members) for k in PRICES}
        groups[name] = dict(**counts, weighted_bytes=sum(counts[k] * PRICES[k] for k in PRICES))
    denominator = sum(group["weighted_bytes"] for group in groups.values())
    for group in groups.values():
        group["weighted_share"] = group["weighted_bytes"] / denominator
    native = snap["native_clauses"]
    return dict(initial_cnf=snap["initial_cnf"], current_cnf=snap["current_cnf"],
                families=groups, live_clauses=native, conflicts=snap["sat"]["conflicts"],
                live_learned_clause_share=native["redundant"] / max(1, sum(native.values())),
                snapshot_seconds=snap["elapsed"], peak_bytes=row["timing"]["peak_rss_bytes"])


def record_profiles(after):
    before = read(OUT / "STAGE1_PROFILE.json")["cases"]
    name = "CLAUSE_PROFILE"
    checkpoint(name, status="PROFILED", prices=PRICES,
               method="Weights carried forward from 1416. Shares describe submitted CNF storage "
                      "by family. Native live learned clauses and child peak RSS are measured separately.",
               cases={tag: dict(stock=memory_profile(before[f"stock_profile_{tag}"]),
                                compact=memory_profile(after[f"compact_300_{tag}"]))
                      for tag in ("EN_c", "EN_a")})
    return pin(OUT / f"{name}.json")


def stagecontrols(mode):
    begin(f"1_CONTROLS_{mode}")
    tiny = toy_checks(mode)
    checkpoint("TOY_ORACLES", status="PASS", mode=mode, cases=tiny)
    control = control_pool(mode)
    checkpoint("EMPTY_POOL", status="PASS", mode=mode, en1=control)


def stage1(mode):
    begin(1)
    need(read(OUT / "STAGE0.json")["status"] == "PASS", "stage 0 failed")
    match_path = OUT / f"STAGE1_MATCH_{mode}.json"
    match = read(match_path)
    need(match["status"] == "PASS", "no historical EN_c text reproduced with chosen layout")
    match_input = read(OUT / "STAGE0.json")["cases"]["EN_c"]["input"]
    replay_case = parse(checked(match_input))
    replay_pool = read(checked(match["run"]["output"]))["certificates"]
    matched_replays = [validate_witness(replay_case, record) for record in replay_pool
                       if record["text_sha256"] in match["matched"]]
    need(matched_replays, "historical text absent from saved pool")
    controls = [OUT / f"{name}.json" for name in ("TOY_ORACLES", "EMPTY_POOL")]
    if not all(path.exists() and read(path).get("mode") == mode
               and read(path).get("status") == "PASS" for path in controls):
        stagecontrols(mode)
    cases = prepare_all()
    practice_pins = source_puzzle_inputs(cases)
    measurements = measure_pair(mode, cases)
    need(all("families" in row["solver"] and row["status"] not in ("NO_SNAPSHOT", "CHILD_ERROR")
             for row in measurements.values()), "compact 300-second profile missing")
    checkpoint("STAGE1", status="PASS", mode=mode, history_match=pin(match_path),
               toy_checks=pin(OUT / "TOY_ORACLES.json"), control=pin(OUT / "EMPTY_POOL.json"),
               matched_replays=matched_replays, practice_inputs=practice_pins, prepared=cases,
               measurements=measurements, clause_profile=record_profiles(measurements))
    source_paths = [*NEW_SCRIPTS, *(Path(item["path"]) for item in read(OLD / "FREEZE.json")["source_pins"])]
    checkpoint("FREEZE", status="FROZEN_BEFORE_PILOT_AND_MAIN", step=1420,
               stage0=pin(OUT / "STAGE0.json"), stage1=pin(OUT / "STAGE1.json"),
               source_pins=list(map(pin, source_paths)), python=sys.version.split()[0],
               pysat=version("python-sat"), numpy=version("numpy"),
               engine=dict(layout=mode, variant="B", seed=1409, max_distinct_texts=POOL_LIMIT,
                           layout_rule=("Use binary prefix transport with direct forced-glyph anchors "
                                        "if at most 40% is known and the stock estimate reaches 1450 MiB "
                                        "or for the seven-card controls. Use shared binary suffix decode "
                                        "guards after 192 stock links for large starting formulas, "
                                        "448 otherwise, and immediately on the seven-card controls."
                                        if mode == "adaptive" else "See pinned layout in cn1420_pool.py."),
                           solver_children=2, solver_threads=1, watchdog_rss_bytes=4 * GIB,
                           conflicts_per_slice=240, decisions_per_slice="max(12000, 2 * variables)",
                           watchdog_pool="Atomic per-certificate snapshot; save a copy before SIGKILL. "
                                         "Only physically verified certificates saved below 4 GiB "
                                         "and within the case budget are eligible."),
               scoring=dict(**read(OUT / "STAGE0.json")["scoring"], required=MIN_CORRECT,
                            inclusive_cutoff=True, rules=RULE_NAMES,
                            equivalence="Both the planted and returned legal keys exactly reproduce "
                                        "all nine ciphertexts, including every differing letter."),
               pilot=dict(case="EN_a", seconds=900,
                          continue_rule="Keep going if peak RSS is below 3 GiB or either selector "
                                        "returns at least 1007 characters under the normal return rules."),
               main=dict(three_eighths=THREE_EIGHTHS, seconds_3_8=1800,
                         quarter=QUARTER, seconds_quarter=2400, seconds_quarter_fi_cut=1800,
                         nulls=NULLS, seconds_null=1200,
                         drop_order=["Q25_EN", "Q25_FI extra 600 s"],
                         clean_null="Both selectors abstain on an evaluable pool under the same "
                                    "time and memory stop policy.",
                         handoff="At least three of the four 3/8 plants under one selector, "
                                 "and the 3/8 null abstains under both selectors."),
               actual_input_runs=0, recovery_gate_credit=0)


def frozen_inputs():
    path = OUT / "FREEZE.json"
    frozen = read(path)
    remote = subprocess.check_output(["git", "show", f"origin/main:{path}"], timeout=20)
    need(sha256(remote).hexdigest() == pin(path)["sha256"], "freeze has not reached origin main")
    scoring = frozen["scoring"]
    for item in [frozen["stage0"], frozen["stage1"], *frozen["source_pins"],
                 *scoring["assets"], scoring["r2"], scoring["guard"]]:
        checked(item)
    need((version("python-sat"), version("numpy")) == (frozen["pysat"], frozen["numpy"]),
         "solver or scoring package changed")
    return frozen, read(OUT / "STAGE1.json")["prepared"]


def run_batch(phase, tags, cap, frozen, cases):
    engine = frozen["engine"]
    jobs = [sat_job(f"{phase}_{tag}", POOL, checked(cases[tag]["solver_input"]),
                    checked(cases[tag]["root_export"]["root"]), cap,
                    engine["max_distinct_texts"], engine["layout"]) for tag in tags]
    timings = children(jobs)
    runs = {tag: profile_result(timings[job[0]]) for tag, job in zip(tags, jobs, strict=True)}
    checkpoint(f"{phase.upper()}_SEALED", status="SEALED_PRACTICE_OUTPUTS",
               rows={tag: {key: run[key] for key in ("status", "timing", "output")}
                     for tag, run in runs.items()})
    return runs


def grade_batch(phase, runs, frozen, cases):
    graded = {}
    for tag, run in runs.items():
        timing = run["timing"]
        raw = read(checked(run["output"])) if run["output"] else {}
        allowed = run["status"] not in {"CHILD_ERROR", "NO_SNAPSHOT", "STOPPED_BEFORE_FIRST_SNAPSHOT"}
        case = parse(checked(cases[tag]["solver_input"]))
        grading = pool_grade(case, tag, cases[tag], raw, timing["cap_seconds"], frozen["scoring"], allowed)
        graded[tag] = dict(**run, grading=grading, known=cases[tag]["known"],
                           peak_bytes=max(timing["peak_rss_bytes"], timing["sampled_rss_bytes"]))
        checkpoint(f"{phase.upper()}_{tag}", **graded[tag])
    return graded


def returns(grading, rule):
    selected = grading[rule]
    return bool(selected and selected["correct"] is not None and selected["correct"] >= MIN_CORRECT
                and selected["reencrypted"] == 9 and selected["all_differences_equivalent"])


def clean_null(row):
    return (row["status"] in {"CAPPED", "EXHAUSTED", "UNSAT", "UNSAT_ROOT", "TEXT_LIMIT",
                              "WATCHDOG_TIME", "WATCHDOG_MEMORY"}
            and "families" in row["solver"]
            and all(row["grading"][rule] is None for rule in RULE_NAMES))


def stage2():
    begin(2)
    frozen, cases = frozen_inputs()
    load_numpy()
    cfg = frozen["pilot"]
    tag = cfg["case"]
    runs = run_batch("pilot", (tag,), cfg["seconds"], frozen, cases)
    row = grade_batch("pilot", runs, frozen, cases)[tag]
    rules = [rule for rule in RULE_NAMES if returns(row["grading"], rule)]
    below = row["peak_bytes"] < 3 * GIB
    observed = "families" in row["solver"] and row["status"] not in {"CHILD_ERROR", "NO_SNAPSHOT"}
    proceed = observed and (below or bool(rules))
    checkpoint("STAGE2", status="CONTINUE" if proceed else "STOP", proceed=proceed,
               case=pin(OUT / f"PILOT_{tag}.json"), peak_under_3_gib=below, return_rules=rules,
               conflicts=row["solver"].get("sat", {}).get("conflicts"),
               families=row["solver"].get("families", {}),
               native_clauses=row["solver"].get("native_clauses", {}))


def stage3():
    begin(3)
    need(read(OUT / "STAGE2.json")["proceed"], "pilot continuation rule failed")
    frozen, cases = frozen_inputs()
    load_numpy()
    settings = frozen["main"]
    all_runs = {}
    for phase, tags in (("main38a", settings["three_eighths"][:2]),
                        ("main38b", settings["three_eighths"][2:])):
        begin(f"3_{phase.upper()}")
        all_runs[phase] = run_batch(phase, tags, settings["seconds_3_8"], frozen, cases)

    # Reserve both nulls first. The requested quarter drop order is frozen.
    available = deadline() - awake() - RESERVE - settings["seconds_null"] - 30
    drops = {}
    begin("3_QUARTER")
    if available >= settings["seconds_quarter"]:
        all_runs["quarter"] = run_batch("quarter", settings["quarter"], settings["seconds_quarter"],
                                        frozen, cases)
    else:
        drops["Q25_EN"] = "awake budget reserved for both matched nulls"
        drops["Q25_FI extra 600 s"] = "awake budget reserved for both matched nulls"
        if available >= settings["seconds_quarter_fi_cut"]:
            all_runs["quarter"] = run_batch("quarter", ("Q25_FI",), settings["seconds_quarter_fi_cut"],
                                            frozen, cases)
        else:
            drops["Q25_FI"] = "fewer than 1800 seconds left after reserving both nulls"
    begin("3_NULLS")
    all_runs["nulls"] = run_batch("nulls", settings["nulls"], settings["seconds_null"], frozen, cases)

    grades = {}
    paths = {}
    for phase, runs in all_runs.items():
        grades.update(grade_batch(phase, runs, frozen, cases))
        paths.update({tag: pin(OUT / f"{phase.upper()}_{tag}.json") for tag in runs})
    counts = {rule: sum(returns(grades[tag]["grading"], rule) for tag in THREE_EIGHTHS)
              for rule in RULE_NAMES}
    quarter_certs = {tag: grades[tag]["grading"]["certificates"] for tag in QUARTER if tag in grades}
    checkpoint("STAGE3", status="COMPLETE", cases=paths, drops=drops, counts_3_8=counts,
               quarter_certificates=quarter_certs,
               null_clean={tag: clean_null(grades[tag]) for tag in NULLS})


def stage4():
    begin(4)
    if not (OUT / "STAGE3.json").exists():
        checkpoint("STAGE4", status="NO_HANDOFF", reason="main ladder did not run")
        return
    main = read(OUT / "STAGE3.json")
    eligible = [rule for rule, count in main["counts_3_8"].items()
                if count >= 3 and main["null_clean"]["gate_null"]]
    if eligible:
        (OUT / "HANDOFF.md").write_text(
            "# Fresh 3/8 practice gate handoff\n\n"
            f"Step 1420 returned at least three of four synthetic practice plants under "
            f"{' and '.join(eligible)}, with the 3/8 null abstaining under both selectors. "
            "Use the pinned engine and set the selected rule before generating four fresh "
            "plants and matched nulls. Seal outputs before grading. "
            "Lane 3 owns packet generation if its existing gate fails.\n\n"
            "[Solver and settings](FREEZE.json) · [Practice results](STAGE3.json)\n")
    checkpoint("STAGE4", status="HANDOFF" if eligible else "NO_HANDOFF", selectors=eligible,
               counts_3_8=main["counts_3_8"], null_clean=main["null_clean"],
               actual_input_runs=0, recovery_gate_credit=0)


def stagearchive():
    need(awake() < deadline(), "four-hour awake cap")
    leaves = sorted(path for path in WORK.rglob("*")
                    if path.is_file() and path.name != ".gitignore"
                    and path.relative_to(WORK).parts[0] not in {"cache", "tmp"})
    files = [pin(path) for path in leaves]
    freeze_path = OUT / "FREEZE.json"
    mode = read(freeze_path)["engine"]["layout"] if freeze_path.exists() else None
    base = f"{PYTHON} -B scripts/cn1420_run.py"
    stages = [f"{base} 0", f"{base} profile"]
    starts = sorted(OUT.glob("STAGE1_PROBE_*_PLAN.json"))
    planned = [read(path)["modes"] for path in starts]
    if (OUT / "STAGE1_PROBE_sparse_thin_400_START.json").exists() and ["sparse", "thin_400"] not in planned:
        planned.insert(0, ["sparse", "thin_400"])
    stages += [f"{base} probe " + " ".join(modes) for modes in planned]
    if mode:
        stages += [f"{base} 1 {mode}", f"{base} 2", f"{base} 3", f"{base} 4"]
    checkpoint("BULK_MANIFEST", status="VERIFIED_LOCAL", files=files,
               seed=1409, python=sys.version.split()[0], pysat=version("python-sat"),
               numpy=version("numpy"), stages=stages,
               replay_note="Use a fresh task-owned run root and start clock. "
                           "Individual receipts pin child commands and inputs. "
                           "For direct child replay re-anchor the two absolute awake arguments.")


def run(stage):
    globals()[f"stage{stage}"](*sys.argv[2:])
