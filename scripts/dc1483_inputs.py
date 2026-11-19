"""Prepare hash-pinned opened inputs and run the wide-mask root propagator."""
from dataclasses import replace
from pathlib import Path
from shutil import copyfile
import subprocess

from cl1466_engine import LayoutCase, load_case
from cl1466_inputs import encode_case
from dc1483_watch import Job, WORK, solo
from dl1457_packets import ASSETS
from lb1394_common import LENGTHS, PREFIXES
from sc1409_replay_io import native_input, pin, read, verify, write

PINNED = "2c8154cd2226b274379c4ce506517850df081af2"
OLD_CLAUSE = Path("results/clauselean_1466_20261119")
OLD_LADDER = Path("results/deckladder2_1457_20261119")
LANE2 = Path("/Users/vycdev/code/NoitaEyePuzzle-lane2")
ROOT_TOOL = WORK / "root_export"
PANEL = ("en0", "en1", "fi0", "fi1")


def copy_opened(spec, dest):
    src = Path(spec["path"])
    if not src.is_file():
        src = LANE2 / src
    actual = pin(src)
    assert all(actual[field] == spec[field] for field in ("sha256", "bytes")), src
    copyfile(src, dest)
    copied = pin(dest)
    assert all(copied[field] == spec[field] for field in ("sha256", "bytes")), dest
    return dict(source=actual, copied=copied)


def opened_replay():
    source = read(OLD_CLAUSE / "STAGE3_INPUTS.json")["cases"]["en0"]
    files = {key: copy_opened(source[key], WORK / dest) for key, dest in [
        ("packet", "inputs/29-en0.json"), ("root", "inputs/29-en0.root.json"),
        ("answer", "answers/29-en0.json"),
    ]}
    packet = WORK / "inputs/29-replay.json"
    raw = read(files["packet"]["copied"]["path"])
    for field in ("lm", "source_model"):
        raw[field] = str(ASSETS / Path(raw[field]).name)
    write(packet, raw)
    return files, pin(packet)


def packet_path(label):
    return WORK / "inputs" / f"{label}.json"


def root_path(label):
    return WORK / "inputs" / f"{label}.root.json"


def answer_path(label):
    return WORK / "answers" / f"{label}.json"


def as_case(packet):
    n, a = packet["n"], packet["a"]
    readers = packet["readers"]
    assert readers == [n*x//a for x in range(a)]
    assert a == 27 and tuple(map(len, packet["ciphertext"])) == LENGTHS
    assert [len(body) for body in packet["crib"]] == list(LENGTHS)
    assert all(all(x is not None for x in body[:k]) and all(x is None for x in body[k:])
               for body, k in zip(packet["crib"], PREFIXES, strict=True))
    language = packet["language"]
    assert language in ("en", "fi")
    return LayoutCase(n, a, {}, {0: list(range(n))}, packet["ciphertext"], packet["crib"],
                      str(ASSETS / f"lm_{language}.bin"), str(ASSETS / f"S_{language}.bin"), readers)


def ladder_case(n, name):
    spec = read(OLD_LADDER / "PLANTS.json")["sizes"][str(n)][name]
    label = f"opened{n}_{name}"
    source = verify(spec["packet"])
    write(packet_path(label), encode_case(as_case(read(source["path"]))))
    answer = None if spec["key"] is None else copy_opened(spec["key"], answer_path(label))
    return dict(source=source, packet=pin(packet_path(label)), answer=answer, key_seed=spec.get("key_seed"),
                frontier_search_seed=spec["seed"], shuffle_seed=spec.get("shuffle_seed"))


def check_pinned_sources():
    tracked = [
        "scripts/cl1466_lean.py", "scripts/cl1466_engine.py", "scripts/cs1464_engine.py",
        "scripts/cg1426_pool.py", "scripts/sc1409_replay_sat.py", "scripts/sc1409_sat.py",
        "scripts/sc1409_replay_io.py", "scripts/nm1399_run.py", "scripts/tt1298_search.cpp",
        "scripts/pf1451_pool.py", "scripts/lr1434_score.py", "scripts/bt1440_run.py",
        "scripts/cn1420_stages.py", "scripts/lb1394_common.py",
        str(OLD_CLAUSE / "STAGE3_INPUTS.json"), str(OLD_CLAUSE / "STAGE3.json"),
    ]
    for path in tracked:
        assert subprocess.check_output(["git", "show", f"{PINNED}:{path}"]) == Path(path).read_bytes(), path
    from pf1451_pool import score_config

    scoring = score_config()
    tables = []
    for spec in scoring["assets"]:
        actual = pin(ASSETS / Path(spec["path"]).name)
        assert all(actual[k] == spec[k] for k in ("bytes", "sha256")), (spec, actual)
        tables.append(actual)
    return dict(commit=PINNED, sources=[pin(path) for path in tracked],
                score_assets=tables, scoring_rule=scoring)


def build_root():
    frozen = read(OLD_CLAUSE / "FREEZE.json")
    source_spec = next(item for item in frozen["implementation"] if item["path"] ==
                       "generated/cn1420/stock/root_export.cpp")
    # Floor readers are already the native default at 31, 33 and 37 cards.
    source = copy_opened(source_spec, ROOT_TOOL.with_suffix(".cpp"))
    obj = ROOT_TOOL.with_suffix(".o")
    compile_timing = solo(Job("compile_root", 120, lambda _: [
        "clang++", "-O3", "-std=c++17", "-Wno-deprecated-declarations", "-I", "scripts",
        "-c", ROOT_TOOL.with_suffix(".cpp"), "-o", obj,
    ]))
    link_timing = solo(Job("link_root", 40, lambda _: ["clang++", obj, "-o", ROOT_TOOL]))
    assert compile_timing["watchdog"] is None and link_timing["watchdog"] is None
    return dict(source=source, binary=pin(ROOT_TOOL), compile=compile_timing, link=link_timing)


def root_job(label):
    case = load_case(packet_path(label))
    assert case.readers == [case.n*x//case.a for x in range(case.a)]
    lengths = [next((i for i, ch in enumerate(row) if ch is None), len(row)) for row in case.crib]
    prefix = replace(case, crib=[row[:k] for row, k in zip(case.crib, lengths, strict=True)],
                     ciphertext=[row[:k] for row, k in zip(case.ciphertext, lengths, strict=True)])
    path = WORK / "inputs" / f"{label}.root.txt"
    cap = 90
    native_input(prefix, path, cap)
    return Job(f"root_{label}", cap, lambda _: [ROOT_TOOL, path, root_path(label), "root"])


def check_root(label):
    root = read(root_path(label))
    assert root["status"] == "ROOT_COMPLETE", root["status"]
    case = load_case(packet_path(label))
    from dl1457_packets import graph

    states = graph(case.packet())[0]
    masks = root["root_domains"]
    assert len(masks) == (states + case.a) * case.n
    assert all(0 < mask < 1 << case.n for mask in masks)
    return dict(root=pin(root_path(label)), states=states, maximum_mask_bits=max(map(int.bit_length, masks)))
