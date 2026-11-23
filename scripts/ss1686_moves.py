"""Adapt known prefixes to the archived 1266 smoother and native L1249 menu."""

import ast
from collections import Counter
import math
from pathlib import Path
from random import Random
import time

from fm1577_common import encrypt, legal
from ft1578_runtime import ROOT, read, write
from nj1606_common import check_packet

SMOOTH_SEED = 1283
RANDOM_SEED = 1686001
ITERATIONS = 480
SMOOTH_CAP = 120


def adapter(packet):
    check_packet(packet)
    n = packet["n"]
    assert not packet["names"] and dict(packet["moves"]) == {0: list(range(n))}
    cuts = []
    for body in packet["crib"]:
        cut = body.index(None) if None in body else len(body)
        assert cut and all(x is None for x in body[cut:])
        cuts.append(cut)
    result = {k: packet[k] for k in ("n", "a")}
    result["fixed_actions"] = dict(packet["moves"])
    for name in ("crib", "ciphertext"):
        result[name] = [body[:cut] for body, cut in zip(packet[name], cuts, strict=True)]
    return result


def prefix_hits(packet, key):
    adapted = adapter(packet)
    actual = encrypt(adapted["crib"], key["q"], key["T"], packet["sites"])
    return sum(x == y for left, right in zip(actual, adapted["ciphertext"], strict=True)
               for x, y in zip(left, right, strict=True))


def load_definitions(path, names, scope):
    source = ROOT / "scripts" / path
    tree = ast.parse(source.read_text())
    nodes = [item for item in tree.body if isinstance(item, ast.FunctionDef) and item.name in names]
    assert {item.name for item in nodes} == set(names)
    module = ast.Module(body=nodes, type_ignores=[])
    exec(compile(module, str(source), "exec"), scope)


def smooth(packet_path, destination, seconds):
    import numpy as np
    from scipy.optimize import linear_sum_assignment

    scope = dict(np=np, linear_sum_assignment=linear_sum_assignment, math=math, time=time)
    load_definitions("rx1254_soft.py", {"sinkhorn", "evidence", "initialise"}, scope)
    load_definitions("nh1266_soft.py",
                     {"hard", "anchors", "model_banks", "bootstrap", "joint_step", "joint_relax"},
                     scope)
    packet = read(packet_path)
    p = adapter(packet)
    assert scope["model_banks"](p["n"], p["a"]) == packet["sites"]
    moves, names, meta = scope["joint_relax"](p, seconds, SMOOTH_SEED, ITERATIONS)
    assert np.isfinite(moves).all() and np.isfinite(names).all()
    header = [p["n"], p["a"], *packet["sites"]]
    destination.write_text(" ".join(map(str, [*header, *names.ravel(), *moves.ravel()])) + "\n")
    stats = {k: meta[k] for k in ("seconds", "iterations", "best_surrogate_loss",
                                  "all_observations_per_pass", "anchor_conflicts")}
    write(destination.with_suffix(".json"), stats)


def load_native(path, n, a):
    q, *rows = [list(map(int, line.split())) for line in path.read_text().splitlines()]
    assert len(q) == n and len(rows) == a and all(len(row) == n for row in rows)
    return dict(q=q, T=rows)


def write_native(key, path):
    path.write_text("".join(" ".join(map(str, row)) + "\n" for row in [key["q"], *key["T"]]))


def load_ranks(path):
    lines = iter(path.read_text().splitlines())
    result = []
    for line in lines:
        letter, count, rank, top = map(int, line.split())
        choices = []
        for _ in range(top):
            score, *row = next(lines).split()
            choices.append(dict(score=float(score), row=list(map(int, row))))
        assert letter == len(result)
        result.append(dict(letter=letter, legal_choices=count, true_rank=rank or None, top=choices))
    return result


def random_key(packet):
    rng = Random(RANDOM_SEED)
    n, a, sites = (packet[k] for k in ("n", "a", "sites"))
    names = rng.sample(range(n), n)
    rows = [list(range(n))]
    while len(rows) < a:
        row = list(range(n))
        for _ in range(2):
            i, j = rng.sample(range(n), 2)
            row[i], row[j] = row[j], row[i]
        if legal(row, len(rows), sites, "L1249", n):
            rows.append(row)
    return dict(q=names, T=rows)


def frequency(packet):
    count = Counter(x for line in packet["crib"] for x in line if x is not None)
    variable = set(count) - dict(packet["moves"]).keys()
    return sorted(variable, key=lambda x: (-count[x], x)), count


def used_rows(packet):
    # The final supplied emission in a body does not exercise its action.
    return {x for body in adapter(packet)["crib"] for x in body[:-1]}
