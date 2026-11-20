"""Run TYPEPROBE38 on the explicitly opened synthetic practice panel."""
from dataclasses import replace
from importlib.metadata import version
import os
from pathlib import Path
import random
import shutil
import subprocess
import sys

from tp1488_types import COPIES, WORK, build_copies, move_type

OUT = Path("results/typeprobe38_1488_20261120")
START = OUT / "START.json"
HISTORY = Path("results/clauseguide_1426_20261118")
OLD_INTAKE = Path("results/frontier38_1477_20261119/OPENED_INTAKE.json")
DEV = Path("results/pass716to38_1436_20261118/STAGE0_PRACTICE.json")
OPENED_SEEDS = Path("results/freshgate38_1438_20261118/GENERATION_FREEZE.json")
ROOT_HISTORY = Path("results/clauselean_1420_20261118/STAGE0.json")
LANE1 = Path("/Users/vycdev/code/NoitaEyePuzzle")
ARCHIVE = Path("generated/cg1426")
ENGINE = Path("scripts/cg1426_pool.py")
FREEZE_REV = "cd3353196"
CAP = 600
PANEL = ("dev_EN_a", "dev_fi0", "opened_en0", "opened_fi1")
DEV_NAMES = dict(dev_EN_a="EN_a", dev_EN_c="EN_c", dev_en1="cr_en1", dev_fi0="cr_fi0")
PREFIXES = (37, 38, 44, 38, 51, 46, 44, 45, 42)
PYTHON = Path("/Users/vycdev/eyeloop/venv/bin/python")

import pf1474_common as supervisor
from bx1415_run import extract
from nm1399_run import decrypt, physical
from sc1409_replay_io import native_input, parse, pin, read, text_hash, write

extract("tq1283_common.py", {"readers", "inverse", "defect", "legal", "keygen"}, globals())


def setup():
    assert Path(sys.executable) == PYTHON
    supervisor.WORK, supervisor.OUT, supervisor.START, supervisor.LIMIT = WORK, OUT, START, 14400
    for folder in ("tmp", "cache", "inputs", "evaluator", "jobs", "stock"):
        (WORK / folder).mkdir(parents=True, exist_ok=True)
    for name in ("TMPDIR", "TMP", "TEMP"):
        os.environ[name] = str((WORK / "tmp").resolve())
    os.environ.update(XDG_CACHE_HOME=str((WORK / "cache").resolve()),
                      CLANG_MODULE_CACHE_PATH=str((WORK / "cache/clang").resolve()),
                      PYTHONPATH=os.pathsep.join(str(path.resolve()) for path in (COPIES, Path("scripts"))),
                      PYTHONDONTWRITEBYTECODE="1")
    supervisor.setup()


def check(spec, path=None):
    file = Path(spec["path"]) if path is None else path
    got = pin(file)
    assert (got["sha256"], got["bytes"]) == (spec["sha256"], spec["bytes"]), file
    return file


def release(path, rev):
    assert subprocess.check_output(["git", "show", f"{rev}:{path}"], timeout=30) == path.read_bytes(), path
    return pin(path)


def stage_start(stage):
    assert supervisor.remaining() > 240
    supervisor.checkpoint(f"STAGE{stage}_START", status="STARTED")


def root_job(tag, case, binary):
    folder = WORK / "jobs" / f"root_{tag}"
    packet = WORK / "inputs" / f"{tag}.root-input.txt"
    root = WORK / "inputs" / f"{tag}.root.json"
    known = [row[:next(i for i, x in enumerate(row) if x is None)] for row in case.crib]
    trimmed = replace(case, crib=known, ciphertext=[row[:len(crib)]
                      for row, crib in zip(case.ciphertext, known, strict=True)])
    native_input(trimmed, packet, 90)
    return supervisor.job(folder, 90, [binary, packet, root, "root"]), root


def pinned_engine():
    frozen = HISTORY / "FREEZE.json"
    receipt = read(frozen)
    expected = dict(python=sys.version.split()[0], pysat=version("python-sat"), numpy=version("numpy"))
    assert expected == receipt["versions"]
    dependencies = [
        *receipt["sources"], receipt["selector_spec"], receipt["scoring"]["r2"],
        receipt["scoring"]["guard"], *receipt["scoring"]["assets"],
    ]
    for row in dependencies:
        check(row)
    root_spec = read(ROOT_HISTORY)["root_build"]
    root = check(root_spec["binary"])
    return dict(release=release(frozen, FREEZE_REV), dependencies=dependencies, versions=expected,
                root_binary=pin(root), root_source=pin(check(root_spec["source"])),
                typed_copies=build_copies())


def archived_certificates():
    manifest = {row["path"]: row for row in read(HISTORY / "BULK_MANIFEST.json")["files"]}
    rows = {}
    for spec in read(HISTORY / "STAGE4.json")["cases"]:
        name = spec["case"]
        packet = ARCHIVE / "inputs" / f"{name}.txt"
        output = ARCHIVE / "outputs" / f"confirm_{name}_P.json"
        case = parse(check(manifest[str(packet)]))
        witness = read(check(manifest[str(output)]))["certificates"][spec["decisions"]["C1"]["rank"] - 1]
        key = witness["witness"]
        physical(case.packet(), key, key["plaintext"], case.names, case.moves)
        digest = text_hash(key["plaintext"])
        assert digest == witness["text_sha256"] == spec["decisions"]["C1"]["text_sha256"]
        assert list(map(len, case.crib)) == list(map(len, case.ciphertext))
        assert [sum(x is not None for x in line) for line in case.crib] == list(PREFIXES)
        rows[name] = dict(input=pin(packet), output=pin(output), text_sha256=digest,
                          correct=spec["decisions"]["C1"]["correct"], reencrypted=9)
    return rows


def answer(tag, case):
    if tag in DEV_NAMES:
        spec = read(DEV)["cases"][tag.removeprefix("dev_")]
        path = check(spec["witness"], LANE1 / spec["witness"]["path"])
        raw = read(path)
        key = dict(raw.get("key", raw), plaintext=raw["plaintext"])
        provenance = dict(witness=pin(path))
    else:
        name = tag.removeprefix("opened_")
        row = next(row for row in read(OPENED_SEEDS)["cases"] if row["case"] == name)
        key, attempts = keygen(row["key_seed"], case.n, case.a)
        key["plaintext"] = decrypt(case.packet(), key["q"], key["T"])
        provenance = dict(generator=pin(Path("scripts/tq1283_common.py")), seed=row["key_seed"],
                          public_seed_receipt=pin(OPENED_SEEDS), row_rejections=attempts)
    physical(case.packet(), key, key["plaintext"], case.names, case.moves)
    return key, dict(provenance, planted_text_sha256=text_hash(key["plaintext"]), reencrypted=9)


def stage0():
    stage_start(0)
    supervisor.checkpoint("PINS", status="PINNED", **pinned_engine())
    archival = archived_certificates()
    packet = ARCHIVE / "inputs/EN_c.txt"
    root = packet.with_suffix(".root.json")
    case = parse(packet)
    key, provenance = answer("dev_EN_c", case)
    witness = WORK / "evaluator/control_EN_c.json"
    write(witness, key)
    jobs = []
    for name, seconds, args in (("supplied", 180, [packet, root, witness]), ("toys", 240, [])):
        directory = WORK / "jobs" / f"control_{name}"
        jobs.append(supervisor.job(directory, seconds,
                    [PYTHON, "-B", "scripts/tp1488_controls.py", name, directory / "out.json", *args]))
    completed = {}
    pending = []
    for job in jobs:
        child = job.directory / "child.json"
        if child.is_file():
            completed[job.directory.name] = read(child)
        else:
            pending.append(job)
    if pending:
        for job, row in zip(pending, supervisor.children(*pending), strict=True):
            completed[job.directory.name] = row
    timing = [completed[job.directory.name] for job in jobs]
    for row in timing:
        supervisor.clean(row)
    supplied, toys = (read(job.directory / "out.json") for job in jobs)
    supervisor.checkpoint("STAGE0", status="PASS", archived=archival, supplied=supplied,
                          supplied_source=provenance, toys=toys, children=timing)


def expected_packet(tag):
    spec = read(OLD_INTAKE)[tag]
    source = check(spec["input"], LANE1 / spec["input"]["path"])
    case = parse(source)
    assert (case.n, case.a, len(case.ciphertext), sum(map(len, case.ciphertext))) == (29, 27, 9, 1027)
    assert not case.names and case.moves in ({}, {0: list(range(29))})
    assert [sum(x is not None for x in row) for row in case.crib] == list(PREFIXES)
    assert case.readers == spec["reader_coordinates"]
    return case, pin(source)


def prepare(tags):
    archive = {row["path"]: row for row in read(HISTORY / "BULK_MANIFEST.json")["files"]}
    binary = check(read(OUT / "PINS.json")["root_binary"])
    specs, pending = {}, []
    for tag in tags:
        case, source = expected_packet(tag)
        lang = Path(case.lm).stem.removeprefix("lm_")
        assets = ARCHIVE / "assets"
        model = replace(case, lm=str(assets / f"lm_{lang}.bin"),
                        source_model=str(assets / f"S_{lang}.bin"))
        specs[tag] = dict(source=source, language=lang, known=385)
        if tag in DEV_NAMES:
            dev_spec = read(DEV)["cases"][tag.removeprefix("dev_")]
            dev_path = check(dev_spec["source"], LANE1 / dev_spec["source"]["path"])
            dev = read(dev_path)
            assert dev["ciphertext"] == case.ciphertext
            assert [[None if x in (None, -1) else x for x in line] for line in dev["crib"]] == case.crib
            specs[tag]["practice_source"] = pin(dev_path)
            packet = ARCHIVE / "inputs" / f"{DEV_NAMES[tag]}.txt"
            root = packet.with_suffix(".root.json")
            check(archive[str(packet)])
            check(archive[str(root)])
            original = parse(packet)
            assert (original.crib, original.ciphertext) == (model.crib, model.ciphertext)
        else:
            packet = WORK / "inputs" / f"{tag}.txt"
            native_input(model, packet, CAP)
            assert parse(packet) == model
            job, root = root_job(tag, model, binary)
            timing_path = job.directory / "child.json"
            if timing_path.is_file():
                specs[tag]["root_child"] = read(timing_path)
            else:
                pending.append((tag, job))
        specs[tag].update(packet=pin(packet), root_path=str(root))
    for index in range(0, len(pending), 2):
        batch = pending[index:index + 2]
        for (tag, _), timing in zip(batch, supervisor.children(*(job for _, job in batch)), strict=True):
            specs[tag]["root_child"] = timing
    for spec in specs.values():
        if "root_child" in spec:
            supervisor.clean(spec["root_child"])
        spec["root"] = pin(Path(spec.pop("root_path")))
        assert read(spec["root"]["path"])["status"] in {"ROOT_COMPLETE", "UNSAT"}
    return specs


def solver_job(tag, arm, spec, cap, type_path=None):
    folder = WORK / "jobs" / f"{tag}_{arm}"
    output = folder / "out.json"
    baseline = arm == "B"
    assert baseline == (type_path is None)
    engine = ENGINE if baseline else COPIES / "tp1488_pool.py"
    settings = [] if baseline else [type_path]
    packet, root = check(spec["packet"]), check(spec["root"])

    def command(started):
        return [PYTHON, "-B", engine, "solve", "B", packet, root, output,
                str(started + cap - .8), "400", str(started), "adaptive", *settings]

    return supervisor.job(folder, cap, command)


def pool(job, timing):
    output = job.directory / "out.json"
    assert timing["reaped"]
    assert timing["returncode"] == 0 or timing["watchdog"], timing
    raw = read(output) if output.is_file() else {}
    return dict(output=pin(output) if output.is_file() else None, timing=timing,
                status=timing["watchdog"] or raw.get("status", "NO_SNAPSHOT"))


def grade(tag, spec, run, cap, provenance=None):
    import cg1426_run as scoring
    import cn1420_stages as previous
    previous.asset = lambda language, stem: ARCHIVE / "assets" / f"{stem}_{language}.bin"
    previous.load_numpy()
    packet = check(spec["packet"])
    case = parse(packet)
    raw = read(check(run["output"])) if run["output"] else {}
    if tag.startswith("null_"):
        label, truth_file = tag, {}
    else:
        label = "EN_a"  # The old grader routes this label through planted-key verification.
        witness, origin = answer(tag, case)
        path = WORK / "evaluator" / f"{tag}.json"
        write(path, witness)
        truth_file = dict(answer=pin(path))
        provenance = origin
    run["timing"]["cap_seconds"] = cap
    data = scoring.score_pool(label, dict(spec, solver_input=spec["packet"], **truth_file),
                              run, read(HISTORY / "FREEZE.json")["scoring"])
    pick = data["C1"]
    if pick and truth_file:
        witness = next(item["witness"] for item in raw["certificates"]
                       if item["text_sha256"] == pick["text_sha256"])
        residuals = [i for i, (a, b) in enumerate(zip(
            (x for row in witness["plaintext"] for x in row),
            (x for row in read(check(truth_file["answer"]))["plaintext"] for x in row), strict=True)) if a != b]
        assert len(residuals) == 1027 - pick["correct"]
        pick["residuals"] = residuals
    return dict(status=run["status"], pool=data["certificates"], all_verified=data["all_verified"],
                first=(data["first"] or {}).get("correct"), best=data["best_correct"], C1=pick,
                C1_rule=data["C1_rule"], meets_98=data["meets_98"]["C1"],
                readable_scores=data["readable_scores"],
                stats=raw.get("sat"), answer_provenance=provenance)


def compare(stage, specs, *, arms, cap):
    results, jobs, restrictions, done = [], {}, {}, {}
    for tag, spec in specs.items():
        case = parse(check(spec["packet"]))
        for arm in arms:
            type_path = None
            if arm != "B":
                key, _ = answer(tag, case)
                present = {x for row in case.crib for x in row if x is not None}
                required = {x: move_type(row) for x, row in enumerate(key["T"])
                            if arm == "O" or x not in present}
                type_path = WORK / "inputs" / f"{tag}_{arm}_types.json"
                if type_path.is_file():
                    assert read(type_path) == {str(x): choice for x, choice in required.items()}
                else:
                    write(type_path, required)
                restrictions[tag, arm] = sorted(required)
            job = solver_job(tag, arm, spec, cap, type_path)
            jobs[tag, arm] = job
            receipt = job.directory / "child.json"
            if receipt.is_file():
                done[tag, arm] = read(receipt)
    pending = [slot for slot in jobs if slot not in done]
    for index in range(0, len(pending), 2):
        batch = pending[index:index + 2]
        done.update(zip(batch, supervisor.children(*(jobs[slot] for slot in batch)), strict=True))

    for tag, spec in specs.items():
        sealed = {arm: pool(jobs[tag, arm], done[tag, arm]) for arm in arms}
        seal = OUT / f"{stage}_{tag}_SEALED.json"
        if seal.is_file():
            assert read(seal)["rows"] == sealed
        else:
            supervisor.checkpoint(f"{stage}_{tag}_SEALED", status="SEALED_OUTPUTS", rows=sealed)
        rows = {arm: grade(tag, spec, run, cap)
                | dict(supplied_types=len(restrictions.get((tag, arm), [])),
                       supplied_type_letters=restrictions.get((tag, arm), []))
                for arm, run in sealed.items()}
        results.append(dict(case=tag, arms=rows))
        print(tag, {arm: (row["pool"], (row["C1"] or {}).get("correct"), row["best"])
                    for arm, row in rows.items()}, flush=True)
    return results


def stage1():
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    inputs = OUT / "STAGE1_INPUTS.json"
    if inputs.is_file():
        supervisor.checkpoint("STAGE1_RESUME", status="REUSE_REAPED_PAIRS",
                              opened_seed_receipt=pin(OPENED_SEEDS))
        specs = read(inputs)["cases"]
        specs = {tag: specs[tag] for tag in PANEL}
    else:
        stage_start(1)
        specs = prepare(PANEL)
        supervisor.checkpoint("STAGE1_INPUTS", status="FIXED", cases=specs, cap_seconds=CAP,
                              pool_limit=400, arms=["B", "O"])
    results = compare("STAGE1", specs, arms=("B", "O"), cap=CAP)
    counts = {arm: sum(row["arms"][arm]["meets_98"] for row in results) for arm in ("B", "O")}
    gained = sum(row["arms"]["O"]["meets_98"] and not row["arms"]["B"]["meets_98"]
                 for row in results)
    supervisor.checkpoint("STAGE1", status="GO" if gained >= 2 else "STOP", cases=results,
                          qualifying=counts, O_only=gained, required_O_only=2)
    if gained < 2 and supervisor.remaining() > 2 * CAP + 300:
        supervisor.checkpoint("ABSENT_START", status="STARTED")
        cases = compare("ABSENT", specs, arms=("O_absent",), cap=CAP)
        supervisor.checkpoint("ABSENT", status="COMPLETE", cases=cases,
                              qualifying=sum(row["arms"]["O_absent"]["meets_98"] for row in cases))


if __name__ == "__main__":
    setup()
    stage, = sys.argv[1:]
    try:
        {"0": stage0, "1": stage1}[stage]()
    except Exception as error:
        supervisor.checkpoint(f"STAGE{stage}_ERROR", status="ERROR", error=repr(error))
        raise
