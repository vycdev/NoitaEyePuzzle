"""Rebuild opened practice puzzles and run the frozen 360-letter comparison."""
import ctypes
import os
from pathlib import Path
import resource
import shutil
import signal
import subprocess
import sys
import time
from unittest.mock import patch

WORK = Path("generated/ep1561")
OUT = Path("results/easyplant360_1561_20261121")
LANE1 = Path.home() / "code/NoitaEyePuzzle"
PY = Path.home() / "eyeloop/venv/bin/python"
SCRIPT = Path("scripts/ep1561_run.py")
CAP = 1200
GIB = 1 << 30
TAGS = ("en0", "en1", "fi1", "fi0")
GEOMETRY = Path("results/eyegeom_1279_20261110/EYE_GEOMETRY.json")
CONTRACT = Path("results/editcells_1267_20261110/REPAIRED_CONTRACT.json")
SPECS = {1544: "copytie29", 1547: "eyegate360", 1549: "tiecore360", 1550: "tiewall360",
         1553: "tieblind360", 1554: "tietrim360", 1557: "tiebag360", 1558: "tiecorrob360"}

for folder in ("tmp", "cache", "assets", "inputs", "outputs", "certificates", "archive"):
    (WORK / folder).mkdir(parents=True, exist_ok=True)
def owned_environment():
    environment = os.environ.copy()
    for name in ("TMPDIR", "TMP", "TEMP"):
        environment[name] = str((WORK / "tmp").resolve())
    for name in ("XDG_CACHE_HOME", "CLANG_MODULE_CACHE_PATH", "PYTHONPYCACHEPREFIX"):
        environment[name] = str((WORK / "cache").resolve())
    return environment


os.environ.update(owned_environment())
for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS",
             "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS",
             "RAYON_NUM_THREADS"):
    os.environ[name] = "1"
os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
os.environ["PYTHONHASHSEED"] = "0"
ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)

from cn1420_run import resident
from cr1413_common import opening, recipe
from cr1413_prepare import source_corpus
from cr1558_rules import direct_supports, pairs, partition
from ds1484_packets import decrypt, encrypt, replay
from lb1394_common import awake, utc
from lf1458_family import make_context
from sc1409_replay_io import parse, pin, read, text_hash, write

START = read(OUT / "START.json")["awake_start"]
END = START + 12600


def check_clock(reserve=0):
    assert shutil.disk_usage(WORK).free >= 6 * GIB, "Free disk below 6 GiB"
    assert awake() + reserve < END, "Awake time limit"


def checkpoint(label, **data):
    check_clock()
    row = dict(utc=utc(), awake_seconds=round(awake() - START, 3),
               free_bytes=shutil.disk_usage(WORK).free, **data)
    write(OUT / f"{label}.json", row)
    print(label, row["awake_seconds"], data.get("status", ""), flush=True)


def halt(signum, _frame):
    raise InterruptedError(signum)


signal.signal(signal.SIGTERM, halt)


def child(label, cap, command):
    check_clock(cap + 120)
    launched = awake()
    argv = list(map(str, command(launched) if callable(command) else command))
    logfile = WORK / "tmp" / f"{label}.log"
    peak, watchdog = 0, None
    began = utc()
    with logfile.open("w") as log:
        proc = subprocess.Popen(argv, stdout=log, stderr=subprocess.STDOUT, env=owned_environment())
        try:
            while True:
                peak = max(peak, resident(proc.pid))
                pid, status, metrics = os.wait4(proc.pid, os.WNOHANG)
                if pid:
                    break
                if peak >= 4 * GIB or awake() >= launched + cap:
                    watchdog = "memory" if peak >= 4 * GIB else "time"
                    proc.kill()
                    _, status, metrics = os.wait4(proc.pid, 0)
                    break
                time.sleep(.2)
            proc.returncode = os.waitstatus_to_exitcode(status)
        finally:
            if proc.returncode is None:
                proc.kill()
                proc.wait()
    peak = max(peak, metrics.ru_maxrss)
    if peak >= 4 * GIB:
        watchdog = "memory"
    timing = dict(command=argv, started_utc=began, budget_seconds=cap,
                  awake_seconds=round(awake() - launched, 6),
                  cpu_seconds=metrics.ru_utime + metrics.ru_stime, peak_rss_bytes=peak,
                  watchdog=watchdog, returncode=proc.returncode, reaped=True, log=pin(logfile))
    write(WORK / "outputs" / f"{label}.timing.json", timing)
    return timing


def old(step, file):
    return Path(f"results/{SPECS[step]}_{step}_20261121") / f"{file}.json"


def copy(source, identity, expected=None):
    target = WORK / "archive" / identity / source.name
    target.parent.mkdir(parents=True, exist_ok=True)
    if not target.exists():
        shutil.copyfile(source, target)
    spec = pin(target)
    original = expected or pin(source)
    assert all(spec[name] == original[name] for name in ("bytes", "sha256")), source
    return target


def background():
    geometry = read(GEOMETRY)
    edges = [tuple(map(tuple, pair)) for pair in geometry["S3"]["fixed_background"]]
    groups = partition(geometry["lengths"], edges)
    assert len(groups) == 901 and len(pairs(groups)) == 257
    return [group for group in groups if len(group) > 1]


def local_case(path):
    case = parse(path)
    case.lm, case.source_model = (str(WORK / "assets" / Path(p).name)
                                  for p in (case.lm, case.source_model))
    return case


def source_and_key(geometry, corpus, seeds, cards, edited_cells):
    env = recipe()
    if edited_cells is not None:
        layout = geometry["S3"]
        holes = set(map(tuple, edited_cells))
        retained = [p for p in direct_supports(layout["windows"]) if not holes.intersection(p)]
        branch = dict(layout, edit_cells=edited_cells, retained_copy_equalities=retained)
        env["geometry"] = lambda: dict(geometry, S3=branch)
    text, provenance = env["source"](corpus, seeds["text"], "P")
    readers = [cards * x // 27 for x in range(27)]
    ring = make_context(readers)
    key, retries = ring["keygen"](seeds["key"], cards)
    key["plaintext"] = text
    ciphertext = ring["encrypt"](text, key, cards)
    assert ciphertext == encrypt(text, key["q"], key["T"], readers)
    assert decrypt(ciphertext, key["q"], key["T"], readers,
                   [[None] * len(row) for row in text]) == text
    assert opening(ciphertext, geometry["opening_pairs"], env["lcp"])
    return ciphertext, key, provenance, retries


def get_rows():
    for cohort in ("1544", "1547-original", "1547-replacement", "1554", "1558"):
        step = int(cohort[:4])
        for tag in TAGS:
            if step == 1544:
                row = read(old(step, "INPUTS"))["plants"][tag]
                book = dict(id=row["book"], title=row["title"], body=row["local_body"])
                case_label = f"{tag}-360"
                manifest = read(old(step, "INPUTS"))["labels"][case_label]
                if tag == "en0":
                    manifest = read(old(step, "MANIFEST_CORRECTION"))["corrected_row"]
                packet, root = manifest["packet"], manifest["root"]
                source = LANE1 / "generated/ct1544"
                answer = row["answer"]
            elif step == 1547:
                source = LANE1 / "generated/eg1547"
                replacement = cohort.endswith("replacement")
                prefix = "replacement/" if replacement else ""
                if replacement:
                    source /= "replacement"
                book = read(old(step, prefix + "SOURCE_RESERVATION"))["books"][tag]
                draws = copy(source / "evaluator/draws.json", cohort)
                seeds = copy(source / "evaluator/seeds.json", cohort)
                row = dict(read(draws)[tag], seeds=read(seeds)[tag])
                packet, root = (dict(path=f"generated/eg1547/{prefix}solver/inputs/{tag}{suffix}")
                                for suffix in (".txt", ".root.json"))
                answer = dict(path=f"generated/eg1547/{prefix}evaluator/{tag}.json",
                              sha256=read(old(step, prefix + "INPUTS"))["answer_sha256"][tag])
            else:
                row = read(old(step, "COHORT"))["plants"][tag]
                book = read(old(step, "SOURCE_RESERVATION"))["books"][tag]
                packet, root, answer = (row[k] for k in ("packet", "root", "answer"))
                source = Path("generated") / {1554: "tt1554", 1558: "cr1558"}[step]
            sources = source / "sources"
            body = (sources / f"{tag}.txt" if step == 1544 else
                    sources / (book["id"] if step == 1547 else tag) / "body.txt")
            if step == 1547 and not body.exists():
                pinned_body = Path(book["body"]["path"])
                assert "eg1547" in pinned_body.parts, pinned_body
                body = pinned_body if pinned_body.is_absolute() else LANE1 / pinned_body
            identity = f"{cohort}-{tag}"
            local_book = dict(book, body=pin(copy(body, identity, book["body"])))
            local = {}
            for field, spec in (("packet", packet), ("root", root), ("answer", answer)):
                path = Path(spec["path"])
                if step in (1544, 1547) and not path.is_absolute():
                    path = LANE1 / path
                loc = copy(path, identity, spec if "bytes" in spec else None)
                local[field] = pin(loc)
                assert not spec.get("sha256") or local[field]["sha256"] == spec["sha256"], path
            yield dict(cohort=cohort, tag=tag, language=tag[:2], book=local_book,
                       seeds=row["seeds"], ciphertext_sha256=row["ciphertext_sha256"],
                       edited_cells=row.get("edited_cells"), **local)


def planted_check():
    from ct1544_worker import matches, tied_builder
    from kn25_1493_checks import assumptions, check_key
    import kn25_1493_eager as eager
    from pysat.solvers import Cadical300

    rows = read(OUT / "STAGE0_INVENTORY.json")["plants"]
    spec = next(row for row in rows if (row["cohort"], row["tag"]) == ("1558", "en1"))
    case, key, root = (local_case(spec["packet"]["path"]), read(spec["answer"]["path"]),
                       read(spec["root"]["path"]))
    tied_spec = read(old(1558, "EN1_QUALITY"))["plant"]["tie_files"]["filtered"]
    copied = copy(Path(tied_spec["path"]), "1558-en1-tied", tied_spec)
    trimmed = read(copied)["nonsingleton_classes"]
    result = {}
    for label, groups in (("background", background()), ("trimmed", trimmed)):
        with Cadical300() as solver:
            solver.configure({"seed": 1409})
            model = tied_builder(eager.build, groups)(solver, case, root, "E+P")
            if label == "background":
                check_key(model, solver, key, "eager")
                result[label] = "SAT"
            else:
                assert not matches(key["plaintext"], groups)
                assert not solver.solve(assumptions=assumptions(model, key))
                result[label] = "UNSAT with planted key"
    write(WORK / "outputs" / "en1-fixed-key.json", result)


def stage0():
    checkpoint("STAGE0_START", status="RUNNING")
    from ep1561_inventory import historical

    pins = read(old(1558, "PINS"))["verified"]
    verified = []
    for expected in pins:
        original = Path(expected["path"])
        observed = pin(original)
        assert observed == expected, original
        if original.parent == Path("generated/cr1558/assets"):
            copy(original, "frozen-assets", expected)
            dest = WORK / "assets" / original.name
            if not dest.exists():
                os.link(WORK / "archive/frozen-assets" / original.name, dest)
        verified.append(observed)
    geometry = read(GEOMETRY)
    rows = list(get_rows())
    for row in rows:
        case = local_case(row["packet"]["path"])
        key = read(row["answer"]["path"])
        assert case.n == 29 and case.a == 27
        assert sum(letter is not None for body in case.crib for letter in body) == 360
        a, b = text_hash(case.ciphertext), row["ciphertext_sha256"]
        assert a == b, (row["cohort"], row["tag"], a, b)
        assert len(replay(case.packet(), key)) == 1027
        row["planted_key"] = dict(q=key["q"], T=key["T"])
        row["round_trip_messages"] = 9
        if row["tag"] == "en0":
            rebuilt, regenerated, trace, retries = source_and_key(
                geometry, source_corpus(row["book"]), row["seeds"], 29, row["edited_cells"])
            assert text_hash(rebuilt) == b and regenerated == key, (row["cohort"], a, b)
            row["rebuild"] = dict(ciphertext_sha256=b, provenance=trace, rejected_rows=retries)
    assert len({row["ciphertext_sha256"] for row in rows}) == len(rows) == 20
    historical(rows)
    en0 = read(old(1558, "COHORT"))["plants"]["en0"]
    null = copy(Path(en0["null_packet"]["path"]), "1558-en0-null", en0["null_packet"])
    null_case = local_case(null)
    en0_case = local_case(next(r for r in rows if r["cohort"] == "1558" and r["tag"] == "en0")["packet"]["path"])
    assert null_case.crib == en0_case.crib and text_hash(null_case.ciphertext) == en0["null_ciphertext_sha256"]
    write(WORK / "inputs/background.json", dict(nonsingleton_classes=background()))
    checkpoint("STAGE0_INVENTORY", status="REPLAYED", plants=rows, null=pin(null),
               frozen_1558_files_verified=len(verified), background=pin(WORK / "inputs/background.json"))
    key_timing = child("en1-fixed-key", 120, [PY, "-B", SCRIPT, "planted-check"])
    assert key_timing["returncode"] == 0 and not key_timing["watchdog"], key_timing
    checkpoint("STAGE0", status="PASS", plants=len(rows), rebuilt_cohorts=5,
               all_exact_nine_message_roundtrips=True, inventory=pin(OUT / "STAGE0_INVENTORY.json"),
               en1=read(WORK / "outputs/en1-fixed-key.json"), check_timing=key_timing)


def solve(packet, root, output, stop, launched):
    import ct1544_worker as frozen
    import kn25_1493_eager as eager

    built, original_write = [], eager.write
    first_output = Path(output).with_suffix(".first.json")

    def record_build(solver, *args):
        built.append(solver)
        return build(solver, *args)

    build = eager.build

    def record_snapshot(path, data):
        if len(data["certificates"]) == 1 and not first_output.exists():
            cpu = resource.getrusage(resource.RUSAGE_SELF)
            write(first_output, dict(cpu_seconds=cpu.ru_utime + cpu.ru_stime,
                                    conflicts=built[0].accum_stats()["conflicts"],
                                    first_model_awake_seconds=data["first_model_seconds"]))
        original_write(path, data)

    with (patch.object(frozen, "load_case", local_case),
          patch.object(eager, "build", record_build), patch.object(eager, "write", record_snapshot)):
        frozen.solve(packet, root, output, float(stop), float(launched), WORK / "inputs/background.json")


def selected_run(tag, packet, root):
    import ag1539_grade as grade

    output = WORK / "outputs" / f"{tag}.json"
    timing = child(tag, CAP, lambda t: [PY, "-B", SCRIPT, "solve", packet, root, output, t + CAP - .8, t])
    grade.WORK, grade.OUT, grade.SHUFFLE = WORK, OUT, "en0-shuffle"
    with patch.object(grade, "load_case", local_case), patch.object(grade, "packet", lambda _: Path(packet)):
        result = grade.select(tag, tag, grade.EAGER, timing)
    stats, _, _ = result
    if stats["solver_snapshot"]:
        raw = read(output)
        stats.update(initial_cnf=raw["initial_cnf"], root_fixed=raw["root_fixed"],
                     conflicts_end=raw["sat"]["conflicts"])
    first = output.with_suffix(".first.json")
    stats["first_certificate_work"] = read(first) if first.exists() else None
    if not stats["solver_snapshot"] or stats["status"] not in {"EXHAUSTED", "CAPPED", "TEXT_LIMIT", "UNSAT", "UNSAT_ROOT"}:
        raise RuntimeError(f"Invalid Stage 1 search output for {tag}: {timing}")
    return result


def stage1():
    import ag1539_grade as grade

    assert read(OUT / "STAGE0.json")["status"] == "PASS" and (OUT / "FEATURES.md").is_file()
    freeze = (WORK / "feature-freeze-origin.txt").read_text().strip()
    tracked = subprocess.run(["git", "show", f"{freeze}:{OUT}/FEATURES.md"],
                             capture_output=True, check=True, timeout=15)
    assert tracked.stdout == (OUT / "FEATURES.md").read_bytes()
    checkpoint("STAGE1_START", status="RUNNING", feature_freeze_commit=freeze, cap=CAP)
    pre = read(OUT / "STAGE0_INVENTORY.json")
    plants = {row["tag"]: row for row in pre["plants"] if row["cohort"] == "1558"}
    sealed = {}
    reason = None
    for tag in (*TAGS, "en0-shuffle"):
        spec = plants[tag.removesuffix("-shuffle")]
        is_null = tag.endswith("-shuffle")
        if is_null and awake() + CAP + 1800 >= END:
            reason = "Shuffle dropped for time"
            break
        packet = pre["null"]["path"] if is_null else spec["packet"]["path"]
        selected = selected_run(tag, packet, spec["root"]["path"])
        grade.seal(f"STAGE1_{tag.upper()}", {tag: selected})
        sealed[tag] = (selected, packet, spec)
        if tag == "en0" and not selected[0]["certificates"]:
            reason = "LOAD-SUSPECT"
            break
    checkpoint("STAGE1_SEALED", cases={tag: row[0][0] for tag, row in sealed.items()})
    results = {}
    for tag, (selected, packet, spec) in sealed.items():
        with (patch.object(grade, "load_case", local_case), patch.object(grade, "packet", lambda _: Path(packet)),
              patch.object(grade, "answer", lambda _: Path(spec["answer"]["path"]))):
            result = grade.grade(selected)
        if selected[2] and not tag.endswith("-shuffle"):
            case = local_case(packet)
            truth = replay(case.packet(), read(spec["answer"]["path"]))
            chosen = replay(case.packet(), selected[2]["witness"])
            residuals = [i for i, (a, b) in enumerate(zip(truth, chosen, strict=True)) if a != b]
            assert 1027 - len(residuals) == result["C1_correct"]
            result.update(residual_positions=residuals, certified_equivalent=True, exact_messages=9)
        results[tag] = result
    checkpoint("STAGE1", status=reason or "COMPLETE", runs=results, gate_credit=0)


if __name__ == "__main__":
    action, *args = sys.argv[1:]
    {"stage0": stage0, "planted-check": planted_check, "stage1": stage1, "solve": solve}[action](*args)
