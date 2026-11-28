"""Run the frozen stage gates for the synthetic WindowDeck experiment."""

from fractions import Fraction
from hashlib import sha256
from importlib.metadata import version
import resource
import shutil
import subprocess
import sys
import time

from ft1578_runtime import ROOT, awake, environment, pin, read, utc, verify, write

OUT = ROOT / "results/windowdeck_2007_20261128"
WORK = OUT / "generated"
EXECUTABLE = WORK / "wd2007-v1"
BUILD = ["clang++", "-std=c++20", "-O3", "-Wall", "-Wextra", "-Werror"]
SOURCE = ROOT / "scripts/wd2007_v1.cpp"
DR = "baa324048"
START = read(OUT / "START.json")


def deadline():
    return START["start_awake"] + START["awake_limit_s"] - 150


def check():
    if awake() >= deadline():
        raise TimeoutError("Stage reached the awake deadline with 150 seconds reserved for closeout")


def checkpoint(label, **fields):
    path = OUT / f"{label}.json"
    if path.exists():
        raise FileExistsError(path)
    write(path, dict(utc=utc(), awake_s=round(awake() - START["start_awake"], 3), **fields))
    print(label, fields.get("status", ""), flush=True)


def stage(label):
    check()
    checkpoint(f"{label}_START", deadline_awake=deadline())


def total_cpu():
    children = resource.getrusage(resource.RUSAGE_CHILDREN)
    return time.process_time() + children.ru_utime + children.ru_stime


def git_source(revision, relative):
    return subprocess.check_output(["git", "show", f"{revision}:{relative}"], cwd=ROOT, timeout=15)


def origin_reader():
    known = {}
    for name in ("dr2003_v1.cpp", "dr2003_run.py", "dr2003_grade.py"):
        path = f"scripts/{name}"
        content = git_source("origin/main", path)
        assert content == git_source(DR, path)
        known[name] = sha256(content).hexdigest()
    return known


def prepare():
    from wd2007_archive import Detector
    from wd2007_cases import BOOK_RECIPE, CONTROLS, load_sources, seed
    from wd2007_model import toy_checks
    from wd2007_search import CEILING_CPU, ORACLE_CPU, PROOF_SECONDS, READER_CPU, WITHHELD_CPU

    stage("FREEZE")
    detector = Detector(WORK)
    _, _, sources = load_sources(WORK / "sources")
    subprocess.run([*BUILD, str(SOURCE), "-o", str(EXECUTABLE)], check=True, timeout=60)
    files = ("wd2007_archive.py", "wd2007_cases.py", "wd2007_model.py", "wd2007_run.py",
             "wd2007_search.py", "wd2007_v1.cpp", "wj1969_cases.py", "wj1969_windows.py",
             "fs1883_geometry.py", "eg1279_detect.cpp")
    checkpoint("PROTOCOL", status="FROZEN_BEFORE_DRAW",
               model="83 positions, unit advance, 16 moved sites, shared-prefix schedule bits",
               objective="One vote per distinct ordered glyph arrow within each separate detected window if D0 R_right inv(R_left) inv(D0) maps its first glyph to its second. Each arrow may fail independently. No reader-bank constraint in the window objective. Compare scores as exact fractions of available votes across sheets.",
               oracle="Native and scalar checks on all planted windows and detected literal copies. For each known complete hypothesis, test all one-transposition alternatives at fixed move and true schedule, and a 3-CPU-second joint hot-start search. Higher score or a non-gauge tie that cannot replay at its own move falsifies the joint planted objective. If neither is witnessed, use the frozen exact joint decision model. Require 7/8 certified successes. Never retune on these sheets.",
               replay_equivalence="At the candidate move, enumerate all 83 possible space reader sites. Each determines all space times from ciphertext. A legal bank must include the space site, include all occupied letter sites, forbid adjacent sites, extend to 27 readers and obey the no-double predicate. Replay-equivalent ties are allowed.",
               gauge="Minimize transposition distance over the full AGL(1,83) affine orbit; also report rotation-only after both decks are in unit coordinates.",
               ceiling="Supply move and all true pre-window space decisions, optimize the same vote score with single-worker CP-SAT, bound forced positions across optimal completions and record the first sealed result's distances. Stop if 3/4 sealed positions are over 16 swaps away.",
               withheld="Four dev plants plus one copy-span-preserving glyph shuffle and one W4 using the same copied words. 3/4 plants must be within 16 swaps on the full affine metric and strictly above both optimized control fractions. Retain inputs and seal all outputs before grading.",
               chain="Unchanged dr2003-v1 Mode 1, in gauge with advance 1, from each recovered deck. Accept only a legal exact nine-body replay. Require 3/4 plants and 0/2 controls. Feasibility only.",
               budgets=dict(oracle_hot_cpu=ORACLE_CPU, oracle_proof_wall_s=PROOF_SECONDS,
                            ceiling_cpu_cap=CEILING_CPU, withheld_cpu=WITHHELD_CPU,
                            reader_cpu=READER_CPU, maximum_workers=2),
               cohorts=BOOK_RECIPE, controls=CONTROLS,
               seed_rule="First 8 bytes of SHA-256 wd2007-v1/<label>, big-endian",
               master_seeds={phase: {k: seed(f"source/{phase}/{k}/0") for k in recipe}
                             for phase, recipe in BOOK_RECIPE.items()},
               archived_reader_revision=DR, archived_reader_origin_hashes=origin_reader(),
               toolchain=dict(python=sys.version.split()[0], z3=version("z3-solver"),
                              ortools=version("ortools"),
                              clang=subprocess.check_output(["clang++", "--version"], text=True,
                                                            timeout=10).splitlines()[0]),
               evidence_only="Synthetic only. Synthetic framing and practice inputs are allowlisted through listed archive receipts. No Eye ciphertext or actual-input run.",
               detector=pin(WORK / "eg1279_detector.dylib"), detector_name=type(detector).__name__,
               source_pins=[pin(ROOT / "scripts" / path) for path in files], input_pins=sources,
               executable=pin(EXECUTABLE), build=BUILD, toy_checks=toy_checks(),
               exact_repeat="None in IDEAS and research map. CK1225 used external transport families, EF1247 checked conjugacy under keys, and 1969 used detected windows in a crib join.")


def intake():
    from wd2007_archive import Detector, replay_detector, replay_reader

    stage("INTAKE")
    started = total_cpu()
    archive = replay_reader(WORK / "archive")
    detector = replay_detector(Detector(WORK))
    checkpoint("INTAKE", cpu_s=round(total_cpu() - started, 6),
               archive_reader=archive, detector=detector)


def oracle():
    from wd2007_archive import Detector
    from wd2007_cases import load_sources, save_cases, seed
    from wd2007_model import check_windows
    from wd2007_search import inspect_oracle

    protocol = read(OUT / "PROTOCOL.json")
    for spec in [*protocol["source_pins"], protocol["detector"], protocol["executable"]]:
        verify(spec)
    stage("STAGE0")
    cpu = total_cpu()
    detector = Detector(WORK)
    frame, corpus, sources = load_sources(WORK / "sources")
    assert sources == protocol["input_pins"]
    cohorts = {name: save_cases(WORK, name, frame, corpus, detector, check)
               for name in ("oracle", "dev")}
    checkpoint("DRAWS", stage0_cpu_s=round(total_cpu() - cpu, 6), cohorts=cohorts)
    rows = {}
    for label, spec in cohorts["oracle"].items():
        check()
        packet = read(ROOT / verify(spec["packet"])["path"])
        answer = read(ROOT / verify(spec["answer"])["path"])
        cipher, windows = packet["ciphertext"], packet["windows"]
        plain = answer["plaintext"]
        exact = [w for w in windows if plain[w[0]][w[1]:w[1]+w[4]] == plain[w[2]][w[3]:w[3]+w[4]]]
        row = inspect_oracle(EXECUTABLE, packet, answer, seed(f"oracle/search/{label}"), deadline())
        row["detector_exact_copy_audit"] = check_windows(answer, cipher, exact)
        row["detector_windows"] = len(windows)
        write(WORK / "oracle" / f"{label}-result.json", row)
        compact = row | {"hot_search": {k: v for k, v in row["hot_search"].items() if k != "schedule"}}
        rows[label] = compact
        print(label, row["status"], row["planted_matches"], row["best_swap_matches"],
              row["hot_search"]["matches"], flush=True)
    passes = sum(row["status"] == "PASS" for row in rows.values())
    checkpoint("STAGE0", status="PASS" if passes >= 7 else "OBJECTIVE_ORACLE_MISS",
               passes=passes, total_cpu_s=round(total_cpu() - cpu, 6), rows=rows)


def ceiling_stage():
    from wd2007_model import affine_distance, space_schedule
    from wd2007_search import CEILING_CPU, ceiling

    if read(OUT / "STAGE0.json")["status"] != "PASS":
        raise RuntimeError("Stage 1 requires the objective oracle pass")
    stage("STAGE1")
    cases = read(OUT / "DRAWS.json")["cohorts"]["dev"]
    rows = {}
    for label, spec in cases.items():
        check()
        packet, key = (read(ROOT / verify(spec[k])["path"]) for k in ("packet", "answer"))
        rows[label] = ceiling(packet, key["separator_row"], space_schedule(key["plaintext"]),
                              min(CEILING_CPU, deadline() - awake()))
    checkpoint("STAGE1_SEAL", rows=rows)
    misses = 0
    unknown = 0
    for label, row in rows.items():
        if row["status"] != "OPTIMAL":
            unknown += 1
        if "deck" in row:
            truth = read(ROOT / cases[label]["answer"]["path"])["q"]
            row["distance"] = affine_distance(row["deck"], truth)
            row["unit_distance"] = affine_distance(row["deck"], truth, full=False)
            misses += row["status"] == "OPTIMAL" and row["distance"]["transpositions"] > 16
    checkpoint("STAGE1", status="CEILING_STOP" if misses >= 3 else "PASS",
               rows=rows, proven_optimum_far=misses, uncertified=unknown,
               total_cpu_s=sum(row["cpu_s"] for row in rows.values()))


def withheld_stage():
    from wd2007_archive import Detector
    from wd2007_cases import load_sources, make_controls, seed
    from wd2007_model import affine_distance
    from wd2007_search import run_native, WITHHELD_CPU

    if read(OUT / "STAGE1.json")["status"] != "PASS":
        raise RuntimeError("Stage 2 requires the information ceiling pass")
    stage("STAGE2")
    cases = read(OUT / "DRAWS.json")["cohorts"]["dev"]
    frame, _, _ = load_sources(WORK / "sources")
    controls = make_controls(WORK, frame, Detector(WORK), check)
    results = {}
    for label, spec in (cases | controls).items():
        check()
        packet = read(ROOT / verify(spec["packet"])["path"])
        results[label] = run_native(EXECUTABLE, packet, 0, seed(f"withheld/{label}"),
                                    WITHHELD_CPU, deadline())
    path = WORK / "dev" / "withheld-sealed.json"
    write(path, results)
    checkpoint("STAGE2_SEAL", control_packets=controls, sealed=pin(path))
    values = {k: Fraction(r["matches"], max(1, r["opportunities"])) for k, r in results.items()}
    control_maximum = max(values[k] for k in controls)
    rows, wins = {}, 0
    for label, item in results.items():
        row = {k: v for k, v in item.items() if k != "schedule"} | {"fraction": str(values[label])}
        if label in cases:
            truth = read(ROOT / verify(cases[label]["answer"])["path"])["q"]
            row["distance"] = affine_distance(item["deck"], truth)
            row["unit_distance"] = affine_distance(item["deck"], truth, full=False)
            row["beats_controls"] = values[label] > control_maximum
            wins += row["distance"]["transpositions"] <= 16 and row["beats_controls"]
        rows[label] = row
    complete = all(r["cpu_s"] >= WITHHELD_CPU for r in rows.values())
    checkpoint("STAGE2", status="PASS" if complete and wins >= 3 else "WITHHELD_STOP",
               matched_budgets=complete, plants_qualifying=wins, rows=rows,
               total_cpu_s=sum(r["cpu_s"] for r in rows.values()))


def reader_stage():
    from dc2006_model import legal_unit, reverse_replay
    from sz1996_practice import digest
    from wd2007_cases import seed
    from wd2007_search import READER_CPU

    if read(OUT / "STAGE2.json")["status"] != "PASS":
        raise RuntimeError("Stage 3 requires the withheld pass")
    stage("STAGE3")
    folder = WORK / "reader"
    folder.mkdir(exist_ok=True)
    content = git_source("origin/main", "scripts/dr2003_v1.cpp")
    assert sha256(content).hexdigest() == origin_reader()["dr2003_v1.cpp"]
    source = folder / "dr2003_v1.cpp"
    source.write_bytes(content)
    reader = folder / "dr2003-v1"
    subprocess.run([*BUILD, str(source), "-o", str(reader)], check=True, timeout=60)
    archived = read(ROOT / "results/cipheronly_2000_20261128/PROTOCOL.json")["model_pins"]
    models = {}
    for lang, item in archived.items():
        spec = item["pin"]
        reference = ROOT.with_name("NoitaEyePuzzle-lane3") / spec["path"]
        model = folder / f"{lang}.lm"
        if not model.exists():
            verify(spec, reference)
            shutil.copyfile(reference, model)
        verify(spec, model)
        models[lang] = model
    cases = read(OUT / "DRAWS.json")["cohorts"]["dev"]
    controls = read(OUT / "STAGE2_SEAL.json")["control_packets"]
    selected = read(ROOT / read(OUT / "STAGE2_SEAL.json")["sealed"]["path"])
    links = {}
    for label, fit in selected.items():
        check()
        original = (cases | controls)[label]
        glyphs = read(ROOT / verify(original["packet"])["path"])["ciphertext"]
        language = original.get("parent", label)[:2]
        fields = [[1, 1, seed(f"reader/{label}"), READER_CPU, deadline()], fit["deck"]]
        fields += [[len(body), *body] for body in glyphs]
        wire = "".join(" ".join(map(str, row)) + "\n" for row in fields)
        output = subprocess.run([str(reader), str(models[language])], input=wire, text=True,
                                capture_output=True, check=True, timeout=deadline()-awake()+2)
        target = folder / f"{label}.out"
        target.write_text(output.stdout)
        links[label] = pin(target)
    checkpoint("STAGE3_SEAL", outputs=links, binary=pin(reader))
    rows = {}
    for label, spec in links.items():
        lines = (ROOT / verify(spec)["path"]).read_text().splitlines()
        glyphs = read(ROOT / (cases | controls)[label]["packet"]["path"])["ciphertext"]
        deck, sites, row = [list(map(int, line.split())) for line in lines[4:7]]
        cpu = float(lines[2].split()[1])
        assert legal_unit(deck, sites, row)
        plain = reverse_replay(glyphs, deck, sites, row)
        rows[label] = dict(cpu_s=cpu, exact_nine_body_replay=plain is not None,
                           text_sha256=digest(plain) if plain is not None else None)
        if plain is not None:
            write(folder / f"{label}-plaintext.json", plain)
    reads = sum(rows[k]["exact_nine_body_replay"] for k in cases)
    nulls = sum(rows[k]["exact_nine_body_replay"] for k in controls)
    checkpoint("STAGE3", status="PASS" if reads >= 3 and not nulls else "READER_STOP",
               reads=reads, controls_read=nulls, rows=rows,
               total_cpu_s=sum(row["cpu_s"] for row in rows.values()))


def main():
    environment(WORK / "tmp")
    task = {"intake": intake, "prepare": prepare, "oracle": oracle, "ceiling": ceiling_stage,
            "withheld": withheld_stage, "reader": reader_stage}
    task[sys.argv[1]]()


if __name__ == "__main__":
    main()
