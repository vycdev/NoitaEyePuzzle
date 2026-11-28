"""Enumerate shared-opening toy keys and verify physical planted assignments."""
from pathlib import Path
from random import Random
import sys

from cb1978_metrics import check
from cb1978_model import FAMILIES, build
from ft1578_runtime import read, write
from jc1962_cases import absent_letters, replay, replay_class
from jc1962_toys import exhaust, toy_encode
from jl1966_cases import at_zero, pattern, rotate
from jl1966_model import build as baseline, next_key


def key_id(witness):
    return tuple(tuple(witness[name]) for name in ("q", "separator_row", "sites"))


def toy(seed, variant):
    rng = Random(seed)
    n = 5 + variant % 3
    count = 3
    space = count - 1
    width = 2 + variant % 2
    sites = [p + 1 for p in rng.sample(range(n - 1), count - 1)] + [0]
    q = rng.sample(range(n), n)
    support = rng.sample(range(n), width)
    move = list(range(n))
    for d, s in zip(support, support[1:] + support[:1], strict=True):
        move[d] = s
    shared = [0, 0 if variant % 2 else space]
    group = variant // 8
    if group == 0:
        lines = [shared + [0, 0, space], shared + [1, 1, space], shared + [space, 1, 0]]
        k = 2
    else:
        lines = [shared + [0, 1] + rng.choices(range(count), k=7),
                 shared + [1, 0] + rng.choices(range(count), k=7),
                 shared + [space, 0] + rng.choices(range(count), k=7)]
        k = 2 + variant % 4
    if group == 2:
        lines[0][2:4] = [0, 0]
        k = 4
    ciphertext = toy_encode(sites, q, move, lines)
    if group == 2:
        ciphertext[0][3] = ciphertext[0][2]
    crib, _ = pattern([row[:k] for row in lines], space)
    return at_zero(dict(n=n, width=width, reader_count=count,
                        ciphertext=ciphertext, pattern=crib))


def enumerate_all(model, case, *, enabled=False):
    found = {}
    try:
        while witness := next_key(model):
            replay(case, witness)
            key = key_id(witness)
            assert key not in found
            found[key] = witness
            model.block_joint_key(witness["q"], witness["separator_row"], witness["sites"])
        return found, model.shape() if enabled else None
    finally:
        model.solver.delete()


def compare_toys(output):
    rows = []
    activity = set()
    for variant in range(24):
        seed = 1978000 + variant
        case = toy(seed, variant)
        absent = absent_letters(case)
        expected = {key_id(witness): witness for witness in exhaust(case)}
        classes = {replay_class(witness["plaintext"], absent) for witness in expected.values()}
        for mask in ("", "a", "b", "c", FAMILIES):
            model = build(case, "first", mask)
            if not mask:
                original = baseline(case)
                try:
                    assert type(model) is type(original) and model.shape() == original.shape()
                finally:
                    original.solver.delete()
            found, shape = enumerate_all(model, case, enabled=True)
            assert expected == found, (seed, mask, len(expected), len(found))
            assert {replay_class(w["plaintext"], absent) for w in found.values()} == classes
            activity.update(name for name, count in shape.get("additional_clauses", {}).items() if count)
        rows.append(dict(seed=seed, keys=len(expected), replay_classes=len(classes),
                         shared_prefix=2, n=case["n"], width=case["width"]))
    assert {"a", "b", "c", "history_definition"} <= activity
    write(output, dict(status="PASS", cases=rows, exact_comparisons=len(rows) * 5,
                       key_count_total=sum(row["keys"] for row in rows),
                       replay_class_count_total=sum(row["replay_classes"] for row in rows),
                       active_families=sorted(activity), metrics_precheck=check()))


def planted(input_path, truth_path, output):
    case = at_zero(read(input_path))
    truth = read(truth_path)
    prefixes = [row[:len(crib)] for row, crib in zip(truth["plaintext"], case["prefixes"], strict=True)]
    crib, names = pattern(prefixes, case["reader_count"] - 1)
    assert crib == case["prefixes"]
    unnamed_true = set(range(case["reader_count"])) - set(names)
    # Unnamed tokens must be ordered by the sites after rotation.
    anchor = truth["sites"][-1]
    unnamed_true = sorted(unnamed_true, key=lambda a: (truth["sites"][a] - anchor) % case["n"])
    names.update(zip(unnamed_true, sorted(absent_letters(case)), strict=True))
    rotated = rotate(truth, anchor)
    sites = [None] * len(names)
    for a, b in names.items():
        sites[b] = rotated["sites"][a]
    plain = [[names[a] for a in line] for line in truth["plaintext"]]
    witness = rotated | dict(sites=sites, plaintext=plain)
    assert replay(case, witness) == 9
    model = build(case, "second")
    try:
        pin_key = model.f.add
        for row, glyph in zip(model.reset_map, witness["q"], strict=True):
            pin_key([row[glyph]])
        for d, (row, source) in enumerate(zip(model.moves, witness["separator_row"], strict=True)):
            var = row[source]
            if var is not None:
                pin_key([var])
            else:
                assert len(model.moves[d]) == 1
        for row, site in zip(model.site, sites, strict=True):
            pin_key([row[site]])
        labels = {}
        for path, line in zip(model.paths, plain, strict=True):
            for i, a in zip(path, line, strict=True):
                assert labels.setdefault(i, a) == a
        physical = {-1: witness["q"]}
        for i, (parent, glyph) in enumerate(model.cells):
            a = labels[i]
            deck = physical[parent]
            site = sites[a]
            assert glyph == deck[site]
            pin_key([model.hits[i][site]])
            if i not in model.decks:
                continue
            advanced = deck[1:] + deck[:1]
            if a == model.space:
                moved = [advanced[s] for s in witness["separator_row"]]
                physical[i] = moved
                for bits, card in zip(model.decks[i], moved, strict=True):
                    for digit, bit in enumerate(bits):
                        pin_key([bit if card >> digit & 1 else -bit])
            else:
                physical[i] = advanced
        assert next_key(model) == witness
        write(output, dict(status="PASS", letters=sum(map(len, plain)), replayed_bodies=9,
                           families=list(FAMILIES), shape=model.shape()))
    finally:
        model.solver.delete()


if __name__ == "__main__":
    command, *paths = sys.argv[1:]
    globals()[command](*map(Path, paths))
