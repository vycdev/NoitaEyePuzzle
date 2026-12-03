"""Frozen W068 base screen. Run from the repository root with Python -B."""

import argparse
from collections import Counter
from itertools import permutations, product
import json
from pathlib import Path
import random
import subprocess
import time

from closure import analyze, decide
from replay import absolute_clusters, independently_decide, read_rows, verify_certificate

ROOT = Path(__file__).resolve().parents[3]
OUTPUT = ROOT / "results/work/W068"
NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4")
SCHEDULE = (1, 2)
WIDTHS = (3, 4, 5)
SEED = 20261203068


def utc():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def save(name, value):
    serialized = json.dumps(value, separators=(",", ":"), sort_keys=True)
    with (OUTPUT / name).open("x", encoding="utf-8") as handle:
        handle.write(serialized + "\n")


def read_input():
    dataset = json.loads((ROOT / "data/derived/messages.json").read_text(encoding="utf-8"))["messages"]
    physical_reads = tuple(read_rows(dataset[name]["rows"]) for name in NAMES)
    numeric_reads = tuple(tuple(dataset[name]["values"]) for name in NAMES)
    assert numeric_reads == physical_reads
    bodies = tuple(values[1:] for values in numeric_reads)
    physical_bodies = tuple(values[1:] for values in physical_reads)
    assert all(body[0] == 66 for body in bodies)
    assert set().union(*map(set, bodies)) == set(range(83))
    return bodies, physical_bodies


def check_partition(bodies, labels, width, phases, physical_bodies=None):
    closure = analyze(bodies, labels, width, SCHEDULE, phases)
    components = closure.component_vector()
    decision = decide(labels, width, components)
    other = absolute_clusters(
        physical_bodies if physical_bodies is not None else bodies, labels, width, SCHEDULE, phases
    )
    assert other == components, (width, phases)
    biggest = None if decision.largest_boundary is None else len(decision.largest_boundary)
    assert independently_decide(labels, width, other) == (
        decision.duplicate is not None, decision.distinct_words, biggest
    ), (width, phases)
    return closure, decision


def literal_masks(width, alphabet_size):
    words = tuple(product(range(alphabet_size), repeat=width))
    keys = tuple(permutations(words, 3))
    counts = {}
    for a, b, length in product(range(3), range(3), SCHEDULE):
        flags = bytearray((len(keys) + 7) // 8)
        for index, key in enumerate(keys):
            if key[a][-length:] == key[b][:length]:
                flags[index // 8] |= 1 << (index % 8)
        counts[a, b, length] = int.from_bytes(flags, "little")
    return counts, len(keys)


def tiny_controls():
    cases = tuple(product(range(3), repeat=2)) + tuple(product(range(3), repeat=3))
    labels = tuple(range(3))
    report = {}
    for width in WIDTHS:
        literal, key_count = literal_masks(width, 2)
        body_masks = {}
        for body, phase in product(cases, range(2)):
            admissible = (1 << key_count) - 1
            for position in range(len(body) - 1):
                length = 1 + ((position + phase) % 2)
                admissible &= literal[body[position], body[position + 1], length]
            body_masks[body, phase] = admissible
        counts = Counter()
        for bodies in product(cases, repeat=2):
            for phases in product(range(2), repeat=2):
                _, decision = check_partition(bodies, labels, width, phases)
                solution = bool(body_masks[bodies[0], phases[0]] & body_masks[bodies[1], phases[1]])
                assert not solution or decision.survives, (bodies, width, phases)
                counts["phase_cases"] += 1
                counts["literal_binary_sat"] += solution
                counts["forced_rejects"] += not decision.survives
                counts["binary_unsat_survivors"] += decision.survives and not solution
        report[width] = {"literal_codebooks": key_count, **counts}
    return report


def cyclic_plant(width, rng):
    steps = tuple(width - SCHEDULE[index % 2] for index in range(82))
    starts = [0]
    for step in steps:
        starts.append(starts[-1] + step)
    cycle_size = starts.pop()
    for attempt in range(1, 101):
        source = tuple(rng.randrange(30) for _ in range(cycle_size))
        source_with_wrap = source + source[:width - 1]
        book = [source_with_wrap[start:start + width] for start in starts]
        if len(set(book)) == 82:
            break
    else:
        raise AssertionError("could not find a unique cyclic inventory")
    offsets = rng.sample(range(82), k=8)
    phases = tuple(offset % 2 for offset in offsets)
    bodies = [tuple((offset + cell) % 82 for cell in range(90 + index))
              for index, offset in enumerate(offsets)]
    final_word = book[bodies[-1][-1]]
    alternative = next(final_word[:-1] + (letter,) for letter in range(30)
                       if final_word[:-1] + (letter,) not in book)
    book.append(alternative)
    bodies[-1] = bodies[-1][:-1] + (82,)
    assert set().union(*map(set, bodies)) == set(range(83))
    for index, (body, phase) in enumerate(zip(bodies, phases)):
        source_clock = starts[offsets[index]]
        for cell, label in enumerate(body):
            expected = tuple(source[(source_clock + char) % cycle_size] for char in range(width))
            if index == 7 and cell == len(body) - 1:
                expected = expected[:-1] + (alternative[-1],)
            assert book[label] == expected
            source_clock += width - (1 if (cell + phase) % 2 == 0 else 2)
    return bodies, book, phases, attempt


def verify_words(bodies, book, phases):
    assert len(set(book)) == len(book)
    for body, phase in zip(bodies, phases):
        for cell, (left, right) in enumerate(zip(body, body[1:])):
            length = 1 + ((cell + phase) % 2)
            assert book[left][-length:] == book[right][:length]


def synthetic_controls():
    rng = random.Random(SEED)
    plants = []
    for width in WIDTHS:
        for _ in range(2):
            bodies, book, phases, attempt = cyclic_plant(width, rng)
            verify_words(bodies, book, phases)
            _, decision = check_partition(bodies, tuple(range(83)), width, phases)
            assert decision.survives
            plants.append({"width": width, "starts": phases, "attempt": attempt,
                           "distinct_words": decision.distinct_words,
                           "max_boundary": len(decision.largest_boundary or [])})

    boundary_controls = []
    for width, n in [(5, 30), (5, 31), (4, 31)]:
        bodies = [(0, x) for x in range(1, n)] + [(x, 0) for x in range(1, n)] + [(1, 2)]
        phases = (1,) * len(bodies)
        labels = tuple(range(n))
        closure, decision = check_partition(bodies, labels, width, phases)
        if width == 5:
            verify_words(bodies, [(0, 0, label, 0, 0) for label in labels], phases)
            assert decision.duplicate is None and len(decision.largest_boundary) == n
        if n == 30:
            assert decision.survives
        elif width == 5:
            assert decision.overflow is not None
            equations = closure.evidence(decision.overflow, (0, 1, 3, 4))
            verify_certificate(bodies, labels, width, SCHEDULE, phases, decision.overflow, equations, "overflow")
        else:
            assert decision.duplicate is not None and decision.distinct_words == 1
            equations = closure.evidence(decision.duplicate, range(width))
            verify_certificate(bodies, labels, width, SCHEDULE, phases, decision.duplicate, equations, "duplicate")
        boundary_controls.append({"width": width, "labels": n, "survives": decision.survives,
                                  "dup": decision.duplicate is not None, "overflow": decision.overflow is not None})
    return {"seed": SEED, "full_inventory_plants": plants, "boundary_controls": boundary_controls,
            "tiny_literal": tiny_controls()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("controls", "eyes"))
    args = parser.parse_args()
    start = utc()
    clock = time.perf_counter()
    if args.stage == "controls":
        controls = synthetic_controls()
        controls.update(start_utc=start, end_utc=utc(), wall_seconds=time.perf_counter() - clock)
        save("controls.json", controls)
        print(json.dumps(controls, sort_keys=True))
        return

    assert (OUTPUT / "controls.json").exists(), "run controls first"
    bodies, physical = read_input()
    labels = tuple(range(83))
    summary = {}
    for width in WIDTHS:
        count = Counter()
        unique_word_counts = Counter()
        boundary_sizes = Counter()
        certs = []
        for mask in range(1 << len(bodies)):
            phases = tuple((mask >> index) & 1 for index in range(len(bodies)))
            closure, decision = check_partition(bodies, labels, width, phases, physical)
            count["settings"] += 1
            count["survivors"] += decision.survives
            unique_word_counts[decision.distinct_words] += 1
            if width == 5:
                boundary_sizes[len(decision.largest_boundary)] += 1
            case = {"phase_mask": mask}
            for kind, selection, coordinates in (
                ("duplicate", decision.duplicate, range(width)),
                ("overflow", decision.overflow, (0, 1, 3, 4)),
            ):
                if selection is None:
                    continue
                count[kind] += 1
                edges = closure.evidence(selection, coordinates)
                verify_certificate(physical, labels, width, SCHEDULE, phases, selection, edges, kind)
                count["equations_replayed"] += len(edges)
                case[kind] = {"labels": selection, "edges": edges}
            certs.append(case)
        save(f"certificates_w{width}.json", certs)
        summary[width] = {**count, "distinct_signatures_histogram": unique_word_counts,
                          "largest_boundary_histogram": boundary_sizes}
    result = {"start_utc": start, "end_utc": utc(), "wall_seconds": time.perf_counter() - clock,
              "bodies": NAMES, "body_lengths": list(map(len, bodies)), "labels": len(labels),
              "physical_values_checked_including_marker": sum(map(len, bodies)) + len(bodies),
              "adjacencies": sum(len(body) - 1 for body in bodies),
              "distinct_ordered_adjacencies": len({(a, b) for body in bodies for a, b in zip(body, body[1:])}),
              "schedule": SCHEDULE, "widths": summary}
    save("base.json", result)
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
