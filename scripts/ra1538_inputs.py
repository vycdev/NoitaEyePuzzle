"""Verify, copy and replay the archived synthetic inputs for ROWAGREE29."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import shutil
import subprocess

from ds1484_packets import replay
from nm1399_run import physical
from sc1409_replay_io import parse, pin, read, text_hash, verify, write

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "generated/ra1538"
OUT = ROOT / "results/rowagree29_1538_20261121"
SOLVER = WORK / "solver"
EN0, P3, HIT, SHUFFLE = "391_EN0", "360_P3", "400_EN0", "360_shuffle"
MISSES = (EN0, P3)
SP = ROOT / "results/satport29_1534_20261120"
BG = ROOT / "results/budget29_1535_20261120"
LANE3 = ROOT.with_name("NoitaEyePuzzle-lane3")
CONTROLLER = "63b36827a1107c4cf77572d3dd784f5a6759050d"


def verified_copy(item, dest):
    original = verify(item)
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(original["path"], dest)
    return dict(source=original, copy=verify(dict(item, path=str(dest))))


def archive_case(report, label):
    details = report["roots"][label]["data"]
    packet_path = SOLVER / "inputs" / f"{label}.txt"
    archived = verified_copy(details["packet"], WORK / "archive" / packet_path.name)
    root = verified_copy(details["root"], packet_path.with_suffix(".root.json"))
    # Keep the complete original packet and change only its two score-table paths.
    case = parse(archived["copy"]["path"])
    tokens = Path(archived["copy"]["path"]).read_text().splitlines(keepends=True)
    for asset in (case.lm, case.source_model):
        lines = [i for i, line in enumerate(tokens) if line.strip() == asset]
        assert len(lines) == 1, asset
        tokens[lines[0]] = str(WORK / "assets" / Path(asset).name) + "\n"
    packet_path.parent.mkdir(parents=True, exist_ok=True)
    packet_path.write_text("".join(tokens))
    local = parse(packet_path)
    assert local.packet() == case.packet() and local.names == case.names and local.moves == case.moves
    known = sum(letter is not None for body in local.crib for letter in body)
    assert known == int(label[:3]) and len(local.ciphertext) == 9
    return dict(packet=pin(packet_path), root=root["copy"], archive=archived, original_root=root["source"],
                original_cnf=details["counts"], known=known)


def prepare():
    frozen = read(BG / "INPUTS.json")
    program = "scripts/bg1535_run.py"
    expected = subprocess.check_output(["git", "show", f"{CONTROLLER}:{program}"], cwd=ROOT)
    controller = pin(ROOT / program)
    assert controller["sha256"] == sha256(expected).hexdigest()
    assert pin(LANE3 / program)["sha256"] == controller["sha256"]
    controller_copy = verified_copy(controller, WORK / "archive" / Path(program).name)

    satport = read(SP / "STAGE0.json")
    scripts = {}
    for row in frozen["solver_scripts"]:
        spec = row["copied"]
        name = Path(spec["path"]).name
        verify(dict(spec, path=str(ROOT / "scripts" / name)))
        scripts[name] = verified_copy(spec, SOLVER / "scripts" / name)
    runtime = [verify(item) for item in frozen["runtime"]]
    c1 = [verify(item) for item in frozen["selector"]]
    c1.extend(verify(item) for item in satport["frozen_builder_sources"])
    assets = {}
    for row in frozen["assets"]:
        spec = row["copied"]
        name = Path(spec["path"]).name
        own = next(item for item in satport["C1_assets"] if Path(item["path"]).name == name)
        assert verify(own)["sha256"] == spec["sha256"]
        assets[name] = verified_copy(spec, WORK / "assets" / name)

    cases = {label: archive_case(satport, label) for label in (*MISSES, HIT, SHUFFLE)}
    finnish = read(ROOT / "results/findesc29_1530_20261120/BULK_MANIFEST.json")["files"]
    p3_answer = next(item for item in finnish if item["path"] == "generated/fd1530/answers/P3.json")
    hit = read(ROOT / "results/known718_1520_20261120/FRESH_GRADE.json")["cases"]["fresh_en0"]["C1"]
    assert hit["correct"] == 1027
    answers = dict(zip((*MISSES, HIT), (frozen["cases"]["391-en0"]["answer"], p3_answer, hit["witness"]), strict=True))
    for label, spec in answers.items():
        receipt = verified_copy(spec, WORK / "answers" / f"{label}.json")
        cases[label].update(answer=receipt["copy"], original_answer=receipt["source"])

    adapter = verified_copy(pin(ROOT / "scripts/ra1538_pins.py"), SOLVER / "scripts/ra1538_pins.py")
    write(WORK / "manifest.json", cases)
    return cases, dict(controller_commit=CONTROLLER, controller=controller_copy, solver_scripts=scripts,
                       native_solver_and_python=runtime, frozen_selection_and_builder=c1, scoring_tables=assets,
                       adapter=adapter, cases=cases)


def verify_record(case, record):
    key = record["witness"]
    text = key["plaintext"]
    flat = replay(case.packet(), key)
    physical(case.packet(), key, text, case.names, case.moves)
    assert len(text) == 9 and len(flat) == 1027 and text_hash(text) == record["text_sha256"]


def read_pool(path):
    return [json.loads(line) for line in Path(path).read_text().splitlines()]


def archive_pools(cases):
    pools = {label: [] for label in (*MISSES, HIT)}
    sources = {}
    failures = []
    counts = {}
    retained = read(SP / "RETAINED.json")["kept"]
    ep = read(BG / "391-EN0.json")
    for label in pools:
        case = parse(cases[label]["packet"]["path"])
        counts[label] = Counter()
        archived = [(name, name.split("_")[1], entry["certificate_file"], entry["distinct"])
                    for name, entry in retained.items() if name.endswith(f"_{label}")]
        if label == EN0:
            archived.append(("extended_ep_391_EN0", "E+P", ep["raw"], ep["legal_certificates_replayed"]))
        for name, backend, spec, expected in archived:
            suffix = ".json" if backend == "E+P" else ".jsonl"
            receipt = verified_copy(spec, WORK / "archive" / f"{name}{suffix}")
            sources[name] = receipt
            saved = receipt["copy"]["path"]
            rows = read(saved)["certificates"] if backend == "E+P" else read_pool(saved)
            assert len(rows) == expected
            if backend == "E+P":
                assert [row["text_sha256"] for row in rows] == ep["certificate_hashes"]
            for i, record in enumerate(rows, 1):
                try:
                    verify_record(case, record)
                except (AssertionError, KeyError, TypeError, ValueError) as error:
                    failures.append(dict(label=label, source=name, ordinal=i,
                                         error=type(error).__name__, detail=str(error)))
                    continue
                pools[label].append(dict(record, backend=backend, source=name))
                counts[label][backend] += 1
    assert all(pools.values())
    for label, pool in pools.items():
        write(WORK / "archive" / f"{label}_validated.json", pool)
    return dict(sources=sources, valid_per_solver=counts, failures=failures,
                legal_certificates={label: len(pool) for label, pool in pools.items()},
                messages_replayed={label: 9 * len(pool) for label, pool in pools.items()},
                repeated_keys={label: len(pool) - len({(tuple(row["witness"]["q"]),
                             tuple(map(tuple, row["witness"]["T"]))) for row in pool})
                               for label, pool in pools.items()})
