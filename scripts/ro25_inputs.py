"""Verify the frozen puzzle dependencies and recreate the opened 1475 inputs."""
from collections import Counter
from dataclasses import replace
from hashlib import sha256
from itertools import pairwise
import json
from pathlib import Path
from random import Random
import shutil

from cl1466_engine import LayoutCase
from ds1484_packets import replay
from lf1458_family import family, make_context
from ro25_runtime import OUT, ROOT, WORK, checked, committed, pin, read, write
from sc1409_replay_io import Case

OLD = ROOT / "results/readersoff_1475_20261119"
FAMILY = ROOT / "results/layoutfam_1458_20261119/FAMILY.json"
UNION = ROOT / "results/known25_1493_20261120/FREEZE.json"
PROP = WORK / "build/prop1458"
ROOT_EXPORT = WORK / "build/root_export"
LAYOUTS = dict(en0="floor-02-rev", en1="floor-01", fi0="stride-15", fi1="floor-03-rev")
NULL = "null_en0"
ORDER = (NULL, *LAYOUTS)
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
PREFIXES = (39, 41, 47, 40, 54, 49, 47, 48, 45)
MINIMUM = 1007


def menu():
    rows = read(FAMILY)["29"]
    assert rows == [dict(row, readers=list(row["readers"])) for row in family(29, 27)]
    assert len(rows) == len({tuple(row["readers"]) for row in rows}) == 82
    return rows


def verify_and_copy():
    old = read(OLD / "PINS.json")
    frozen = read(UNION)
    committed(UNION, "67c0e5b66")
    paths = [checked(item) for item in frozen["deps"] + frozen["sources"]]
    paths += [checked(row["copy"]) for row in frozen["copies"]]
    for rows in old["revisions"].values():
        for spec in rows:
            original = Path(spec["path"])
            scope = "scripts" if "scripts" in original.parts else "results"
            path = ROOT.joinpath(*original.parts[original.parts.index(scope):])
            paths.append(checked(dict(spec, path=str(path))))
    for name in ("rs1455_solve.py", "rs1455_model.py"):
        path = ROOT / "scripts" / name
        committed(path, "9b5abab64")
        paths.append(path)
    copies = []
    for spec in (*old["binaries"], *old["scoring"]):
        name = Path(spec["path"]).name
        if spec in old["binaries"]:
            src = checked(spec)
            dst = WORK / "build" / name
        else:
            src = checked(dict(spec, path=str(ROOT / "generated/kn25_1493/assets" / name)))
            dst = WORK / "assets" / name
        if not dst.exists():
            shutil.copy2(src, dst)
        copies.append(dict(original=pin(src), local=pin(checked(dict(spec, path=str(dst))))))
    assert frozen["prefixes"] == list(PREFIXES) and frozen["lengths"] == list(LENGTHS)
    return dict(refuter_revision="9b5abab64", union_revision="67c0e5b66",
                refuter_pin_receipt=pin(OLD / "PINS.json"), union_freeze=pin(UNION),
                code=[pin(path.relative_to(ROOT)) for path in sorted(set(paths))], copies=copies)


def from_opened(label):
    source = read(OLD / "INPUT_SEAL.json")["cases"][label]["input"]
    raw = read(checked(source))
    assert not {"readers", "sites"} & raw.keys()
    return from_data(raw), source


def from_data(raw):
    language = Path(raw["lm"]).stem.removeprefix("lm_")
    assert language in {"en", "fi"}
    assert tuple(map(len, raw["ciphertext"])) == LENGTHS
    return Case(**(raw | dict(names=dict(raw["names"]), moves=dict(raw["moves"]),
                               lm=str(WORK / "assets" / f"lm_{language}.bin"),
                               source_model=str(WORK / "assets" / f"S_{language}.bin"))))


def frame(case, sizes=PREFIXES):
    assert all(all(x is not None for x in row[:size]) for row, size in zip(case.crib, sizes, strict=True))
    return replace(case, crib=[row[:size] + [None] * (len(row) - size)
                               for row, size in zip(case.crib, sizes, strict=True)])


def solver_data(case):
    return dict(vars(case), names=list(case.names.items()), moves=list(case.moves.items()))


def clamped(case, layout):
    return LayoutCase(**dict(vars(case), sites=layout["readers"]))


def verify_shuffle(parent, control):
    assert parent.crib == control.crib
    for a, b, n in zip(parent.ciphertext, control.ciphertext, PREFIXES, strict=True):
        assert a[:n] == b[:n] and a[n:] != b[n:] and Counter(a[n:]) == Counter(b[n:])
        assert all(x != y for x, y in pairwise(b))


def opened_inputs():
    cases, inputs = {}, {}
    for label in ORDER:
        original, pin_1475 = from_opened(label)
        case = frame(original)
        dest = WORK / "inputs" / f"{label}.json"
        write(dest, solver_data(case))
        cases[label] = (original, case)
        inputs[label] = dict(previous=pin_1475, input=pin(dest))
    verify_shuffle(cases["en0"][1], cases[NULL][1])
    return cases, inputs


def opened_answer(label, case, index):
    protocol = read(OLD / "PROTOCOL.json")
    seed = read(OLD / "STAGE2.json")["seed"]
    encoded = (json.dumps(seed, sort_keys=True) + "\n").encode()
    assert sha256(encoded).hexdigest() == protocol["frozen_seed_sha256"]
    selection = Random(seed["layout"]).sample(protocol["layouts"]["draw_menu"], 4)
    draws = Random(seed["draws"])
    for name, layout in zip(LAYOUTS, selection, strict=True):
        source_seed, key_seed = draws.getrandbits(64), draws.getrandbits(64)
        assert layout == LAYOUTS[name]
        if name == label:
            break
    else:
        raise ValueError(label)
    context = make_context(index[layout]["readers"])
    key, trials = context["keygen"](key_seed, 29)
    key["plaintext"] = context["decrypt"](case.ciphertext, key, 29)
    assert len(replay(clamped(case, index[layout]).packet(), key)) == 1027
    return key, dict(key_seed=key_seed, source_seed=source_seed, row_rejections=trials)
