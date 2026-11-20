"""Prepare the opened synthetic comparison and verify its historical pins."""
import copy
from dataclasses import asdict, replace
from pathlib import Path
import random
import shutil
import sys

from cl1466_engine import LayoutCase, load_case
from dl1457_grade import definitions
from dl1457_plants import audit_null
from ds1484_packets import graph, replay
from lb1394_common import LENGTHS, PREFIXES, awake
from lg1522_checks import c1_pins
from sc1409_replay_io import native_input, pin, read, verify, write
from sc1527_runtime import GIB, OUT, PYTHON, WORK, Job, batch, checkpoint, origin, setup

LABELS = ("en0", "en1", "fi0", "fi1")
OLD = Path("/Users/vycdev/code/NoitaEyePuzzle-longjob-eagersuffix31_1499_20261120")
OLD_REL = Path("results/eagersuffix30_1487_20261120")
OLD_SNAPSHOT = Path("generated/lg1522/job_copy")
OLD_GRADE = Path("results/ljgrade31_1522_20261120/STAGE1.json")
ARCHIVE = WORK / "archive"
INPUTS = WORK / "inputs"
OUTPUTS = WORK / "outputs"
ASSETS = Path("results/freshgate716c_1412_20261118/generated/intake/assets")
ENGINE = Path("scripts/es1487_engine.py")
CHECKS = Path("scripts/sc1527_checks.py")
PLAN = OUT / "FREEZE.json"
SEEDS = {str(n): {name: 15_270_000_000 + n * 10 + i for i, name in enumerate(LABELS)} for n in (29, 30)}
NULL_SEED = 15_271_000_031
TEXT_LIMIT = 400
ARM = "E+P"
STAGE2_LANES = (("31_en1", "30_en0", "30_fi0", "29_en0", "31_null"),
                ("31_fi1", "30_en1", "30_fi1", "29_en1", "29_fi0", "29_fi1"))


def checked_copy(source, target, expected=None):
    row = pin(source)
    if expected:
        assert all(row[k] == expected[k] for k in ("sha256", "bytes")), source
    shutil.copy2(source, target)
    output = pin(target)
    assert all(output[k] == row[k] for k in ("sha256", "bytes")), source
    return output


def take_archive():
    assert awake() < origin() + 1500
    checkpoint("STAGE0_START", status="RUNNING")
    oldplan = OLD_REL / "LONGJOB_PLAN.json"
    archived_plan = read(OLD / oldplan)
    assert archived_plan == read(OLD_SNAPSHOT / oldplan)
    assert archived_plan["arm"] == ARM
    engine_pin = next(x for x in archived_plan["source_pins"] if Path(x["path"]) == ENGINE)
    verify(engine_pin)
    frozen = read(OLD / OLD_REL / "GATE_FREEZE.json")
    for row in frozen["solver_stack"]:
        verify(row)
    cases = {}
    for label in LABELS:
        entry = archived_plan["cases"][label]
        target = f"31_{label}"
        cases[target] = {part: checked_copy(OLD / entry[part]["path"],
                         INPUTS / (target + ext), entry[part]) for part, ext in (
                             ("clause", ".json"), ("root", ".root.json"), ("answer", ".key.json"))}
        assert verify(entry["answer"])["sha256"] == cases[target]["answer"]["sha256"]
        raw = read(verify(entry["archived_packet"])["path"])
        case = load_case(cases[target]["clause"]["path"])
        assert case.packet() == {k: raw[k] for k in case.packet()}
    archive_files = {}
    archive_paths = [oldplan, OLD_REL / "GATE_FREEZE.json",
                     *(OLD_REL / "generated" / f"{name}.json" for name in ("RESULT", "PROGRESS"))]
    reference = read(OLD_GRADE)
    for label in LABELS:
        info = reference["cases"][label]["true_branch"]["attempts"][0]
        for part in ("raw", "timing"):
            receipt = info[part]
            rel = Path(receipt["path"]).relative_to(OLD_SNAPSHOT)
            archive_files[Path(rel).name] = checked_copy(OLD / rel, ARCHIVE / Path(rel).name, receipt)
    for rel in archive_paths:
        archive_files[rel.name] = checked_copy(OLD / rel, ARCHIVE / rel.name, pin(OLD_SNAPSHOT / rel))
    first = read(archive_files["long_fi1_25_00.json"]["path"])["certificates"][0]
    branch, = [item for item in archived_plan["tasks"] if item["id"] == "fi1_25"]
    data = dict(cases=cases, archive_files=archive_files, engine=engine_pin,
                archive_reference=dict(expected=first["text_sha256"], slot=branch["slot"],
                                       glyph=branch["glyph"], historical_seconds=first["seconds"]))
    write(WORK / "intake.json", data)
    return data


def reproduce():
    intake = take_archive()
    entry = intake["cases"]["31_fi1"]
    ref = intake["archive_reference"]
    cap = 1200
    out = OUTPUTS / "archive_reproduction.json"
    job = Job("archive_reproduction", cap, lambda start: [PYTHON, "-B", CHECKS,
              "archive", entry["clause"]["path"], entry["root"]["path"], out,
              start + cap - .8, start, ref["slot"], ref["glyph"]])
    timing = batch([job], origin() + 1495, workers=1)[job.name]
    assert timing["returncode"] == 0, timing
    result = read(out)
    hit, = result["certificates"]
    case = load_case(entry["clause"]["path"])
    assert len(replay(case.packet(), hit["witness"])) == 1027
    assert hit["text_sha256"] == ref["expected"], (hit["text_sha256"], ref["expected"])
    write(WORK / "archive_check.json", dict(ref, status="PASS", hashes_match=True,
                    reproduced_seconds=hit["seconds"] + result["solver_startup_seconds"],
                    source=pin(out), timing=timing, used_key_assumptions=False))


def check_archive_witness():
    intake = read(WORK / "intake.json")
    ref = intake["archive_reference"]
    entry = intake["cases"]["31_fi1"]
    source = intake["archive_files"]["long_fi1_25_00.json"]
    out = OUTPUTS / "archive_witness.json"
    job = Job("archive_witness", 210, lambda _: [PYTHON, "-B", CHECKS, "archive-witness", out,
              entry["clause"]["path"], entry["root"]["path"], source["path"], ref["slot"], ref["glyph"]])
    timing = batch([job], origin() + 1495, workers=1)[job.name]
    assert timing["returncode"] == 0, timing
    result = read(out)
    assert result["text_sha256"] == ref["expected"]
    write(WORK / "archive_witness_check.json", dict(result, timing=timing))


def serialize(ident, packet, answer):
    n, lang = packet["n"], packet["language"]
    case = LayoutCase(n, 27, {}, {0: list(range(n))}, packet["ciphertext"], packet["crib"],
                      str(ASSETS / f"lm_{lang}.bin"), str(ASSETS / f"S_{lang}.bin"), packet["readers"])
    path = INPUTS / f"{ident}.json"
    write(path, asdict(case) | {"moves": list(case.moves.items()), "names": list(case.names.items())})
    info = dict(clause=pin(path), answer=None)
    if answer is not None:
        path = INPUTS / f"{ident}.key.json"
        write(path, answer)
        info["answer"] = pin(path)
    return info


def frame(entry, ident):
    case = load_case(entry["clause"]["path"])
    n = int(ident.split("_")[0])
    assert (case.n, case.a, case.names, case.moves) == (n, 27, {}, {0: list(range(n))})
    assert case.readers == [n*x//27 for x in range(27)]
    assert tuple(map(len, case.ciphertext)) == tuple(map(len, case.crib)) == LENGTHS
    for line, k in zip(case.crib, PREFIXES, strict=True):
        assert None not in line[:k] and all(x is None for x in line[k:])


def prepare():
    intake = read(WORK / "intake.json")
    entries = intake["cases"]
    c1 = c1_pins()
    gen_src = Path("scripts/tq1283_common.py")
    null_src = Path("scripts/fg1389_run.py")
    generator = definitions(str(gen_src), {"readers", "inverse", "defect", "legal", "keygen", "encrypt", "decrypt"},
                            dict(random=random))
    shuffle = definitions(str(null_src), {"match_null"}, dict(copy=copy, random=random))["match_null"]
    root_export = Path(verify(read(ARCHIVE / "GATE_FREEZE.json")["root_export"])["path"])
    draws = {}
    for n in (29, 30):
        for label, seed in SEEDS[str(n)].items():
            truth = read(entries[f"31_{label}"]["answer"]["path"])
            text = truth["plaintext"]
            key, trials = generator["keygen"](seed, n)
            cipher = generator["encrypt"](text, key, n)
            assert text == generator["decrypt"](cipher, key, n)
            packet = dict(n=n, a=27, readers=generator["readers"](n), language=label[:2], ciphertext=cipher,
                          crib=[row[:k] + [None]*(len(row)-k) for row, k in zip(text, PREFIXES, strict=True)])
            witness = dict(key, plaintext=text, source_id=truth["source_id"])
            assert len(replay(packet, witness)) == 1027
            assert all(x != y for line in cipher for x, y in zip(line, line[1:]))
            ident = f"{n}_{label}"
            entries[ident] = serialize(ident, packet, witness)
            draws[ident] = dict(seed=seed, row_draws=trials)
    parent = load_case(entries["31_en0"]["clause"]["path"]).packet() | {"language": "en"}
    null, trials = shuffle(parent, NULL_SEED)
    audit_null(parent, null, NULL_SEED, trials)
    entries["31_null"] = serialize("31_null", null, None)
    draws["31_null"] = dict(seed=NULL_SEED, suffix_draws=trials, parent="31_en0")

    roots = []
    for ident, entry in entries.items():
        frame(entry, ident)
        if "root" in entry:
            continue
        case = load_case(entry["clause"]["path"])
        prefix = replace(case, crib=[line[:k] for line, k in zip(case.crib, PREFIXES, strict=True)],
                         ciphertext=[line[:k] for line, k in zip(case.ciphertext, PREFIXES, strict=True)])
        source = INPUTS / f"{ident}.root.txt"
        target = INPUTS / f"{ident}.root.json"
        native_input(prefix, source, 60)
        roots.append(Job("root_" + ident, 60, lambda _, source=source, target=target:
                         [root_export, source, target, "root"]))
    root_timing = {}
    for job in roots[:]:
        previous = OUTPUTS / f"{job.name}.timing.json"
        timing = read(previous) if previous.exists() else {}
        if timing.get("returncode") == 0 and timing.get("watchdog") is None:
            root_timing[job.name] = timing
            roots.remove(job)
    root_timing.update(batch(roots, origin() + 1495, workers=1))
    for ident, entry in entries.items():
        if "root" in entry:
            continue
        assert root_timing["root_" + ident]["returncode"] == 0
        target = INPUTS / f"{ident}.root.json"
        root = read(target)
        case = load_case(entry["clause"]["path"])
        assert root["status"] == "ROOT_COMPLETE" and all(0 < m < 1 << case.n for m in root["root_domains"])
        assert len(root["root_domains"]) == (graph(case.packet())[0] + case.a) * case.n
        entry["root"] = pin(target)

    jobs, check_timing, check_jobs = [], {}, {}
    for n in (29, 30, 31):
        entry, donor = entries[f"{n}_en0"], entries[f"{n}_en1"]
        paths = [entry[part]["path"] for part in ("clause", "root", "answer")]
        out = OUTPUTS / f"check_{n}.json"
        name = f"check_{n}"
        old_timing = OUTPUTS / f"{name}.timing.json"
        timing = read(old_timing) if old_timing.exists() else {}
        if timing.get("returncode") == 0 and timing.get("watchdog") is None:
            check_timing[name] = timing
            check_jobs[n] = name
            continue
        if old_timing.exists():
            name += "_retry"
        job = Job(name, 240, lambda _, out=out, paths=paths, donor=donor:
                  [PYTHON, "-B", CHECKS, "check", out, *paths, donor["answer"]["path"]])
        check_jobs[n] = name
        jobs.append(job)
    check_timing.update(batch(jobs, origin() + 1495, workers=1))
    checks = {}
    for n in (29, 30, 31):
        timing = check_timing[check_jobs[n]]
        assert timing["returncode"] == 0 and timing["watchdog"] is None
        check = read(OUTPUTS / f"check_{n}.json")
        assert check["status"] == "PASS"
        checks[str(n)] = dict(check, timing=timing)
    write(WORK / "prepared.json", dict(cases=entries, c1=c1, draws=draws, root_timing=root_timing,
                                      supplied_key_checks=checks,
                                      preliminary_31_attempt=read(OUTPUTS / "check_31.timing.json"),
                                      generator=pin(gen_src), shuffler=pin(null_src),
                                      root_export=pin(root_export)))


def freeze():
    intake = read(WORK / "intake.json")
    prepared = read(WORK / "prepared.json")
    archive = read(WORK / "archive_witness_check.json")
    assert archive["status"] == "PASS" and awake() < origin() + 1500
    direct = WORK / "archive_check.json"
    direct_timing = OUTPUTS / "archive_reproduction.timing.json"
    assert read(direct_timing)["reaped"], "Direct archive search is still active"
    attempt = read(OUTPUTS / "archive_reproduction.json")
    direct_receipt = read(direct) if direct.exists() else dict(
        status=attempt["status"], certificates=len(attempt["certificates"]),
        timing=read(direct_timing), output=pin(OUTPUTS / "archive_reproduction.json"))
    checkpoint("STAGE0", status="PASS", supplied_key=prepared["supplied_key_checks"],
               root_timing=prepared["root_timing"], archived_reproduction=archive,
               direct_archive_search=direct_receipt,
               preliminary_31_attempt=prepared["preliminary_31_attempt"],
               archive_files=intake["archive_files"])
    plan = dict(law="L1249", arm=ARM, known_fraction="7/16", known_prefixes=PREFIXES, message_lengths=LENGTHS,
                readers="floor(n*x/27)", text_limit=TEXT_LIMIT, readable_old4=-2.46,
                minimum_characters=1007, c1=prepared["c1"], cases=prepared["cases"], draws=prepared["draws"],
                generators=[prepared["generator"], prepared["shuffler"]], root_export=prepared["root_export"],
                source_pins=[intake["engine"], *[pin(p) for p in sorted(Path("scripts").glob("sc1527_*.py"))]],
                stages={"1": ["31_en0", "31_fi0"], "2": STAGE2_LANES},
                budgets_by_cards={"29": 1200, "30": 1200, "31": 2400},
                watchdog_bytes=4*GIB, disk_floor_bytes=6*GIB, workers=2, stage2_closeout_reserve=900,
                reducer="Drop the shuffle first, then 29-card cases, if the awake clock cannot fit the schedule.",
                scale_estimator="Median and range of same-text uncensored adjacent time ratios, with censored ratio bounds. Project a 31-card median only when complete observed data or an explicitly identified censored fit supports it.",
                trigger="Stage 1 certificate or supported median 31-card time under 6 hours. Opened study, zero fresh gate credit.")
    write(PLAN, plan)


if __name__ == "__main__":
    setup()
    command, = sys.argv[1:]
    {"archive": reproduce, "archive-witness": check_archive_witness,
     "prepare": prepare, "freeze": freeze}[command]()
