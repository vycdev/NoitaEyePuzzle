"""Pin the opened practice inputs, and rebuild the archived shuffle locally."""
from dataclasses import replace
from pathlib import Path
import subprocess

from cl1466_engine import load_case
from lb1394_common import LENGTHS, PREFIXES, write as sorted_write
from pf1451_pool import score_config
from sc1409_replay_io import native_input, pin, read, verify, write
from w4c1471_grade import w4_physical
from w4c1471_inputs import case_for, encode_case
from w4ep1491_watch import Job, WORK, supervise

REPAIR = Path("results/w4repair_1482_20261119")
PHASE = Path("results/w4phase_1486_20261119")
POOLS = Path("results/poolfix716_1489_20261120")
LADDER = Path("results/w4ladder_1473_20261119")
ROOT_EXE = Path("generated/w4l1473/root_w4")
ENGLISH = ("A_en", "C_en", "new_en_A", "new_en_C1", "new_en_C2")
PLANTS = (*ENGLISH, "C_fi")
PILOT = ("A_en", "new_en_C1")
ORIGINAL_COMMIT = "b06879a83b24d2484e07ba5718fd71852a42fd75"


def verify_local(spec, expected):
    assert spec["path"] == str(expected), (spec["path"], expected)
    return verify(spec)


def framing(case):
    assert case.n == 29 and case.a == 27 and case.readers == [29 * x // 27 for x in range(27)]
    assert not case.names and case.moves in ({}, {0: list(range(29))})
    assert tuple(map(len, case.ciphertext)) == LENGTHS
    assert tuple(sum(x is not None for x in line) for line in case.crib) == PREFIXES
    assert all(line[:k].count(None) == 0 for line, k in zip(case.crib, PREFIXES, strict=True))
    language = Path(case.lm).stem.removeprefix("lm_")
    assert language in ("en", "fi")
    assert case.lm == f"generated/cg1426/assets/lm_{language}.bin"
    assert case.source_model == f"generated/cg1426/assets/S_{language}.bin"


def plant_inputs():
    stage = read(REPAIR / "STAGE0.json")
    bulk = {row["path"]: row for row in read(REPAIR / "BULK_MANIFEST.json")["files"]}
    cases = {}
    for name in PLANTS:
        specs = stage["inputs"][name]
        prefix = Path("generated/w4e1476" if name.startswith("new_") else "generated/w4l1473")
        case = dict(packet=verify_local(specs["packet"], prefix / "inputs" / f"{name}.json"),
                    root=verify_local(specs["C"], f"generated/w4e1476/inputs/{name}_C.root.json"),
                    answer=verify_local(specs["answer"], prefix / "answers" / f"{name}.json"),
                    archive_checks=[])
        if name in PILOT:
            repair_path = f"generated/w4r1482/outputs/panel_PR_{name}.json"
            phase_path = f"generated/w4g1486/outputs/pilot_{name}.certificates.jsonl"
            case["archive_checks"] = [
                verify_local(bulk[repair_path], repair_path),
                verify_local(read(PHASE / f"CAPTURE_pilot_{name}.json")["stream"], phase_path),
            ]
        framing(load_case(case["packet"]["path"]))
        cases[name] = case
    assets = [verify(spec) for spec in stage["score_assets"]]
    rule = score_config()
    assert all(verify(spec) for spec in (rule["r2"], rule["guard"], *rule["assets"]))
    return cases, assets, rule


def root_job(name, case, cap=90):
    prefix = replace(case, crib=[line[:k] for line, k in zip(case.crib, PREFIXES, strict=True)],
                     ciphertext=[line[:k] for line, k in zip(case.ciphertext, PREFIXES, strict=True)])
    raw = WORK / "inputs" / f"{name}.root.txt"
    sites = WORK / "inputs" / f"{name}.readers.txt"
    root = WORK / "inputs" / f"{name}.root.json"
    native_input(prefix, raw, cap - 2)
    sites.write_text(" ".join(map(str, case.readers)) + "\n")
    return Job("root_" + name, cap, lambda _: [ROOT_EXE, raw, root, "root", sites]), root, [pin(raw), pin(sites)]


def shuffle_input():
    """Reproduce the 1414/1489 shuffle byte for byte, then use the 7/16 crib."""
    archive = read(POOLS / "STAGE1_FREEZE.json")["cases"]["shuffle"]["packet"]
    assert archive["path"] == "../NoitaEyePuzzle/generated/w4x1414/inputs/null_50.json"
    receipt = read("results/w4exact_1414_20261118/PLANT_FREEZE.json")
    expected = receipt["cases"]["null"]["rungs"]["50"]["packet"]
    assert expected["path"] == "generated/w4x1414/inputs/null_50.json"
    assert all(archive[field] == expected[field] for field in ("bytes", "sha256"))
    history = read("results/heavymove_1321_20261111/PLANTS.json")["plants"]
    source, = (row for row in history if row["tag"] == "shuffle")
    spec = verify_local(source["input"], "generated/hw1321/inputs/shuffle.json")
    opened = verify_local(source["answer"], "generated/hw1321/answers/shuffle.json")
    packet = read(spec["path"])
    witness = read(opened["path"])
    text = witness["plaintext"]
    packet["crib"] = [line[:len(line) // 2] + [None] * (len(line) - len(line) // 2) for line in text]
    restored = WORK / "inputs" / "shuffle_50_rebuilt.json"
    sorted_write(restored, packet)
    sealed = verify(expected | {"path": str(restored)})
    packet["crib"] = [line[:k] + [None] * (len(line) - k)
                      for line, k in zip(text, PREFIXES, strict=True)]
    case = case_for(packet)
    framing(case)
    w4_physical(case.packet(), witness["key"], text, case.names, case.moves)
    path = WORK / "inputs" / "shuffle.json"
    write(path, encode_case(case))
    job, root, root_inputs = root_job("shuffle", case)

    entry = next(row for row in read(LADDER / "BULK_MANIFEST.json")["files"]
                 if row["path"] == str(ROOT_EXE))
    root_exe = verify(entry)

    def lane():
        return (yield job)

    timing = supervise(null_root=lane())["null_root"]
    assert timing["returncode"] == 0 and read(root)["status"] in ("ROOT_COMPLETE", "UNSAT")
    return dict(packet=pin(path), root=pin(root), answer=None,
                provenance=dict(original_packet=spec, opened_shuffle_source=opened,
                                exact_archived_50=sealed, root_executable=root_exe,
                                root_inputs=root_inputs, root_timing=timing))


def origin_pins():
    originals = WORK / "original"
    files = {f"scripts/es1487_{suffix}.py": originals / f"w4ep1491_{suffix}.py"
             for suffix in ("engine", "run", "checks", "watch")}
    files.update({f"results/eagersuffix30_1487_20261120/{name}.json": originals / f"{name}.json"
                  for name in ("PINS", "SIZE", "STAGE0", "STAGE1", "STAGE2")})
    return {path: dict(pin(local), git_blob=subprocess.check_output(
        ["git", "hash-object", str(local)], text=True).strip())
            for path, local in files.items()}
