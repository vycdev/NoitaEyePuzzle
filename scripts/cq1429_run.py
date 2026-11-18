"""Rebuild and run the frozen CLAUSELEAN puzzle engine on practice packets."""

from collections import Counter
from dataclasses import replace
from functools import lru_cache
from importlib.metadata import version
import itertools
from itertools import permutations
from pathlib import Path
import py_compile
import subprocess
import shutil
import sys

from bx1415_run import extract
from cq1429_runtime import (
    GIB, OUT, POOL, PYTHON, WORK, asset, checked, checkpoint, child, children,
    configure, need, sat_job,
)
from cq1429_gate import check_gate
from nm1399_run import legal_row
from sc1409_replay_io import Case, grade, native_input, parse, pin, read, text_hash

OLD = Path("results/clauselean_1420_20261118")
ROOT_TOOL = WORK / "stock/root_export"
ROOT_SOURCE = ROOT_TOOL.with_suffix(".cpp")
POOL_LIMIT = 50
CANDIDATES = ("worst_message",)
ALPHABET = 27
FLOOR = -2.46
MARGIN = .00533242767891994

extract("mc1383_run.py", {"applyrule"}, globals())
extract("bp1400_run.py", {"flat", "matrix", "scores"}, globals())
extract("gd1404_guard.py", {"gram_indices", "features", "allows"}, globals())
extract("tq1283_common.py", {"readers", "inverse", "defect", "legal", "encrypt",
                            "decrypt", "certificate"}, globals())


@lru_cache(maxsize=4)
def table(language, order):
    return np.memmap(asset(language, {4: "lm", 5: "S"}[order]), dtype="<f8", mode="r")


def root_export(tag, case):
    lengths = [next((i for i, x in enumerate(row) if x is None), len(row)) for row in case.crib]
    trimmed = replace(case, crib=[row[:size] for row, size in zip(case.crib, lengths, strict=True)],
                      ciphertext=[row[:size] for row, size in zip(case.ciphertext, lengths, strict=True)])
    source = WORK / "inputs" / f"{tag}.root-input.txt"
    target = WORK / "inputs" / f"{tag}.root.json"
    native_input(trimmed, source, 90)
    timing = child(f"{tag}_root", [ROOT_TOOL, source, target, "root"], 95)
    root = read(target)
    need(root["status"] in {"ROOT_COMPLETE", "UNSAT"}, f"{tag}: root did not finish")
    return dict(source=pin(source), root=pin(target), known_lengths=lengths,
                status=root["status"], timing=timing)


def prepare_case(tag, case, language):
    case = replace(case, lm=str(asset(language, "lm")), source_model=str(asset(language, "S")))
    path = WORK / "inputs" / f"{tag}.txt"
    native_input(case, path, 90)
    need(case == parse(path), f"{tag}: native format changed")
    return dict(input=pin(path), language=language, **root_export(tag, case))


def validate(case, item, truth=None):
    witness = item["witness"]
    result = grade(case, witness, truth)
    need(result["text_sha256"] == item["text_sha256"], "certificate digest differs")
    need(result["reencrypted"] == len(case.ciphertext)
         and certificate(case.packet(), witness, witness["plaintext"]), "independent replay differs")
    return result


def seal(job):
    tag, _, cap = job
    timing_path = WORK / "outputs" / f"{tag}.timing.json"
    timing = read(timing_path) if timing_path.exists() else children([job])[tag]
    need(timing["cap_seconds"] == cap, f"{tag}: saved cap differs")
    saved = timing.get("saved_before_kill")
    path = WORK / "outputs" / f"{tag}.json"
    if saved is None and path.exists():
        saved = pin(path)
    need(timing["returncode"] == 0 or timing["watchdog"],
         f"{tag}: child error, see {timing['log']['path']}")
    return dict(output=saved, timing=timing, cap=cap)


def grade_pool(spec, sealed, answer=None):
    global np
    import numpy as np

    case = parse(checked(spec["input"]))
    raw = read(checked(sealed["output"])) if sealed["output"] else {}
    truth = None
    if answer is not None:
        original = replace(case, names={}, moves={})
        key = read(checked(answer))
        truth = key["plaintext"]
        witness = {"witness": key, "text_sha256": text_hash(key["plaintext"])}
        need(validate(original, witness, truth)["correct"] == 1027, "planted replay differs")
    verified, eligible, seen = [], [], set()
    for rank, item in enumerate(raw.get("certificates", []), 1):
        row = validate(case, item, truth)
        need(row["text_sha256"] not in seen, "duplicate certificate")
        seen.add(row["text_sha256"])
        elapsed = item["seconds"] + raw["solver_startup_seconds"]
        row.update(rank=rank, seconds=elapsed, all_differences_equivalent=truth is not None,
                   eligible=elapsed <= sealed["cap"] and item["peak_rss_bytes"] < 4 * GIB)
        verified.append(row)
        if row["eligible"]:
            eligible.append((item["witness"], row))

    lang = spec["language"]
    scoring = read(OLD / "FREEZE.json")["scoring"]
    score_case = case.packet() | dict(lm_path=asset(lang, "lm"), S_path=asset(lang, "S"))
    texts = matrix([key for key, _ in eligible], score_case)
    four = scores(texts, score_case, 4)
    five = scores(texts, score_case, 5)
    for index, (_, row) in enumerate(eligible):
        row.update(old4=float(four[index]), S=float(five[index]))
    r2 = applyrule("R2", texts, five, four)
    r0 = applyrule("R0", texts, five, four)
    r2 = eligible[r2][1] if r2 is not None else None
    guarded = None
    if r0 is not None:
        known = [[x is not None for x in row] for row in case.crib]
        quality = features(texts[r0], known, lang, ("worst_message",))
        candidate = eligible[r0][1]
        candidate.update(worst_message=quality["worst_message"])
        if allows("worst_message", scoring["thresholds"], quality, lang, known):
            guarded = candidate
    best_correct = max((row for _, row in eligible if row["correct"] is not None),
                       key=lambda row: row["correct"], default=None)
    best_language = max((row for _, row in eligible), key=lambda row: row["S"], default=None)
    solver = {name: raw[name] for name in ("status", "initial_cnf", "current_cnf", "policy",
              "topology", "build_and_root_seconds", "sat", "complete_sat_models",
              "rejected_partial_models", "duplicate_text_models", "deepest_model_replay_by_message")
              if name in raw}
    return dict(solver=solver, all_verified=len(verified), pool=len(eligible),
                certificate_grades=verified, best_correct=best_correct, best_language=best_language,
                C1=r2 or guarded, C1_source="R2" if r2 else "R0_guarded" if guarded else None,
                R2=r2, R0_guarded=guarded, readable_scores=int(np.count_nonzero(four >= scoring["floor"])))


def run_pool(tag, spec, cap, limit=POOL_LIMIT):
    return seal(sat_job(tag, POOL, checked(spec["input"]), checked(spec["root"]), cap, limit, "adaptive"))


def toy_oracle():
    references = Path("results/clause716_1409_20261118")
    historical = read(references / "RUN_toy_B.json")
    source = checked(historical["input"], Path("generated/sc1409/runs/toy.txt"))
    case = parse(source)
    spec = prepare_case("toy", case, "en")
    cards = tuple(range(case.n))
    moves = [row for row in permutations(cards) if legal_row(row, case.n, case.readers, 1)]
    forced = {case.readers[k[0]]: ct[0] for k, ct in zip(case.crib, case.ciphertext, strict=True)}
    observed = Counter()
    for q in permutations(cards):
        if any(q[site] != glyph for site, glyph in forced.items()):
            continue
        for row in moves:
            key = dict(q=list(q), T=[list(cards), list(row)])
            text = decrypt(case.ciphertext, key, case.n, case.a)
            if text is None:
                continue
            if any(known is not None and known != x for crib, line in zip(case.crib, text, strict=True)
                   for known, x in zip(crib, line, strict=True)):
                continue
            need(certificate(case.packet(), key, text), "invalid exhaustive toy witness")
            observed[tuple(map(tuple, text))] += 1
    sealed = run_pool("toy", spec, 60)
    raw = read(checked(sealed["output"]))
    for item in raw["certificates"]:
        validate(case, item)
    texts = {tuple(map(tuple, item["witness"]["plaintext"])) for item in raw["certificates"]}
    need(raw["status"] == "EXHAUSTED" and texts == set(observed) and texts, "toy differs from brute force")
    return dict(spec=spec, sealed=sealed, distinct_texts=len(texts),
                compatible_keys=sum(observed.values()), row_catalogue=len(moves))


def stage0():
    if not (OUT / "STAGE0_START.json").exists():
        checkpoint("STAGE0_START", status="REBUILDING")
    old = read(OLD / "FREEZE.json")
    need(version("python-sat") == old["pysat"] and sys.version.split()[0] == old["python"],
         "solver runtime version differs")
    for item in old["source_pins"]:
        checked(item)
    # These modules are byte-for-byte copies of the verified pushed engine.
    checked_sources = []
    for name in ("cn1420_pool.py", "sc1409_sat.py", "sc1409_replay_sat.py"):
        source = Path("scripts") / name
        local = WORK / "stock" / name
        shutil.copyfile(source, local)
        checked(pin(source), local)
        py_compile.compile(str(local), cfile=str(local.with_suffix(".pyc")), doraise=True)
        checked_sources.append(pin(local))
    for expected in old["scoring"]["assets"]:
        name = Path(expected["path"]).name
        source = Path("generated/dm1424/assets") / name
        target = WORK / "assets" / name
        shutil.copyfile(checked(expected, source), target)
        checked(expected, target)
    source = Path("scripts/mb1405_decode.cpp").read_text()
    before = "for(int p=0;p<a+1;++p)for(int r=0;r<n;++r)"
    need(source.count(before) == 1, "pinned root patch differs")
    ROOT_SOURCE.write_text(source.replace(before, "for(int p=0;p<a+states;++p)for(int r=0;r<n;++r)"))
    checked(read("results/satmove83_1408_20261118/STAGE1.json")["generated_source"], ROOT_SOURCE)
    build_receipt = WORK / "outputs/root_build.timing.json"
    if build_receipt.exists() and ROOT_TOOL.exists():
        build = read(build_receipt)
        need(build["returncode"] == 0 and build["reaped"], "root build did not exit cleanly")
    else:
        build = child("root_build", ["clang++", "-O3", "-std=c++17", "-Wno-deprecated-declarations",
                                     "-I", "scripts", ROOT_SOURCE, "-o", ROOT_TOOL], 120)

    case = parse("generated/cr1413/inputs/en1_3_8_base.txt")
    need((case.n, case.a, sum(x is not None for row in case.crib for x in row)) == (29, 27, 385),
         "1413 en1 has different framing")
    replay_timing = WORK / "outputs/cr_en1_pin.timing.json"
    if replay_timing.exists():
        tag = "cr_en1_pin"
        source = WORK / "inputs" / f"{tag}.txt"
        trimmed = WORK / "inputs" / f"{tag}.root-input.txt"
        root = WORK / "inputs" / f"{tag}.root.json"
        rendered = parse(source)
        need((case.ciphertext, case.crib, case.names, case.moves) ==
             (rendered.ciphertext, rendered.crib, rendered.names, rendered.moves),
             "saved 29-card input differs from the reference")
        spec = dict(input=pin(source), language="en", source=pin(trimmed), root=pin(root),
                    timing=read(WORK / "outputs/cr_en1_pin_root.timing.json"),
                    status=read(root)["status"],
                    known_lengths=[sum(x is not None for x in row) for row in case.crib])
    else:
        spec = prepare_case("cr_en1_pin", case, "en")
    expected = read(OLD / "MAIN38B_cr_en1.json")
    prefix_size = 3
    sealed = run_pool("cr_en1_pin", spec, 1380, prefix_size)
    answer = pin("generated/cr1413/answers/en1.json")
    graded = grade_pool(spec, sealed, answer)
    need(graded["solver"].get("initial_cnf") == expected["solver"]["initial_cnf"],
         "29-card starting formula differs")
    hashes = [row["text_sha256"] for row in graded["certificate_grades"]]
    need(hashes == expected["text_hashes"][:prefix_size], f"29-card certificate prefix differs: {hashes}")
    need(graded["R0_guarded"] and graded["R0_guarded"]["correct"] == 1027
         and graded["R0_guarded"]["text_sha256"] == expected["grading"]["R0_guarded"]["text_sha256"],
         "29-card guarded R0 did not reproduce the exact answer")
    checkpoint("STAGE0", status="PASS", sources=checked_sources, root_source=pin(ROOT_SOURCE),
               root_binary=pin(ROOT_TOOL), build=build, input=spec, answer=answer, sealed=sealed,
               expected_prefix=expected["text_hashes"][:prefix_size], scored=graded, toy=toy_oracle(),
               deck_parameter="Existing case.n and native n, no engine edits")


DOMAIN = Path("results/domain43_1424_20261118")
DM = Path("generated/dm1424")
JP = Path("generated/jp1425")
HANDOFF_LIMIT = 1007
MEMORY_ADMISSION = int(3.5 * GIB)


def practice_case(path):
    packet = read(path)
    case = Case(packet["n"], packet["a"], {}, {}, packet["ciphertext"], packet["crib"], "-", "-")
    need((case.n, case.a, len(case.ciphertext), sum(map(len, case.ciphertext))) == (43, 27, 9, 1027),
         f"{path}: framing differs")
    need(case.readers == packet["readers"], f"{path}: supplied readers differ")
    return case, packet["language"]


def prepare_panel():
    panel = {}
    manifests = (DOMAIN / "BULK_MANIFEST.json", Path("results/joint43_1425_20261118/BULK_MANIFEST.json"))
    pins = {item["path"]: item for manifest in manifests for item in read(manifest)["files"]}
    domain_inputs = {
        "1315001": (DM, ("90", "75")),
        "1315004": (DM, ("90", "75")),
        "fresh_en": (JP, ("75",)),
        "fresh_fi": (JP, ("75",)),
    }
    for label, (base, fractions) in domain_inputs.items():
        source = base / "inputs" / f"{label}.json"
        answer = base / "answers" / f"{label}.json"
        case, language = practice_case(checked(pins[str(source)]))
        answer_pin = pins[str(answer)]
        checked(answer_pin)
        for fraction in fractions:
            renamed = f"{label}_{fraction}"
            if fraction == "90":
                # Use exactly the per-message prefixes opened in the 1424 panel.
                prior = DM / "inputs" / ("panel_en.txt" if label == "1315001" else "panel_fi.txt")
                native = parse(checked(pins[str(prior)]))
                need(native.ciphertext == case.ciphertext and native.readers == case.readers
                     and not native.names and set(native.moves) <= {0}, "1424 panel key or framing differs")
                selected = replace(case, crib=native.crib)
                need(all(x is None or x == y
                         for old, new in zip(case.crib, selected.crib, strict=True)
                         for x, y in zip(old, new, strict=True)), "1424 90% crib differs on the 75% prefix")
            else:
                selected = case
            spec = prepare_case(renamed, selected, language)
            need(sum(spec["known_lengths"]) == (920 if fraction == "90" else 766), "wrong crib size")
            panel[renamed] = dict(**spec, label=label, fraction=int(fraction),
                                  source_packet=pins[str(source)], answer=answer_pin)

    null_source = checked(read(DOMAIN / "NULL_PACKET.json")["input"])
    null, language = practice_case(null_source)
    for fraction in (90, 75):
        mask = parse(checked(panel[f"1315001_{fraction}"]["input"])).crib
        crib = [[value if x is not None else None for value, x in zip(a, b, strict=True)]
                for a, b in zip(null.crib, mask, strict=True)]
        need(crib == mask, "null and English crib differ")
        spec = prepare_case(f"null_{fraction}", replace(null, crib=crib), language)
        panel[f"null_{fraction}"] = dict(**spec, label="1424099", fraction=fraction,
                                        source_packet=pin(null_source), answer=None)
    return panel


def supplied_controls(spec):
    source = parse(checked(spec["input"]))
    planted = read(checked(spec["answer"]))
    moves = dict(enumerate(planted["T"]))
    names = dict(enumerate(planted["q"]))
    physical_case = replace(source, names=names, moves=moves)
    prefixes = [row[:n] for row, n in zip(planted["plaintext"], spec["known_lengths"], strict=True)]
    ciphertext = [row[:n] for row, n in zip(source.ciphertext, spec["known_lengths"], strict=True)]
    need(encrypt(prefixes, planted, source.n, source.a) == ciphertext, "true prefix does not replay")
    identity = list(range(source.n))
    for index, row in moves.items():
        if row == identity or not legal_row(identity, source.n, source.readers, index):
            continue
        wrong = moves | {index: identity}
        mismatch = encrypt(prefixes, {"q": planted["q"], "T": list(wrong.values())}, source.n, source.a)
        if mismatch != ciphertext:
            break
    else:
        raise ValueError("no legal wrong row with a known-prefix conflict")
    return dict(true=prepare_case("supplied_true", physical_case, spec["language"]),
                wrong=prepare_case("supplied_wrong", replace(physical_case, moves=wrong), spec["language"]),
                wrong_letter=index, wrong_test="Replace the first replay-inconsistent active row with legal identity.")


def count_cnf(tag, spec):
    output = WORK / "outputs" / f"{tag}.json"
    timing = child(tag, [PYTHON, "-B", "scripts/cq1429_child.py", checked(spec["input"]),
                         checked(spec["root"]), output], 300)
    return dict(output=pin(output), timing=timing, **read(output))


def run_git(*args):
    return subprocess.run(["git", "-c", "pack.threads=1", *args], check=True,
                          capture_output=True, text=True, timeout=50).stdout.strip()


def publish(message, paths):
    run_git("add", "--", *paths)
    subprocess.run([PYTHON, "-B", "scripts/check_artifact_budget.py"], check=True, timeout=30)
    run_git("diff", "--cached", "--check")
    run_git("commit", "-m", message)
    revision = run_git("rev-parse", "HEAD")
    for attempt in range(1, 7):
        try:
            run_git("push", "origin", "main")
            break
        except subprocess.CalledProcessError as error:
            print(f"push attempt {attempt}: {error.stderr.strip()}", flush=True)
            if "[rejected]" not in error.stderr or attempt == 6:
                raise
            run_git("pull", "--rebase", "origin", "main")
            revision = run_git("rev-parse", "HEAD")
    return revision


def stage1():
    need(read(OUT / "STAGE0.json")["status"] == "PASS", "the 29-card pin must pass")
    checkpoint("STAGE1_START", status="PREPARING")
    panel = prepare_panel()
    controls = supplied_controls(panel["1315001_90"])
    sizes = {fraction: count_cnf(f"size_{fraction}", panel[f"1315001_{fraction}"])
             for fraction in (90, 75)}
    plan = checkpoint("PILOT_FREEZE", status="FROZEN_BEFORE_43_CARD_SOLVES",
                      parent_freeze=pin(OLD / "FREEZE.json"),
                      stage0=pin(OUT / "STAGE0.json"), panel=panel, controls=controls, sizes=sizes,
                      probe_seconds=300, admission_peak_bytes=MEMORY_ADMISSION,
                      control_results_required={"true": "1027/1027", "wrong": "UNSAT"},
                      main_90_seconds=1800, main_75_seconds=1200, null_seconds=600,
                      selector="C1 uses R2 first, then guarded R0, with the packet's language.",
                      continuation="75% requires an eligible 75% probe and at least one 90% C1 return at 1007/1027 or better.",
                      null_rule="Run the frozen 1424 suffix shuffle at the 75% reveal when that stage runs. If any 90% case returns and 75% is withheld, run the same null at its original 90% reveal.",
                      clean_null="A completed or capped evaluable run with zero scores at or above the frozen readability floor, with all selectors abstaining.",
                      transfer="At least three of four 75% cases at 1007/1027 or better under C1 with full legal replay and a clean null. Practice transfer only.",
                      drop_order=["fresh_fi_75", "fresh_en_75"])
    commit = publish("Freeze CLAUSE43 size pilot and practice settings",
                     ["scripts/cq1429_runtime.py", "scripts/cq1429_run.py", "scripts/cq1429_child.py",
                      "scripts/cq1429_gate.py", str(OUT)])
    checkpoint("PILOT_PUBLICATION", commit=commit)
    check_gate("PILOT_PUBLICATION")
    result = {}
    for tag, answer in (("true", panel["1315001_90"]["answer"]), ("wrong", None)):
        spec = controls[tag]
        sealed = run_pool(f"supplied_{tag}", spec, 300, 1)
        checkpoint(f"CONTROL_{tag.upper()}_SEALED", **sealed)
        grades = grade_pool(spec, sealed, answer)
        result[tag] = grades
        if tag == "true":
            need(grades["pool"] == 1 and grades["best_correct"]["correct"] == 1027,
                 "true 43-card control did not return 1027/1027")
        else:
            need(grades["pool"] == 0 and grades["solver"].get("status") in {"UNSAT", "UNSAT_ROOT"},
                 "wrong 43-card control did not prove UNSAT")
        checkpoint(f"CONTROL_{tag.upper()}", **grades)
        check_gate(f"CONTROL_{tag.upper()}")

    probes = {}
    for fraction in (90, 75):
        spec = panel[f"1315001_{fraction}"]
        sealed = run_pool(f"probe_{fraction}", spec, 300)
        raw = read(checked(sealed["output"])) if sealed["output"] else {}
        initial = raw.get("initial_cnf")
        if initial:
            need(initial == sizes[fraction]["initial_cnf"], "count-only formula differs from native builder")
        peak = sealed["timing"]["peak_rss_bytes"]
        admitted = bool(initial and peak < MEMORY_ADMISSION and sealed["timing"]["watchdog"] != "memory")
        probes[str(fraction)] = dict(sealed=sealed, initial_cnf=initial,
                                    build_seconds=raw.get("build_and_root_seconds"),
                                    current_cnf=raw.get("current_cnf"), sat=raw.get("sat"),
                                    candidate_count=len(raw.get("certificates", [])),
                                    status=raw.get("status"), peak_rss_bytes=peak, admitted=admitted)
        checkpoint(f"PROBE_{fraction}", **probes[str(fraction)])
        check_gate(f"PROBE_{fraction}")
    admitted = [int(fraction) for fraction, row in probes.items() if row["admitted"]]
    checkpoint("STAGE1", status="PASS", pilot_commit=commit, controls=result,
               sizes={key: row["initial_cnf"] for key, row in sizes.items()}, probes=probes)
    checkpoint("PROTOCOL", status="FROZEN_BEFORE_MAIN", pilot_commit=commit,
               pilot_plan=pin(OUT / "PILOT_FREEZE.json"), stage1=pin(OUT / "STAGE1.json"),
               admitted_fractions=admitted, settings={key: plan[key] for key in
                   ("main_90_seconds", "main_75_seconds", "null_seconds", "selector", "continuation",
                    "null_rule", "clean_null", "transfer", "drop_order")})
    commit = publish("Freeze CLAUSE43 protocol after measured memory probes", [str(OUT)])
    checkpoint("PROTOCOL_PUBLICATION", commit=commit)


def frozen_panel():
    publication = read(OUT / "PROTOCOL_PUBLICATION.json")
    run_git("merge-base", "--is-ancestor", publication["commit"], "origin/main")
    protocol = read(OUT / "PROTOCOL.json")
    plan = read(checked(protocol["pilot_plan"]))
    return protocol, plan["panel"]


def practice_run(tag, panel, cap):
    spec = panel[tag]
    sealed = run_pool(f"main_{tag}", spec, cap)
    checkpoint(f"RUN_{tag}_SEALED", **sealed)
    grades = grade_pool(spec, sealed, spec["answer"])
    receipt = checkpoint(f"RUN_{tag}", practice_only=True, known=sum(spec["known_lengths"]),
                         cap=cap, peak_rss_bytes=sealed["timing"]["peak_rss_bytes"],
                         stop=sealed["timing"]["watchdog"] or grades["solver"].get("status"),
                         **grades)
    check_gate(f"RUN_{tag}")
    return receipt


def stage2():
    protocol, panel = frozen_panel()
    checkpoint("STAGE2_START", status="RUNNING", admitted=protocol["admitted_fractions"])
    if 90 not in protocol["admitted_fractions"]:
        checkpoint("STAGE2", status="WITHHELD_BY_MEMORY_RULE", cases=[], continue_75=False,
                   any_return=False)
        return
    results = [practice_run(tag, panel, protocol["settings"]["main_90_seconds"])
               for tag in ("1315001_90", "1315004_90")]
    success = any(row["C1"] and row["C1"]["correct"] >= HANDOFF_LIMIT for row in results)
    checkpoint("STAGE2", status="COMPLETE", cases=[pin(OUT / f"RUN_{tag}_90.json")
               for tag in ("1315001", "1315004")], any_return=any(row["C1"] for row in results),
               reached_98_percent=success,
               continue_75=success and 75 in protocol["admitted_fractions"])


def stage3():
    from cq1429_runtime import awake, deadline, RESERVE

    protocol, panel = frozen_panel()
    stage2_result = read(OUT / "STAGE2.json")
    checkpoint("STAGE3_START", status="CHECKING_CONTINUATION")
    settings = protocol["settings"]
    if not stage2_result["continue_75"]:
        result = None
        if stage2_result["any_return"]:
            result = practice_run("null_90", panel, settings["null_seconds"])
        status = "WITHHELD_NO_ELIGIBLE_90_RETURN"
        if stage2_result.get("reached_98_percent"):
            status = "WITHHELD_BY_75_MEMORY_RULE"
        checkpoint("STAGE3", status=status, cases=[], null=result, transfer=False)
        return
    cases = ["1315001_75", "1315004_75", "fresh_en_75", "fresh_fi_75"]
    drops = []
    # Reserve the required null and closeout before admitting another plant.
    plant_cap = settings["main_75_seconds"]
    null_cap = settings["null_seconds"]
    while len(cases) > 2 and deadline() - awake() <= len(cases) * plant_cap + null_cap + RESERVE + 120:
        drop = cases.pop()
        need(drop == settings["drop_order"][len(drops)], "stage 3 drop order differs")
        drops.append(drop)
    rows = [practice_run(tag, panel, plant_cap) for tag in cases]
    null = practice_run("null_75", panel, null_cap)
    clean = (null["stop"] in {"time", "CAPPED", "UNSAT", "UNSAT_ROOT", "EXHAUSTED", "TEXT_LIMIT"}
             and bool(null["solver"])
             and null["C1"] is None and null["R2"] is None and null["R0_guarded"] is None
             and null["readable_scores"] == 0)
    passes = sum(bool(row["C1"] and row["C1"]["correct"] >= HANDOFF_LIMIT) for row in rows)
    transfer = passes >= 3 and clean
    checkpoint("STAGE3", status="COMPLETE", cases=[pin(OUT / f"RUN_{tag}.json") for tag in cases],
               dropped_for_time=drops, null=pin(OUT / "RUN_null_75.json"), null_clean=clean,
               eligible_passes=passes, denominator=4, transfer=transfer)
    if transfer:
        (OUT / "HANDOFF.md").write_text(
            "# Proposed fresh 43-card practice gate\n\n"
            "Freeze a fresh blind gate on four new balanced English and Finnish L1249, 43-card "
            "plants and a matched 75% shuffled-suffix null. Supply readers and reveal 766 "
            "known characters with card names and moves unknown. Use the unchanged adaptive "
            "engine, C1, 1,200 s per plant and 600 s on the null, with the 4 GiB watchdog. "
            "Seal the results before reading answers. Require 3 of 4 at 1,007/1,027 or more "
            "with legal, exact nine-message replay for both witnesses and a clean null. "
            "This handoff contains no generated packets.\n")


def main():
    configure()
    stages = {"0": stage0, "1": stage1, "2": stage2, "3": stage3}
    for number in sys.argv[1:]:
        check_gate(f"STAGE{number}_START")
        try:
            stages[number]()
        except Exception as error:
            checkpoint(f"STAGE{number}_ERROR", status="STOPPED", error=repr(error))
            check_gate(f"STAGE{number}_STOP")
            raise
        check_gate(f"STAGE{number}_END")


if __name__ == "__main__":
    main()
