"""Audit proof scope, lexical cap coverage and selected physical contradictions."""

from collections import Counter, defaultdict
from itertools import product
import json
from math import prod
from pathlib import Path
import random
import time

from run import NOTE, OUT, read, sha, utc, pins
from codebook import literal_book
from rotor import describe, intersections, literal_grade, supports
from plants import ALPHABET, ARMS, LENGTHS, PERIOD
from literal import physical_bodies
from roles import load_eyes


def lexical_rectangles(prefix, order, base):
    """Disjoint coordinate boxes strictly before the first extension of a prefix."""
    bound = list(prefix) + [0] * (len(order) - len(prefix))
    free = ((0, base),) * len(order)
    rectangles = []
    for i, digit in enumerate(bound):
        if digit == 0:
            continue
        limits = list(free)
        for previous in range(i):
            limits[order[previous]] = (bound[previous], bound[previous] + 1)
        limits[order[i]] = (0, digit)
        rectangles.append(tuple(limits))
    return rectangles


def size(rectangle):
    return prod(stop - start for start, stop in rectangle)


def shared_size(first, second):
    return prod(max(0, min(stop_a, stop_b) - max(start_a, start_b))
                for (start_a, stop_a), (start_b, stop_b) in zip(first, second))


def union_coverage(forward, backward):
    return (sum(map(size, forward)) + sum(map(size, backward))
            - sum(shared_size(a, b) for a, b in product(forward, backward)))


def tiny_coverage():
    rng = random.Random("W234|audit-coverage")
    for _ in range(120):
        base, dims = rng.randint(2, 5), rng.randint(2, 5)
        first = tuple(rng.sample(range(dims), dims))
        second = tuple(rng.sample(range(dims), dims))
        a = tuple(rng.randrange(base) for _ in range(rng.randint(1, dims)))
        b = tuple(rng.randrange(base) for _ in range(rng.randint(1, dims)))
        a_box = lexical_rectangles(a, first, base)
        b_box = lexical_rectangles(b, second, base)
        exact = sum(tuple(vec[i] for i in first[:len(a)]) < a
                    or tuple(vec[i] for i in second[:len(b)]) < b
                    for vec in product(range(base), repeat=dims))
        assert union_coverage(a_box, b_box) == exact
    return 120


def order_box(tree):
    order = tree.get("body_order", list(range(len(LENGTHS))))
    if tree["status"] == "exhausted" and not tree["survivors"]:
        return [((0, PERIOD),) * (len(order) - 1)]
    if not tree.get("last_checked"):
        return []
    return lexical_rectangles(tree["last_checked"][1:], [i - 1 for i in order[1:]], PERIOD)


def evidence(packet, origins, boundaries, glyph):
    result = []
    for q in boundaries:
        sides = []
        for phase in (q, (q + 1) % PERIOD):
            examples = [(i + 1, t + 1) for i, (body, shift) in enumerate(zip(packet, origins))
                        for t, label in enumerate(body) if label == glyph
                        and (t + shift) % PERIOD == phase]
            assert examples
            sides.append(examples)
        result.append(sides)
    return result


def conflicting_glyph(packet, origins):
    observed = supports(packet, PERIOD, origins)
    per_glyph = defaultdict(list)
    for boundary, overlap in enumerate(intersections(observed)):
        for glyph in overlap:
            per_glyph[glyph].append(boundary)
    for glyph, boundaries in sorted(per_glyph.items()):
        address_sets = [{q, (q - 1) % PERIOD} for q in boundaries]
        if not set.intersection(*address_sets):
            return {"glyph": glyph, "boundaries": boundaries,
                    "address_sets": [sorted(row) for row in address_sets],
                    "physical_cells": evidence(packet, origins, boundaries, glyph)}
    raise AssertionError("Expected a concrete globally inconsistent glyph")


def pair_routes(a, b):
    if "pairs" in a and "pairs" in b:
        assert a["pairs"] == b["pairs"]
        pairs_done = len(a["pairs"]) * PERIOD
    else:
        pairs_done = None
    assert a["common"] == b["common"]
    return {
        "pair_cells_replayed": pairs_done,
        "tree_statuses": (a["tree"]["status"], b["tree"]["status"]),
        "first_order_prefix_lower_bound": sum(map(size, order_box(a["tree"]))),
        "second_order_prefix_lower_bound": sum(map(size, order_box(b["tree"]))),
        "union_lower_bound": union_coverage(order_box(a["tree"]), order_box(b["tree"])),
        "nominal_anchored_origins": PERIOD ** (len(LENGTHS) - 1),
    }


def protocol_pins():
    protocols = {
        "A": ("gaps.py", ("gaps_qualify", "gaps_packed", "gaps_literal")),
        "B": ("codebook.py", ("codebook",)),
        "C": ("disjoint_book.py", ("disjoint_book",)),
        "D": ("extra_ban.py", ("extra_ban",)),
        "E": ("transpose.py", ("transpose",)),
        "F": ("disjoint_replay.py", ("disjoint_replay",)),
        "G": ("extra_exact.py", ("extra_exact",)),
        "H": ("subsets.py", ("subsets",)),
        "J": ("extra_continue.py", ("extra_continue",)),
    }
    note = NOTE.read_text()
    for label, (script, stages) in protocols.items():
        section = note.split(f"### Follow-up {label}", 1)[1].split("\n\n### ", 1)[0].strip()
        code = Path(__file__).with_name(script).read_bytes()
        for stage in stages:
            row = read(stage)
            saved = row["pins"] if label == "A" else row
            assert saved["protocol_sha256"] == sha(section.encode())
            assert saved["code_sha256"] == sha(code)
    return len(protocols)


def no_pruning_core(packet, deadline):
    indices = (4, 5, 7)
    inherited = read("subsets")
    group = next(row for row in inherited["groups"] if tuple(row["indices"]) == indices)
    assert group["status"] == "absent"
    assert all(inherited["singletons"]) and all(row["passing_origins"] for row in inherited["pairs"])
    core = tuple(packet[i] for i in indices)
    grades = Counter()
    weaker = Counter()
    first_witness = None
    status = "complete"
    for u, v in product(range(PERIOD), repeat=2):
        if time.process_time() >= deadline:
            status = "capped"
            break
        origins = (0, u, v)
        occupied = supports(core, PERIOD, origins)
        baseline = literal_grade(occupied, ALPHABET, ARMS[2])[0]
        stronger = literal_book(occupied, ALPHABET)[0]
        assert stronger != "passes"
        grades[stronger] += 1
        weaker[baseline] += 1
        if baseline == "passes" and first_witness is None:
            first_witness = describe(core, PERIOD, ALPHABET, ARMS[2], origins)
    if status == "complete":
        assert sum(grades.values()) == PERIOD**2
    return {
        "panel_indices": indices, "status": status, "literal_stronger": dict(grades),
        "literal_weaker": dict(weaker), "first_weaker_witness": first_witness,
    }


def main():
    out = OUT / "audit.json"
    assert not out.exists()
    began, start = time.process_time(), utc()
    packet, hashes = load_eyes()
    literal = physical_bodies()
    assert packet == literal
    assert all(read(name)["pins"] == pins() for name in ("qualification", "plants", "eyes", "replay"))
    for name in ("eyes", "replay", "gaps_packed", "gaps_literal", "codebook", "disjoint_book", "extra_ban"):
        assert read(name)["inputs_sha256"] == hashes

    no_shift = (0,) * len(LENGTHS)
    shared = intersections(supports(literal, PERIOD, no_shift))[13]
    assert shared == {5, 14, 21, 48}
    result = {
        "input_sha256": hashes, "tiny_coverage_checks": tiny_coverage(),
        "common_boundary_13_to_14": {g: evidence(literal, no_shift, (13,), g) for g in sorted(shared)},
    }
    result["followup_protocols_verified"] = protocol_pins()
    result["main"] = [pair_routes(a, b) for a, b in zip(read("eyes")["rows"], read("replay")["rows"])]
    result["disjoint_basic"] = pair_routes(read("gaps_packed"), read("gaps_literal"))
    for tag in ("disjoint_book", "extra_ban"):
        record = read(tag)
        result[tag] = pair_routes(record["primary"], record["literal"])
    codebook = read("codebook")
    result["W136_strong_vectors"] = [
        {"origins": row["origins"], "W136_witness": row["w136_vector"],
         **conflicting_glyph(literal, row["origins"])}
        for row in codebook["historical"] if row["w136_vector"] in (6, 10)
    ]
    assert len(result["W136_strong_vectors"]) == 2

    result["two_active_transpose"] = read("transpose")["tree"]["status"]
    result["disjoint_literal_site_search"] = read("disjoint_replay")["tree"]["status"]
    triple = read("extra_exact")
    result["three_active_exact"] = {name: triple[name]["tree"]["status"]
                                    for name in ("primary", "literal")}
    continuation = read("extra_continue")
    result["three_active_exact"]["continuation"] = continuation["tree"]["status"]
    result["smallest_core_replay"] = no_pruning_core(literal, began + 17.5)
    frozen = NOTE.read_text().split("### Follow-up I", 1)[1].split("\n\n### ", 1)[0].strip()
    result["smallest_core_protocol_sha256"] = sha(frozen.encode())
    stages = ("qualification", "plants", "eyes", "replay", "gaps_qualify", "gaps_packed", "gaps_literal",
              "codebook", "disjoint_book", "extra_ban", "transpose", "disjoint_replay",
              "extra_exact", "subsets", "extra_continue")
    result["receipt_bytes"] = sum((OUT / (stage + ".json")).stat().st_size for stage in stages)
    result["reported_stage_cpu_seconds"] = sum(read(stage)["cpu_seconds"] for stage in stages)
    result["cpu_seconds"] = time.process_time() - began
    result.update(start_utc=start, end_utc=utc(),
                  code_sha256=sha(Path(__file__).read_bytes()))
    assert result["reported_stage_cpu_seconds"] + result["cpu_seconds"] + 8 < 2400
    assert all((OUT / (stage + ".json")).stat().st_size < 2**20 for stage in stages)
    blob = json.dumps(result, sort_keys=True, indent=2) + "\n"
    assert result["receipt_bytes"] + len(blob.encode()) < 5 * 2**20
    out.write_text(blob)
    print(out.relative_to(OUT.parent.parent), result["reported_stage_cpu_seconds"],
          result["receipt_bytes"], result["end_utc"], flush=True)


if __name__ == "__main__":
    main()
