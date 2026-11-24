"""Build synthetic copy-puzzle controls and pin the archived practice inputs."""

import argparse
from dataclasses import asdict
from itertools import combinations, permutations
from pathlib import Path
from random import Random

from jp1746_solver import RUN, awake, digest, read, solve_case, sync_write, utc
from cl1466_checks import toy_root
from cl1466_engine import LayoutCase
from fm1577_common import draw_row, encrypt, legal
from jp1746_model import (Components, GEOMETRY, REPAIRS, independent_key_search, infer, physical)


REPORT = Path("results/jointpair_1746_20261124")
ARCHIVE = Path("results/sealed57_800_1738_20261124")
V6 = Path("results/top8_57_1734_20261124/SEALED_800_FREEZE.json")
V3 = Path("results/hidden57_1712_20261124/FREEZE.json")
SEED = 17460001


def record(name, **data):
    start = read(REPORT / "START.json")
    moment = awake()
    if moment >= start["awake_deadline"]:
        raise TimeoutError("Task awake limit reached")
    out = dict(utc=utc(), awake_seconds=round(moment - start["awake_start"], 3), **data)
    sync_write(REPORT / f"{name}.json", out)
    return out


def geometry():
    observed = read(GEOMETRY)
    return dict(windows=observed["S3"]["windows"], lengths=observed["lengths"],
                edits=read(REPAIRS)["selections"]["S3"]["optimal_edit_sets"])


def row_bank(n, x, sites):
    """Exhaust the three allowed cycle types without enumerating n! permutations."""
    identity = list(range(n))
    candidates = [identity]
    if x:
        for a, b, c in combinations(range(n), 3):
            for support in ((a, b, c), (a, c, b)):
                row = identity.copy()
                for i, j in zip(support, support[1:] + support[:1], strict=True):
                    row[i] = j
                candidates.append(row)
        for a, b, c, d in combinations(range(n), 4):
            for j, k, l in ((b, c, d), (c, b, d), (d, b, c)):
                row = identity.copy()
                row[a], row[j], row[k], row[l] = j, a, l, k
                candidates.append(row)
    return [row for row in candidates if legal(row, x, sites, "L1249", n)]


def write_case(label, case, **extras):
    source = RUN / "inputs"
    packet = source / f"{label}.packet.json"
    root = source / f"{label}.root.json"
    sync_write(packet, asdict(case) | {k: list(getattr(case, k).items()) for k in ("names", "moves")})
    sync_write(root, toy_root(case))
    return dict(label=label, packet=str(packet), root=str(root), **extras)


def stage0():
    record("STAGE0_START")
    g = geometry()
    rng = Random(SEED)
    n, a = 57, 27
    sites = [n * x // a for x in range(a)]
    text = [[rng.randrange(a) for _ in range(size)] for size in g["lengths"]]
    ties = Components()
    for w in g["windows"]:
        for k in range(w["n"]):
            ties.join((w["i"], w["s"] + k), (w["j"], w["t"] + k))
    for group in ties.groups():
        i, t = group[0]
        for j, u in group:
            text[j][u] = text[i][t]
    rows = [list(range(n))]
    for x in range(1, a):
        while True:
            row = draw_row(rng, n, "L1249")
            if legal(row, x, sites, "L1249", n):
                rows.append(row)
                break
    q = rng.sample(range(n), n)
    cipher = encrypt(text, q, rows, sites)
    case = LayoutCase(n, a, {}, {0: rows[0]}, cipher, text, "-", "-", sites)
    literal, rejected = infer(case, g["windows"], [[]])
    assert not rejected and len(literal) == 1
    key = dict(q=q, T=rows, plaintext=text)
    checked = physical(asdict(case) | dict(names=[], moves=list(case.moves.items())), key, literal)
    assert checked["windows"] == checked["relabellings"] == 18 and checked["messages"] == 9
    whole = write_case("literal57", case)
    sync_write(RUN / "literal57.key.json", key)
    record("STAGE0", literal_round_trip=checked, seed=SEED,
           geometry_sha256=digest(GEOMETRY), repairs_sha256=digest(REPAIRS),
           v3_sha256=digest(V3), v6_sha256=digest(V6), control_packet_sha256=digest(whole["packet"]))

    cases = []
    for label in ("en0", "en1", "en-shuffle"):
        decision = read(ARCHIVE / f"DECISION_{label}.json")
        paths = {key: decision[key]["path"] for key in ("packet", "root", "proposal")}
        assert all(digest(path) == decision[key]["sha256"] for key, path in paths.items())
        cases.append(dict(label=label, **paths))
    sync_write(RUN / "pilot.json", dict(cases=cases, geometry=g))


def toy_cases():
    rng = Random(SEED + 1)
    for n in (11, 13, 17):
        a = 3
        sites = [n * x // a for x in range(a)]
        bank = [row_bank(n, x, sites) for x in range(a)]
        q = rng.sample(range(n), n)
        if n == 13:
            # Exactly two reset completions are invisible to these four reads.
            rows = [bank[0][0], rng.choice(bank[1]), rng.choice(bank[2])]
            text = [[0] * 4, [0] * 5]
            fixed = dict(enumerate(rows))
            hidden_names = (n - 2, n - 1)
        else:
            n_moved = 3 if n == 11 else 4
            rows = [bank[0][0], rng.choice([row for row in bank[1]
                                          if sum(i != j for i, j in enumerate(row)) == n_moved]),
                    rng.choice(bank[2])]
            template = [rng.randrange(a) for _ in range(8)]
            text = [[1, 1, *template, 0, 1], [0, 2, 1, *template, 2, 1]]
            fixed = {0: rows[0], 2: rows[2]}
            hidden_names = rng.sample(range(n), 3)
        starts = (1, 2) if n == 13 else (2, 3)
        width = 2 if n == 13 else 8
        windows = [dict(id=0, i=0, j=1, s=starts[0], t=starts[1], n=width),
                   dict(id=1, i=0, j=1, s=starts[0] + 1, t=starts[1] + 1, n=width - 1)]
        crib = [row[:2] + [None] * (len(row) - 2) for row in text]
        names = {slot: glyph for slot, glyph in enumerate(q) if slot not in hidden_names}
        cipher = encrypt(text, q, rows, sites)
        case = LayoutCase(n, a, names, fixed, cipher, crib, "-", "-", sites)
        resets = []
        for glyphs in permutations(q[slot] for slot in hidden_names):
            reset = q.copy()
            for slot, glyph in zip(hidden_names, glyphs, strict=True):
                reset[slot] = glyph
            resets.append(reset)
        banks = [[fixed[x]] if x in fixed else bank[x] for x in range(a)]
        yield case, dict(windows=windows, edits=[[]]), resets, banks


def exactness():
    record("STAGE1_START")
    measured = []
    for case, geom, resets, banks in toy_cases():
        label = f"exact{case.n}"
        spec = write_case(label, case, enumerate_keys=True)
        output = RUN / label
        branches, rejected = infer(case, geom["windows"], geom["edits"])
        assert not rejected and len(branches) == 1
        expected = independent_key_search(asdict(case), branches, banks, resets)
        assert expected
        state = solve_case(spec, output, geom, wall=read(REPORT / "START.json")["awake_deadline"])
        assert state["status"] == "EXHAUSTED"
        observed = {}
        for i in range(state["witness_count"]):
            key = read(output / f"witness_{i}.json")["key"]
            sig = tuple(key["q"]), tuple(map(tuple, key["T"]))
            assert sig not in observed
            observed[sig] = tuple(map(tuple, key["plaintext"]))
        assert observed == expected
        rows = 1
        for bank in banks:
            rows *= len(bank)
        measured.append(dict(cards=case.n, legal_keys=len(observed), reset_completions=len(resets),
                             row_tuples=rows, enumerated_trials=rows*len(resets),
                             windows=len(geom["windows"]), cpu_seconds=state["cpu_seconds"]))
    assert any(row["legal_keys"] == 2 for row in measured)
    record("EXACTNESS", cases=measured)


def resume_plan():
    rng = Random(SEED + 2)
    n = 17
    sites = [0, 5, 11]
    q = rng.sample(range(n), n)
    moves = {x: list(range(n)) for x in range(3)}
    assert all(legal(row, x, sites, "L1249", n) for x, row in moves.items())
    text = [[0, 0, 0], [0, 0, 0, 0]]
    case = LayoutCase(n, 3, {i: q[i] for i in range(5)}, moves,
                      encrypt(text, q, list(moves.values()), sites),
                      [[0, None, None], [0, None, None, None]], "-", "-", sites)
    spec = write_case("resume17", case, enumerate_keys=True)
    geom = dict(windows=[dict(id=0, i=0, j=1, s=1, t=2, n=2)], edits=[[]])
    sync_write(RUN / "resume.json", dict(geometry=geom, cases=[spec]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=["0", "exact", "resume-plan"])
    action = parser.parse_args().stage
    {"0": stage0, "exact": exactness, "resume-plan": resume_plan}[action]()
