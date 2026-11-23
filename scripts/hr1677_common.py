"""Pinned inputs and clocks for the 37-card practice row study."""

from collections import Counter
from hashlib import sha256
from struct import pack

from ft1578_runtime import ROOT, awake, read, utc, verify, write

WORK = ROOT / "generated/hardrows37_1677"
OUT = ROOT / "results/hardrows37_1677_20261123"
LANE1 = ROOT.with_name("NoitaEyePuzzle")
ARCHIVE = LANE1 / "results/sealed37_1668_20261123"
FREEZE = ROOT / "results/split43_1665_20261123/FREEZE.json"
TIMER = WORK / "solver/deadline.dylib"
BRIDGE = WORK / "solver/learner.dylib"
PILOT = "pilot-en-960"
POLICY = read(FREEZE)["split"]


def checkpoint(name, **fields):
    start = read(OUT / "START.json")["start_awake"]
    elapsed = awake() - start
    row = dict(utc=utc(), awake_seconds=round(elapsed, 3),
               remaining_awake_seconds=round(14400 - elapsed, 3), **fields)
    write(OUT / f"{name}.json", row)
    print(name, row.get("status"), row["awake_seconds"], flush=True)
    return row


def begin(number, cap):
    now = awake()
    deadline = min(now + cap, read(OUT / "START.json")["start_awake"] + 14400 - 180)
    if deadline <= now:
        raise TimeoutError("Run budget expired")
    checkpoint(f"STAGE{number}_START", status="RUNNING", deadline_awake=deadline)
    return deadline


def archive_pin(manifest, tag, part):
    assert tag in (PILOT, "fi0-960")
    spec = (manifest["answers"][tag.removesuffix("-960")] if part == "answer"
            else manifest["inputs"][tag][part])
    return verify(spec, LANE1 / spec["path"])


def paths(tag):
    assert tag in (PILOT, "fi0-960", "fresh-en-960", "fresh-en-960-shuffle")
    plant = tag.removesuffix("-shuffle")
    label = plant.removesuffix("-960")
    return (WORK / "inputs" / f"{tag}.packet.json", WORK / "inputs" / f"{plant}.root.json",
            WORK / "evaluator" / f"{label}.answer.json")


def build_stock(solver, crop, root, hash_formula=True):
    from sp1665_search import stock

    if not hash_formula:
        return (*stock(solver, crop, root), None)
    digest = sha256(b"hr1677-stock-cnf-v1\0")
    original = solver.add_clause

    def add(clause, **kwargs):
        digest.update(pack(f"<{len(clause)+1}i", *clause, 0))
        return original(clause, **kwargs)

    # Hash the ordered, zero-terminated signed 32-bit literals passed to SAT.
    solver.add_clause = add
    try:
        pool, types = stock(solver, crop, root)
    finally:
        solver.add_clause = original
    return pool, types, digest.hexdigest()


def row_variables(pool, types):
    return {
        x: {abs(lit) for arcs in move.inverse for lit in arcs.values() if abs(lit) > 1}
        | {abs(lit) for arm in types.get(x, ()) for lit in arm}
        for x, move in enumerate(pool.moves)
    }


def frequency(crop):
    return Counter(x for body in crop.crib for x in body)


def planted_literals(pool, types, truth):
    from fm1577_encoding import assumptions

    result = set(assumptions(pool, truth["q"], truth["T"]))
    # An explicit cube can refer to a negative arc even if its opposite is
    # fixed only by the one-hot constraint, so assign each arc directly.
    for x, row in enumerate(truth["T"]):
        width = sum(site != old for site, old in enumerate(row))
        if x in types:
            result.update(types[x][(0, 3, 4).index(width)])
        for site, arcs in enumerate(pool.moves[x].inverse):
            chosen = (row[site] + 1) % pool.n
            result.update(-lit for old, lit in arcs.items() if old != chosen and lit > 1)
    return result
