"""Frozen inputs and placement for the synthetic W4 letter-floor study."""

from collections import Counter
from datetime import datetime, timezone
from itertools import combinations
import os
from pathlib import Path
from random import Random
from shutil import copyfile
import subprocess

from cd1917_intake import ROOT, audit, awake, matched, pin, read, support, write
from cd1917_run import wire


OUT = ROOT / "results/letterfloor_1927_20261127"
WORK = OUT / "generated"
WIDE = ROOT / "results/wide360_1909_20261127/wd1909_STAGE0.json"
GEOMETRY = ROOT / "results/chartcheck_1886_20261127/EYE_SUPPLY_R.json"
PREVIOUS = ROOT.with_name("NoitaEyePuzzle") / "results/deckwithheld_1923_20261127"
BASE = ROOT / "scripts/cd1917_search.cpp"
PATCH = ROOT / "scripts/dw1923_search.patch"
SOURCE = WORK / "dw1923_search.cpp"
ENGINE = WORK / "dw1923_search"
PAIR_SOURCE = WORK / "lf1927_two_keys.cpp"
PAIR_ENGINE = WORK / "lf1927_two_keys"
BUILD = ["clang++", "-std=c++20", "-O3", "-Wall", "-Wextra", "-Werror"]
PLANTS = ("FA-360", "FB-360")
ENGLISH = "EN1-600"
RUNGS = (360, 240, 160, 100, 60, 30, 0)
CAPS = (10, 60, 300)
GROUPS = ("all", "top20")
ARMS = ("R1", "R2", "P")
SEEDS = {"R1": 192701, "R2": 192702, "shuffle": 192703, "toys": 192704}


def checkpoint(label, **fields):
    stamp = dict(utc=datetime.now(timezone.utc).isoformat(timespec="milliseconds"),
                 awake_seconds=round(awake() - read(OUT / "START.json")["awake_origin"], 3),
                 **fields)
    write(OUT / f"{label}.json", stamp)
    print(label, stamp.get("status", ""), stamp["awake_seconds"], flush=True)
    return stamp


def remaining():
    return read(OUT / "START.json")["awake_origin"] + 10800 - awake()


def begin(label):
    deadline = awake() + remaining() - 120
    if deadline <= awake():
        raise TimeoutError(f"Awake limit before {label}")
    checkpoint(label + "_START", status="RUNNING", native_awake_deadline=deadline)
    return deadline


def configure_local_writes():
    (WORK / "tmp").mkdir(parents=True, exist_ok=True)
    os.environ.update(TMPDIR=str(WORK / "tmp"), TEMP=str(WORK / "tmp"),
                      TMP=str(WORK / "tmp"), OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1",
                      MKL_NUM_THREADS="1", VECLIB_MAXIMUM_THREADS="1")


def same_bytes(actual, expected):
    assert {k: actual[k] for k in ("bytes", "sha256")} == {
        k: expected[k] for k in ("bytes", "sha256")}, actual


def import_case(case):
    specs = read(WIDE)["decks"][case]
    local = {}
    for field in ("packet", "mask", "truth"):
        spec = specs[field]
        path = ROOT / spec["path"]
        assert path.parent in (ROOT / "generated/wide360_1909/inputs",
                               ROOT / "generated/wide360_1909/evaluator")
        same_bytes(pin(path), spec)
        target = WORK / f"{case}.{field}.json"
        copyfile(path, target)
        same_bytes(pin(target), spec)
        local[field] = pin(target)
    return local


def materials(case):
    return tuple(read(WORK / f"{case}.{field}.json") for field in ("packet", "mask", "truth"))


def compile_engine(deadline):
    if SOURCE.exists():
        SOURCE.unlink()
    with PATCH.open("rb") as delta:
        subprocess.run(["patch", "-s", "-o", str(SOURCE), str(BASE)], stdin=delta,
                       cwd=ROOT, check=True, timeout=min(60, deadline - awake()))
    subprocess.run([*BUILD, str(SOURCE), "-o", str(ENGINE)], cwd=ROOT, check=True,
                   timeout=min(60, deadline - awake()))


def compile_two_keys(deadline):
    """Use the frozen all-key traversal and stop once its second witness is written."""
    source = SOURCE.read_text()
    changes = {
        "(witnesses && !all_keys)": "witnesses >= (all_keys ? 2 : 1)",
        'const char* status = capped ? "CAPPED"': 'const char* status = witnesses == 2 && all_keys ? "TWO_KEYS" : capped ? "CAPPED"',
        "while (choices && !capped)": "while (choices && !capped && witnesses < 2)",
    }
    for old, new in changes.items():
        assert source.count(old) == (2 if old.startswith("(witnesses") else 1)
        source = source.replace(old, new)
    PAIR_SOURCE.write_text(source)
    subprocess.run([*BUILD, str(PAIR_SOURCE), "-o", str(PAIR_ENGINE)], cwd=ROOT,
                   check=True, timeout=min(60, deadline - awake()))


def policy_for(packet, truth, group):
    if group == "all":
        selected = list(range(packet["a"]))
    else:
        assert group == "top20"
        counts = Counter(x for line in packet["crib"] for x in line if x is not None)
        selected = [0, *sorted(range(1, packet["a"]), key=lambda x: (-counts[x], x))[:20]]
    return [(0, support(row)) if x in selected else (-1, []) for x, row in enumerate(truth["T"])]


def direct_cells(packet, mask, truth, expected):
    cells = []
    for b, (crib, codes, word) in enumerate(zip(packet["crib"], mask["mask"], truth["plaintext"], strict=True)):
        for t, (letter, code, planted) in enumerate(zip(crib, codes, word, strict=True)):
            assert code in (0, 1, 2) and (letter == planted if code else letter is None)
            if code == 1:
                cells.append((b, t))
    assert len(cells) == expected and not packet.get("names")
    return cells


def opening_pairs(ciphertext):
    return [(a, b, next((t for t, (x, y) in enumerate(zip(ciphertext[a], ciphertext[b])) if x != y),
                        min(len(ciphertext[a]), len(ciphertext[b]))))
            for a, b in combinations(range(len(ciphertext)), 2)]


def placement(packet, cells, geometry):
    header = geometry["header"]
    pairs = opening_pairs(packet["ciphertext"])
    assert pairs == list(map(tuple, header["opening_pairs"]))
    assert list(map(len, packet["ciphertext"])) == header["lengths"]
    prefix = {(m, t) for a, b, fork in pairs for m in (a, b) for t in range(fork)}
    fork_limit = max(f for f, _ in header["opening_tree"])
    window = {tuple(cell) for entry in geometry["constraints"] if entry["class"] == "window"
              for cell in entry["cells"]}
    groups = [
        lambda cell: cell in prefix,
        lambda cell: cell[1] <= fork_limit,
        lambda cell: cell in window,
        lambda cell: True,
    ]
    ordered = []
    selected = set()
    counts = []
    for eligible in groups:
        add = sorted((cell for cell in cells if cell not in selected and eligible(cell)),
                     key=lambda cell: (cell[1], cell[0]))
        ordered.extend(add)
        selected.update(add)
        counts.append(len(add))
    assert len(ordered) == len(cells)
    return ordered, counts


def reduce_crib(packet, cells):
    kept = set(cells)
    crib = [[x if (b, t) in kept else None for t, x in enumerate(body)]
            for b, body in enumerate(packet["crib"])]
    assert len(kept) == sum(x is not None for body in crib for x in body)
    return packet | {"crib": crib}


def shuffle(packet, seed):
    """Keep known glyphs, the shared opening tree and each body's glyph counts."""
    rng = Random(seed)
    pairs = opening_pairs(packet["ciphertext"])
    last_fork = {}
    for a, b, p in pairs:
        for m in (a, b):
            last_fork[m] = max(last_fork.get(m, -1), p)
    result = []
    for m, (glyphs, crib) in enumerate(zip(packet["ciphertext"], packet["crib"], strict=True)):
        new = glyphs.copy()
        mutable = [t for t, x in enumerate(crib) if x is None and t > last_fork[m]]
        if len(mutable) >= 2:
            for _ in range(12 * len(mutable)):
                a, b = rng.sample(mutable, 2)
                if new[a] == new[b]:
                    continue
                new[a], new[b] = new[b], new[a]
                if any(new[t] == new[j] for t in (a, b)
                       for j in (t - 1, t + 1) if 0 <= j < len(new)):
                    new[a], new[b] = new[b], new[a]
        result.append(new)
    control = packet | {"ciphertext": result}
    changes = matched(packet, control)
    assert opening_pairs(result) == pairs
    return control, changes


def prepare_wires(tag, packet, control, policy):
    folder = WORK / "wires" / tag
    folder.mkdir(parents=True, exist_ok=True)
    reset = [-1] * packet["n"]
    wire(folder / "plant.txt", packet, reset, policy)
    wire(folder / "shuffle.txt", control, reset, policy)
    return {kind: pin(folder / f"{kind}.txt") for kind in ("plant", "shuffle")}


def case_id(case, arm, group, rung):
    return f"{case}_{arm}_{group}_{rung}"
