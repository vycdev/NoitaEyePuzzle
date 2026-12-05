"""Screen four held-out streams against chart-independent W394 repeat constraints."""

import json
from itertools import combinations, groupby
import random
import resource
from time import perf_counter, process_time

import literal
import repeat_masks as mask
import repeat_reference as reference
import w394_model as model
from w394_replay import emit

SEED = 394120521
ORDERED_DRIVES = ((5, 7, 7, 9), (9, 7, 7, 5))
CPU_LIMIT = 1800


def brute(source, wire, rates, modulus):
    return any(all(((source[i] + d * i) % modulus == (source[j] + d * j) % modulus)
                   == (wire[i] == wire[j]) for i, j in combinations(range(len(wire)), 2))
               for d in rates)


def toy_checks():
    rng = random.Random(SEED)
    trials = checked = 0
    for modulus in (5, 7, 11):
        for toy in range(72):
            size = rng.randint(2, modulus)
            stream = bytes(rng.randrange(modulus) for _ in range(4 * modulus))
            starts = len(stream) - size + 1
            if toy % 2:
                p = rng.randrange(starts)
                d = rng.randrange(modulus)
                chart = rng.sample(range(modulus), modulus)
                wire = tuple(chart[(rank + i * d) % modulus]
                             for i, rank in enumerate(stream[p:p + size]))
            else:
                wire = tuple(rng.randrange(modulus) for _ in range(size))
            space = mask.source_differences(stream, size - 1, modulus)
            domain = (1 << starts) - 1
            for rates in (tuple(range(modulus)), tuple(sorted(rng.sample(range(modulus), 2)))):
                out = mask.support(0, mask.pair_constraints(wire), rates, space, domain, modulus)
                for i in range(starts):
                    plain = stream[i:i + size]
                    truth = brute(plain, wire, rates, modulus)
                    if truth != bool((out >> i) & 1) or truth != bool(reference.admissible(plain, wire, rates, modulus)):
                        raise AssertionError((modulus, wire, plain, rates, "tiny census disagreement"))
                    checked += 1
                trials += 1
    return {"toy_menus": trials, "toy_windows_checked": checked}


def fixture_checks():
    rng = random.Random(SEED + 1)
    pairs_checked = 0
    for law in model.LAWS:
        for text in literal.PLANTS.values():
            template = literal.fixture_wires(text)
            values = emit(template, text, law)[2:]
            p = 0
            relabel = rng.sample(range(83), 83)
            for pair, row in groupby(template.slots[2:], key=lambda slot: slot.cell.pair):
                n = len(tuple(row))
                wire = values[p:p + n]
                variant = tuple(relabel[c] for c in wire)
                drive = model.MATERIALS[law.order[pair % 4]].room
                ranks = bytes(model.RANKS[c] for c in text[p:p + n])
                padding = bytes(rng.randrange(30) for _ in range(12))
                stream = padding + ranks + padding[::-1]
                width = len(stream) - n + 1
                domain = (1 << width) - 1
                table = mask.source_differences(stream, n - 1)
                options = (drive,), mask.ROOM_RATES, tuple(range(83))
                for rates in options:
                    direct = sum(1 << i for i in range(width)
                                 if reference.admissible(stream[i:i + n], wire, rates))
                    baseline = mask.support(0, mask.pair_constraints(wire), rates, table, domain)
                    altered = mask.support(0, mask.pair_constraints(variant), rates, table, domain)
                    if baseline != direct or altered != direct or not baseline & (1 << len(padding)):
                        raise AssertionError("Natural fixture or relabeling failed")
                p += n
                pairs_checked += 1
            if p != len(text):
                raise AssertionError("A natural fixture escaped the row census")
    adjacent_decoy = (10, 9, 10, 18, 25), (10, 9, 82, 18, 25)
    ranks = bytes((10, 4, 0, 3, 5))
    actual, broken = adjacent_decoy
    if not reference.admissible(ranks, actual, (5,)) or reference.admissible(ranks, broken, (5,)):
        raise AssertionError("Repeat-sensitive rejection failed")
    if any(a == b for row in adjacent_decoy for a, b in zip(row, row[1:])):
        raise AssertionError("Repeat-sensitive decoy did not preserve the adjacency pattern")
    return {"full_natural_fixture_pairs": pairs_checked, "relabelled_fixture_pairs": pairs_checked,
            "nonadjacent_repeat_decoy": "passed adjacency and failed the exact drive-5 law"}


def payloads_from_csv(wires):
    return {panel: tuple(tuple(slot.cell.value for slot in row) for _, row in
                         groupby(wire.slots[2:], key=lambda slot: slot.cell.pair))
            for panel, wire in wires.items()}


def held_out_streams():
    for lang in model.LANGUAGES:
        source = model.halves(lang)[1]
        yield f"{lang}-spaced", source
        yield f"{lang}-letters", bytes(c for c in source if c < 29)


def main():
    start, wall, cpu = model.utc(), perf_counter(), process_time()
    resource.setrlimit(resource.RLIMIT_CPU, (CPU_LIMIT, CPU_LIMIT + 1))
    preflight = {**toy_checks(), **fixture_checks()}
    groups, wires = model.read_eye()
    read_rows = payloads_from_csv(wires)
    pinned_rows = {panel: (rows[0][2:],) + rows[1:] for panel, rows in groups.items()}
    if read_rows != pinned_rows:
        raise AssertionError("Independent CSV wire rows disagree")
    if any(a == b for rows in pinned_rows.values() for row in rows for a, b in zip(row, row[1:])):
        raise AssertionError("Independent adjacency prefix path requires no Eye doubles")
    max_gap = max(len(row) for panel in pinned_rows.values() for row in panel) - 1
    all_streams = {}
    for stream_name, source in held_out_streams():
        stream_wall = perf_counter()
        by_panel = {}
        maps = mask.source_differences(source, max_gap)
        for panel in model.PANELS:
            a = mask.screen(source, maps, pinned_rows[panel], ORDERED_DRIVES)
            b = reference.screen(source, read_rows[panel], ORDERED_DRIVES)
            if a != b:
                raise AssertionError((stream_name, panel, "independent repeat check mismatch", a, b))
            by_panel[panel] = a
            print(model.utc(), stream_name, panel, a["positions"],
                  [entry["count"] for entry in a["matches"].values()],
                  a["at_most_failed_rows"], flush=True)
        all_streams[stream_name] = {"length": len(source), "panels": by_panel,
                                    "wall_seconds": perf_counter() - stream_wall}
        del maps
    summary = {"utc_start": start, "menus": ORDERED_DRIVES, "seed": SEED,
               "inputs": [model.pin(path) for path in [
                   model.CSV_PATH, model.JSON_PATH, *model.EDITIONS.values(), model.HERE / "repeat_census.py",
                   model.HERE / "repeat_masks.py", model.HERE / "repeat_reference.py"]],
               "fixed_controls": preflight, "streams": all_streams, "cpu_limit": CPU_LIMIT,
               "wall_seconds": perf_counter() - wall, "cpu_seconds": process_time() - cpu, "utc_end": model.utc()}
    model.write_json(model.RESULTS / "repeat_census.json", summary)
    print(summary["utc_end"], summary["wall_seconds"])


if __name__ == "__main__":
    main()
