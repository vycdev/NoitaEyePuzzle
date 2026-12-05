"""Row-histogram-matched no-double companions of the frozen positive controls."""

import argparse
from collections import Counter
from itertools import pairwise
from random import Random
from time import perf_counter, process_time

from controls import band
from decision import binary_witness, canonical, decide, independent_cnf, projection
from framing import GEN, PHASES, RESULTS, indexed, indexed_scan, read, save, uninterrupted


def matched(packet, rng):
    all_options = [indexed_scan(packet, phase) for phase in PHASES]
    changed = 0
    result = []
    for panel, source in enumerate(packet):
        out = []
        origin = 0
        for row, word in enumerate(source):
            candidates = [{i - origin for start, _ in index[panel][row] for i in range(start, start + 3)}
                          for index in all_options]
            slots = sorted(set.intersection(*candidates))
            if slots and (slots[0] == 0 or slots[-1] == len(word) - 1):
                raise ValueError("a proposed shuffle would change a row-edge cell")
            letters = [word[i] for i in slots]
            if not letters:
                out.append(tuple(word))
            else:
                for _ in range(1024):
                    rng.shuffle(letters)
                    scrambled = list(word)
                    for i, g in zip(slots, letters, strict=True):
                        scrambled[i] = g
                    if all(a != b for a, b in pairwise(scrambled)):
                        changed += sum(a != b for a, b in zip(word, scrambled, strict=True))
                        out.append(tuple(scrambled))
                        break
                else:
                    raise ValueError("a histogram shuffle exhausted its row budget")
            origin += len(word)
        result.append(tuple(out))
    if not changed:
        raise ValueError("identical companion")
    for phase in PHASES:
        archived = all_options[phase]
        replay = indexed(result, phase)
        for before, after in zip(archived, replay, strict=True):
            for left, right in zip(before, after, strict=True):
                assert [start for start, _ in left] == [start for start, _ in right]
                assert Counter(g for _, trio in left for g in trio) == Counter(g for _, trio in right for g in trio)
    for before, after in zip(packet, result, strict=True):
        old = [g for word in before for g in word]
        new = [g for word in after for g in word]
        assert old[:25] == new[:25] and all(a != b for a, b in pairwise(new))
    return tuple(result), changed


def search(role):
    wall = perf_counter()
    start = process_time()
    finished = RESULTS / "controls.json"
    originals = read(finished)["outcomes"] if finished.exists() else read(GEN / "control_progress.json")
    arms = ("free", "carry")
    relevant = [row for row in originals if row["role"] == role]
    assert len(relevant) == 12
    outfits = []
    for i, original in enumerate(relevant, 0 if role == "restart" else 12):
        seed = 359400 + i
        fixture = read(GEN / f"synthetic_{original['seed']}.json")
        packet, changed = matched(fixture["packet"], Random(seed))
        planted = {int(g) for g, color in fixture["truth"]["chart"].items() if color == 0}
        row = {"seed": seed, "plant": original["seed"], "changed_cells": changed, "branches": {}}
        source_phase = original["generating_phase"]
        source_arm = "free" if role == "restart" else "carry"
        row["generating_scope"] = f"{source_arm}_{source_phase}"
        assert original["branches"][row["generating_scope"]]["status"] == "SAT"
        for arm in arms:
            for p in PHASES:
                branch_start = process_time()
                tapes = uninterrupted(indexed(packet, p), arm)
                audited = uninterrupted(indexed_scan(packet, p), arm)
                assert tapes == audited
                clauses, top, flags, states = projection(tapes)
                other, other_top = independent_cnf(audited)
                assert top == other_top and canonical(clauses) == canonical(other)
                proof = f"histogram_{seed}_{arm}_{p}"
                result, _ = decide(
                    clauses, top, branch_start + 10, branch_start + 7, proof,
                    lambda model: binary_witness(audited, model, flags, states), other,
                )
                result["planted_chart_violating_tapes"] = sum(
                    not band([sum(g in planted for g in word) for _, word in tape]) for tape in audited.values()
                )
                row["branches"][f"{arm}_{p}"] = result
        outfits.append(row)
        save(GEN / f"histogram_{seed}.json", {"packet": packet, "source": original["seed"]})
        save(GEN / f"histogram_{role}_progress.json", outfits)
        print(seed, [item["status"] for item in row["branches"].values()], flush=True)
    save(RESULTS / f"histogram_{role}.json", {
        "role": role, "packets": outfits, "cpu_seconds": process_time() - start,
        "wall_seconds": perf_counter() - wall,
    })


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("role", choices=("restart", "carry"))
    search(parser.parse_args().role)
